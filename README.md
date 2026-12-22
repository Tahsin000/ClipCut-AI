![ClipCut AI](assets/clipcut-ai-cover.png)

# ClipCut AI

Containerized AI video jump-cut pipeline powered by `faster-whisper`, `Ollama`, and `FFmpeg`, with a FastAPI job runner and a React + Tailwind CSS + shadcn/ui web dashboard.

## Features

- **Automated Jump-Cut Pipeline**: Transcribes spoken video segments with `faster-whisper`, filters out filler phrases and false starts using a local `Ollama` LLM (`qwen2.5:3b`), cuts kept clips with `FFmpeg`, and concatenates them into a final MP4.
- **Web Dashboard**: Multi-clip drag-and-drop uploader, existing input selection, sequential background job queue, live Server-Sent Events (SSE) progress tracking per clip and stage, Edit Decision List (EDL) inspection table, and built-in video playback and download.
- **Persistent Storage**: Media folders (`inputs`, `outputs`, `logs`, `temp_clips`) and model caches (`ollama_models`, `whisper_cache`) persist across `docker compose down`.
- **CLI Mode**: Run `python harness_engine.py` directly for headless batch processing of files in `inputs/`.

## Quick Start (Docker Compose)

1. Copy the environment template if you want to customize model or filler settings:

```bash
cp .env.example .env
```

2. Build and start all services (`ollama`, `ollama-init`, `backend`, `frontend`):

```bash
docker compose up --build -d
```

On the first run, `ollama-init` pulls `qwen2.5:3b` into the `ollama_models` volume automatically.

3. Open the web interface at:

```text
http://localhost:3000
```

4. To stop services while keeping all videos, logs, and downloaded models intact:

```bash
docker compose down
```

### Optional NVIDIA GPU Mode

To enable NVIDIA GPU acceleration for `ollama` and `faster-whisper` (requires the NVIDIA Container Toolkit on the host):

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build -d
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `WHISPER_MODEL` | `small` | Whisper model size (`tiny`, `base`, `small`, `medium`, `large-v3`) |
| `WHISPER_DEVICE` | `cpu` | Inference device (`cpu` or `cuda`) |
| `WHISPER_COMPUTE_TYPE` | `int8` | Precision (`int8`, `float16`, `float32`) |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Ollama model tag used for segment filtering |
| `OLLAMA_HOST` | `http://ollama:11434` | Ollama API base URL |
| `EXTRA_FILLERS` | empty | Optional comma-separated list of additional filler words to exclude |
| `FRONTEND_PORT` | `3000` | Host port mapped to Nginx |

## API Endpoints

- `GET /api/health` - Check FFmpeg, Ollama, and Whisper readiness.
- `GET /api/inputs` - List supported videos currently in `inputs/`.
- `DELETE /api/inputs/{filename}` - Remove a file from `inputs/`.
- `POST /api/jobs` - Upload clips (`files`) and/or select existing filenames (`existing_files`) to queue a job.
- `GET /api/jobs` - List all queued, running, completed, and failed jobs.
- `GET /api/jobs/{job_id}` - Get status, per-clip progress, and EDL rows for a job.
- `GET /api/jobs/{job_id}/events` - Stream real-time job updates via Server-Sent Events.
- `GET /api/jobs/{job_id}/output` - Stream or download the rendered MP4 (`?download=true`) or CSV (`?file=csv`).
- `GET /api/jobs/{job_id}/csv` - Download the Edit Decision List CSV.

## Local Development (Without Docker)

### Backend

```bash
pip install -r backend/requirements.txt
uvicorn backend.app:app --reload --port 8000
```

CLI batch mode:

```bash
python harness_engine.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```text
.
|-- assets/                   # Cover image and visual assets
|-- harness_engine.py         # Core transcription, LLM filtering, cutting, and concat logic
|-- backend/
|   |-- app.py                # FastAPI REST API, worker queue, and SSE stream
|   |-- Dockerfile
|   +-- requirements.txt
|-- frontend/
|   |-- src/                  # React + TypeScript + shadcn/ui dashboard
|   |-- Dockerfile
|   |-- nginx.conf            # Reverse proxy for /api/* with SSE buffering disabled
|   +-- package.json
|-- docker-compose.yml
|-- docker-compose.gpu.yml
|-- .env.example
+-- inputs/ outputs/ logs/ temp_clips/
```
