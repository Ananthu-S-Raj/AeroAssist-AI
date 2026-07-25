import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { VersionBadge } from "@/features/policies/components/VersionBadge";
import { PipelineStatus } from "@/features/policies/components/PipelineStatus";
import { ActionToolbar } from "@/features/policies/components/ActionToolbar";
import type { PolicyMetadata } from "@/api/policies";

interface PolicyCardProps {
  policy: PolicyMetadata;
  onActivate: () => void;
  onArchive: () => void;
  onDelete: () => void;
  onIngest: () => void;
  onGenerateEmbeddings: () => void;
  onDeleteEmbeddings: () => void;
  onRefresh: () => void;
  loading?: boolean;
}

export function PolicyCard({
  policy,
  onActivate,
  onArchive,
  onDelete,
  onIngest,
  onGenerateEmbeddings,
  onDeleteEmbeddings,
  onRefresh,
  loading,
}: PolicyCardProps) {
  return (
    <Card className="overflow-hidden">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="text-base font-semibold truncate">{policy.title}</h3>
              <VersionBadge version={policy.version} />
              <StatusBadge status={policy.status} />
            </div>
            <p className="mt-1 text-xs text-muted-foreground">
              <span className="font-mono">{policy.policy_code}</span>
              {" \u2022 "}
              <span className="capitalize">{policy.category.replace(/_/g, " ")}</span>
              {" \u2022 "}
              Uploaded {new Date(policy.uploaded_at).toLocaleDateString()} by{" "}
              {policy.uploaded_by}
            </p>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <PipelineStatus
          knowledgeBaseStatus={policy.knowledge_base_status}
          embeddingStatus={policy.embedding_status}
        />

        <div className="flex flex-wrap gap-x-6 gap-y-1 text-xs text-muted-foreground">
          {policy.chunk_count !== null && policy.chunk_count !== undefined && (
            <span>Chunks: {policy.chunk_count}</span>
          )}
          {policy.embedding_status && (
            <span className="capitalize">
              Embedding: {policy.embedding_status}
            </span>
          )}
          {policy.last_indexed_at && (
            <span>
              Last indexed: {new Date(policy.last_indexed_at).toLocaleDateString()}
            </span>
          )}
          {policy.description && (
            <span className="w-full truncate" title={policy.description}>
              {policy.description}
            </span>
          )}
        </div>

        <ActionToolbar
          status={policy.status}
          knowledgeBaseStatus={policy.knowledge_base_status}
          embeddingStatus={policy.embedding_status}
          onActivate={onActivate}
          onArchive={onArchive}
          onDelete={onDelete}
          onIngest={onIngest}
          onGenerateEmbeddings={onGenerateEmbeddings}
          onDeleteEmbeddings={onDeleteEmbeddings}
          onRefresh={onRefresh}
          loading={loading}
        />
      </CardContent>
    </Card>
  );
}
