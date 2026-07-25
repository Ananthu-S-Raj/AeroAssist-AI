import { cn } from "@/lib/utils";
import { Check } from "lucide-react";

interface PipelineStatusProps {
  knowledgeBaseStatus: string | null;
  embeddingStatus: string | null;
}

type Stage = "uploaded" | "chunked" | "embedded" | "ready";

function computeStage(
  knowledgeBaseStatus: string | null,
  embeddingStatus: string | null
): Stage {
  if (embeddingStatus === "complete") return "ready";
  if (embeddingStatus === "failed") return "embedded";
  if (knowledgeBaseStatus === "complete") return "embedded";
  if (knowledgeBaseStatus === "ingesting") return "chunked";
  return "uploaded";
}

function isStageActive(
  stage: Stage,
  currentStage: Stage
): "complete" | "current" | "pending" {
  const order: Stage[] = ["uploaded", "chunked", "embedded", "ready"];
  const stageIdx = order.indexOf(stage);
  const currentIdx = order.indexOf(currentStage);

  if (stageIdx < currentIdx) return "complete";
  if (stageIdx === currentIdx) return "current";
  return "pending";
}

const stages: { key: Stage; label: string }[] = [
  { key: "uploaded", label: "Uploaded" },
  { key: "chunked", label: "Chunked" },
  { key: "embedded", label: "Embedded" },
  { key: "ready", label: "Ready" },
];

export function PipelineStatus({
  knowledgeBaseStatus,
  embeddingStatus,
}: PipelineStatusProps) {
  const current = computeStage(knowledgeBaseStatus, embeddingStatus);

  return (
    <div className="flex items-center gap-1">
      {stages.map((stage, i) => {
        const state = isStageActive(stage.key, current);
        const isLast = i === stages.length - 1;

        return (
          <div key={stage.key} className="flex items-center gap-1">
            <div
              className={cn(
                "flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors",
                state === "complete" &&
                  "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
                state === "current" &&
                  "bg-primary text-primary-foreground",
                state === "pending" &&
                  "bg-muted text-muted-foreground"
              )}
            >
              {state === "complete" && <Check className="h-3 w-3" />}
              {stage.label}
            </div>
            {!isLast && (
              <span
                className={cn(
                  "text-sm",
                  state === "complete"
                    ? "text-green-500"
                    : "text-muted-foreground/40"
                )}
              >
                →
              </span>
            )}
          </div>
        );
      })}
    </div>
  );
}
