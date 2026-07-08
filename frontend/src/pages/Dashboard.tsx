import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { History as HistoryIcon, AlertCircle } from "lucide-react";
import { TopNav } from "@/components/TopNav";
import { RequestPanel } from "@/components/RequestPanel";
import { RecentRequests } from "@/components/RecentRequests";
import { WorkflowAnimation } from "@/components/WorkflowAnimation";
import { ExecutionTimeline } from "@/components/ExecutionTimeline";
import { ReflectionPanel } from "@/components/ReflectionPanel";
import { DocumentCard } from "@/components/DocumentCard";
import { HistorySidebar } from "@/components/HistorySidebar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useAgent } from "@/hooks/useAgent";
import { useHistory } from "@/hooks/useHistory";
import { useHealth } from "@/hooks/useHealth";
import { useTheme } from "@/hooks/useTheme";
import type { HistoryRecord } from "@/types/agent";

const STAGE_LABEL: Record<string, string> = {
  idle: "Waiting for a request",
  planning: "Planning…",
  executing: "Executing…",
  reflecting: "Reflecting…",
  memory: "Generating DOCX…",
  document: "Generating DOCX…",
  done: "Done",
};

export default function Dashboard() {
  const { theme, toggle } = useTheme();
  const { isOnline, health } = useHealth();
  const { result, stage, isLoading, error, generate } = useAgent();
  const { records, isLoading: historyLoading, refresh } = useHistory();
  const [historyOpen, setHistoryOpen] = useState(false);

  const handleSubmit = async (request: string) => {
    await generate(request);
    refresh();
  };

  const handleSelectHistory = (record: HistoryRecord) => {
    // A lightweight way to revisit a past request: drop it back into the box.
    // (Full re-hydration of plan/reflection would need a GET /agent/:id endpoint.)
    document
      .getElementById("request-textarea-anchor")
      ?.scrollIntoView({ behavior: "smooth", block: "center" });
    void record;
  };

  return (
    <div className="min-h-screen">
      <TopNav isOnline={isOnline} health={health} theme={theme} onToggleTheme={toggle} />

      <div className="mx-auto max-w-[1400px] px-6 py-8">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold tracking-tight">Dashboard</h2>
            <p className="text-[12.5px] text-muted dark:text-muted-dark">
              Describe what you need. The agent plans, drafts, reflects, and ships a .docx.
            </p>
          </div>
          <Button variant="outline" size="sm" onClick={() => setHistoryOpen(true)}>
            <HistoryIcon size={14} />
            History
          </Button>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-10">
          {/* LEFT — 30% */}
          <div className="space-y-6 lg:col-span-3" id="request-textarea-anchor">
            <RequestPanel onSubmit={handleSubmit} isLoading={isLoading} />
            <RecentRequests records={records} isLoading={historyLoading} onSelect={handleSelectHistory} />
          </div>

          {/* RIGHT — 70% */}
          <div className="space-y-6 lg:col-span-7">
            <Card>
              <CardHeader>
                <CardTitle>Execution dashboard</CardTitle>
                <span className="text-[11px] font-medium text-accent">{STAGE_LABEL[stage]}</span>
              </CardHeader>
              <CardContent>
                <WorkflowAnimation stage={stage} />
              </CardContent>
            </Card>

            <AnimatePresence mode="wait">
              {error && (
                <motion.div
                  initial={{ opacity: 0, y: -6 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="flex items-start gap-2 rounded-lg border border-status-failed/30 bg-status-failed/5 p-3 text-[12.5px] text-status-failed"
                >
                  <AlertCircle size={15} className="mt-0.5 shrink-0" />
                  {error}
                </motion.div>
              )}
            </AnimatePresence>

            {result && (
              <motion.div
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                className="grid grid-cols-1 gap-6 md:grid-cols-2"
              >
                <div className="md:col-span-2">
                  <ExecutionTimeline tasks={result.plan} />
                </div>
                <ReflectionPanel assumptions={result.assumptions} notes={result.reflection} />
                <DocumentCard result={result} />
              </motion.div>
            )}

            {!result && !isLoading && (
              <ExecutionTimeline tasks={[]} />
            )}
          </div>
        </div>
      </div>

      <HistorySidebar
        open={historyOpen}
        onClose={() => setHistoryOpen(false)}
        records={records}
        onSelect={handleSelectHistory}
      />
    </div>
  );
}
