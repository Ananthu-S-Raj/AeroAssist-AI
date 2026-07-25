import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Shield, Upload, RefreshCw, FileText, CheckCircle, Database } from "lucide-react";
import { toast } from "sonner";
import { policiesApi } from "@/api/policies";
import { knowledgeApi } from "@/api/knowledge";
import { embeddingsApi } from "@/api/embeddings";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { SectionCard } from "@/components/ui/SectionCard";
import { LoadingState } from "@/components/ui/LoadingState";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import { Button } from "@/components/ui/button";
import { PolicyCard } from "@/features/policies/components/PolicyCard";
import { UploadDialog, type UploadFormData } from "@/features/policies/components/UploadDialog";
import { ConfirmationDialog } from "@/features/policies/components/ConfirmationDialog";

export function PoliciesPage() {
  const queryClient = useQueryClient();
  const [uploadOpen, setUploadOpen] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<number | null>(null);
  const [processingId, setProcessingId] = useState<number | null>(null);

  const policiesQuery = useQuery({
    queryKey: ["policies"],
    queryFn: policiesApi.list,
  });

  const policies = policiesQuery.data?.items ?? [];
  const activePolicies = policies.filter((p) => p.status === "active").length;
  const ingestedPolicies = policies.filter(
    (p) => p.knowledge_base_status === "complete"
  ).length;

  const uploadMutation = useMutation({
    mutationFn: (data: UploadFormData) =>
      policiesApi.create(
        data.file!,
        data.policyCode,
        data.title,
        data.category,
        data.version,
        data.effectiveDate,
        data.uploadedBy,
        data.description || undefined,
        data.notes || undefined
      ),
    onSuccess: () => {
      toast.success("Policy uploaded successfully");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
      setUploadOpen(false);
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to upload policy");
    },
  });

  const activateMutation = useMutation({
    mutationFn: (id: number) => policiesApi.activate(id),
    onSuccess: () => {
      toast.success("Policy activated");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to activate policy");
    },
    onSettled: () => setProcessingId(null),
  });

  const archiveMutation = useMutation({
    mutationFn: (id: number) => policiesApi.archive(id),
    onSuccess: () => {
      toast.success("Policy archived");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to archive policy");
    },
    onSettled: () => setProcessingId(null),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => policiesApi.delete(id),
    onSuccess: () => {
      toast.success("Policy deleted");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
      setDeleteTarget(null);
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to delete policy");
    },
    onSettled: () => setProcessingId(null),
  });

  const ingestMutation = useMutation({
    mutationFn: (id: number) => knowledgeApi.ingest(id),
    onSuccess: () => {
      toast.success("Policy ingested successfully");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to ingest policy");
    },
    onSettled: () => setProcessingId(null),
  });

  const generateEmbeddingsMutation = useMutation({
    mutationFn: (id: number) => embeddingsApi.generate(id),
    onSuccess: (res) => {
      toast.success(`${res.vectors_generated} embeddings generated`);
      queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to generate embeddings");
    },
    onSettled: () => setProcessingId(null),
  });

  const deleteEmbeddingsMutation = useMutation({
    mutationFn: (id: number) => embeddingsApi.delete(id),
    onSuccess: () => {
      toast.success("Embeddings cleared");
      queryClient.invalidateQueries({ queryKey: ["policies"] });
    },
    onError: (err: Error) => {
      toast.error(err.message || "Failed to delete embeddings");
    },
    onSettled: () => setProcessingId(null),
  });

  const handleAction = (id: number, action: () => void) => {
    setProcessingId(id);
    action();
  };

  if (policiesQuery.isLoading) {
    return (
      <div className="space-y-6">
        <PageHeader icon={<Shield />} title="Policy & Knowledge Management" />
        <div className="grid gap-4 md:grid-cols-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="rounded-xl border bg-card p-6 animate-pulse">
              <div className="h-4 w-24 bg-muted rounded mb-2" />
              <div className="h-8 w-16 bg-muted rounded" />
            </div>
          ))}
        </div>
        <SectionCard title="Policies">
          <LoadingState variant="inline" />
        </SectionCard>
      </div>
    );
  }

  if (policiesQuery.isError) {
    return (
      <div className="space-y-6">
        <PageHeader icon={<Shield />} title="Policy & Knowledge Management" />
        <ErrorState
          title="Failed to load policies"
          message={(policiesQuery.error as Error)?.message ?? "An unexpected error occurred"}
          onRetry={() => policiesQuery.refetch()}
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        icon={<Shield />}
        title="Policy & Knowledge Management"
        description="Manage airline policies and monitor AI preparation status"
        actions={
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => policiesQuery.refetch()}
            >
              <RefreshCw className="h-4 w-4" />
              Refresh
            </Button>
            <Button size="sm" onClick={() => setUploadOpen(true)}>
              <Upload className="h-4 w-4" />
              Upload Policy
            </Button>
          </div>
        }
      />

      <div className="grid gap-4 md:grid-cols-3">
        <StatCard
          title="Total Policies"
          value={policies.length}
          icon={<FileText className="h-8 w-8" />}
        />
        <StatCard
          title="Active"
          value={activePolicies}
          icon={<CheckCircle className="h-8 w-8" />}
        />
        <StatCard
          title="Ingested"
          value={ingestedPolicies}
          icon={<Database className="h-8 w-8" />}
          description={`${ingestedPolicies} / ${policies.length} policies processed`}
        />
      </div>

      {policies.length === 0 ? (
        <SectionCard>
          <EmptyState
            title="No policies yet"
            description="Upload your first airline policy document to get started."
            icon={<Shield className="h-12 w-12" />}
            action={
              <Button onClick={() => setUploadOpen(true)}>
                <Upload className="h-4 w-4" />
                Upload Policy
              </Button>
            }
          />
        </SectionCard>
      ) : (
        <div className="grid gap-4">
          {policies.map((policy) => (
            <PolicyCard
              key={policy.id}
              policy={policy}
              onActivate={() => handleAction(policy.id, () => activateMutation.mutate(policy.id))}
              onArchive={() => handleAction(policy.id, () => archiveMutation.mutate(policy.id))}
              onDelete={() => setDeleteTarget(policy.id)}
              onIngest={() => handleAction(policy.id, () => ingestMutation.mutate(policy.id))}
              onGenerateEmbeddings={() =>
                handleAction(policy.id, () => generateEmbeddingsMutation.mutate(policy.id))
              }
              onDeleteEmbeddings={() =>
                handleAction(policy.id, () => deleteEmbeddingsMutation.mutate(policy.id))
              }
              onRefresh={() => policiesQuery.refetch()}
              loading={processingId === policy.id}
            />
          ))}
        </div>
      )}

      <UploadDialog
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        onUpload={(data) => uploadMutation.mutate(data)}
        loading={uploadMutation.isPending}
      />

      <ConfirmationDialog
        open={deleteTarget !== null}
        title="Delete Policy"
        message="Are you sure you want to delete this policy? This action cannot be undone. All associated chunks and embeddings will also be removed."
        confirmLabel="Delete"
        variant="destructive"
        onConfirm={() => {
          if (deleteTarget !== null) {
            handleAction(deleteTarget, () => deleteMutation.mutate(deleteTarget));
          }
        }}
        onCancel={() => setDeleteTarget(null)}
        loading={processingId !== null && deleteTarget !== null}
      />
    </div>
  );
}
