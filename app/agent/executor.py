"""
Executor: runs the tasks produced by the Planner.

"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from app.logger import get_logger
from app.models import ExecutionRecord, Task, TaskStatus, utc_now_iso
from app.tools import mock_data
from app.tools.doc_generator import DocumentGenerator
from app.tools.llm import LLMClient, LLMError

logger = get_logger(__name__)

_STRUCTURAL_KEYWORDS_NO_OP = ("understand request", "identify assumption")
_VALIDATE_KEYWORDS = ("validate",)
_DOCX_KEYWORDS = ("word document", "docx")

_BATCH_CONTENT_PROMPT = """You are the content-drafting module of an autonomous AI agent.
You are producing ALL content for a professional {doc_type} based on this request:
\"\"\"{request}\"\"\"

Known assumptions the agent has already made (use these instead of asking questions):
{assumptions}

The agent's execution plan includes these content-related tasks, in order:
{task_titles}

Draft complete, professional content that satisfies all of these tasks at once. Respond
with ONLY a JSON object of this exact shape:
{{
  "title": "Document title",
  "subtitle": "One-line subtitle or tagline, or null",
  "executive_summary": "2-4 sentence executive summary",
  "objectives": ["objective 1", "objective 2", "..."],
  "sections": [
    {{"heading": "Section heading", "body": "1-3 paragraphs of prose", "bullets": ["optional bullet", "..."]}}
  ],
  "table": {{"title": "Table title", "headers": ["col1", "col2"], "rows": [["a", "b"]]}} ,
  "recommendations": ["recommendation 1", "..."],
  "conclusion": "Closing paragraph",
  "task_notes": {{"<task title exactly as given>": "one sentence describing what was drafted for this task"}}
}}
Produce at least 3 distinct sections. Only include "table" if a tabular breakdown (budget,
timeline, comparison) genuinely fits the document type; otherwise use null. Keep prose
concise, professional, and free of filler. Do not restate the request verbatim.
"""


class Executor:
    """Executes tasks and orchestrates tools (LLM, mock data, document generator)."""

    def __init__(self, llm_client: LLMClient | None = None, doc_generator: DocumentGenerator | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.doc_generator = doc_generator or DocumentGenerator()

    @staticmethod
    def empty_content(assumptions: List[str]) -> Dict[str, Any]:
        """Return a freshly initialized, empty document-content accumulator."""
        return {
            "title": None,
            "subtitle": None,
            "executive_summary": None,
            "objectives": [],
            "sections": [],
            "table": None,
            "recommendations": [],
            "conclusion": None,
            "assumptions": list(assumptions),
        }

    @staticmethod
    def classify_task(title: str) -> str:
        """Return one of: 'no_op', 'validate', 'docx', 'content' for a task title."""
        lowered = title.lower()
        if any(kw in lowered for kw in _STRUCTURAL_KEYWORDS_NO_OP):
            return "no_op"
        if any(kw in lowered for kw in _VALIDATE_KEYWORDS):
            return "validate"
        if any(kw in lowered for kw in _DOCX_KEYWORDS):
            return "docx"
        return "content"

    def run_structural_task(self, task: Task, content: Dict[str, Any]) -> ExecutionRecord:
        """
        Complete a task that requires no LLM call: either a no-op task already
        satisfied by planning, or the rule-based validation step.
        """
        task.status = TaskStatus.RUNNING
        started_at = utc_now_iso()
        kind = self.classify_task(task.title)

        if kind == "no_op":
            task.result = "Already satisfied by the planning step (assumptions and intent were resolved there)."
            task.status = TaskStatus.COMPLETED
        elif kind == "validate":
            task.result = self._validate_content(content)
            task.status = TaskStatus.COMPLETED
        else:
            task.result = "No action required."
            task.status = TaskStatus.COMPLETED

        return ExecutionRecord(
            task_id=task.id,
            title=task.title,
            status=task.status,
            started_at=started_at,
            finished_at=utc_now_iso(),
            detail=task.result,
        )

    def draft_all_content(
        self,
        content_tasks: List[Task],
        request: str,
        document_type: str,
        assumptions: List[str],
        content: Dict[str, Any],
    ) -> List[ExecutionRecord]:
        """
        Make exactly ONE LLM call to draft every content-related task's output,
        then mark each task completed. Falls back to mock content per-task
        (no extra LLM calls) if the single call fails.
        """
        started_at = utc_now_iso()
        for task in content_tasks:
            task.status = TaskStatus.RUNNING

        task_titles = "\n".join(f"- {t.title}: {t.description}" for t in content_tasks)
        prompt = _BATCH_CONTENT_PROMPT.format(
            doc_type=document_type.replace("_", " "),
            request=request,
            assumptions="\n".join(f"- {a}" for a in assumptions) or "None",
            task_titles=task_titles or "- Draft the document body",
        )

        try:
            data = self.llm.generate_json(prompt)
            self._merge_batch_into_content(data, content)
            task_notes: Dict[str, str] = data.get("task_notes") or {}
            for task in content_tasks:
                task.result = task_notes.get(task.title, f"Drafted content for '{task.title}'.")
                task.status = TaskStatus.COMPLETED
        except LLMError as exc:
            logger.warning("Batch content drafting failed, using mock fallback: %s", exc)
            self._mock_fallback_batch(content_tasks, content)

        finished_at = utc_now_iso()
        return [
            ExecutionRecord(
                task_id=t.id,
                title=t.title,
                status=t.status,
                started_at=started_at,
                finished_at=finished_at,
                detail=t.result or "",
            )
            for t in content_tasks
        ]

    def render_document(
        self, content: Dict[str, Any], document_type: str, execution_id: str, task: Task, plan: List[Task]
    ) -> Tuple[ExecutionRecord, str]:
        """Render the final .docx (no LLM call) and complete the 'create document' task.

        The task is marked COMPLETED *before* rendering (optimistically) so that
        the execution-plan appendix embedded in the document itself shows this
        task's final status rather than a stale "running" state; it is flipped
        to FAILED afterward if rendering actually raises.
        """
        started_at = utc_now_iso()
        task.status = TaskStatus.COMPLETED
        task.result = "Document rendered successfully."
        try:
            path = self.doc_generator.generate(content, document_type, execution_id, plan=plan)
            task.result = f"Document rendered and saved to {path}."
        except Exception as exc:  # noqa: BLE001
            logger.error("Document generation failed: %s", exc)
            task.status = TaskStatus.FAILED
            task.error = str(exc)
            path = ""

        record = ExecutionRecord(
            task_id=task.id,
            title=task.title,
            status=task.status,
            started_at=started_at,
            finished_at=utc_now_iso(),
            detail=task.result or (task.error or ""),
        )
        return record, path

    @staticmethod
    def _merge_batch_into_content(data: Dict[str, Any], content: Dict[str, Any]) -> None:
        if data.get("title"):
            content["title"] = data["title"]
        if data.get("subtitle"):
            content["subtitle"] = data["subtitle"]
        if data.get("executive_summary"):
            content["executive_summary"] = data["executive_summary"]
        for obj in data.get("objectives") or []:
            if obj not in content["objectives"]:
                content["objectives"].append(obj)
        for section in data.get("sections") or []:
            if isinstance(section, dict):
                content["sections"].append(section)
        if data.get("table"):
            content["table"] = data["table"]
        for rec in data.get("recommendations") or []:
            if rec not in content["recommendations"]:
                content["recommendations"].append(rec)
        if data.get("conclusion"):
            content["conclusion"] = data["conclusion"]

    @staticmethod
    def _mock_fallback_batch(content_tasks: List[Task], content: Dict[str, Any]) -> None:
        """Fill in placeholder content without any further LLM calls."""
        if not content.get("title"):
            content["title"] = "Generated Document"
        if not content.get("executive_summary"):
            content["executive_summary"] = (
                "The language model was unavailable, so this document was generated using "
                "placeholder content. Please review and replace before distribution."
            )
        if not content["objectives"]:
            content["objectives"] = mock_data.sample_kpis()[:3]
        for task in content_tasks:
            content["sections"].append(
                {
                    "heading": task.title,
                    "body": f"Placeholder content for '{task.title}' (LLM unavailable).",
                    "bullets": [],
                }
            )
            task.result = f"Used placeholder content for '{task.title}' (LLM unavailable)."
            task.status = TaskStatus.COMPLETED

    @staticmethod
    def _validate_content(content: Dict[str, Any]) -> str:
        """Purely rule-based validation — no LLM call."""
        issues = []
        if not content.get("title"):
            issues.append("missing title")
        if not content.get("executive_summary") and not content.get("sections"):
            issues.append("no substantive content drafted")
        if len(content.get("sections", [])) == 0:
            issues.append("zero body sections")
        if issues:
            return f"Validation found issues: {', '.join(issues)}."
        return "Validation passed: document content is complete and well-formed."
