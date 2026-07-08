import { useState } from "react";
import { ArrowUp, Loader2, Sparkles } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

const EXAMPLE_PROMPTS = [
  {
    label: "Startup proposal",
    text: "Create a project proposal for launching an AI-powered food delivery startup targeting college students.",
  },
  {
    label: "International expansion",
    text: "Prepare a business proposal for expanding our company internationally. I haven't decided the target country, budget or timeline, so make reasonable assumptions, justify them, and produce a professional proposal.",
  },
  {
    label: "Meeting minutes",
    text: "Write up meeting minutes for our weekly product sync covering roadmap slippage and hiring plans.",
  },
  {
    label: "Risk assessment",
    text: "Draft a risk assessment for migrating our production database to a new cloud provider.",
  },
];

interface RequestPanelProps {
  onSubmit: (request: string) => void;
  isLoading: boolean;
}

export function RequestPanel({ onSubmit, isLoading }: RequestPanelProps) {
  const [value, setValue] = useState("");

  const handleSubmit = () => {
    const trimmed = value.trim();
    if (trimmed.length < 5 || isLoading) return;
    onSubmit(trimmed);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Sparkles size={14} className="text-accent" />
          New request
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Textarea
          rows={6}
          placeholder="Describe the document you need — a proposal, a report, meeting minutes, an SOP…"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) handleSubmit();
          }}
          disabled={isLoading}
        />

        <div>
          <p className="mb-2 text-[11px] font-medium uppercase tracking-wide text-muted dark:text-muted-dark">
            Try an example
          </p>
          <div className="flex flex-wrap gap-1.5">
            {EXAMPLE_PROMPTS.map((example) => (
              <button
                key={example.label}
                type="button"
                onClick={() => setValue(example.text)}
                disabled={isLoading}
                className="rounded-md border border-border px-2.5 py-1 text-[11.5px] text-muted transition-colors hover:border-accent/40 hover:text-ink disabled:opacity-50 dark:border-border-dark dark:text-muted-dark dark:hover:text-ink-dark"
              >
                {example.label}
              </button>
            ))}
          </div>
        </div>

        <Button
          variant="accent"
          className="w-full"
          onClick={handleSubmit}
          disabled={isLoading || value.trim().length < 5}
        >
          {isLoading ? (
            <>
              <Loader2 size={15} className="animate-spin" />
              Working&hellip;
            </>
          ) : (
            <>
              Generate document
              <ArrowUp size={15} className="rotate-45" />
            </>
          )}
        </Button>
        <p className="text-center text-[11px] text-muted dark:text-muted-dark">⌘/Ctrl + Enter to submit</p>
      </CardContent>
    </Card>
  );
}
