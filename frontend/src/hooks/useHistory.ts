import { useCallback, useEffect, useState } from "react";
import { fetchHistory } from "@/services/api";
import type { HistoryRecord } from "@/types/agent";

export function useHistory() {
  const [records, setRecords] = useState<HistoryRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const data = await fetchHistory();
      setRecords(data.records);
    } catch {
      // History is a convenience panel; a failed fetch should not block the app.
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { records, isLoading, refresh };
}
