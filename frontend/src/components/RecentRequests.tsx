import { Clock, FileText } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { HistoryRecord } from "@/types/agent";

interface RecentRequestsProps {
  records: HistoryRecord[];
  isLoading: boolean;
  onSelect: (record: HistoryRecord) => void;
}

export function RecentRequests({ records, isLoading, onSelect }: RecentRequestsProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Clock size={14} className="text-muted dark:text-muted-dark" />
          Recent requests
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading && <p className="text-xs text-muted dark:text-muted-dark">Loading history…</p>}
        {!isLoading && records.length === 0 && (
          <p className="text-xs text-muted dark:text-muted-dark">
            Nothing yet — generate your first document and it'll show up here.
          </p>
        )}
        <ul className="space-y-1">
          {records.slice(0, 6).map((record) => (
            <li key={record.execution_id}>
              <button
                onClick={() => onSelect(record)}
                className="group flex w-full items-start gap-2.5 rounded-md px-2 py-2 text-left transition-colors hover:bg-black/[0.03] dark:hover:bg-white/[0.05]"
              >
                <FileText size={14} className="mt-0.5 shrink-0 text-muted dark:text-muted-dark" />
                <div className="min-w-0">
                  <p className="truncate text-[12.5px] leading-tight text-ink group-hover:text-accent dark:text-ink-dark">
                    {record.request}
                  </p>
                  <p className="mt-0.5 truncate text-[11px] text-muted dark:text-muted-dark">
                    {record.document_type?.replace(/_/g, " ") ?? "document"} &middot;{" "}
                    {new Date(record.timestamp).toLocaleString()}
                  </p>
                </div>
              </button>
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  );
}
