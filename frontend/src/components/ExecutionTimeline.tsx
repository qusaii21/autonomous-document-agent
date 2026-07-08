import { motion } from "framer-motion";
import { Check, Loader2, X, Clock3, Sparkle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge, type BadgeProps } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import type { Task } from "@/types/agent";

const STATUS_CONFIG: Record<Task["status"], { variant: BadgeProps["variant"]; icon: React.ReactNode; label: string }> = {
  pending: { variant: "pending", icon: <Clock3 size={11} />, label: "Pending" },
  running: { variant: "running", icon: <Loader2 size={11} className="animate-spin" />, label: "Running" },
  completed: { variant: "completed", icon: <Check size={11} />, label: "Completed" },
  failed: { variant: "failed", icon: <X size={11} />, label: "Failed" },
};

const INSERTED_MARKERS = ["inserted automatically by the reflection step"];

function wasInsertedByReflection(task: Task): boolean {
  return INSERTED_MARKERS.some((marker) => task.description?.toLowerCase().includes(marker));
}

interface ExecutionTimelineProps {
  tasks: Task[];
}

export function ExecutionTimeline({ tasks }: ExecutionTimelineProps) {
  if (tasks.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Execution plan</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-xs text-muted dark:text-muted-dark">
            The agent's self-generated task list will appear here once you submit a request.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Execution plan</CardTitle>
        <span className="text-[11px] text-muted dark:text-muted-dark">{tasks.length} tasks</span>
      </CardHeader>
      <CardContent>
        <ol className="relative space-y-3 border-l border-border pl-5 dark:border-border-dark">
          {tasks.map((task, i) => {
            const config = STATUS_CONFIG[task.status];
            const inserted = wasInsertedByReflection(task);
            return (
              <motion.li
                key={task.id}
                initial={{ opacity: 0, x: -6 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.04, duration: 0.25 }}
                className="relative"
              >
                <span
                  className={cn(
                    "absolute -left-[25px] top-1 h-2.5 w-2.5 rounded-full border-2 border-surface dark:border-surface-dark",
                    task.status === "completed" && "bg-status-completed",
                    task.status === "running" && "bg-status-running",
                    task.status === "failed" && "bg-status-failed",
                    task.status === "pending" && "bg-status-pending"
                  )}
                />
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-[13px] font-medium">
                    {task.id}. {task.title}
                  </span>
                  <Badge variant={config.variant}>
                    {config.icon}
                    {config.label}
                  </Badge>
                  {inserted && (
                    <Badge variant="inserted">
                      <Sparkle size={11} />
                      Added by reflection
                    </Badge>
                  )}
                </div>
                {task.result && (
                  <p className="mt-1 text-[12px] leading-snug text-muted dark:text-muted-dark">{task.result}</p>
                )}
                {task.error && <p className="mt-1 text-[12px] leading-snug text-status-failed">{task.error}</p>}
              </motion.li>
            );
          })}
        </ol>
      </CardContent>
    </Card>
  );
}
