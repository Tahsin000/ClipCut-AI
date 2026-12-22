import csv
import json
import os
import subprocess
import threading
from pathlib import Path
from typing import Callable, Iterable, Optional

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.vad import VadOptions, get_speech_timestamps
import ollama
from tqdm import tqdm

INPUT_DIR = Path(os.getenv("INPUT_DIR", "inputs"))
TEMP_DIR = Path(os.getenv("TEMP_DIR", "temp_clips"))
LOG_DIR = Path(os.getenv("LOG_DIR", "logs"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "outputs"))

def _int_env(name: str, default: int) -> int:
    """Read an integer environment variable safely, falling back on blank values."""
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


WHISPER_MODEL_NAME = os.getenv("WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
WHISPER_CPU_THREADS = _int_env("WHISPER_CPU_THREADS", min(os.cpu_count() or 4, 8))
WHISPER_BEAM_SIZE = _int_env(
    "WHISPER_BEAM_SIZE", 1 if WHISPER_DEVICE == "cpu" else 5
)
WHISPER_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "").strip() or None

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_BATCH_SIZE = max(1, _int_env("OLLAMA_BATCH_SIZE", 40))
EXTRA_FILLERS = os.getenv("EXTRA_FILLERS", "").strip()

SUPPORTED_EXTENSIONS = (".mp4", ".mov", ".mkv", ".webm")
SAMPLE_RATE = 16000

_whisper_lock = threading.Lock()
_whisper_model: Optional[WhisperModel] = None

ProgressCallback = Callable[[dict], None]
CancelCheck = Callable[[], bool]


class JobCancelledError(Exception):
    """Raised when a running pipeline job is cancelled."""


