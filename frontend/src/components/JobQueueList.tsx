import { Ban, CheckCircle2, Clock, Loader2, XCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import type { JobRecord } from "@/types";

interface JobQueueListProps {
  jobs: JobRecord[];
  selectedJobId: string | null;
  onSelectJob: (jobId: string) => void;
}

function StatusIcon({ status }: { status: JobRecord["status"] }) {
  if (status === "done") {
    return <CheckCircle2 className="size-4 text-emerald-600" />;
  }
  if (status === "error") {
    return <XCircle className="size-4 text-destructive" />;
  }
  if (status === "cancelled") {
    return <Ban className="size-4 text-muted-foreground" />;
  }
  if (status === "running") {
    return <Loader2 className="size-4 animate-spin text-primary" />;
  }
  return <Clock className="size-4 text-muted-foreground" />;
}

function formatTime(epochSeconds: number): string {
  return new Date(epochSeconds * 1000).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function JobQueueList({
  jobs,
  selectedJobId,
  onSelectJob,
}: JobQueueListProps) {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between gap-2">
          <div>
            <CardTitle className="text-lg">Job Queue</CardTitle>
            <CardDescription>
              Select a job to inspect live progress and results.
            </CardDescription>
          </div>
          <Badge variant="outline">{jobs.length}</Badge>
        </div>
      </CardHeader>
      <CardContent>
        {jobs.length === 0 ? (
          <p className="rounded-md border border-dashed p-6 text-center text-sm text-muted-foreground">
            No jobs queued yet. Upload clips above to begin.
          </p>
        ) : (
          <ul className="max-h-80 space-y-2 overflow-y-auto pr-1">
            {jobs.map((job) => {
              const selected = job.job_id === selectedJobId;
              return (
                <li key={job.job_id}>
                  <button
                    type="button"
                    onClick={() => onSelectJob(job.job_id)}
                    className={`w-full rounded-lg border p-3 text-left transition-colors ${
                      selected
                        ? "border-primary bg-primary/5"
                        : "bg-card hover:bg-muted/40"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex min-w-0 items-center gap-2">
                        <StatusIcon status={job.status} />
                        <span className="truncate text-sm font-medium">
                          {job.output_name}
                        </span>
                      </div>
                      <Badge
                        variant={
                          job.status === "error"
                            ? "destructive"
                            : job.status === "done"
                              ? "default"
                              : job.status === "cancelled"
                                ? "outline"
                                : "secondary"
                        }
                        className="capitalize"
                      >
                        {job.stage}
                      </Badge>
                    </div>
                    <div className="mt-2 flex items-center justify-between text-xs text-muted-foreground">
                      <span>
                        {job.clips.length} clip(s) - {formatTime(job.created_at)}
                      </span>
                      <span>{Math.round(job.overall_progress)}%</span>
                    </div>
                    <Progress value={job.overall_progress} className="mt-1.5 h-1.5" />
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
