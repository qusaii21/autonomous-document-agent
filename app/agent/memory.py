"""
Memory: lightweight persistence of past executions to a JSON file on
disk (outputs/memory/history.json). No database dependency is needed
for a project of this scope, and a flat JSON file is trivial to
inspect during a live demo.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from app.config import settings
from app.logger import get_logger
from app.models import utc_now_iso

logger = get_logger(__name__)


class Memory:
    """Reads and appends execution records to a single JSON history file."""

    def __init__(self, memory_file: Path | None = None) -> None:
        self.memory_file = memory_file or settings.MEMORY_FILE
        if not self.memory_file.exists():
            self._write_all([])

    def append(
        self,
        execution_id: str,
        request: str,
        document_type: str,
        assumptions: List[str],
        filename: str,
        summary: str,
    ) -> None:
        """Append a new execution record to the history file."""
        records = self._read_all()
        records.append(
            {
                "execution_id": execution_id,
                "request": request,
                "document_type": document_type,
                "assumptions": assumptions,
                "filename": filename,
                "summary": summary,
                "timestamp": utc_now_iso(),
            }
        )
        self._write_all(records)
        logger.info("Memory updated with execution %s", execution_id)

    def all_records(self) -> List[Dict[str, Any]]:
        """Return every stored execution record, most recent first."""
        records = self._read_all()
        return list(reversed(records))

    def _read_all(self) -> List[Dict[str, Any]]:
        try:
            with open(self.memory_file, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, FileNotFoundError) as exc:
            logger.warning("Memory file unreadable (%s), starting fresh.", exc)
            return []

    def _write_all(self, records: List[Dict[str, Any]]) -> None:
        with open(self.memory_file, "w", encoding="utf-8") as fh:
            json.dump(records, fh, indent=2)
