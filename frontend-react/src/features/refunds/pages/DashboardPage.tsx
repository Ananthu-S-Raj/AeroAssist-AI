import { useQueries, useQuery } from "@tanstack/react-query";
import {
  LayoutDashboard,
  RefreshCw,
  FileText,
  BookOpen,
  Activity,
  Database,
} from "lucide-react";
import { healthApi } from "@/api/health";
import { refundsApi } from "@/api/refunds";
import { policiesApi } from "@/api/policies";
import { embeddingsApi } from "@/api/embeddings";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { SectionCard } from "@/components/ui/SectionCard";
import { DataTable, type Column } from "@/components/ui/DataTable";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ErrorState } from "@/components/ui/ErrorState";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { RefundResponse } from "@/api/refunds";

const refundColumns: Column<RefundResponse>[] = [
  { key: "request_id", header: "Request ID", cell: (r) => <span className="font-mono text-xs">{r.request_id}</span> },
  { key: "passenger_name", header: "Passenger", cell: (r) => r.passenger_name },
  { key: "route", header: "Route", cell: (r) => `${r.route_origin} \u2192 ${r.route_destination}` },
  { key: "status", header: "Status", cell: (r) => <StatusBadge status={r.status} /> },
  { key: "created_at", header: "Created", cell: (r) => new Date(r.created_at).toLocaleDateString() },
];

export function DashboardPage() {
  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: healthApi.check,
  });

  const refundsQuery = useQuery({
    queryKey: ["refunds"],
    queryFn: refundsApi.list,
  });

  const policiesQuery = useQuery({
    queryKey: ["policies"],
    queryFn: policiesApi.list,
  });

  const policiesData = policiesQuery.data?.items ?? [];
  const policyIds = policiesData.map((p) => p.id);

  const embeddingQueries = useQueries({
    queries: policyIds.map((id) => ({
      queryKey: ["embedding-status", id],
      queryFn: () => embeddingsApi.status(id),
      enabled: policyIds.length > 0,
    })),
  });

  const refunds = refundsQuery.data?.items ?? [];
  const recentRefunds = [...refunds]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    )
    .slice(0, 5);

  const statusCounts = refunds.reduce<Record<string, number>>((acc, r) => {
    acc[r.status] = (acc[r.status] ?? 0) + 1;
    return acc;
  }, {});

  const policies = policiesData;
  const activePolicies = policies.filter((p) => p.status === "active").length;
  const archivedPolicies = policies.filter(
    (p) => p.status === "archived"
  ).length;

  const embeddedCount = embeddingQueries.filter(
    (q) => q.data?.embedding_status === "complete"
  ).length;
  const totalVectors = embeddingQueries.reduce(
    (sum, q) => sum + (q.data?.vector_count ?? 0),
    0
  );

  const health = healthQuery.data;

  const isLoadingAny =
    healthQuery.isLoading || refundsQuery.isLoading || policiesQuery.isLoading;

  const isErrorAny =
    healthQuery.isError || refundsQuery.isError || policiesQuery.isError;

  if (isLoadingAny) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <LayoutDashboard className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold text-foreground">Dashboard</h1>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Card key={i}>
              <CardContent className="p-6">
                <div className="space-y-2 animate-pulse">
                  <div className="h-4 w-24 bg-muted rounded" />
                  <div className="h-8 w-16 bg-muted rounded" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
        <Card>
          <CardContent className="p-6">
            <div className="space-y-3 animate-pulse">
              <div className="h-4 w-48 bg-muted rounded" />
              <div className="h-10 w-full bg-muted rounded" />
              <div className="h-10 w-full bg-muted rounded" />
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (isErrorAny) {
    return (
      <ErrorState
        title="Failed to load dashboard"
        message="Some data could not be loaded. Please try again."
        onRetry={() => {
          healthQuery.refetch();
          refundsQuery.refetch();
          policiesQuery.refetch();
        }}
      />
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        icon={<LayoutDashboard />}
        title="Dashboard"
        description="Overview of the refund processing system"
        actions={
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              healthQuery.refetch();
              refundsQuery.refetch();
              policiesQuery.refetch();
            }}
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </Button>
        }
      />

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="System Status"
          value={health?.status === "healthy" ? "Healthy" : "Unhealthy"}
          icon={<Activity className="h-8 w-8" />}
          description={
            health ? `v${health.version} \u2022 ${health.database}` : undefined
          }
          trend={
            health?.status === "healthy"
              ? { value: "Operational", positive: true }
              : undefined
          }
        />
        <StatCard
          title="Total Refunds"
          value={refunds.length}
          icon={<FileText className="h-8 w-8" />}
        />
        <StatCard
          title="Policies"
          value={policies.length}
          icon={<BookOpen className="h-8 w-8" />}
          description={`${activePolicies} active, ${archivedPolicies} archived`}
        />
        <StatCard
          title="Embeddings"
          value={`${embeddedCount} / ${policies.length}`}
          icon={<Database className="h-8 w-8" />}
          description={`${totalVectors} vectors total`}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <SectionCard title="Refund Status Distribution">
          {Object.keys(statusCounts).length > 0 ? (
            <div className="space-y-3">
              {Object.entries(statusCounts).map(([status, count]) => (
                <div
                  key={status}
                  className="flex items-center justify-between"
                >
                  <StatusBadge status={status} />
                  <span className="text-sm font-medium">{count}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground text-center py-4">
              No refunds found.
            </p>
          )}
        </SectionCard>

        <SectionCard
          title="Recent Refunds"
          action={
            <Button
              variant="outline"
              size="sm"
              onClick={() => refundsQuery.refetch()}
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
          }
        >
          <DataTable
            columns={refundColumns}
            data={recentRefunds}
            isLoading={refundsQuery.isLoading}
            isError={refundsQuery.isError}
            error={refundsQuery.error as Error | null}
            onRetry={() => refundsQuery.refetch()}
            keyExtractor={(r) => r.id}
            emptyTitle="No refunds yet"
            emptyDescription="Create a refund request to get started."
          />
        </SectionCard>
      </div>
    </div>
  );
}
