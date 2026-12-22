import { useState } from "react";
import {
  AlertCircle,
  Ban,
  CheckCircle2,
  Download,
  FileSpreadsheet,
  Film,
  Scissors,
  Trash2,
} from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { getEdlCsvUrl, getOutputVideoUrl } from "@/lib/api";
import type { JobRecord } from "@/types";

interface JobMonitorProps {
  job: JobRecord | null;
  onCancelJob: (jobId: string) => Promise<void>;
  onDeleteJob: (jobId: string) => Promise<void>;
}

const STAGE_LABELS: Record<string, string> = {
  queued: "Queued",
  transcribing: "Transcribing",
  filtering: "AI Filtering",
  cutting: "Cutting",
  joining: "Joining",
  done: "Completed",
  error: "Failed",
  cancelled: "Cancelled",
};

function formatStage(stage: string): string {
  return STAGE_LABELS[stage] ?? stage;
}

function getBadgeVariant(
  status: string
): "default" | "secondary" | "destructive" | "outline" {
  if (status === "done") return "default";
  if (status === "error") return "destructive";
  if (
    status === "running" ||
    status === "transcribing" ||
    status === "filtering" ||
    status === "cutting" ||
    status === "joining"
  ) {
    return "secondary";
  }
  return "outline";
}

