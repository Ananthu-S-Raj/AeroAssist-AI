import {
  CheckCircle,
  Archive,
  Trash2,
  Brain,
  Database,
  Trash,
  RefreshCw,
} from "lucide-react";
import { Button } from "@/components/ui/button";

interface ActionToolbarProps {
  status: string;
  knowledgeBaseStatus: string | null;
  embeddingStatus: string | null;
  onActivate?: () => void;
  onArchive?: () => void;
  onDelete?: () => void;
  onIngest?: () => void;
  onGenerateEmbeddings?: () => void;
  onDeleteEmbeddings?: () => void;
  onRefresh?: () => void;
  loading?: boolean;
}

export function ActionToolbar({
  status,
  knowledgeBaseStatus,
  embeddingStatus,
  onActivate,
  onArchive,
  onDelete,
  onIngest,
  onGenerateEmbeddings,
  onDeleteEmbeddings,
  onRefresh,
  loading,
}: ActionToolbarProps) {
  const isActive = status === "active";
  const isArchived = status === "archived";
  const isIngested = knowledgeBaseStatus === "complete";
  const isEmbedded = embeddingStatus === "complete";

  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {isArchived && onActivate && (
        <Button variant="outline" size="sm" onClick={onActivate} disabled={loading}>
          <CheckCircle className="h-3.5 w-3.5" />
          Activate
        </Button>
      )}
      {isActive && onArchive && (
        <Button variant="outline" size="sm" onClick={onArchive} disabled={loading}>
          <Archive className="h-3.5 w-3.5" />
          Archive
        </Button>
      )}
      {onDelete && (
        <Button
          variant="outline"
          size="sm"
          onClick={onDelete}
          disabled={loading}
          className="text-destructive hover:text-destructive"
        >
          <Trash2 className="h-3.5 w-3.5" />
          Delete
        </Button>
      )}
      {!isIngested && onIngest && (
        <Button variant="outline" size="sm" onClick={onIngest} disabled={loading}>
          <Brain className="h-3.5 w-3.5" />
          Ingest
        </Button>
      )}
      {isIngested && !isEmbedded && onGenerateEmbeddings && (
        <Button variant="outline" size="sm" onClick={onGenerateEmbeddings} disabled={loading}>
          <Database className="h-3.5 w-3.5" />
          Generate Embd.
        </Button>
      )}
      {isEmbedded && onDeleteEmbeddings && (
        <Button variant="outline" size="sm" onClick={onDeleteEmbeddings} disabled={loading}>
          <Trash className="h-3.5 w-3.5" />
          Clear Embd.
        </Button>
      )}
      {onRefresh && (
        <Button variant="ghost" size="sm" onClick={onRefresh} disabled={loading}>
          <RefreshCw className="h-3.5 w-3.5" />
        </Button>
      )}
    </div>
  );
}
