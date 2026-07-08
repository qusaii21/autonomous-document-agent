import { Moon, Sun, Bot, Circle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import type { HealthResponse } from "@/types/agent";
import type { Theme } from "@/hooks/useTheme";

interface TopNavProps {
  isOnline: boolean;
  health: HealthResponse | null;
  theme: Theme;
  onToggleTheme: () => void;
}

export function TopNav({ isOnline, health, theme, onToggleTheme }: TopNavProps) {
  return (
    <header className="sticky top-0 z-20 border-b border-border bg-canvas/80 backdrop-blur dark:border-border-dark dark:bg-canvas-dark/80">
      <div className="mx-auto flex h-16 max-w-[1400px] items-center justify-between px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-ink text-canvas dark:bg-ink-dark dark:text-canvas-dark">
            <Bot size={16} strokeWidth={2.25} />
          </div>
          <div>
            <h1 className="text-[15px] font-semibold leading-none tracking-tight">Autonomous AI Agent</h1>
            <p className="mt-1 text-[11.5px] font-mono text-muted dark:text-muted-dark">
              Planner &middot; Executor &middot; Reflection &middot; Memory
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <Badge variant={isOnline ? "completed" : "failed"} className="hidden sm:inline-flex">
            <Circle size={7} className="fill-current" />
            {isOnline ? `Online${health ? ` · ${health.model}` : ""}` : "Offline"}
          </Badge>
          <Button variant="ghost" size="icon" onClick={onToggleTheme} aria-label="Toggle theme">
            {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
          </Button>
        </div>
      </div>
    </header>
  );
}
