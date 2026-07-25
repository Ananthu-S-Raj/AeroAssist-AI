import { RotateCcw } from "lucide-react";

export function RefundDetailPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <RotateCcw className="h-6 w-6 text-primary" />
        <h1 className="text-2xl font-bold text-foreground">Refund Details</h1>
      </div>
      <div className="rounded-lg border border-border bg-card p-8 text-center">
        <p className="text-muted-foreground">
          Refund detail view will be implemented in a future sprint.
        </p>
      </div>
    </div>
  );
}
