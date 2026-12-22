import asyncio
import json
import queue
import shutil
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

import harness_engine as engine

STAGE_WEIGHTS = {
    "transcribing": (0.0, 0.45),
    "filtering": (0.45, 0.60),
    "cutting": (0.60, 1.0),
}
TERMINAL_STATUSES = {"done", "error", "cancelled"}

app = FastAPI(title="ClipCut AI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_jobs_lock = threading.Lock()
_jobs: dict[str, dict] = {}
_cancel_events: dict[str, threading.Event] = {}
_job_queue: queue.Queue[str] = queue.Queue()
_job_subscribers: dict[str, list[tuple[asyncio.AbstractEventLoop, asyncio.Queue]]] = {}
_jobs_file = engine.LOG_DIR / "jobs_history.json"


def _sanitize_filename(filename: str) -> str:
    """Keep only a safe basename for uploaded or output files."""
    name = Path(filename).name.strip()
    if not name or name in {".", ".."}:
        raise HTTPException(status_code=400, detail="Invalid filename.")
    return name


def _save_jobs_history() -> None:
    """Persist job summaries to disk so state survives container restarts."""
    try:
        engine.ensure_directories()
        snapshot = list(_jobs.values())
        _jobs_file.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"Warning: failed to persist job history: {exc}")


def _load_jobs_history() -> None:
    """Load persisted job summaries from disk on startup."""
    if not _jobs_file.exists():
        return
    try:
        items = json.loads(_jobs_file.read_text(encoding="utf-8"))
        for item in items:
            job_id = item.get("job_id")
            if not job_id:
                continue
            if item.get("status") in {"queued", "running"}:
                item["status"] = "error"
                item["stage"] = "error"
                item["error"] = "Interrupted by container restart."
                item["message"] = "Interrupted by container restart."
            _jobs[job_id] = item
    except Exception as exc:
        print(f"Warning: failed to load job history: {exc}")


def _notify_subscribers(job_id: str, payload: dict) -> None:
    """Push a copy of the job state to all active SSE listeners."""
    listeners = _job_subscribers.get(job_id, [])
    encoded = json.dumps(payload)
    for loop, async_q in list(listeners):
        try:
            loop.call_soon_threadsafe(async_q.put_nowait, encoded)
        except Exception:
            pass


def _compute_clip_progress(stage: str, stage_progress: float) -> float:
    """Map a per-clip stage and stage percentage to 0..100 clip progress."""
    start_w, end_w = STAGE_WEIGHTS.get(stage, (0.0, 1.0))
    clamped = max(0.0, min(100.0, stage_progress))
    return round((start_w + (end_w - start_w) * (clamped / 100.0)) * 100.0, 1)


