"""
Pydantic schemas defining the API's request and response contracts.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

from app.config import settings


class AgentRequest(BaseModel):
    """Incoming payload for POST /agent."""

    request: str = Field(..., description="Natural language request describing what to produce.")

    @field_validator("request")
    @classmethod
    def validate_request(cls, value: Any) -> str:
        if value is None:
            raise ValueError("request must not be null")
        if not isinstance(value, str):
            raise ValueError("request must be a string")
        stripped = value.strip()
        if len(stripped) == 0:
            raise ValueError("request must not be empty")
        if len(stripped) < settings.MIN_REQUEST_LENGTH:
            raise ValueError(
                f"request must be at least {settings.MIN_REQUEST_LENGTH} characters long"
            )
        return stripped


class TaskSchema(BaseModel):
    id: int
    title: str
    description: str = ""
    status: str
    result: Optional[str] = None
    error: Optional[str] = None


class ExecutionRecordSchema(BaseModel):
    task_id: int
    title: str
    status: str
    started_at: str
    finished_at: Optional[str] = None
    detail: str = ""


class ReflectionSchema(BaseModel):
    task_id: int
    task_title: str
    is_sufficient: bool
    missing_points: List[str] = []
    inserted_task_title: Optional[str] = None
    raw_notes: str = ""


class ExecutionMetricsSchema(BaseModel):
    execution_duration_seconds: float
    llm_call_count: int
    tasks_executed: int
    tasks_inserted: int
    document_size_bytes: int
    generated_timestamp: str


class AgentResponse(BaseModel):
    """Response returned by POST /agent."""

    success: bool
    execution_id: str
    plan: List[TaskSchema]
    execution_history: List[ExecutionRecordSchema]
    assumptions: List[str]
    reflection: List[ReflectionSchema]
    document_path: Optional[str]
    document_filename: Optional[str] = None
    download_url: Optional[str] = None
    summary: str
    document_type: Optional[str] = None
    error: Optional[str] = None
    metrics: Optional[ExecutionMetricsSchema] = None


class HistoryRecordSchema(BaseModel):
    execution_id: str
    request: str
    document_type: Optional[str] = None
    filename: Optional[str] = None
    document_filename: Optional[str] = None
    download_url: Optional[str] = None
    assumptions: List[str] = []
    summary: str = ""
    timestamp: str


class HistoryResponse(BaseModel):
    total: int
    records: List[HistoryRecordSchema]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    model: str
