import { motion } from "framer-motion";
import { Brain, ListChecks, RotateCcw, Database, FileOutput, Check } from "lucide-react";
import { cn } from "@/lib/utils";
import type { WorkflowStage } from "@/types/agent";

const STAGES: { key: WorkflowStage; label: string; icon: React.ReactNode }[] = [
  { key: "planning", label: "Planning", icon: <Brain size={15} /> },
  { key: "executing", label: "Executing", icon: <ListChecks size={15} /> },
  { key: "reflecting", label: "Reflection", icon: <RotateCcw size={15} /> },
  { key: "memory", label: "Memory", icon: <Database size={15} /> },
  { key: "document", label: "Word Document", icon: <FileOutput size={15} /> },
];

function stageIndex(stage: WorkflowStage): number {
  if (stage === "idle") return -1;
  if (stage === "done") return STAGES.length;
  return STAGES.findIndex((s) => s.key === stage);
}

export function WorkflowAnimation({ stage }: { stage: WorkflowStage }) {
  const activeIndex = stageIndex(stage);

  return (
    <div className="relative flex items-stretch justify-between gap-1 py-2">
      {STAGES.map((s, i) => {
        const isDone = activeIndex > i || stage === "done";
        const isActive = activeIndex === i;

        return (
          <div key={s.key} className="relative flex flex-1 flex-col items-center">
            {i > 0 && (
              <div className="absolute -left-1/2 top-[19px] h-px w-full bg-border dark:bg-border-dark">
                <motion.div
                  className="h-full bg-accent"
                  initial={{ width: "0%" }}
                  animate={{ width: isDone || isActive ? "100%" : "0%" }}
                  transition={{ duration: 0.5, ease: "easeInOut" }}
                />
              </div>
            )}

            <motion.div
              className={cn(
                "relative z-10 flex h-10 w-10 items-center justify-center rounded-full border-2 bg-surface transition-colors dark:bg-surface-dark",
                isDone && "border-accent bg-accent text-white",
                isActive && !isDone && "border-accent text-accent",
                !isDone && !isActive && "border-border text-muted dark:border-border-dark dark:text-muted-dark"
              )}
              animate={isActive && !isDone ? { scale: [1, 1.06, 1] } : { scale: 1 }}
              transition={{ duration: 1.1, repeat: isActive && !isDone ? Infinity : 0, ease: "easeInOut" }}
            >
              {isActive && !isDone && (
                <span className="absolute inline-flex h-full w-full animate-pulseRing rounded-full" />
              )}
              {isDone ? <Check size={16} /> : s.icon}
            </motion.div>

            <span
              className={cn(
                "mt-2 text-center text-[11px] font-medium leading-tight",
                (isActive || isDone) ? "text-ink dark:text-ink-dark" : "text-muted dark:text-muted-dark"
              )}
            >
              {s.label}
            </span>
          </div>
        );
      })}
    </div>
  );
}
