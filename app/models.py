"""
Domain models shared across the agent: enums and dataclasses.

These are intentionally separate from `schemas.py` (Pydantic request/response
models) because they represent internal execution state rather than
wire-format contracts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional


class TaskStatus(str, Enum):
    """Lifecycle states of a single execution task."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentType(str, Enum):
    """Document categories the agent knows how to draft."""

    BUSINESS_PROPOSAL = "business_proposal"
    PROJECT_PLAN = "project_plan"
    MEETING_MINUTES = "meeting_minutes"
    SOP = "sop"
    TECHNICAL_DESIGN_DOCUMENT = "technical_design_document"
    PRODUCT_REQUIREMENTS_DOCUMENT = "product_requirements_document"
    BUSINESS_REPORT = "business_report"
    MARKETING_STRATEGY = "marketing_strategy"
    RISK_ASSESSMENT = "risk_assessment"
    GENERIC_REPORT = "generic_report"


@dataclass
class Task:
    """A single unit of work inside the agent's execution plan."""

    id: int
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
        }


@dataclass
class ReflectionNote:
    """The outcome of the LLM reflecting on a single completed task."""

    task_id: int
    task_title: str
    is_sufficient: bool
    missing_points: List[str] = field(default_factory=list)
    inserted_task_title: Optional[str] = None
    raw_notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "task_title": self.task_title,
            "is_sufficient": self.is_sufficient,
            "missing_points": self.missing_points,
            "inserted_task_title": self.inserted_task_title,
            "raw_notes": self.raw_notes,
        }


@dataclass
class ExecutionRecord:
    """One entry in the execution history log returned to the client."""

    task_id: int
    title: str
    status: TaskStatus
    started_at: str
    finished_at: Optional[str] = None
    detail: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "status": self.status.value,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "detail": self.detail,
        }


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()
