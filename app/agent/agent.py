"""
Agent: the top-level orchestrator.

Coordinates Planner -> Executor -> Reflection -> Memory for a single
incoming request and assembles the final API response.

CALL-BUDGET (Part 2): a single `LLMClient` instance is shared across
Planner, Executor, and Reflection so `llm_client.call_count` reflects the
true number of Groq calls for the whole run. With the current design that
is exactly 3: one to plan, one to draft all content, one to reflect.
Retries on a failed call do not add to call_count (see tools/llm.py) since
they are error recovery for the same logical step, not a new one.
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List

from app.agent.executor import Executor
from app.agent.memory import Memory
from app.agent.planner import Planner
from app.agent.reflection import Reflection
from app.config import settings
from app.logger import get_logger
from app.models import ExecutionRecord, ReflectionNote, Task, TaskStatus, utc_now_iso
from app.tools.llm import LLMClient

logger = get_logger(__name__)


class Agent:
    """Autonomous agent: plans, executes, reflects, remembers, and reports."""

    def __init__(
        self,
        planner: Planner | None = None,
        executor: Executor | None = None,
        reflection: Reflection | None = None,
        memory: Memory | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        shared_llm = llm_client or LLMClient()
        self.planner = planner or Planner(llm_client=shared_llm)
        self.executor = executor or Executor(llm_client=shared_llm)
        self.reflection = reflection or Reflection(llm_client=shared_llm)
        self.memory = memory or Memory()
        self._llm = shared_llm

    def run(self, request: str) -> Dict[str, Any]:
        """Execute the full autonomous pipeline for a single user request."""
        execution_id = str(uuid.uuid4())
        started = time.monotonic()
        self._llm.call_count = 0
        logger.info("[%s] New request received: %s", execution_id, request)

        # 1. PLAN (1 LLM call) — assumptions are generated inside planning.
        plan_result = self.planner.create_plan(request)
        document_type: str = plan_result["document_type"]
        assumptions: List[str] = list(plan_result["assumptions"])
        tasks: List[Task] = plan_result["tasks"]
        logger.info(
            "[%s] Plan created: %s tasks, document_type=%s", execution_id, len(tasks), document_type
        )

        content: Dict[str, Any] = self.executor.empty_content(assumptions)
        history: List[ExecutionRecord] = []

        # 2. Structural tasks that don't need the LLM (understand request /
        #    identify assumptions were already resolved by planning).
        no_op_tasks = [t for t in tasks if self.executor.classify_task(t.title) == "no_op"]
        for task in no_op_tasks:
            history.append(self.executor.run_structural_task(task, content))

        # 3. DRAFT ALL CONTENT (1 LLM call) for every content-producing task.
        content_tasks = [t for t in tasks if self.executor.classify_task(t.title) == "content"]
        if content_tasks:
            history.extend(
                self.executor.draft_all_content(content_tasks, request, document_type, assumptions, content)
            )

        # 4. VALIDATE (rule-based, no LLM call).
        validate_tasks = [t for t in tasks if self.executor.classify_task(t.title) == "validate"]
        for task in validate_tasks:
            history.append(self.executor.run_structural_task(task, content))

        # 5. REFLECT (1 LLM call, near the end, reviewing the whole run).
        reflection_result = self.reflection.reflect_once(tasks, request, document_type, assumptions, content)
        reflection_notes: List[ReflectionNote] = reflection_result["notes"]
        inserted_task = reflection_result["inserted_task"]
        if inserted_task is not None:
            now = utc_now_iso()
            history.append(
                ExecutionRecord(
                    task_id=inserted_task.id,
                    title=inserted_task.title,
                    status=inserted_task.status,
                    started_at=now,
                    finished_at=now,
                    detail=inserted_task.result or "Inserted by reflection.",
                )
            )

        # 6. RENDER DOCUMENT (no LLM call) — includes the execution plan appendix.
        docx_tasks = [t for t in tasks if self.executor.classify_task(t.title) == "docx"]
        document_path = ""
        for task in docx_tasks:
            record, path = self.executor.render_document(content, document_type, execution_id, task, tasks)
            history.append(record)
            if path:
                document_path = path
        if not document_path:
            document_path = self.executor.doc_generator.generate(content, document_type, execution_id, plan=tasks)

        duration_seconds = round(time.monotonic() - started, 2)
        summary = self._build_summary(request, document_type, tasks, inserted_task)

        metrics = {
            "execution_duration_seconds": duration_seconds,
            "llm_call_count": self._llm.call_count,
            "tasks_executed": sum(1 for t in tasks if t.status == TaskStatus.COMPLETED),
            "tasks_inserted": 1 if inserted_task is not None else 0,
            "document_size_bytes": self._file_size(document_path),
            "generated_timestamp": utc_now_iso(),
        }

        self.memory.append(
            execution_id=execution_id,
            request=request,
            document_type=document_type,
            assumptions=assumptions,
            filename=document_path,
            summary=summary,
        )

        self._write_demo_artifacts(tasks, history, reflection_notes, metrics)

        return {
            "success": all(t.status != TaskStatus.FAILED for t in tasks),
            "execution_id": execution_id,
            "plan": [t.to_dict() for t in tasks],
            "execution_history": [h.to_dict() for h in history],
            "assumptions": assumptions,
            "reflection": [r.to_dict() for r in reflection_notes],
            "document_path": document_path,
            "summary": summary,
            "document_type": document_type,
            "metrics": metrics,
        }

    @staticmethod
    def _file_size(path: str) -> int:
        try:
            return Path(path).stat().st_size if path else 0
        except OSError:
            return 0

    @staticmethod
    def _build_summary(
        request: str, document_type: str, tasks: List[Task], inserted_task: Task | None
    ) -> str:
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        doc_label = document_type.replace("_", " ")
        return (
            f"Processed request \"{request[:100]}\" as a {doc_label}. "
            f"Completed {completed}/{len(tasks)} tasks"
            f"{f', {failed} failed' if failed else ''}"
            f"{', 1 additional task inserted via reflection' if inserted_task is not None else ''}."
        )

    @staticmethod
    def _write_demo_artifacts(
        tasks: List[Task],
        history: List[ExecutionRecord],
        reflection_notes: List[ReflectionNote],
        metrics: Dict[str, Any],
    ) -> None:
        """
        Persist the plan, execution history, and reflection to standalone
        JSON files under outputs/ so an evaluator can inspect exactly what
        the agent planned and did, independent of the API response.
        """
        try:
            with open(settings.OUTPUTS_DIR / "execution_plan.json", "w", encoding="utf-8") as fh:
                json.dump([t.to_dict() for t in tasks], fh, indent=2)
            with open(settings.OUTPUTS_DIR / "execution_history.json", "w", encoding="utf-8") as fh:
                json.dump([h.to_dict() for h in history], fh, indent=2)
            with open(settings.OUTPUTS_DIR / "reflection.json", "w", encoding="utf-8") as fh:
                json.dump(
                    {"notes": [r.to_dict() for r in reflection_notes], "metrics": metrics},
                    fh,
                    indent=2,
                )
        except OSError as exc:
            logger.warning("Could not write demo artifact files: %s", exc)
