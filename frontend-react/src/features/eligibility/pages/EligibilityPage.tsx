import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import {
  Brain,
  Loader2,
  CheckCircle2,
  XCircle,
  HelpCircle,
  FileText,
  AlertTriangle,
  ArrowRight,
  BookOpen,
  Lightbulb,
  User,
  Ticket,
  MapPin,
  Calendar,
  CreditCard,
  Clock,
  Cpu,
  Layers,
  ListChecks,
} from "lucide-react";
import { toast } from "sonner";
import { eligibilityApi } from "@/api/eligibility";
import { refundsApi } from "@/api/refunds";
import type { EligibilityResponse } from "@/api/eligibility";
import type { RefundResponse } from "@/api/refunds";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { LoadingState } from "@/components/ui/LoadingState";
import { EmptyState } from "@/components/ui/EmptyState";
import { cn } from "@/lib/utils";

function EligibilityBadge({ value }: { value: string }) {
  const map: Record<string, { label: string; className: string }> = {
    eligible: {
      label: "Eligible",
      className: "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
    },
    ineligible: {
      label: "Ineligible",
      className: "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400",
    },
    manual_review: {
      label: "Manual Review",
      className: "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400",
    },
  };
  const config = map[value] ?? { label: value, className: "bg-muted text-muted-foreground" };

  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold",
        config.className
      )}
    >
      {value === "eligible" && <CheckCircle2 className="h-4 w-4" />}
      {value === "ineligible" && <XCircle className="h-4 w-4" />}
      {value === "manual_review" && <HelpCircle className="h-4 w-4" />}
      {config.label}
    </span>
  );
}

function ConfidenceMeter({ value }: { value: number }) {
  const color =
    value >= 80
      ? "bg-green-500"
      : value >= 50
        ? "bg-yellow-500"
        : "bg-red-500";

  return (
    <div className="flex items-center gap-3">
      <div className="h-2.5 flex-1 rounded-full bg-muted overflow-hidden">
        <div
          className={cn("h-full rounded-full transition-all duration-500", color)}
          style={{ width: `${value}%` }}
        />
      </div>
      <span className="text-sm font-mono font-medium tabular-nums w-10 text-right">
        {value}%
      </span>
    </div>
  );
}

function RefundSummary({ refund }: { refund: RefundResponse }) {
  const rows: { label: string; value: string; icon: React.ReactNode }[] = [
    { label: "Passenger", value: refund.passenger_name, icon: <User className="h-3.5 w-3.5" /> },
    { label: "PNR", value: refund.pnr, icon: <Ticket className="h-3.5 w-3.5" /> },
    { label: "Route", value: `${refund.route_origin} → ${refund.route_destination}`, icon: <MapPin className="h-3.5 w-3.5" /> },
    { label: "Status", value: refund.status, icon: <ListChecks className="h-3.5 w-3.5" /> },
    { label: "Payment Method", value: refund.payment_method || "N/A", icon: <CreditCard className="h-3.5 w-3.5" /> },
    { label: "Created", value: new Date(refund.created_at).toLocaleDateString(), icon: <Calendar className="h-3.5 w-3.5" /> },
  ];

  return (
    <SectionCard title="Refund Summary" icon={<FileText className="h-4 w-4" />}>
      <div className="grid gap-3 sm:grid-cols-2">
        {rows.map((row, i) => (
          <div key={i} className="flex items-center gap-2 text-sm">
            <span className="text-muted-foreground">{row.icon}</span>
            <span className="text-muted-foreground min-w-[90px]">{row.label}:</span>
            <span className="font-medium truncate">{row.value}</span>
          </div>
        ))}
      </div>
    </SectionCard>
  );
}

