"""
Planner: converts a natural language request into a structured
execution plan using the LLM. Nothing here is hardcoded — the model
decides how many tasks are needed and what they are.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.logger import get_logger
from app.models import DocumentType, Task
from app.tools.llm import LLMClient, LLMError

logger = get_logger(__name__)

_VALID_DOC_TYPES = [d.value for d in DocumentType]

_PLANNER_SYSTEM_PROMPT = """You are the planning module of an autonomous AI agent.
Given a user's request, you must:
1. Classify the document type the user needs, choosing exactly one value from this list:
   {doc_types}
   If nothing fits well, use "generic_report".
2. Identify any information the user did NOT specify that would be needed to produce a
   professional document (e.g. budget, timeline, target audience, country, team size).
   For each missing item, state a reasonable assumption you will make instead.
3. Generate a step-by-step execution plan as a JSON array of tasks. Each task is an object
   with "title" (short, action-oriented, e.g. "Identify assumptions") and "description"
   (one sentence explaining what the step does). Produce between 5 and 8 tasks covering,
   at minimum: understanding the request, identifying assumptions, generating an outline,
   drafting content, creating the Word document, and validating the output.

Respond with ONLY a JSON object of this exact shape:
{{
  "document_type": "one_of_the_allowed_values",
  "assumptions": ["assumption 1", "assumption 2"],
  "tasks": [
    {{"title": "...", "description": "..."}}
  ]
}}
"""


class Planner:
    """Generates an execution plan and initial assumptions via the LLM."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()

    def create_plan(self, request: str) -> Dict[str, Any]:
        """
        Return a dict with keys: document_type (str), assumptions (list[str]),
        tasks (list[Task]).
        """
        prompt = (
            f"{_PLANNER_SYSTEM_PROMPT.format(doc_types=', '.join(_VALID_DOC_TYPES))}\n\n"
            f"User request:\n\"\"\"\n{request}\n\"\"\""
        )

        try:
            raw = self.llm.generate_json(prompt)
            return self._parse_plan(raw)
        except (LLMError, ValueError, KeyError) as exc:
            logger.error("Planner failed to get a valid plan from the LLM: %s", exc)
            return self._fallback_plan()

    @staticmethod
    def _parse_plan(raw: Dict[str, Any]) -> Dict[str, Any]:
        doc_type = raw.get("document_type", "generic_report")
        if doc_type not in _VALID_DOC_TYPES:
            doc_type = "generic_report"

        assumptions = raw.get("assumptions") or []
        if not isinstance(assumptions, list):
            assumptions = [str(assumptions)]

        raw_tasks = raw.get("tasks") or []
        tasks: List[Task] = []
        for idx, item in enumerate(raw_tasks, start=1):
            if isinstance(item, dict):
                title = item.get("title", f"Task {idx}")
                description = item.get("description", "")
            else:
                title = str(item)
                description = ""
            tasks.append(Task(id=idx, title=title, description=description))

        if not tasks:
            tasks = Planner._default_tasks()

        return {"document_type": doc_type, "assumptions": assumptions, "tasks": tasks}

    @staticmethod
    def _default_tasks() -> List[Task]:
        titles = [
            ("Understand request", "Parse the user's request to determine intent and scope."),
            ("Identify assumptions", "Determine what information is missing and assume reasonable defaults."),
            ("Generate outline", "Produce a section-by-section outline for the document."),
            ("Write document content", "Draft the full text content for each section."),
            ("Create Word document", "Render the drafted content into a formatted .docx file."),
            ("Validate output", "Check the generated document for completeness and consistency."),
        ]
        return [Task(id=i, title=t, description=d) for i, (t, d) in enumerate(titles, start=1)]

    @staticmethod
    def _fallback_plan() -> Dict[str, Any]:
        """Used if the LLM is unreachable — keeps the agent functional in degraded mode."""
        return {
            "document_type": "generic_report",
            "assumptions": [
                "The LLM planning service was unavailable, so a default execution plan was used."
            ],
            "tasks": Planner._default_tasks(),
        }
