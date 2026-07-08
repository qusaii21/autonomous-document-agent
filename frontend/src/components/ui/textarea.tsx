import * as React from "react";
import { cn } from "@/lib/utils";

export const Textarea = React.forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>(
  ({ className, ...props }, ref) => (
    <textarea
      ref={ref}
      className={cn(
        "w-full resize-none rounded-lg border border-border bg-transparent px-3.5 py-3 text-sm leading-relaxed",
        "placeholder:text-muted focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-accent",
        "dark:border-border-dark dark:placeholder:text-muted-dark",
        className
      )}
      {...props}
    />
  )
);
Textarea.displayName = "Textarea";
