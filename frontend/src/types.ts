export interface HealthStatus {
  status: string;
  ffmpeg_ready: boolean;
  ollama_ready: boolean;
  ollama_host: string;
  ollama_model: string;
  ollama_models: string[];
  whisper_model: string;
  whisper_device: string;
  whisper_compute_type: string;
}

export interface InputFileInfo {
  name: string;
  size_bytes: number;
  modified_at: number;
}

export interface ClipProgress {
  name: string;
  status: "queued" | "running" | "done" | "error" | "cancelled";
  stage: string;
  progress: number;
  message: string;
}

export interface EdlRow {
  source_file: string;
  segment_id: number;
  start: number;
  end: number;
  decision: "KEEP" | "DROP";
  text: string;
  clip_path: string;
}

export interface JobRecord {
  job_id: string;
  status: "queued" | "running" | "done" | "error" | "cancelled";
  stage: string;
  overall_progress: number;
  message: string;
  error: string | null;
  created_at: number;
  started_at: number | null;
  finished_at: number | null;
  output_name: string;
  output_video: string | null;
  csv_filename: string | null;
  total_segments: number;
  kept_segments: number;
  edl_rows: EdlRow[];
  clips: ClipProgress[];
}
