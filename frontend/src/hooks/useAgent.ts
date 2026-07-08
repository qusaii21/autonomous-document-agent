import { useCallback, useState } from "react";
import { runAgent } from "@/services/api";
import type { AgentResponse, WorkflowStage } from "@/types/agent";

interface UseAgentState {
  result: AgentResponse | null;
  stage: WorkflowStage;
  isLoading: boolean;
  error: string | null;
}

/**
 * Drives a single /agent request. Because the real call is synchronous
 * end-to-end, we simulate the visual stage progression (planning -> executing
 * -> reflecting -> memory -> document) on a timer so the UI communicates what
 * the agent is doing, then reconciles with the real response the moment it
 * arrives.
 */
export function useAgent() {
  const [state, setState] = useState<UseAgentState>({
    result: null,
    stage: "idle",
    isLoading: false,
    error: null,
  });

  const generate = useCallback(async (request: string) => {
    setState({ result: null, stage: "planning", isLoading: true, error: null });

    const stageSequence: WorkflowStage[] = ["planning", "executing", "reflecting", "memory", "document"];
    let stageIndex = 0;
    const timer = window.setInterval(() => {
      stageIndex = Math.min(stageIndex + 1, stageSequence.length - 1);
      setState((prev) => (prev.isLoading ? { ...prev, stage: stageSequence[stageIndex] } : prev));
    }, 900);

    try {
      const result = await runAgent(request);
      window.clearInterval(timer);
      setState({ result, stage: "done", isLoading: false, error: null });
    } catch (err) {
      window.clearInterval(timer);
      const message = axiosErrorMessage(err);
      setState({ result: null, stage: "idle", isLoading: false, error: message });
    }
  }, []);

  const reset = useCallback(() => {
    setState({ result: null, stage: "idle", isLoading: false, error: null });
  }, []);

  return { ...state, generate, reset };
}

function axiosErrorMessage(err: unknown): string {
  if (typeof err === "object" && err !== null && "response" in err) {
    const response = (err as { response?: { data?: { detail?: string; error?: string } } }).response;
    return response?.data?.detail ?? response?.data?.error ?? "The agent request failed.";
  }
  if (err instanceof Error) return err.message;
  return "The agent request failed.";
}