function ProcessingMetadataPanel({ meta }: { meta: EligibilityResponse["processing_metadata"] }) {
  if (!meta) return null;

  const rows: { label: string; value: string; icon: React.ReactNode }[] = [
    { label: "LLM Model", value: meta.model, icon: <Brain className="h-3.5 w-3.5" /> },
    { label: "Embedding Model", value: meta.embedding_model, icon: <Layers className="h-3.5 w-3.5" /> },
    { label: "Prompt Version", value: meta.prompt_version, icon: <FileText className="h-3.5 w-3.5" /> },
    { label: "Retrieved Chunks", value: `${meta.retrieved_chunks} / ${meta.retrieval_top_k}`, icon: <Layers className="h-3.5 w-3.5" /> },
    { label: "Processing Time", value: `${meta.processing_time_ms.toLocaleString()} ms`, icon: <Clock className="h-3.5 w-3.5" /> },
  ];

  return (
    <SectionCard title="Processing Metadata" icon={<Cpu className="h-4 w-4" />}>
      <div className="grid gap-2 sm:grid-cols-2">
        {rows.map((row, i) => (
          <div key={i} className="flex items-center gap-2 text-sm">
            <span className="text-muted-foreground">{row.icon}</span>
            <span className="text-muted-foreground min-w-[120px]">{row.label}:</span>
            <span className="font-mono text-xs font-medium">{row.value}</span>
          </div>
        ))}
      </div>
    </SectionCard>
  );
}

