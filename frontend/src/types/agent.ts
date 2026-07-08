export type TaskStatus = "pending" | "running" | "completed" | "failed";

export interface Task {
  id: number;
  title: string;
  description: string;
  status: TaskStatus;
  result: string | null;
  error: string | null;
}

export interface ExecutionRecord {
  task_id: number;
  title: string;
  status: TaskStatus;
  started_at: string;
  finished_at: string | null;
  detail: string;
}

export interface ReflectionNote {
  task_id: number;
  task_title: string;
  is_sufficient: boolean;
  missing_points: string[];
  inserted_task_title: string | null;
  raw_notes: string;
}

export interface ExecutionMetrics {
  execution_duration_seconds: number;
  llm_call_count: number;
  tasks_executed: number;
  tasks_inserted: number;
  document_size_bytes: number;
  generated_timestamp: string;
}

export interface AgentResponse {
  success: boolean;
  execution_id: string;
  plan: Task[];
  execution_history: ExecutionRecord[];
  assumptions: string[];
  reflection: ReflectionNote[];
  document_path: string | null;
  document_filename: string | null;
  download_url: string | null;
  summary: string;
  document_type: string | null;
  error: string | null;
  metrics: ExecutionMetrics | null;
}

export interface HistoryRecord {
  execution_id: string;
  request: string;
  document_type: string | null;
  filename: string | null;
  document_filename: string | null;
  download_url: string | null;
  assumptions: string[];
  summary: string;
  timestamp: string;
}

export interface HistoryResponse {
  total: number;
  records: HistoryRecord[];
}

export interface HealthResponse {
  status: string;
  app_name: string;
  version: string;
  model: string;
}

export type WorkflowStage = "idle" | "planning" | "executing" | "reflecting" | "memory" | "document" | "done";