def _update_job_from_event(job_id: str, event: dict) -> None:
    """Apply a pipeline progress event to the tracked job dictionary."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job or job.get("status") in TERMINAL_STATUSES:
            return

        stage = event.get("stage", "running")
        stage_progress = float(event.get("stage_progress", 0.0))
        clip_index = int(event.get("clip_index", 1))
        total_clips = max(len(job["clips"]), 1)
        message = event.get("message", "")

        job["stage"] = stage
        job["message"] = message

        if stage == "joining":
            for clip in job["clips"]:
                if clip["status"] != "done":
                    clip["status"] = "done"
                    clip["stage"] = "done"
                    clip["progress"] = 100.0
            join_portion = max(0.0, min(100.0, stage_progress)) / 100.0
            job["overall_progress"] = round(90.0 + join_portion * 10.0, 1)
        else:
            idx = max(0, min(clip_index - 1, total_clips - 1))
            for i, clip in enumerate(job["clips"]):
                if i < idx:
                    clip["status"] = "done"
                    clip["stage"] = "done"
                    clip["progress"] = 100.0
                elif i == idx:
                    clip["status"] = "running"
                    clip["stage"] = stage
                    clip["progress"] = _compute_clip_progress(stage, stage_progress)
                    clip["message"] = message

            clip_avg = sum(c["progress"] for c in job["clips"]) / total_clips
            job["overall_progress"] = round(clip_avg * 0.9, 1)

        snapshot = json.loads(json.dumps(job))

    _notify_subscribers(job_id, snapshot)


def _worker_loop() -> None:
    """Process queued video jobs sequentially so CPU and RAM remain stable."""
    while True:
        job_id = _job_queue.get()
        job_temp_dir = engine.TEMP_DIR / job_id
        concat_filename = f"concat_list_{job_id}.txt"
        try:
            with _jobs_lock:
                job = _jobs.get(job_id)
                cancel_event = _cancel_events.get(job_id)
                if not job or job.get("status") == "cancelled" or (cancel_event and cancel_event.is_set()):
                    if job and job.get("status") != "cancelled":
                        job["status"] = "cancelled"
                        job["stage"] = "cancelled"
                        job["message"] = "Cancelled before processing started."
                        job["finished_at"] = time.time()
                        _save_jobs_history()
                        snapshot = json.loads(json.dumps(job))
                    else:
                        snapshot = None
                    if snapshot:
                        _notify_subscribers(job_id, snapshot)
                    continue

                job["status"] = "running"
                job["stage"] = "transcribing"
                job["message"] = "Starting pipeline..."
                job["started_at"] = time.time()
                input_paths = [engine.INPUT_DIR / clip["name"] for clip in job["clips"]]
                output_name = job["output_name"]
                csv_filename = job["csv_filename"]
                snapshot = json.loads(json.dumps(job))

            _notify_subscribers(job_id, snapshot)

            result = engine.run_harness(
                video_files=input_paths,
                output_name=output_name,
                csv_filename=csv_filename,
                progress_callback=lambda ev, jid=job_id: _update_job_from_event(jid, ev),
                temp_dir=job_temp_dir,
                concat_filename=concat_filename,
                cancel_check=cancel_event.is_set if cancel_event else None,
            )

            with _jobs_lock:
                job = _jobs.get(job_id)
                if job:
                    job["status"] = "done"
                    job["stage"] = "done"
                    job["overall_progress"] = 100.0
                    job["finished_at"] = time.time()
                    job["output_video"] = (
                        Path(result["output_video"]).name if result["output_video"] else None
                    )
                    job["csv_filename"] = (
                        Path(result["csv_path"]).name if result["csv_path"] else csv_filename
                    )
                    job["edl_rows"] = result["edl_rows"]
                    job["total_segments"] = result["total_segments"]
                    job["kept_segments"] = result["kept_segments"]
                    job["message"] = (
                        f"Completed. Kept {result['kept_segments']} of "
                        f"{result['total_segments']} segments."
                    )
                    for clip in job["clips"]:
                        clip["status"] = "done"
                        clip["stage"] = "done"
                        clip["progress"] = 100.0
                    _save_jobs_history()
                    snapshot = json.loads(json.dumps(job))
                else:
                    snapshot = None

            if snapshot:
                _notify_subscribers(job_id, snapshot)
        except engine.JobCancelledError:
            with _jobs_lock:
                job = _jobs.get(job_id)
                if job:
                    job["status"] = "cancelled"
                    job["stage"] = "cancelled"
                    job["message"] = "Cancelled by user."
                    job["finished_at"] = time.time()
                    for clip in job["clips"]:
                        if clip["status"] in {"queued", "running"}:
                            clip["status"] = "cancelled"
                            clip["stage"] = "cancelled"
                    _save_jobs_history()
                    snapshot = json.loads(json.dumps(job))
                else:
                    snapshot = None
            if snapshot:
                _notify_subscribers(job_id, snapshot)
        except Exception as exc:
            with _jobs_lock:
                job = _jobs.get(job_id)
                if job:
                    job["status"] = "error"
                    job["stage"] = "error"
                    job["error"] = str(exc)
                    job["message"] = f"Job failed: {exc}"
                    job["finished_at"] = time.time()
                    _save_jobs_history()
                    snapshot = json.loads(json.dumps(job))
                else:
                    snapshot = None
            if snapshot:
                _notify_subscribers(job_id, snapshot)
        finally:
            shutil.rmtree(job_temp_dir, ignore_errors=True)
            concat_path = engine.LOG_DIR / concat_filename
            if concat_path.exists():
                concat_path.unlink(missing_ok=True)
            _job_queue.task_done()


@app.on_event("startup")
def on_startup() -> None:
    """Initialize directories, load history, and start the background job worker."""
    engine.ensure_directories()
    _load_jobs_history()
    worker = threading.Thread(target=_worker_loop, daemon=True)
    worker.start()


@app.get("/api/health")
def health_check() -> dict:
    """Report backend, Ollama, and FFmpeg readiness."""
    ollama_ready = False
    ollama_models: list[str] = []
    try:
        client = engine.get_ollama_client()
        listed = client.list()
        models = getattr(listed, "models", None) or listed.get("models", [])
        ollama_models = [
            getattr(m, "model", None) or m.get("name", "") for m in models
        ]
        ollama_ready = True
    except Exception:
        ollama_ready = False

    ffmpeg_ready = shutil.which("ffmpeg") is not None
    return {
        "status": "ok",
        "ffmpeg_ready": ffmpeg_ready,
        "ollama_ready": ollama_ready,
        "ollama_host": engine.OLLAMA_HOST,
        "ollama_model": engine.OLLAMA_MODEL,
        "ollama_models": ollama_models,
        "whisper_model": engine.WHISPER_MODEL_NAME,
        "whisper_device": engine.WHISPER_DEVICE,
        "whisper_compute_type": engine.WHISPER_COMPUTE_TYPE,
    }


@app.get("/api/inputs")
def list_inputs() -> dict:
    """List video files currently stored in the inputs volume."""
    engine.ensure_directories()
    files = engine.discover_input_videos()
    return {
        "files": [
            {
                "name": path.name,
                "size_bytes": path.stat().st_size,
                "modified_at": path.stat().st_mtime,
            }
            for path in files
        ]
    }


@app.delete("/api/inputs/{filename}")
def delete_input(filename: str) -> dict:
    """Remove an input video file from the inputs volume."""
    safe_name = _sanitize_filename(filename)
    target = engine.INPUT_DIR / safe_name
    if not target.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    target.unlink()
    return {"deleted": safe_name}


@app.post("/api/jobs")
async def create_job(
    files: list[UploadFile] = File(default=[]),
    existing_files: Optional[str] = Form(default=None),
    output_name: Optional[str] = Form(default=None),
) -> dict:
    """Upload clips or pick existing inputs and enqueue a video processing job."""
    engine.ensure_directories()
    selected_names: list[str] = []

    for upload in files:
        if not upload.filename:
            continue
        safe_name = _sanitize_filename(upload.filename)
        if Path(safe_name).suffix.lower() not in engine.SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format: {safe_name}",
            )
        destination = engine.INPUT_DIR / safe_name
        with open(destination, "wb") as buffer:
            while chunk := await upload.read(1024 * 1024):
                await asyncio.to_thread(buffer.write, chunk)
        if safe_name not in selected_names:
            selected_names.append(safe_name)

    if existing_files:
        try:
            parsed = json.loads(existing_files)
            if not isinstance(parsed, list):
                raise ValueError("existing_files must be a JSON array.")
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        for item in parsed:
            safe_name = _sanitize_filename(str(item))
            target = engine.INPUT_DIR / safe_name
            if not target.exists():
                raise HTTPException(
                    status_code=404, detail=f"Input file not found: {safe_name}"
                )
            if safe_name not in selected_names:
                selected_names.append(safe_name)

    if not selected_names:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one video upload or existing input file.",
        )

    job_id = uuid.uuid4().hex[:10]
    safe_output = _sanitize_filename(output_name or f"final_{job_id}.mp4")
    if not safe_output.lower().endswith(".mp4"):
        safe_output = f"{safe_output}.mp4"
    csv_filename = f"edit_decision_list_{job_id}.csv"

    job_record = {
        "job_id": job_id,
        "status": "queued",
        "stage": "queued",
        "overall_progress": 0.0,
        "message": f"Queued {len(selected_names)} clip(s)",
        "error": None,
        "created_at": time.time(),
        "started_at": None,
        "finished_at": None,
        "output_name": safe_output,
        "output_video": None,
        "csv_filename": csv_filename,
        "total_segments": 0,
        "kept_segments": 0,
        "edl_rows": [],
        "clips": [
            {
                "name": name,
                "status": "queued",
                "stage": "queued",
                "progress": 0.0,
                "message": "Waiting in queue",
            }
            for name in selected_names
        ],
    }

    with _jobs_lock:
        _jobs[job_id] = job_record
        _cancel_events[job_id] = threading.Event()
        _save_jobs_history()

    _job_queue.put(job_id)
    return job_record


@app.post("/api/jobs/{job_id}/cancel")
def cancel_job(job_id: str) -> dict:
    """Cancel a queued or running job so later queued jobs can proceed."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        if job["status"] in TERMINAL_STATUSES:
            return json.loads(json.dumps(job))

        cancel_event = _cancel_events.setdefault(job_id, threading.Event())
        cancel_event.set()

        if job["status"] == "queued":
            job["status"] = "cancelled"
            job["stage"] = "cancelled"
            job["message"] = "Cancelled by user."
            job["finished_at"] = time.time()
            for clip in job["clips"]:
                clip["status"] = "cancelled"
                clip["stage"] = "cancelled"
            _save_jobs_history()
        else:
            job["message"] = "Cancelling after active step..."

        snapshot = json.loads(json.dumps(job))

    _notify_subscribers(job_id, snapshot)
    return snapshot


