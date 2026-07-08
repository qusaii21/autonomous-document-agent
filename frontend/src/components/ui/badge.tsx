import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-medium leading-none",
  {
    variants: {
      variant: {
        neutral: "bg-black/[0.05] text-muted dark:bg-white/[0.08] dark:text-muted-dark",
        pending: "bg-status-pending/10 text-status-pending",
        running: "bg-status-running/10 text-status-running",
        completed: "bg-status-completed/10 text-status-completed",
        failed: "bg-status-failed/10 text-status-failed",
        inserted: "bg-status-inserted/10 text-status-inserted",
        accent: "bg-accent-soft text-accent dark:bg-accent-softDark",
      },
    },
    defaultVariants: { variant: "neutral" },
  }
);

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement>, VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}
