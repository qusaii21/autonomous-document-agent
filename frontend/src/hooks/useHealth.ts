import { useEffect, useState } from "react";
import { fetchHealth } from "@/services/api";
import type { HealthResponse } from "@/types/agent";

export function useHealth(pollIntervalMs = 15_000) {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [isOnline, setIsOnline] = useState(false);

  useEffect(() => {
    let cancelled = false;

    async function check() {
      try {
        const data = await fetchHealth();
        if (!cancelled) {
          setHealth(data);
          setIsOnline(true);
        }
      } catch {
        if (!cancelled) {
          setIsOnline(false);
        }
      }
    }

    check();
    const interval = window.setInterval(check, pollIntervalMs);
    return () => {
      cancelled = true;
      window.clearInterval(interval);
    };
  }, [pollIntervalMs]);

  return { health, isOnline };
}
