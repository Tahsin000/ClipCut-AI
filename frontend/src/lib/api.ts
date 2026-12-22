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

export async function createJob(params: {
  files: File[];
  existingFiles: string[];
  outputName?: string;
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

  const res = await fetch("/api/jobs", {
    method: "POST",
    body: form,
  });
  return handleResponse<JobRecord>(res);
}

export function subscribeJobEvents(
  jobId: string,
  onUpdate: (job: JobRecord) => void,
  onError?: () => void
): () => void {
  const source = new EventSource(`/api/jobs/${encodeURIComponent(jobId)}/events`);

  source.onmessage = (event) => {
    try {
      const parsed = JSON.parse(event.data) as JobRecord;
      onUpdate(parsed);
      if (parsed.status === "done" || parsed.status === "error") {
        source.close();
      }
    } catch {
      // Ignore malformed SSE keep-alive or partial chunks.
    }
  };

  source.onerror = () => {
    if (onError) {
      onError();
    }
    source.close();
  };

  return () => {
    source.close();
  };
}

export function getOutputVideoUrl(jobId: string, download = false): string {
  const base = `/api/jobs/${encodeURIComponent(jobId)}/output`;
  return download ? `${base}?download=true` : base;
}

export function getEdlCsvUrl(jobId: string): string {
  return `/api/jobs/${encodeURIComponent(jobId)}/csv`;
}
