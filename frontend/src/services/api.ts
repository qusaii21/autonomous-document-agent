import axios from "axios";
import type { AgentResponse, HealthResponse, HistoryResponse } from "@/types/agent";

// In dev, Vite proxies these paths to the FastAPI backend (see vite.config.ts).
// In production, set VITE_API_BASE_URL to the deployed backend origin.
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

export const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120_000,
});

export async function runAgent(request: string): Promise<AgentResponse> {
  const { data } = await api.post<AgentResponse>("/agent", { request });
  return data;
}

export async function fetchHistory(): Promise<HistoryResponse> {
  const { data } = await api.get<HistoryResponse>("/history");
  return data;
}

export async function fetchHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>("/health");
  return data;
}

/** Build an absolute URL for a document download/open link returned by the API. */
export function resolveFileUrl(path: string | null | undefined): string | null {
  if (!path) return null;
  return `${BASE_URL}${path}`;
}
