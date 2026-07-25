import { Sun, Moon, Bell, User } from "lucide-react";
import { useTheme } from "@/components/layout/theme-context";

export function Navbar() {
  const { theme, setTheme } = useTheme();

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border bg-background/95 px-6 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="flex items-center gap-4">
        <h1 className="text-sm font-medium text-muted-foreground">
          AeroAssist AI Platform
        </h1>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          className="rounded-md p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground"
        >
          {theme === "dark" ? (
            <Sun className="h-4 w-4" />
          ) : (
            <Moon className="h-4 w-4" />
          )}
        </button>

        <button className="rounded-md p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground">
          <Bell className="h-4 w-4" />
        </button>

        <button className="flex items-center gap-2 rounded-md p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground">
          <User className="h-4 w-4" />
          <span className="text-sm">Agent</span>
        </button>
      </div>
    </header>
  );
}
