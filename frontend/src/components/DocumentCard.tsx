import { Download, ExternalLink, FileText, Timer, Zap, ListChecks, HardDrive } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { resolveFileUrl } from "@/services/api";
import type { AgentResponse } from "@/types/agent";

function formatBytes(bytes: number): string {
  if (!bytes) return "—";
  const kb = bytes / 1024;
  return kb > 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${kb.toFixed(0)} KB`;
}

export function DocumentCard({ result }: { result: AgentResponse }) {
  const fileUrl = resolveFileUrl(result.download_url);
  const metrics = result.metrics;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <FileText size={14} className="text-accent" />
          Generated document
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <p className="text-[13px] font-medium capitalize">
            {result.document_type?.replace(/_/g, " ") ?? "Document"}
          </p>
          <p className="mt-1 text-[12.5px] leading-snug text-muted dark:text-muted-dark">{result.summary}</p>
          <p className="mt-2 truncate font-mono text-[11px] text-muted dark:text-muted-dark">
            {result.document_filename}
          </p>
          <p className="font-mono text-[11px] text-muted dark:text-muted-dark">
            exec: {result.execution_id.split("-")[0]}
          </p>
        </div>

        {metrics && (
          <div className="grid grid-cols-2 gap-2 rounded-lg border border-border p-3 text-[11.5px] dark:border-border-dark">
            <MetricRow icon={<Timer size={12} />} label="Duration" value={`${metrics.execution_duration_seconds}s`} />
            <MetricRow icon={<Zap size={12} />} label="LLM calls" value={String(metrics.llm_call_count)} />
            <MetricRow icon={<ListChecks size={12} />} label="Tasks run" value={String(metrics.tasks_executed)} />
            <MetricRow icon={<HardDrive size={12} />} label="Doc size" value={formatBytes(metrics.document_size_bytes)} />
          </div>
        )}

        <div className="flex gap-2">
          <a
            href={fileUrl ?? "#"}
            download
            aria-disabled={!fileUrl}
            className={cn(buttonVariants({ variant: "accent" }), "flex-1", !fileUrl && "pointer-events-none opacity-50")}
          >
            <Download size={14} />
            Download
          </a>
          <a
            href={fileUrl ?? "#"}
            target="_blank"
            rel="noreferrer"
            aria-disabled={!fileUrl}
            className={cn(buttonVariants({ variant: "outline" }), "flex-1", !fileUrl && "pointer-events-none opacity-50")}
          >
            <ExternalLink size={14} />
            Open
          </a>
        </div>
      </CardContent>
    </Card>
  );
}

function MetricRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-center justify-between">
      <span className="flex items-center gap-1.5 text-muted dark:text-muted-dark">
        {icon}
        {label}
      </span>
      <span className="font-mono font-medium">{value}</span>
    </div>
  );
}
