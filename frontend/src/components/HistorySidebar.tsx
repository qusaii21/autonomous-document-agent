import { AnimatePresence, motion } from "framer-motion";
import { X, History as HistoryIcon, FileText } from "lucide-react";
import type { HistoryRecord } from "@/types/agent";

interface HistorySidebarProps {
  open: boolean;
  onClose: () => void;
  records: HistoryRecord[];
  onSelect: (record: HistoryRecord) => void;
}

export function HistorySidebar({ open, onClose, records, onSelect }: HistorySidebarProps) {
  return (
    <AnimatePresence>
      {open && (
        <>
          <motion.div
            className="fixed inset-0 z-30 bg-black/20"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
          />
          <motion.aside
            className="fixed right-0 top-0 z-40 h-full w-full max-w-sm border-l border-border bg-surface p-5 dark:border-border-dark dark:bg-surface-dark"
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", stiffness: 320, damping: 34 }}
          >
            <div className="flex items-center justify-between">
              <h2 className="flex items-center gap-2 text-sm font-semibold">
                <HistoryIcon size={15} />
                Execution history
              </h2>
              <button onClick={onClose} aria-label="Close history" className="rounded-md p-1.5 hover:bg-black/5 dark:hover:bg-white/10">
                <X size={16} />
              </button>
            </div>

            <div className="mt-4 space-y-1 overflow-y-auto scrollbar-thin" style={{ maxHeight: "calc(100vh - 100px)" }}>
              {records.length === 0 && (
                <p className="text-xs text-muted dark:text-muted-dark">No executions recorded yet.</p>
              )}
              {records.map((record) => (
                <button
                  key={record.execution_id}
                  onClick={() => {
                    onSelect(record);
                    onClose();
                  }}
                  className="flex w-full items-start gap-2.5 rounded-lg border border-transparent p-2.5 text-left transition-colors hover:border-border hover:bg-black/[0.02] dark:hover:border-border-dark dark:hover:bg-white/[0.04]"
                >
                  <FileText size={14} className="mt-0.5 shrink-0 text-muted dark:text-muted-dark" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[12.5px] font-medium">{record.request}</p>
                    <p className="mt-0.5 text-[11px] text-muted dark:text-muted-dark">
                      {record.document_type?.replace(/_/g, " ")}
                    </p>
                    <p className="font-mono text-[10.5px] text-muted dark:text-muted-dark">
                      {new Date(record.timestamp).toLocaleString()}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          </motion.aside>
        </>
      )}
    </AnimatePresence>
  );
}
