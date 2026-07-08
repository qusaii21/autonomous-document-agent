"""
Reflection: the agent's self-check mechanism.

CALL-BUDGET NOTE (Part 2 optimization): reflection now runs ONCE, near
the end of execution, reviewing the whole plan and drafted content in a
single LLM call — rather than once per task. If the model decides a task
should be inserted, it returns that task's title AND its content in the
same response, so no second round-trip is needed to draft it.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.logger import get_logger
from app.models import ReflectionNote, Task, TaskStatus
from app.tools.llm import LLMClient, LLMError

logger = get_logger(__name__)

_REFLECTION_PROMPT = """You are the reflection module of an autonomous AI agent. The agent just
finished drafting a "{doc_type}" document for this request:
\"\"\"{request}\"\"\"

Completed tasks and their results:
{task_summaries}

Current assumptions: {assumptions}

Drafted document overview:
{content_overview}

Review the whole run and answer honestly:
1. For each completed task, was it done correctly and is anything missing?
2. Overall, are the current assumptions sufficient?
3. Should ONE additional task be inserted to close a real gap (e.g. a missing risk section,
   a missing timeline)? Only recommend this if there's a genuine, material gap.

Respond with ONLY a JSON object of this exact shape:
{{
  "notes": [
    {{"task_title": "<exact task title>", "is_sufficient": true/false, "missing_points": ["..."]}}
  ],
  "overall_sufficient": true/false,
  "should_insert_task": true/false,
  "inserted_task": {{
    "title": "short task title, or null",
    "heading": "section heading for the new content, or null",
    "body": "1-2 paragraphs of professional prose for the new section, or null",
    "bullets": ["optional bullet", "..."]
  }},
  "summary_note": "one sentence overall reasoning"
}}
If should_insert_task is false, set inserted_task fields to null.
"""


class Reflection:
    """Runs exactly one self-check LLM call at the end of execution."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()

    def reflect_once(
        self,
        tasks: List[Task],
        request: str,
        document_type: str,
        assumptions: List[str],
        content: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Run a single reflection pass over the whole execution.

        Returns a dict with keys:
            notes (list[ReflectionNote]),
            inserted_task (Task | None) — already appended to `tasks` if created,
            content_updated (bool) — whether `content` was mutated with new material.
        """
        task_summaries = "\n".join(
            f"- {t.title}: status={t.status.value}, result={t.result or 'n/a'}"
            for t in tasks
            if t.status == TaskStatus.COMPLETED
        )
        content_overview = self._summarize_content(content)

        prompt = _REFLECTION_PROMPT.format(
            doc_type=document_type,
            request=request,
            task_summaries=task_summaries or "None",
            assumptions="; ".join(assumptions) or "None",
            content_overview=content_overview,
        )

        try:
            data = self.llm.generate_json(prompt)
        except LLMError as exc:
            logger.warning("Reflection LLM call failed, skipping self-check: %s", exc)
            return {
                "notes": [
                    ReflectionNote(
                        task_id=0,
                        task_title="overall",
                        is_sufficient=True,
                        raw_notes=f"Reflection unavailable: {exc}",
                    )
                ],
                "inserted_task": None,
                "content_updated": False,
            }

        notes = self._parse_notes(data, tasks)
        inserted_task, content_updated = self._maybe_insert_task(data, tasks, content)

        return {"notes": notes, "inserted_task": inserted_task, "content_updated": content_updated}

    @staticmethod
    def _parse_notes(data: Dict[str, Any], tasks: List[Task]) -> List[ReflectionNote]:
        title_to_id = {t.title: t.id for t in tasks}
        notes = []
        for item in data.get("notes") or []:
            title = item.get("task_title", "unknown")
            notes.append(
                ReflectionNote(
                    task_id=title_to_id.get(title, 0),
                    task_title=title,
                    is_sufficient=bool(item.get("is_sufficient", True)),
                    missing_points=item.get("missing_points") or [],
                )
            )
        if not notes:
            notes.append(
                ReflectionNote(
                    task_id=0,
                    task_title="overall",
                    is_sufficient=bool(data.get("overall_sufficient", True)),
                    raw_notes=data.get("summary_note", ""),
                )
            )
        return notes

    @staticmethod
    def _maybe_insert_task(data: Dict[str, Any], tasks: List[Task], content: Dict[str, Any]):
        if not data.get("should_insert_task"):
            return None, False

        inserted = data.get("inserted_task") or {}
        title = inserted.get("title")
        if not title:
            return None, False

        new_task = Task(
            id=max((t.id for t in tasks), default=0) + 1,
            title=str(title),
            description="Inserted automatically by the reflection step.",
            status=TaskStatus.COMPLETED,
        )

        heading = inserted.get("heading") or title
        body = inserted.get("body")
        bullets = inserted.get("bullets") or []
        content_updated = False
        if body or bullets:
            content["sections"].append({"heading": heading, "body": body, "bullets": bullets})
            content_updated = True

        new_task.result = f"Reflection inserted this task and drafted '{heading}' directly."
        tasks.append(new_task)
        logger.info("Reflection inserted new task: %s", new_task.title)
        return new_task, content_updated

    @staticmethod
    def _summarize_content(content: Dict[str, Any]) -> str:
        parts = []
        if content.get("title"):
            parts.append(f"Title: {content['title']}")
        if content.get("executive_summary"):
            parts.append("Has executive summary.")
        parts.append(f"{len(content.get('sections', []))} section(s) drafted.")
        if content.get("recommendations"):
            parts.append(f"{len(content['recommendations'])} recommendation(s).")
        return "\n".join(parts)