def ensure_directories() -> None:
    """Create required working directories if they do not exist."""
    for directory in (INPUT_DIR, TEMP_DIR, LOG_DIR, OUTPUT_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def _check_cancelled(cancel_check: Optional[CancelCheck]) -> None:
    """Abort pipeline work promptly when cancellation has been requested."""
    if cancel_check is not None and cancel_check():
        raise JobCancelledError("Job cancelled by user.")


def get_whisper_model() -> WhisperModel:
    """Load and cache the faster-whisper model instance."""
    global _whisper_model
    if _whisper_model is not None:
        return _whisper_model

    with _whisper_lock:
        if _whisper_model is None:
            print(
                f"Loading Whisper model ({WHISPER_MODEL_NAME}, "
                f"device={WHISPER_DEVICE}, compute_type={WHISPER_COMPUTE_TYPE}, "
                f"cpu_threads={WHISPER_CPU_THREADS})..."
            )
            _whisper_model = WhisperModel(
                WHISPER_MODEL_NAME,
                device=WHISPER_DEVICE,
                compute_type=WHISPER_COMPUTE_TYPE,
                cpu_threads=WHISPER_CPU_THREADS,
            )
            print("Whisper model loaded.")
    return _whisper_model


def get_ollama_client() -> ollama.Client:
    """Return an Ollama client pointed at the configured host."""
    return ollama.Client(host=OLLAMA_HOST, timeout=120.0)


def _emit(callback: Optional[ProgressCallback], payload: dict) -> None:
    """Send a progress event if a callback is provided."""
    if callback is not None:
        callback(payload)


def _extract_audio_f32(video_path: Path) -> np.ndarray:
    """Decode audio to 16 kHz mono float32 PCM quickly via FFmpeg."""
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "-f",
        "f32le",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        if "does not contain any stream" in err or not proc.stdout:
            return np.zeros(0, dtype=np.float32)
        raise RuntimeError(f"FFmpeg audio decode failed for {video_path.name}: {err}")
    if not proc.stdout:
        return np.zeros(0, dtype=np.float32)
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def _group_speech_windows(
    speech_chunks: list[dict],
    sample_rate: int = SAMPLE_RATE,
    max_window_s: float = 28.0,
    max_gap_s: float = 0.6,
) -> list[tuple[int, int]]:
    """Group VAD speech timestamps into <=28s timeline windows for fast chunked progress."""
    if not speech_chunks:
        return []

    max_samples = int(max_window_s * sample_rate)
    max_gap_samples = int(max_gap_s * sample_rate)
    windows: list[tuple[int, int]] = []

    cur_start: Optional[int] = None
    cur_end: Optional[int] = None

    for chunk in speech_chunks:
        c_start = int(chunk["start"])
        c_end = int(chunk["end"])
        if c_end <= c_start:
            continue

        # Split oversized continuous speech regions into bounded windows.
        pos = c_start
        while pos < c_end:
            slice_end = min(pos + max_samples, c_end)
            if cur_start is None or cur_end is None:
                cur_start, cur_end = pos, slice_end
            elif (
                (pos - cur_end) <= max_gap_samples
                and (slice_end - cur_start) <= max_samples
            ):
                cur_end = slice_end
            else:
                windows.append((cur_start, cur_end))
                cur_start, cur_end = pos, slice_end
            pos = slice_end

    if cur_start is not None and cur_end is not None:
        windows.append((cur_start, cur_end))

    return windows


def generate_transcript(
    video_path: Path,
    progress_callback: Optional[ProgressCallback] = None,
    clip_index: int = 1,
    total_clips: int = 1,
    cancel_check: Optional[CancelCheck] = None,
) -> list[dict]:
    """Generate timestamped speech segments using FFmpeg audio decode, VAD, and chunked Whisper."""
    _check_cancelled(cancel_check)
    _emit(
        progress_callback,
        {
            "stage": "transcribing",
            "clip_name": video_path.name,
            "clip_index": clip_index,
            "total_clips": total_clips,
            "stage_progress": 2.0,
            "message": f"Loading Whisper ({WHISPER_MODEL_NAME})...",
        },
    )
    model = get_whisper_model()

    _check_cancelled(cancel_check)
    _emit(
        progress_callback,
        {
            "stage": "transcribing",
            "clip_name": video_path.name,
            "clip_index": clip_index,
            "total_clips": total_clips,
            "stage_progress": 5.0,
            "message": f"Extracting audio from {video_path.name}",
        },
    )
    audio = _extract_audio_f32(video_path)
    total_duration = round(len(audio) / SAMPLE_RATE, 2)
    if total_duration <= 0.05:
        _emit(
            progress_callback,
            {
                "stage": "transcribing",
                "clip_name": video_path.name,
                "clip_index": clip_index,
                "total_clips": total_clips,
                "stage_progress": 100.0,
                "message": "No audio stream found",
            },
        )
        return []

    _check_cancelled(cancel_check)
    _emit(
        progress_callback,
        {
            "stage": "transcribing",
            "clip_name": video_path.name,
            "clip_index": clip_index,
            "total_clips": total_clips,
            "stage_progress": 8.0,
            "message": f"Detecting speech regions ({total_duration:.1f}s)",
        },
    )
    speech_chunks = get_speech_timestamps(audio, VadOptions())
    windows = _group_speech_windows(speech_chunks)
    if not windows:
        _emit(
            progress_callback,
            {
                "stage": "transcribing",
                "clip_name": video_path.name,
                "clip_index": clip_index,
                "total_clips": total_clips,
                "stage_progress": 100.0,
                "message": "No speech regions detected",
            },
        )
        return []

    language = WHISPER_LANGUAGE
    if language is None:
        sample_parts = [audio[s:e] for s, e in windows[:6]]
        sample_audio = np.concatenate(sample_parts)[: 30 * SAMPLE_RATE]
        detected_lang, _, _ = model.detect_language(sample_audio)
        language = detected_lang

    print(
        f"Transcribing: {video_path.name} "
        f"(Total: {total_duration}s, windows={len(windows)}, lang={language}, beam={WHISPER_BEAM_SIZE})"
    )

    transcript_data: list[dict] = []
    seg_id = 0
    best_of = 1 if WHISPER_BEAM_SIZE <= 1 else 5
    temperature: float | list[float] = 0.0 if WHISPER_BEAM_SIZE <= 1 else [0.0, 0.2]

    with tqdm(
        total=len(windows),
        unit="win",
        bar_format="{l_bar}{bar}| {n}/{total} windows [{elapsed}<{remaining}]",
        colour="green",
    ) as pbar:
        for w_idx, (w_start, w_end) in enumerate(windows, start=1):
            _check_cancelled(cancel_check)
            offset_sec = w_start / SAMPLE_RATE
            win_end_sec = w_end / SAMPLE_RATE
            chunk_audio = audio[w_start:w_end]

            segments, _ = model.transcribe(
                chunk_audio,
                language=language,
                vad_filter=False,
                beam_size=WHISPER_BEAM_SIZE,
                best_of=best_of,
                temperature=temperature,
                condition_on_previous_text=False,
            )

            for seg in segments:
                text = seg.text.strip()
                if not text:
                    continue
                abs_start = round(max(offset_sec, offset_sec + seg.start), 2)
                abs_end = round(min(win_end_sec, offset_sec + seg.end), 2)
                if abs_end - abs_start < 0.08:
                    continue
                transcript_data.append(
                    {
                        "id": seg_id,
                        "start": abs_start,
                        "end": abs_end,
                        "text": text,
                    }
                )
                seg_id += 1

            pbar.update(1)
            pct = min(round(10.0 + (w_idx / len(windows)) * 90.0, 1), 99.5)
            _emit(
                progress_callback,
                {
                    "stage": "transcribing",
                    "clip_name": video_path.name,
                    "clip_index": clip_index,
                    "total_clips": total_clips,
                    "stage_progress": pct,
                    "message": (
                        f"Transcribed window {w_idx}/{len(windows)} "
                        f"({win_end_sec:.1f}s / {total_duration:.1f}s)"
                    ),
                },
            )

    _emit(
        progress_callback,
        {
            "stage": "transcribing",
            "clip_name": video_path.name,
            "clip_index": clip_index,
            "total_clips": total_clips,
            "stage_progress": 100.0,
            "message": f"Found {len(transcript_data)} speech segments",
        },
    )
    print(f"Found {len(transcript_data)} speech segments.")
    return transcript_data


def filter_with_ollama(
    transcript_data: list[dict],
    progress_callback: Optional[ProgressCallback] = None,
    clip_name: str = "",
    clip_index: int = 1,
    total_clips: int = 1,
    cancel_check: Optional[CancelCheck] = None,
) -> list[int]:
    """Use Ollama in bounded batches to keep meaningful speech and drop filler words."""
    if not transcript_data:
        return []

    print(f"Analyzing transcript with Ollama ({OLLAMA_MODEL})...")
    filler_examples = '"um", "uh", "ah", "erm", "like"'
    if EXTRA_FILLERS:
        extra_tokens = ", ".join(
            f'"{token.strip()}"'
            for token in EXTRA_FILLERS.split(",")
            if token.strip()
        )
        if extra_tokens:
            filler_examples = f"{filler_examples}, {extra_tokens}"

    batches = [
        transcript_data[i : i + OLLAMA_BATCH_SIZE]
        for i in range(0, len(transcript_data), OLLAMA_BATCH_SIZE)
    ]
    total_batches = len(batches)
    client = get_ollama_client()
    keep_ids: list[int] = []

    for b_idx, batch in enumerate(batches, start=1):
        _check_cancelled(cancel_check)
        pct = round(10.0 + ((b_idx - 1) / total_batches) * 85.0, 1)
        _emit(
            progress_callback,
            {
                "stage": "filtering",
                "clip_name": clip_name,
                "clip_index": clip_index,
                "total_clips": total_clips,
                "stage_progress": pct,
                "message": (
                    f"Filtering batch {b_idx}/{total_batches} "
                    f"({len(transcript_data)} segments) with {OLLAMA_MODEL}"
                ),
            },
        )

        simplified_text = [
            {"id": item["id"], "text": item["text"]} for item in batch
        ]
        valid_ids = {item["id"] for item in batch}

        prompt = f"""
You are a video editing assistant. Analyze these transcript segments.
Identify the segments that contain MEANINGFUL content and should be KEPT.
EXCLUDE segments that are only filler words (like {filler_examples}), silence, or false starts.

Return ONLY a JSON object with a single key "keep_ids" containing a list of integer IDs to keep.
Example output: {{"keep_ids": [0, 2, 3, 5]}}

Transcript:
{json.dumps(simplified_text, ensure_ascii=False)}
"""
        try:
            response = client.chat(
                model=OLLAMA_MODEL,
                messages=[{"role": "user", "content": prompt}],
                format="json",
                options={"temperature": 0.1},
            )
            result = json.loads(response["message"]["content"])
            batch_keep = [
                int(seg_id)
                for seg_id in result.get("keep_ids", [])
                if isinstance(seg_id, (int, str))
                and str(seg_id).isdigit()
                and int(seg_id) in valid_ids
            ]
            keep_ids.extend(batch_keep)
        except Exception as exc:
            print(
                f"Warning: Ollama batch {b_idx}/{total_batches} failed ({exc}). "
                "Keeping batch segments as fallback."
            )
            keep_ids.extend(item["id"] for item in batch)

    print(
        f"Ollama selected {len(keep_ids)}/{len(transcript_data)} segments to keep."
    )
    _emit(
        progress_callback,
        {
            "stage": "filtering",
            "clip_name": clip_name,
            "clip_index": clip_index,
            "total_clips": total_clips,
            "stage_progress": 100.0,
            "message": f"Selected {len(keep_ids)} of {len(transcript_data)} segments",
        },
    )
    return keep_ids


def cut_and_log_csv(
    video_path: Path,
    transcript_data: list[dict],
    keep_ids: list[int],
    csv_writer: csv.writer,
    progress_callback: Optional[ProgressCallback] = None,
    clip_index: int = 1,
    total_clips: int = 1,
    temp_dir: Optional[Path] = None,
    cancel_check: Optional[CancelCheck] = None,
) -> tuple[list[Path], list[dict]]:
    """Cut kept segments using FFmpeg and write rows to the edit decision list CSV."""
    ensure_directories()
    clip_dir = temp_dir or TEMP_DIR
    clip_dir.mkdir(parents=True, exist_ok=True)

    saved_clips: list[Path] = []
    edl_rows: list[dict] = []
    keep_set = set(keep_ids)
    total_segments = max(len(transcript_data), 1)

    with tqdm(
        total=len(transcript_data),
        desc="Cutting clips",
        unit="clip",
        colour="cyan",
    ) as pbar:
        for idx, item in enumerate(transcript_data, start=1):
            _check_cancelled(cancel_check)
            status = "KEEP" if item["id"] in keep_set else "DROP"

            if status == "KEEP":
                clip_name = f"{video_path.stem}_part_{item['id']}.mp4"
                clip_path = clip_dir / clip_name
                duration = round(max(item["end"] - item["start"], 0.05), 3)

                cmd = [
                    "ffmpeg",
                    "-nostdin",
                    "-y",
                    "-ss",
                    str(item["start"]),
                    "-i",
                    str(video_path),
                    "-t",
                    str(duration),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "ultrafast",
                    "-crf",
                    "23",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "128k",
                    "-avoid_negative_ts",
                    "make_zero",
                    str(clip_path),
                ]
                proc = subprocess.run(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                if proc.returncode != 0:
                    raise RuntimeError(
                        f"FFmpeg failed cutting {clip_name}: {proc.stderr.strip()}"
                    )
                saved_clips.append(clip_path)
                clip_file_str = str(clip_path)
            else:
                clip_file_str = "NONE"

            row = {
                "source_file": video_path.name,
                "segment_id": item["id"],
                "start": item["start"],
                "end": item["end"],
                "decision": status,
                "text": item["text"],
                "clip_path": clip_file_str,
            }
            edl_rows.append(row)
            csv_writer.writerow(
                [
                    row["source_file"],
                    row["segment_id"],
                    row["start"],
                    row["end"],
                    row["decision"],
                    row["text"],
                    row["clip_path"],
                ]
            )
            pbar.update(1)

            pct = round((idx / total_segments) * 100.0, 1)
            _emit(
                progress_callback,
                {
                    "stage": "cutting",
                    "clip_name": video_path.name,
                    "clip_index": clip_index,
                    "total_clips": total_clips,
                    "stage_progress": pct,
                    "message": f"Processed segment {idx}/{len(transcript_data)}",
                },
            )

    return saved_clips, edl_rows


def join_final_video(
    clip_paths: list[Path],
    output_name: str = "final_output.mp4",
    progress_callback: Optional[ProgressCallback] = None,
    log_dir: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    concat_filename: str = "concat_list.txt",
    cancel_check: Optional[CancelCheck] = None,
) -> Optional[Path]:
    """Concatenate kept clip files into a single final MP4 using FFmpeg."""
    if not clip_paths:
        print("No clips to join.")
        return None

    _check_cancelled(cancel_check)
    ensure_directories()
    active_log_dir = log_dir or LOG_DIR
    active_output_dir = output_dir or OUTPUT_DIR
    active_log_dir.mkdir(parents=True, exist_ok=True)
    active_output_dir.mkdir(parents=True, exist_ok=True)

    concat_file = active_log_dir / concat_filename
    with open(concat_file, "w", encoding="utf-8") as handle:
        for path in clip_paths:
            safe_path = str(path.resolve()).replace("'", "'\\''")
            handle.write(f"file '{safe_path}'\n")

    output_path = active_output_dir / output_name
    print(f"Joining {len(clip_paths)} clips into {output_path}...")
    _emit(
        progress_callback,
        {
            "stage": "joining",
            "clip_name": output_name,
            "clip_index": len(clip_paths),
            "total_clips": len(clip_paths),
            "stage_progress": 25.0,
            "message": f"Joining {len(clip_paths)} kept clips",
        },
    )

    cmd = [
        "ffmpeg",
        "-nostdin",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-c",
        "copy",
        str(output_path),
    ]
    proc = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"FFmpeg failed joining final video: {proc.stderr.strip()}"
        )

    _emit(
        progress_callback,
        {
            "stage": "joining",
            "clip_name": output_name,
            "clip_index": len(clip_paths),
            "total_clips": len(clip_paths),
            "stage_progress": 100.0,
            "message": f"Final video saved to {output_path}",
        },
    )
    print(f"Done. Final video saved at: {output_path}")
    return output_path


def discover_input_videos(input_dir: Optional[Path] = None) -> list[Path]:
    """List supported video files inside the input directory in sorted order."""
    directory = input_dir or INPUT_DIR
    if not directory.exists():
        return []
    return [
        path
        for path in sorted(directory.iterdir())
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]


def run_harness(
    video_files: Optional[Iterable[Path]] = None,
    output_name: str = "final_output.mp4",
    csv_filename: str = "edit_decision_list.csv",
    progress_callback: Optional[ProgressCallback] = None,
    temp_dir: Optional[Path] = None,
    log_dir: Optional[Path] = None,
    output_dir: Optional[Path] = None,
    concat_filename: str = "concat_list.txt",
    cancel_check: Optional[CancelCheck] = None,
) -> dict:
    """Run the end-to-end transcription, LLM filtering, cutting, and joining pipeline."""
    ensure_directories()
    active_log_dir = log_dir or LOG_DIR
    active_temp_dir = temp_dir or TEMP_DIR
    active_output_dir = output_dir or OUTPUT_DIR
    active_log_dir.mkdir(parents=True, exist_ok=True)

    selected_files = (
        [Path(vf) for vf in video_files]
        if video_files is not None
        else discover_input_videos()
    )
    if not selected_files:
        print("No video files found in inputs folder.")
        return {
            "output_video": None,
            "csv_path": None,
            "edl_rows": [],
            "kept_clips": [],
            "total_segments": 0,
            "kept_segments": 0,
        }

    total_clips = len(selected_files)
    print(f"Found {total_clips} video(s) to process.")
    all_kept_clips: list[Path] = []
    all_edl_rows: list[dict] = []
    csv_path = active_log_dir / csv_filename

    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(
            [
                "Source_File",
                "Segment_ID",
                "Start",
                "End",
                "Decision",
                "Text",
                "Clip_Path",
            ]
        )

        for idx, video_path in enumerate(selected_files, start=1):
            _check_cancelled(cancel_check)
            print(f"--- [{idx}/{total_clips}] Processing: {video_path.name} ---")
            transcript = generate_transcript(
                video_path,
                progress_callback=progress_callback,
                clip_index=idx,
                total_clips=total_clips,
                cancel_check=cancel_check,
            )
            keep_ids = filter_with_ollama(
                transcript,
                progress_callback=progress_callback,
                clip_name=video_path.name,
                clip_index=idx,
                total_clips=total_clips,
                cancel_check=cancel_check,
            )
            kept_clips, edl_rows = cut_and_log_csv(
                video_path,
                transcript,
                keep_ids,
                writer,
                progress_callback=progress_callback,
                clip_index=idx,
                total_clips=total_clips,
                temp_dir=active_temp_dir,
                cancel_check=cancel_check,
            )
            all_kept_clips.extend(kept_clips)
            all_edl_rows.extend(edl_rows)

    print(f"Edit Decision List saved to: {csv_path}")
    final_output = join_final_video(
        all_kept_clips,
        output_name=output_name,
        progress_callback=progress_callback,
        log_dir=active_log_dir,
        output_dir=active_output_dir,
        concat_filename=concat_filename,
        cancel_check=cancel_check,
    )

    kept_count = sum(1 for row in all_edl_rows if row["decision"] == "KEEP")
    return {
        "output_video": str(final_output) if final_output else None,
        "csv_path": str(csv_path),
        "edl_rows": all_edl_rows,
        "kept_clips": [str(path) for path in all_kept_clips],
        "total_segments": len(all_edl_rows),
        "kept_segments": kept_count,
    }


if __name__ == "__main__":
    run_harness()