export function JobMonitor({ job, onCancelJob, onDeleteJob }: JobMonitorProps) {
  const [edlFilter, setEdlFilter] = useState<"ALL" | "KEEP" | "DROP">("ALL");

  if (!job) {
    return (
      <Card className="flex min-h-[420px] items-center justify-center">
        <CardContent className="py-12 text-center">
          <Scissors className="mx-auto mb-3 size-10 text-muted-foreground" />
          <p className="text-base font-medium">No Active Job Selected</p>
          <p className="mt-1 text-sm text-muted-foreground">
            Upload clips or pick a job from the queue to track transcription,
            filtering, cutting, and final export.
          </p>
        </CardContent>
      </Card>
    );
  }

  const filteredRows = job.edl_rows.filter((row) =>
    edlFilter === "ALL" ? true : row.decision === edlFilter
  );

  const droppedSegments = Math.max(job.total_segments - job.kept_segments, 0);

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <CardTitle className="text-lg">{job.output_name}</CardTitle>
              <CardDescription>
                Job ID: <span className="font-mono">{job.job_id}</span>
              </CardDescription>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant={getBadgeVariant(job.status)}>
                {formatStage(job.stage)}
              </Badge>
              {(job.status === "queued" || job.status === "running") && (
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => void onCancelJob(job.job_id)}
                >
                  <Ban className="size-3.5" />
                  Cancel
                </Button>
              )}
              {(job.status === "done" ||
                job.status === "error" ||
                job.status === "cancelled") && (
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  className="text-muted-foreground hover:text-destructive"
                  onClick={() => void onDeleteJob(job.job_id)}
                >
                  <Trash2 className="size-3.5" />
                  Remove
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">{job.message}</span>
              <span className="font-semibold">
                {Math.round(job.overall_progress)}%
              </span>
            </div>
            <Progress value={job.overall_progress} className="h-2.5" />
          </div>

          {job.error && (
            <Alert variant="destructive">
              <AlertCircle className="size-4" />
              <AlertTitle>Processing Error</AlertTitle>
              <AlertDescription>{job.error}</AlertDescription>
            </Alert>
          )}

          {job.status === "done" && (
            <div className="grid grid-cols-3 gap-2 rounded-lg border bg-muted/30 p-3 text-center">
              <div>
                <p className="text-xs text-muted-foreground">Total Segments</p>
                <p className="text-lg font-semibold">{job.total_segments}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Kept</p>
                <p className="text-lg font-semibold text-emerald-600">
                  {job.kept_segments}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Removed</p>
                <p className="text-lg font-semibold text-muted-foreground">
                  {droppedSegments}
                </p>
              </div>
            </div>
          )}

          <div className="space-y-2">
            <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Per-Clip Pipeline Progress
            </p>
            <div className="space-y-2">
              {job.clips.map((clip, idx) => (
                <div
                  key={`${clip.name}-${idx}`}
                  className="rounded-lg border bg-background p-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex min-w-0 items-center gap-2">
                      <Film className="size-4 shrink-0 text-muted-foreground" />
                      <span className="truncate text-sm font-medium">
                        {clip.name}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={getBadgeVariant(clip.status)}>
                        {formatStage(clip.stage)}
                      </Badge>
                      <span className="w-10 text-right text-xs font-medium">
                        {Math.round(clip.progress)}%
                      </span>
                    </div>
                  </div>
                  <Progress value={clip.progress} className="mt-2 h-1.5" />
                  <p className="mt-1.5 text-xs text-muted-foreground">
                    {clip.message}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      {job.status === "done" && (
        <Card>
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="size-5 text-emerald-600" />
                <div>
                  <CardTitle className="text-lg">Export & Edit Report</CardTitle>
                  <CardDescription>
                    Preview the final cut video and inspect AI keep/drop
                    decisions.
                  </CardDescription>
                </div>
              </div>
              <div className="flex flex-wrap gap-2">
                {job.output_video && (
                  <a
                    href={getOutputVideoUrl(job.job_id, true)}
                    download
                    className="inline-flex h-8 items-center justify-center gap-1.5 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground shadow transition-colors hover:bg-primary/90"
                  >
                    <Download className="size-4" />
                    Download MP4
                  </a>
                )}
                {job.csv_filename && (
                  <a
                    href={getEdlCsvUrl(job.job_id)}
                    download
                    className="inline-flex h-8 items-center justify-center gap-1.5 rounded-md border border-input bg-background px-3 text-xs font-medium shadow-sm transition-colors hover:bg-accent hover:text-accent-foreground"
                  >
                    <FileSpreadsheet className="size-4" />
                    Download CSV
                  </a>
                )}
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="video" className="w-full">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="video">Final Video</TabsTrigger>
                <TabsTrigger value="edl">
                  Edit Decision List ({job.edl_rows.length})
                </TabsTrigger>
              </TabsList>

              <TabsContent value="video" className="mt-4">
                {job.output_video ? (
                  <div className="overflow-hidden rounded-lg border bg-black">
                    <video
                      key={job.job_id}
                      src={getOutputVideoUrl(job.job_id)}
                      controls
                      playsInline
                      className="max-h-[460px] w-full"
                    />
                  </div>
                ) : (
                  <Alert>
                    <AlertDescription>
                      No speech segments were kept for this job, so no final MP4
                      was generated. Check the EDL tab for segment details.
                    </AlertDescription>
                  </Alert>
                )}
              </TabsContent>

              <TabsContent value="edl" className="mt-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex gap-1.5">
                    {(["ALL", "KEEP", "DROP"] as const).map((filter) => (
                      <Button
                        key={filter}
                        type="button"
                        size="sm"
                        variant={edlFilter === filter ? "default" : "outline"}
                        onClick={() => setEdlFilter(filter)}
                      >
                        {filter}
                      </Button>
                    ))}
                  </div>
                  <span className="text-xs text-muted-foreground">
                    Showing {filteredRows.length} of {job.edl_rows.length}{" "}
                    segments
                  </span>
                </div>

                <div className="max-h-[400px] overflow-auto rounded-md border">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Source</TableHead>
                        <TableHead>Time (s)</TableHead>
                        <TableHead>Decision</TableHead>
                        <TableHead>Transcript</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredRows.length === 0 ? (
                        <TableRow>
                          <TableCell
                            colSpan={4}
                            className="py-6 text-center text-muted-foreground"
                          >
                            No matching segments.
                          </TableCell>
                        </TableRow>
                      ) : (
                        filteredRows.map((row) => (
                          <TableRow key={`${row.source_file}-${row.segment_id}`}>
                            <TableCell className="max-w-[140px] truncate font-mono text-xs">
                              {row.source_file}
                            </TableCell>
                            <TableCell className="font-mono text-xs">
                              {row.start.toFixed(2)} - {row.end.toFixed(2)}
                            </TableCell>
                            <TableCell>
                              <Badge
                                variant={
                                  row.decision === "KEEP"
                                    ? "default"
                                    : "secondary"
                                }
                              >
                                {row.decision}
                              </Badge>
                            </TableCell>
                            <TableCell className="max-w-md whitespace-normal text-sm">
                              {row.text}
                            </TableCell>
                          </TableRow>
                        ))
                      )}
                    </TableBody>
                  </Table>
                </div>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
