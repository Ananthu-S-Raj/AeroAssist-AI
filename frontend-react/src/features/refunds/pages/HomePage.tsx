import { Home } from "lucide-react";

export function HomePage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Home className="h-6 w-6 text-primary" />
        <h1 className="text-2xl font-bold text-foreground">AeroAssist AI</h1>
      </div>
      <div className="rounded-lg border border-border bg-card p-8 text-center">
        <p className="text-muted-foreground">
          Welcome to AeroAssist AI. Use the sidebar to navigate.
        </p>
      </div>
    </div>
  );
}