@app.delete("/api/jobs/{job_id}")
def delete_job(job_id: str) -> dict:
    """Remove a finished or cancelled job from history."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        if job["status"] == "running":
            raise HTTPException(
                status_code=409,
                detail="Cancel the running job before deleting it.",
            )
        if job["status"] == "queued":
            cancel_event = _cancel_events.setdefault(job_id, threading.Event())
            cancel_event.set()
        _jobs.pop(job_id, None)
        _cancel_events.pop(job_id, None)
        _save_jobs_history()
    return {"deleted": job_id}


@app.get("/api/jobs")
def list_jobs() -> dict:
    """Return all jobs sorted newest first."""
    with _jobs_lock:
        ordered = sorted(
            _jobs.values(),
            key=lambda item: item.get("created_at", 0),
            reverse=True,
        )
        return {"jobs": json.loads(json.dumps(ordered))}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str) -> dict:
    """Return status and EDL details for a single job."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        return json.loads(json.dumps(job))


@app.get("/api/jobs/{job_id}/events")
async def stream_job_events(job_id: str) -> StreamingResponse:
    """Stream real-time Server-Sent Events for a job's progress."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        initial = json.loads(json.dumps(job))

    loop = asyncio.get_running_loop()
    async_q: asyncio.Queue[str] = asyncio.Queue()
    _job_subscribers.setdefault(job_id, []).append((loop, async_q))

    async def event_generator():
        try:
            yield f"data: {json.dumps(initial)}\n\n"
            if initial["status"] in TERMINAL_STATUSES:
                return
            while True:
                try:
                    data = await asyncio.wait_for(async_q.get(), timeout=15.0)
                    yield f"data: {data}\n\n"
                    parsed = json.loads(data)
                    if parsed.get("status") in TERMINAL_STATUSES:
                        break
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            subs = _job_subscribers.get(job_id, [])
            _job_subscribers[job_id] = [
                pair for pair in subs if pair[1] is not async_q
            ]

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/jobs/{job_id}/output")
def download_output(
    job_id: str, download: bool = False, file: str = "video"
) -> FileResponse:
    """Serve or download the rendered MP4 output or CSV EDL for a completed job."""
    if file == "csv":
        return download_csv(job_id)

    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        output_video = job.get("output_video")

    if not output_video:
        raise HTTPException(status_code=404, detail="Output video not ready.")
    path = engine.OUTPUT_DIR / _sanitize_filename(output_video)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Output video file missing.")

    headers = {}
    if download:
        headers["Content-Disposition"] = f'attachment; filename="{path.name}"'
    return FileResponse(path, media_type="video/mp4", headers=headers)


@app.get("/api/jobs/{job_id}/csv")
def download_csv(job_id: str) -> FileResponse:
    """Download the Edit Decision List CSV for a completed job."""
    with _jobs_lock:
        job = _jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        csv_filename = job.get("csv_filename")

    if not csv_filename:
        raise HTTPException(status_code=404, detail="CSV report not available.")
    path = engine.LOG_DIR / _sanitize_filename(csv_filename)
    if not path.exists():
        raise HTTPException(status_code=404, detail="CSV file missing.")

    return FileResponse(
        path,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{path.name}"'},
    )
