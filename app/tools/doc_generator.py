"""
Document Tool: renders a structured content dictionary into a polished
Microsoft Word (.docx) file using python-docx.

This module knows nothing about the LLM or the agent's planning logic.
It receives a plain dictionary of sections and turns it into a
formatted document. Keeping it dumb-and-independent makes it easy to
test and to swap out later (e.g. for a PDF renderer).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT

from app.config import settings
from app.logger import get_logger
from app.tools.datetime_tool import human_readable_timestamp, timestamp_for_filename

logger = get_logger(__name__)

_ACCENT_COLOR = RGBColor(0x1F, 0x4E, 0x79)
_MUTED_COLOR = RGBColor(0x59, 0x59, 0x59)


class DocumentGenerator:
    """Builds a professional .docx report from structured content."""

    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir or settings.DOCUMENTS_DIR

    def generate(
        self,
        content: Dict[str, Any],
        doc_type: str,
        execution_id: str,
        plan: List[Any] | None = None,
    ) -> str:
        """
        Build the .docx file and return its filesystem path.

        Expected `content` keys (all optional except title):
            title, subtitle, executive_summary, objectives (list[str]),
            sections (list[{heading, body, bullets}]), table
            ({headers, rows}), recommendations (list[str]),
            conclusion (str), assumptions (list[str])

        `plan`, if provided, is a list of Task objects (or objects with
        .title/.status/.result) rendered as an appendix so the evaluator
        can see the agent planned before it acted.
        """
        document = Document()
        self._configure_base_styles(document)

        self._add_title_page(document, content, doc_type)
        self._add_executive_summary(document, content)
        self._add_objectives(document, content)
        self._add_main_sections(document, content)
        self._add_table(document, content)
        self._add_recommendations(document, content)
        self._add_conclusion(document, content)
        if plan:
            self._add_execution_plan_appendix(document, plan)
        self._add_footer(document, execution_id)

        filename = self._build_filename(doc_type, execution_id)
        filepath = self.output_dir / filename
        document.save(str(filepath))
        logger.info("Document generated: %s", filepath)
        return str(filepath)

    @staticmethod
    def _add_execution_plan_appendix(document: Document, plan: List[Any]) -> None:
        """Append a small appendix listing the agent's execution plan and outcomes."""
        document.add_page_break()
        document.add_heading("Appendix: Agent Execution Plan", level=1)
        note = document.add_paragraph()
        note_run = note.add_run(
            "This document was produced by an autonomous agent. The steps below show "
            "the plan it generated for itself and the outcome of each step."
        )
        note_run.italic = True
        note_run.font.color.rgb = _MUTED_COLOR

        table = document.add_table(rows=1, cols=3)
        table.style = "Light Grid Accent 1"
        header_cells = table.rows[0].cells
        for idx, label in enumerate(("#", "Task", "Status")):
            header_cells[idx].text = label
            for paragraph in header_cells[idx].paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True

        for task in plan:
            row_cells = table.add_row().cells
            row_cells[0].text = str(getattr(task, "id", ""))
            row_cells[1].text = str(getattr(task, "title", ""))
            status = getattr(task, "status", "")
            status_value = getattr(status, "value", status)
            row_cells[2].text = str(status_value)

    @staticmethod
    def _configure_base_styles(document: Document) -> None:
        style = document.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(11)

    def _add_title_page(self, document: Document, content: Dict[str, Any], doc_type: str) -> None:
        title = content.get("title") or doc_type.replace("_", " ").title()
        title_para = document.add_heading(level=0)
        run = title_para.add_run(title)
        run.font.color.rgb = _ACCENT_COLOR
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = content.get("subtitle")
        if subtitle:
            sub_para = document.add_paragraph()
            sub_run = sub_para.add_run(subtitle)
            sub_run.italic = True
            sub_run.font.size = Pt(13)
            sub_run.font.color.rgb = _MUTED_COLOR
            sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        meta_para = document.add_paragraph()
        meta_run = meta_para.add_run(f"Generated on {human_readable_timestamp()}")
        meta_run.font.size = Pt(9)
        meta_run.font.color.rgb = _MUTED_COLOR
        meta_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        document.add_paragraph()

    def _add_executive_summary(self, document: Document, content: Dict[str, Any]) -> None:
        summary = content.get("executive_summary")
        if not summary:
            return
        document.add_heading("Executive Summary", level=1)
        document.add_paragraph(summary)

    def _add_objectives(self, document: Document, content: Dict[str, Any]) -> None:
        objectives: List[str] = content.get("objectives") or []
        if not objectives:
            return
        document.add_heading("Objectives", level=1)
        for item in objectives:
            document.add_paragraph(item, style="List Bullet")

    def _add_main_sections(self, document: Document, content: Dict[str, Any]) -> None:
        sections: List[Dict[str, Any]] = content.get("sections") or []
        for section in sections:
            heading = section.get("heading", "Section")
            document.add_heading(heading, level=1)
            body = section.get("body")
            if body:
                document.add_paragraph(body)
            bullets = section.get("bullets") or []
            for bullet in bullets:
                document.add_paragraph(bullet, style="List Bullet")

    def _add_table(self, document: Document, content: Dict[str, Any]) -> None:
        table_data = content.get("table")
        if not table_data:
            return
        headers: List[str] = table_data.get("headers") or []
        rows: List[List[str]] = table_data.get("rows") or []
        if not headers or not rows:
            return

        document.add_heading(table_data.get("title", "Details"), level=1)
        table = document.add_table(rows=1, cols=len(headers))
        table.style = "Light Grid Accent 1"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        header_cells = table.rows[0].cells
        for idx, header_text in enumerate(headers):
            header_cells[idx].text = str(header_text)
            for paragraph in header_cells[idx].paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True

        for row_data in rows:
            row_cells = table.add_row().cells
            for idx, value in enumerate(row_data):
                if idx < len(row_cells):
                    row_cells[idx].text = str(value)

    def _add_recommendations(self, document: Document, content: Dict[str, Any]) -> None:
        recommendations: List[str] = content.get("recommendations") or []
        if not recommendations:
            return
        document.add_heading("Recommendations", level=1)
        for item in recommendations:
            document.add_paragraph(item, style="List Bullet")

    def _add_conclusion(self, document: Document, content: Dict[str, Any]) -> None:
        conclusion = content.get("conclusion")
        if not conclusion:
            return
        document.add_heading("Conclusion", level=1)
        document.add_paragraph(conclusion)

        assumptions: List[str] = content.get("assumptions") or []
        if assumptions:
            document.add_heading("Assumptions Made", level=2)
            for assumption in assumptions:
                document.add_paragraph(assumption, style="List Bullet")

    @staticmethod
    def _add_footer(document: Document, execution_id: str) -> None:
        section = document.sections[0]
        footer = section.footer
        paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        paragraph.text = (
            f"Generated by Autonomous AI Agent | Execution ID: {execution_id} | "
            f"{human_readable_timestamp()}"
        )
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.font.size = Pt(8)
            run.font.color.rgb = _MUTED_COLOR

    @staticmethod
    def _build_filename(doc_type: str, execution_id: str) -> str:
        short_id = execution_id.split("-")[0]
        return f"{doc_type}_{timestamp_for_filename()}_{short_id}.docx"
