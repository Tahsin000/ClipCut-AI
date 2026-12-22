import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Scissors } from "lucide-react";
import { ClipUploader } from "@/components/ClipUploader";
import { JobMonitor } from "@/components/JobMonitor";
import { JobQueueList } from "@/components/JobQueueList";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  cancelJob,
  createJob,
  deleteInput,
  deleteJob,
  fetchHealth,
  fetchInputs,
  fetchJobs,
  subscribeJobEvents,
} from "@/lib/api";
import type { HealthStatus, InputFileInfo, JobRecord } from "@/types";

export function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [inputs, setInputs] = useState<InputFileInfo[]>([]);
  const [jobs, setJobs] = useState<JobRecord[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  const loadWorkspace = useCallback(async () => {
    try {
      const [healthRes, inputsRes, jobsRes] = await Promise.all([
        fetchHealth(),
        fetchInputs(),
        fetchJobs(),
      ]);
      setHealth(healthRes);
      setInputs(inputsRes);
      setJobs(jobsRes);
      setApiError(null);
      setSelectedJobId((prev) => {
        if (prev && jobsRes.some((j) => j.job_id === prev)) return prev;
        return jobsRes[0]?.job_id ?? null;
      });
    } catch (err) {
      setApiError(
        err instanceof Error
          ? err.message
          : "Unable to connect to backend service."
      );
    }
  }, []);

  useEffect(() => {
    void loadWorkspace();
  }, [loadWorkspace]);

  const selectedJob =
    jobs.find((job) => job.job_id === selectedJobId) ?? null;
  const activeJobStatus = selectedJob?.status;
  const hasActiveJobs = jobs.some(
    (job) => job.status === "queued" || job.status === "running"
  );

  useEffect(() => {
    if (!selectedJobId) return;
    if (activeJobStatus !== "queued" && activeJobStatus !== "running") return;

    const unsubscribe = subscribeJobEvents(
      selectedJobId,
      (updated) => {
        setJobs((prev) =>
          prev.map((item) =>
            item.job_id === updated.job_id ? updated : item
          )
        );
      },
      () => {
        void loadWorkspace();
      }
    );

    return unsubscribe;
  }, [selectedJobId, activeJobStatus, loadWorkspace]);

  useEffect(() => {
    if (!hasActiveJobs) return;
    const timer = setInterval(() => {
      void fetchJobs()
        .then((jobsRes) => {
          setJobs(jobsRes);
        })
        .catch(() => {
          // Ignore transient poll errors; SSE or next tick will recover.
        });
    }, 3000);
    return () => clearInterval(timer);
  }, [hasActiveJobs]);

  const handleCreateJob = async (params: {
    files: File[];
    existingFiles: string[];
    outputName: string;
  }) => {
    setIsSubmitting(true);
    setUploadProgress(params.files.length > 0 ? 0 : null);
    try {
      const created = await createJob({
        ...params,
        onUploadProgress: (pct) => setUploadProgress(pct),
      });
      setJobs((prev) => [created, ...prev]);
      setSelectedJobId(created.job_id);
      const refreshedInputs = await fetchInputs();
      setInputs(refreshedInputs);
    } finally {
      setIsSubmitting(false);
      setUploadProgress(null);
    }
  };

  const handleDeleteInput = async (filename: string) => {
    await deleteInput(filename);
    const refreshedInputs = await fetchInputs();
    setInputs(refreshedInputs);
  };

  const handleCancelJob = async (jobId: string) => {
    const updated = await cancelJob(jobId);
    setJobs((prev) =>
      prev.map((item) => (item.job_id === updated.job_id ? updated : item))
    );
  };

  const handleDeleteJob = async (jobId: string) => {
    await deleteJob(jobId);
    setJobs((prev) => {
      const remaining = prev.filter((item) => item.job_id !== jobId);
      setSelectedJobId((cur) =>
        cur === jobId ? (remaining[0]?.job_id ?? null) : cur
      );
      return remaining;
    });
  };

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b bg-card">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex size-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Scissors className="size-5" />
            </div>
            <div>
              <h1 className="text-lg font-semibold leading-tight">
                ClipCut AI
              </h1>
              <p className="text-xs text-muted-foreground">
                Whisper + Ollama + FFmpeg Video Jump-Cut Pipeline
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {health ? (
              <>
                <Badge variant={health.ffmpeg_ready ? "secondary" : "destructive"}>
                  FFmpeg {health.ffmpeg_ready ? "Ready" : "Missing"}
                </Badge>
                <Badge variant={health.ollama_ready ? "secondary" : "destructive"}>
                  Ollama {health.ollama_ready ? health.ollama_model : "Offline"}
                </Badge>
                <Badge variant="outline">
                  Whisper {health.whisper_model} ({health.whisper_compute_type})
                </Badge>
              </>
            ) : (
              <Badge variant="outline">Connecting...</Badge>
            )}
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => void loadWorkspace()}
            >
              <RefreshCw className="size-3.5" />
              Refresh
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
        {apiError && (
          <Alert variant="destructive">
            <AlertTitle>Backend Unavailable</AlertTitle>
            <AlertDescription>{apiError}</AlertDescription>
          </Alert>
        )}

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="space-y-6 lg:col-span-5">
            <ClipUploader
              existingInputs={inputs}
              isSubmitting={isSubmitting}
              uploadProgress={uploadProgress}
              onDeleteInput={handleDeleteInput}
              onSubmitJob={handleCreateJob}
            />
            <JobQueueList
              jobs={jobs}
              selectedJobId={selectedJobId}
              onSelectJob={setSelectedJobId}
            />
          </div>

          <div className="lg:col-span-7">
            <JobMonitor
              job={selectedJob}
              onCancelJob={handleCancelJob}
              onDeleteJob={handleDeleteJob}
            />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
