import { useRef, useState, type DragEvent } from "react";
import {
  ArrowDown,
  ArrowUp,
  Film,
  FolderOpen,
  Loader2,
  Play,
  Trash2,
  Upload,
  X,
} from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { InputFileInfo } from "@/types";

interface ClipUploaderProps {
  existingInputs: InputFileInfo[];
  isSubmitting: boolean;
  uploadProgress: number | null;
  onDeleteInput: (filename: string) => Promise<void>;
  onSubmitJob: (params: {
    files: File[];
    existingFiles: string[];
    outputName: string;
  }) => Promise<void>;
}

const ACCEPTED_EXTENSIONS = [".mp4", ".mov", ".mkv", ".webm"];

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  const kb = bytes / 1024;
  if (kb < 1024) return `${kb.toFixed(1)} KB`;
  const mb = kb / 1024;
  if (mb < 1024) return `${mb.toFixed(1)} MB`;
  return `${(mb / 1024).toFixed(2)} GB`;
}

function isSupportedVideo(name: string): boolean {
  const lower = name.toLowerCase();
  return ACCEPTED_EXTENSIONS.some((ext) => lower.endsWith(ext));
}

export function ClipUploader({
  existingInputs,
  isSubmitting,
  uploadProgress,
  onDeleteInput,
  onSubmitJob,
}: ClipUploaderProps) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [stagedFiles, setStagedFiles] = useState<File[]>([]);
  const [selectedExisting, setSelectedExisting] = useState<string[]>([]);
  const [outputName, setOutputName] = useState("final_output.mp4");
  const [isDragging, setIsDragging] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  const addFiles = (incoming: FileList | File[]) => {
    setLocalError(null);
    const list = Array.from(incoming);
    const rejected: string[] = [];

    setStagedFiles((prev) => {
      const next = [...prev];
      for (const file of list) {
        if (!isSupportedVideo(file.name)) {
          rejected.push(file.name);
          continue;
        }
        const exists = next.some(
          (f) => f.name === file.name && f.size === file.size
        );
        if (!exists) {
          next.push(file);
        }
      }
      return next;
    });

    if (rejected.length > 0) {
      setLocalError(
        `Unsupported format skipped: ${rejected.join(", ")}. Allowed: .mp4, .mov, .mkv, .webm`
      );
    }
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    if (event.dataTransfer.files && event.dataTransfer.files.length > 0) {
      addFiles(event.dataTransfer.files);
    }
  };

  const moveStagedFile = (index: number, direction: -1 | 1) => {
    const target = index + direction;
    setStagedFiles((prev) => {
      if (target < 0 || target >= prev.length) return prev;
      const copy = [...prev];
      const [item] = copy.splice(index, 1);
      copy.splice(target, 0, item);
      return copy;
    });
  };

  const removeStagedFile = (index: number) => {
    setStagedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const toggleExistingFile = (filename: string) => {
    setSelectedExisting((prev) =>
      prev.includes(filename)
        ? prev.filter((name) => name !== filename)
        : [...prev, filename]
    );
  };

  const totalSelected = stagedFiles.length + selectedExisting.length;

  const handleSubmit = async () => {
    if (totalSelected === 0) {
      setLocalError("Add or select at least one video clip to start.");
      return;
    }
    setLocalError(null);
    try {
      await onSubmitJob({
        files: stagedFiles,
        existingFiles: selectedExisting,
        outputName,
      });
      setStagedFiles([]);
      setSelectedExisting([]);
    } catch (err) {
      setLocalError(
        err instanceof Error ? err.message : "Failed to queue video job."
      );
    }
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between gap-2">
          <div>
            <CardTitle className="text-lg">Add Clips to Queue</CardTitle>
            <CardDescription>
              Upload clips or reuse files already in the inputs folder.
            </CardDescription>
          </div>
          {totalSelected > 0 && (
            <Badge variant="secondary">{totalSelected} selected</Badge>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <Tabs defaultValue="upload" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="upload">
              <Upload className="size-4" />
              Upload Clips
            </TabsTrigger>
            <TabsTrigger value="library">
              <FolderOpen className="size-4" />
              Inputs ({existingInputs.length})
            </TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="mt-3 space-y-3">
            <div
              role="button"
              tabIndex={0}
              onClick={() => fileInputRef.current?.click()}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  fileInputRef.current?.click();
                }
              }}
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragging(true);
              }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={handleDrop}
              className={`flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed px-4 py-7 text-center transition-colors ${
                isDragging
                  ? "border-primary bg-primary/5"
                  : "border-border hover:border-primary/50 hover:bg-muted/40"
              }`}
            >
              <Upload className="mb-2 size-7 text-muted-foreground" />
              <p className="text-sm font-medium">
                Drag and drop video clips here, or click to browse
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                Supports .mp4, .mov, .mkv, .webm (ordered top to bottom)
              </p>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept=".mp4,.mov,.mkv,.webm,video/*"
                className="hidden"
                onChange={(e) => {
                  if (e.target.files) {
                    addFiles(e.target.files);
                    e.target.value = "";
                  }
                }}
              />
            </div>

            {stagedFiles.length > 0 && (
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-muted-foreground">
                  <span>Upload Queue ({stagedFiles.length})</span>
                  <button
                    type="button"
                    className="hover:text-foreground"
                    onClick={() => setStagedFiles([])}
                  >
                    Clear all
                  </button>
                </div>
                <ul className="max-h-52 space-y-1.5 overflow-y-auto pr-1">
                  {stagedFiles.map((file, idx) => (
                    <li
                      key={`${file.name}-${file.size}-${idx}`}
                      className="flex items-center justify-between gap-2 rounded-md border bg-muted/30 px-2.5 py-2 text-sm"
                    >
                      <div className="flex min-w-0 items-center gap-2">
                        <Film className="size-4 shrink-0 text-muted-foreground" />
                        <div className="min-w-0">
                          <p className="truncate font-medium">{file.name}</p>
                          <p className="text-xs text-muted-foreground">
                            {formatBytes(file.size)}
                          </p>
                        </div>
                      </div>
                      <div className="flex shrink-0 items-center gap-1">
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="size-7"
                          disabled={idx === 0}
                          onClick={() => moveStagedFile(idx, -1)}
                          aria-label="Move up"
                        >
                          <ArrowUp className="size-3.5" />
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="size-7"
                          disabled={idx === stagedFiles.length - 1}
                          onClick={() => moveStagedFile(idx, 1)}
                          aria-label="Move down"
                        >
                          <ArrowDown className="size-3.5" />
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          size="icon"
                          className="size-7 text-muted-foreground hover:text-destructive"
                          onClick={() => removeStagedFile(idx)}
                          aria-label="Remove file"
                        >
                          <X className="size-3.5" />
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </TabsContent>

          <TabsContent value="library" className="mt-3">
            {existingInputs.length === 0 ? (
              <p className="rounded-md border border-dashed p-6 text-center text-sm text-muted-foreground">
                No video files found in the inputs volume yet.
              </p>
            ) : (
              <ul className="max-h-60 space-y-1.5 overflow-y-auto pr-1">
                {existingInputs.map((item) => {
                  const checked = selectedExisting.includes(item.name);
                  return (
                    <li
                      key={item.name}
                      className={`flex items-center justify-between gap-2 rounded-md border px-3 py-2 text-sm transition-colors ${
                        checked ? "border-primary bg-primary/5" : "bg-card"
                      }`}
                    >
                      <label className="flex min-w-0 flex-1 cursor-pointer items-center gap-2.5">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => toggleExistingFile(item.name)}
                          className="size-4 rounded border-input accent-primary"
                        />
                        <div className="min-w-0">
                          <p className="truncate font-medium">{item.name}</p>
                          <p className="text-xs text-muted-foreground">
                            {formatBytes(item.size_bytes)}
                          </p>
                        </div>
                      </label>
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon"
                        className="size-7 shrink-0 text-muted-foreground hover:text-destructive"
                        onClick={() => {
                          setSelectedExisting((prev) =>
                            prev.filter((name) => name !== item.name)
                          );
                          void onDeleteInput(item.name);
                        }}
                        aria-label={`Delete ${item.name}`}
                      >
                        <Trash2 className="size-3.5" />
                      </Button>
                    </li>
                  );
                })}
              </ul>
            )}
          </TabsContent>
        </Tabs>

        <div className="space-y-1.5">
          <label
            htmlFor="output-name"
            className="text-xs font-medium text-muted-foreground"
          >
            Output filename
          </label>
          <input
            id="output-name"
            type="text"
            value={outputName}
            onChange={(e) => setOutputName(e.target.value)}
            placeholder="final_output.mp4"
            className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
        </div>

        {localError && (
          <Alert variant="destructive">
            <AlertDescription>{localError}</AlertDescription>
          </Alert>
        )}

        {isSubmitting && uploadProgress !== null && (
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs text-muted-foreground">
              <span>Uploading clip(s) to server...</span>
              <span>{uploadProgress}%</span>
            </div>
            <Progress value={uploadProgress} className="h-2" />
          </div>
        )}

        <Button
          type="button"
          className="w-full"
          disabled={isSubmitting || totalSelected === 0}
          onClick={handleSubmit}
        >
          {isSubmitting ? (
            <>
              <Loader2 className="size-4 animate-spin" />
              {uploadProgress !== null
                ? `Uploading (${uploadProgress}%)...`
                : "Queueing..."}
            </>
          ) : (
            <>
              <Play className="size-4" />
              Process {totalSelected > 0 ? `${totalSelected} Clip(s)` : "Clips"}
            </>
          )}
        </Button>
      </CardContent>
    </Card>
  );
}
