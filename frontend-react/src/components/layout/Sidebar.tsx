import { Link, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  RotateCcw,
  FileText,
  Shield,
  BookOpen,
  Sparkles,
  Search,
  Brain,
  ChevronLeft,
  Plane,
} from "lucide-react";
import { cn } from "@/lib/utils";

const navigation = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Refunds", href: "/refunds", icon: RotateCcw },
  { name: "Documents", href: "/documents", icon: FileText },
  { name: "Policies", href: "/policies", icon: Shield },
  { name: "Knowledge", href: "/knowledge", icon: BookOpen },
  { name: "Embeddings", href: "/embeddings", icon: Sparkles },
  { name: "Retrieval", href: "/retrieval", icon: Search },
  { name: "AI Eligibility", href: "/eligibility", icon: Brain },
];

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
}

export function Sidebar({ collapsed, onToggle }: SidebarProps) {
  const location = useLocation();

  return (
    <aside
      className={cn(
        "fixed left-0 top-0 z-40 flex h-full flex-col border-r border-sidebar-border bg-sidebar text-sidebar-foreground transition-all duration-300",
        collapsed ? "w-16" : "w-64"
      )}
    >
      <div className="flex h-14 items-center gap-2 border-b border-sidebar-border px-4">
        <Plane className="h-6 w-6 shrink-0 text-sidebar-primary" />
        {!collapsed && (
          <span className="text-sm font-semibold whitespace-nowrap">
            AeroAssist AI
          </span>
        )}
        <button
          onClick={onToggle}
          className={cn(
            "ml-auto rounded-md p-1 text-sidebar-foreground hover:bg-sidebar-accent",
            collapsed && "ml-0"
          )}
        >
          <ChevronLeft
            className={cn(
              "h-4 w-4 transition-transform",
              collapsed && "rotate-180"
            )}
          />
        </button>
      </div>

      <nav className="flex-1 space-y-1 p-2">
        {navigation.map((item) => {
          const isActive = location.pathname.startsWith(item.href);
          return (
            <Link
              key={item.name}
              to={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
              )}
              title={collapsed ? item.name : undefined}
            >
              <item.icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span>{item.name}</span>}
            </Link>
          );
        })}
      </nav>

      {!collapsed && (
        <div className="border-t border-sidebar-border p-4">
          <p className="text-xs text-muted-foreground">v1.0.0</p>
        </div>
      )}
    </aside>
  );
}
