import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import {
  Search,
  FileSearch,
  Hash,
  BookOpen,
  ArrowRight,
  Loader2,
} from "lucide-react";
import { toast } from "sonner";
import { retrievalApi } from "@/api/retrieval";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { LoadingState } from "@/components/ui/LoadingState";
import { EmptyState } from "@/components/ui/EmptyState";
import { ErrorState } from "@/components/ui/ErrorState";
import { cn } from "@/lib/utils";

export function RetrievalPage() {
  const [refundId, setRefundId] = useState("");
  const [topK, setTopK] = useState("5");

  const searchMutation = useMutation({
    mutationFn: () =>
      retrievalApi.search({
        refund_request_id: Number(refundId),
        top_k: Number(topK),
      }),
    onError: (err: Error) => {
      toast.error(err.message || "Search failed");
    },
  });

  const result = searchMutation.data;

  return (
    <div className="space-y-6">
      <PageHeader
        icon={<FileSearch />}
        title="Policy Retrieval"
        description="Semantic search over airline policies using vector similarity"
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
              onClick={() => searchMutation.mutate()}
              disabled={!refundId || searchMutation.isPending}
            >
              {searchMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Search className="h-4 w-4" />
              )}
              Search
            </Button>
          </div>
        </CardContent>
      </Card>

      {searchMutation.isPending && (
        <SectionCard title="Searching...">
          <LoadingState variant="inline" />
        </SectionCard>
      )}

      {searchMutation.isError && (
        <ErrorState
          title="Search failed"
          message={(searchMutation.error as Error)?.message ?? "An unexpected error occurred"}
          onRetry={() => searchMutation.mutate()}
        />
      )}

      {result && (
        <>
          <SectionCard
            title="Generated Query"
            icon={<Search className="h-4 w-4" />}
          >
            <div className="rounded-md bg-muted p-4">
              <code className="text-sm leading-relaxed">{result.query}</code>
            </div>
            <div className="mt-3 flex gap-4 text-xs text-muted-foreground">
              <span>Refund Request ID: {result.refund_request_id}</span>
              <span>Top K: {result.top_k}</span>
              <span>Results: {result.total_results}</span>
            </div>
          </SectionCard>

          {result.results.length === 0 ? (
            <SectionCard>
              <EmptyState
                title="No results found"
                description="No matching policy chunks were found for this refund request. Ensure the relevant policies have been ingested and embedded."
                icon={<FileSearch className="h-12 w-12" />}
              />
            </SectionCard>
          ) : (
            <div className="space-y-4">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-primary" />
                Retrieved Chunks
                <span className="text-sm font-normal text-muted-foreground">
                  ({result.total_results} results)
                </span>
              </h2>

              {result.results.map((chunk, idx) => (
                <Card
                  key={`${chunk.chunk_id}-${idx}`}
                  className="overflow-hidden"
                >
                  <CardContent className="p-0">
                    <div className="flex items-center justify-between border-b bg-muted/30 px-4 py-2.5">
                      <div className="flex items-center gap-2 text-sm">
                        <span className="font-medium">#{idx + 1}</span>
                        <span className="text-muted-foreground">|</span>
                        <span className="font-medium">
                          {chunk.policy_title}
                        </span>
                        <Badge variant="outline" className="text-xs">
                          v{chunk.policy_version}
                        </Badge>
                        <StatusBadge status={chunk.policy_category} />
                      </div>
                      <div className="flex items-center gap-3 text-xs text-muted-foreground">
                        <span className="flex items-center gap-1">
                          <Hash className="h-3 w-3" />
                          Chunk {chunk.chunk_index}
                        </span>
                        {chunk.page_number && (
                          <span className="flex items-center gap-1">
                            Page {chunk.page_number}
                          </span>
                        )}
                        {chunk.section_title && (
                          <span className="hidden sm:inline">
                            {chunk.section_title}
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="px-4 py-3">
                      <div className="mb-2 flex items-center gap-2">
                        <Badge
                          className={cn(
                            "text-xs font-mono",
                            chunk.similarity_score >= 0.8
                              ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                              : chunk.similarity_score >= 0.6
                                ? "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400"
                                : "bg-muted text-muted-foreground"
                          )}
                        >
                          {Math.round(chunk.similarity_score * 100)}% match
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          Policy: {chunk.policy_code}
                        </span>
                      </div>
                      <p className="text-sm leading-relaxed text-foreground/90 line-clamp-4">
                        {chunk.chunk_text}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </>
      )}

      {!searchMutation.isPending && !searchMutation.isError && !result && (
        <SectionCard>
          <EmptyState
            title="Enter a refund request ID"
            description="Enter a refund request ID above and click Search to retrieve relevant policy chunks."
            icon={<ArrowRight className="h-12 w-12" />}
          />
        </SectionCard>
      )}
    </div>
  );
}
