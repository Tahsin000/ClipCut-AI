import type { HealthStatus, InputFileInfo, JobRecord } from "@/types";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data && typeof data.detail === "string") {
        detail = data.detail;
      }
    } catch {
      // Ignore JSON parse errors on non-JSON error responses.
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth(): Promise<HealthStatus> {
  const res = await fetch("/api/health");
  return handleResponse<HealthStatus>(res);
}

export async function fetchInputs(): Promise<InputFileInfo[]> {
  const res = await fetch("/api/inputs");
  const data = await handleResponse<{ files: InputFileInfo[] }>(res);
  return data.files;
}

export async function deleteInput(filename: string): Promise<void> {
  const res = await fetch(`/api/inputs/${encodeURIComponent(filename)}`, {
    method: "DELETE",
  });
  await handleResponse<{ deleted: string }>(res);
}

export async function fetchJobs(): Promise<JobRecord[]> {
  const res = await fetch("/api/jobs");
  const data = await handleResponse<{ jobs: JobRecord[] }>(res);
  return data.jobs;
}

export async function fetchJob(jobId: string): Promise<JobRecord> {
  const res = await fetch(`/api/jobs/${encodeURIComponent(jobId)}`);
  return handleResponse<JobRecord>(res);
}

export async function cancelJob(jobId: string): Promise<JobRecord> {
  const res = await fetch(`/api/jobs/${encodeURIComponent(jobId)}/cancel`, {
    method: "POST",
  });
  return handleResponse<JobRecord>(res);
}

export async function deleteJob(jobId: string): Promise<void> {
  const res = await fetch(`/api/jobs/${encodeURIComponent(jobId)}`, {
    method: "DELETE",
  });
  await handleResponse<{ deleted: string }>(res);
}

export function createJob(params: {
  files: File[];
  existingFiles: string[];
  outputName?: string;
  onUploadProgress?: (percent: number) => void;
}): Promise<JobRecord> {
  const form = new FormData();
  for (const file of params.files) {
    form.append("files", file);
  }
  if (params.existingFiles.length > 0) {
    form.append("existing_files", JSON.stringify(params.existingFiles));
  }
  if (params.outputName && params.outputName.trim()) {
    form.append("output_name", params.outputName.trim());
  }

  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/jobs");

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && params.onUploadProgress) {
        const pct = Math.min(100, Math.round((event.loaded / event.total) * 100));
        params.onUploadProgress(pct);
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText) as JobRecord);
        } catch {
          reject(new Error("Invalid response from server."));
        }
        return;
      }
      let detail = `Request failed (${xhr.status})`;
      try {
        const data = JSON.parse(xhr.responseText);
        if (data && typeof data.detail === "string") {
          detail = data.detail;
        }
      } catch {
        // Ignore parse failures on non-JSON error bodies.
      }
      reject(new Error(detail));
    };

    xhr.onerror = () => {
      reject(new Error("Network error while uploading job."));
    };

    xhr.send(form);
  });
}

export function subscribeJobEvents(
  jobId: string,
  onUpdate: (job: JobRecord) => void,
  onError?: () => void
): () => void {
  let closed = false;
  let source: EventSource | null = null;
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null;

  const connect = () => {
    if (closed) return;
    source = new EventSource(`/api/jobs/${encodeURIComponent(jobId)}/events`);

    source.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data) as JobRecord;
        onUpdate(parsed);
        if (
          parsed.status === "done" ||
          parsed.status === "error" ||
          parsed.status === "cancelled"
        ) {
          closed = true;
          source?.close();
        }
      } catch {
        // Ignore malformed SSE keep-alive or partial chunks.
      }
    };

    source.onerror = () => {
      source?.close();
      if (onError) {
        onError();
      }
      if (!closed) {
        reconnectTimer = setTimeout(connect, 2000);
      }
    };
  };

  connect();

  return () => {
    closed = true;
    if (reconnectTimer) {
      clearTimeout(reconnectTimer);
    }
    source?.close();
  };
}

export function getOutputVideoUrl(jobId: string, download = false): string {
  const base = `/api/jobs/${encodeURIComponent(jobId)}/output`;
  return download ? `${base}?download=true` : base;
}

export function getEdlCsvUrl(jobId: string): string {
  return `/api/jobs/${encodeURIComponent(jobId)}/csv`;
}
