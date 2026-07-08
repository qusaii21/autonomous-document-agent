"""
API routes: thin FastAPI layer that validates input, delegates to the
Agent, and shapes the response. No business logic lives here.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.agent.agent import Agent
from app.agent.memory import Memory
from app.config import settings
from app.logger import get_logger
from app.schemas import (
    AgentRequest,
    AgentResponse,
    HealthResponse,
    HistoryRecordSchema,
    HistoryResponse,
)

logger = get_logger(__name__)
router = APIRouter()

_agent = Agent()
_memory = Memory()


@router.post("/agent", response_model=AgentResponse)
def run_agent(payload: AgentRequest) -> AgentResponse:
    """
    Accept a natural language request, run the full autonomous pipeline
    (plan -> execute -> reflect -> remember), and return the results
    along with the generated .docx path.
    """
    try:
        result = _agent.run(payload.request)
        filename = Path(result["document_path"]).name if result.get("document_path") else None
        result["document_filename"] = filename
        result["download_url"] = f"/files/documents/{filename}" if filename else None
        return AgentResponse(**result)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unhandled error while running agent")
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {exc}") from exc


@router.get("/history", response_model=HistoryResponse)
def get_history() -> HistoryResponse:
    """Return all previously stored executions from memory, most recent first."""
    records = _memory.all_records()
    for record in records:
        full_path = record.get("filename")
        record["document_filename"] = Path(full_path).name if full_path else None
        record["download_url"] = f"/files/documents/{Path(full_path).name}" if full_path else None
    return HistoryResponse(
        total=len(records),
        records=[HistoryRecordSchema(**record) for record in records],
    )


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Simple liveness/readiness endpoint."""
    return HealthResponse(
        status="ok",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        model=settings.GROQ_MODEL,
    )
