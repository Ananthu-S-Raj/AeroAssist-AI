import { BookOpen } from "lucide-react";

export function KnowledgePage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <BookOpen className="h-6 w-6 text-primary" />
        <h1 className="text-2xl font-bold text-foreground">Knowledge Base</h1>
      </div>
      <div className="rounded-lg border border-border bg-card p-8 text-center">
        <p className="text-muted-foreground">
          Knowledge base management will be implemented in a future sprint.
        </p>
      </div>
    </div>
  );
}
