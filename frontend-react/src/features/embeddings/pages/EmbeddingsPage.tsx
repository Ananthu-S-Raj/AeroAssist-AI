import { Sparkles } from "lucide-react";

export function EmbeddingsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Sparkles className="h-6 w-6 text-primary" />
        <h1 className="text-2xl font-bold text-foreground">Embeddings</h1>
      </div>
      <div className="rounded-lg border border-border bg-card p-8 text-center">
        <p className="text-muted-foreground">
          Embeddings management will be implemented in a future sprint.
        </p>
      </div>
    </div>
  );
}