function ResultCard({ result }: { result: EligibilityResponse }) {
  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardContent className="p-6 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-muted-foreground">
                AI Decision
              </span>
              <EligibilityBadge value={result.eligibility} />
            </div>
            <div>
              <span className="text-sm font-medium text-muted-foreground">
                Confidence
              </span>
              <ConfidenceMeter value={result.confidence} />
            </div>
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <Brain className="h-3 w-3" />
              AI Mode: {result.ai_mode}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6 space-y-3">
            <div className="flex items-center gap-2">
              <Lightbulb className="h-4 w-4 text-primary" />
              <span className="text-sm font-medium">Next Action</span>
            </div>
            <p className="text-sm">{result.next_action}</p>
            {result.missing_information.length > 0 && (
              <div className="space-y-1">
                <span className="text-xs font-medium text-destructive flex items-center gap-1">
                  <AlertTriangle className="h-3 w-3" />
                  Missing Information
                </span>
                <ul className="text-xs text-muted-foreground list-disc list-inside">
                  {result.missing_information.map((item, i) => (
                    <li key={i}>{item}</li>
                  ))}
                </ul>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <SectionCard title="Reasoning" icon={<FileText className="h-4 w-4" />}>
        <p className="text-sm leading-relaxed text-foreground/90 mb-4">
          {result.reasoning}
        </p>
        {result.reasonings.length > 0 && (
          <div className="space-y-2">
            <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
              Reasoning Steps
            </span>
            <ol className="space-y-1.5">
              {result.reasonings.map((step, i) => (
                <li key={i} className="flex gap-2 text-sm">
                  <span className="text-muted-foreground font-mono text-xs mt-0.5 min-w-[1.5rem]">
                    {i + 1}.
                  </span>
                  <span className="text-foreground/90">{step}</span>
                </li>
              ))}
            </ol>
          </div>
        )}
      </SectionCard>

      {result.policy_references.length > 0 && (
        <SectionCard
          title="Retrieved Policy Evidence"
          icon={<BookOpen className="h-4 w-4" />}
        >
          <div className="space-y-3">
            {result.policy_references.map((ref, i) => (
              <div
                key={i}
                className="rounded-md border p-3"
              >
                <div className="flex items-center gap-2 mb-1 flex-wrap">
                  <Badge variant="outline" className="font-mono text-xs">
                    {ref.policy_code}
                  </Badge>
                  <span className="text-sm font-medium">{ref.policy_title}</span>
                  {ref.version && (
                    <span className="text-[10px] text-muted-foreground font-mono">
                      v{ref.version}
                    </span>
                  )}
                  {ref.chunk_id != null && (
                    <span className="text-[10px] text-muted-foreground font-mono">
                      chunk #{ref.chunk_id}
                    </span>
                  )}
                </div>
                <p className="text-xs text-muted-foreground">
                  Section: {ref.section}
                  {ref.page != null && <> · Page: {ref.page}</>}
                  {ref.similarity_score != null && (
                    <> · Relevance: {(ref.similarity_score * 100).toFixed(0)}%</>
                  )}
                </p>
                <p className="text-sm mt-1">{ref.rule_summary}</p>
              </div>
            ))}
          </div>
        </SectionCard>
      )}

      <ProcessingMetadataPanel meta={result.processing_metadata} />
    </div>
  );
}

export function EligibilityPage() {
  const [refundId, setRefundId] = useState("");
  const [topK, setTopK] = useState("5");
  const parsedRefundId = refundId ? Number(refundId) : 0;

  const refundQuery = useQuery({
    queryKey: ["refund", parsedRefundId],
    queryFn: () => refundsApi.getById(parsedRefundId),
    enabled: parsedRefundId > 0,
  });

  const assessMutation = useMutation({
    mutationFn: () =>
      eligibilityApi.assess({
        refund_request_id: parsedRefundId,
        top_k: Number(topK),
      }),
    onError: (err: Error) => {
      toast.error(err.message || "Assessment failed");
    },
  });

  return (
    <div className="space-y-6">
      <PageHeader
        icon={<Brain />}
        title="AI Eligibility Assessment"
        description="Generate structured refund eligibility assessments using retrieved policy context"
      />

      <Card>
        <CardContent className="p-6">
          <div className="flex flex-wrap items-end gap-4">
            <div className="space-y-1.5 min-w-[200px] flex-1">
              <label className="text-sm font-medium">Refund Request ID</label>
              <input
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                type="number"
                placeholder="e.g. 1"
                value={refundId}
                onChange={(e) => setRefundId(e.target.value)}
              />
            </div>
            <div className="space-y-1.5 w-24">
              <label className="text-sm font-medium">Top K</label>
              <select
                className="flex h-9 w-full rounded-md border border-input bg-background px-3 py-1 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                value={topK}
                onChange={(e) => setTopK(e.target.value)}
              >
                {[3, 5, 10, 20].map((n) => (
                  <option key={n} value={n}>{n}</option>
                ))}
              </select>
            </div>
            <Button
              onClick={() => assessMutation.mutate()}
              disabled={!refundId || assessMutation.isPending}
            >
              {assessMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Brain className="h-4 w-4" />
              )}
              Assess
            </Button>
          </div>
        </CardContent>
      </Card>

      {parsedRefundId > 0 && refundQuery.isLoading && (
        <SectionCard title="Loading Refund Details...">
          <LoadingState variant="inline" />
        </SectionCard>
      )}

      {refundQuery.data && !assessMutation.data && (
        <RefundSummary refund={refundQuery.data} />
      )}

      {assessMutation.isPending && (
        <SectionCard title="Generating Assessment...">
          <LoadingState variant="inline" />
        </SectionCard>
      )}

      {assessMutation.isError && (
        <EmptyState
          title="Assessment failed"
          description={
            (assessMutation.error as Error)?.message ??
            "An unexpected error occurred. Please try again."
          }
          icon={<AlertTriangle className="h-12 w-12 text-destructive" />}
          action={
            <Button variant="outline" onClick={() => assessMutation.mutate()}>
              Retry
            </Button>
          }
        />
      )}

      {assessMutation.data && (
        <>
          {refundQuery.data && <RefundSummary refund={refundQuery.data} />}
          <ResultCard result={assessMutation.data} />
        </>
      )}

      {!assessMutation.isPending && !assessMutation.isError && !assessMutation.data && !refundQuery.data && (
        <EmptyState
          title="Enter a refund request ID"
          description="Enter a refund request ID above and click Assess to generate an AI-powered eligibility assessment using retrieved policy context and uploaded documents."
          icon={<ArrowRight className="h-12 w-12" />}
        />
      )}
    </div>
  );
}