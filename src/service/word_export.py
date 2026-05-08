"""
Connect Agent - Word Document Export Module

Generates clean, readable Word documents from agent output data.
Supports feedback packets, extraction results, and structured data.
"""

from __future__ import annotations

import os
import platform
import subprocess
from dataclasses import asdict, is_dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    from docx.enum.style import WD_STYLE_TYPE
except ImportError:
    raise ImportError(
        "python-docx is required for Word export. Install with: pip install python-docx"
    )


class WordExporter:
    """Exports structured data to Microsoft Word documents."""

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize the Word exporter.

        Args:
            output_dir: Directory to save documents. Defaults to './output'
        """
        self.output_dir = Path(output_dir or "./output")
        self.output_dir.mkdir(exist_ok=True)

    def export_feedback_packet(
        self,
        packet: Union[Dict[str, Any], Any],
        filename: Optional[str] = None
    ) -> Path:
        """
        Export a feedback packet to a Word document.

        Args:
            packet: FeedbackPacket object or dict
            filename: Optional filename. Auto-generated if not provided.

        Returns:
            Path to the created document
        """
        # Convert to dict if it's a dataclass
        if is_dataclass(packet):
            data = asdict(packet)
        elif isinstance(packet, dict):
            data = packet
        else:
            raise ValueError("Packet must be a dict or dataclass")

        # Generate filename
        if not filename:
            person = data.get("person", "Unknown").replace(" ", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"feedback_{person}_{timestamp}.docx"

        filepath = self.output_dir / filename

        # Create document
        doc = Document()
        self._setup_document_styles(doc)

        # Title
        title = doc.add_heading("Connect Activity & Feedback Intelligence", 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        # Subtitle
        subtitle = doc.add_heading("Feedback Packet Report", 1)
        subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        # Person and time range
        doc.add_paragraph(f"Person: {data.get('person', 'N/A')}")
        doc.add_paragraph(f"Time Range: {data.get('time_range', 'N/A')}")
        doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Add horizontal line
        doc.add_paragraph().add_run().add_break()

        # Strengths section
        self._add_section(doc, "Key Strengths Observed", data.get("strengths", []))

        # Growth opportunities section
        self._add_section(doc, "Areas for Growth", data.get("growth_opportunities", []))

        # Example behaviors section
        self._add_section(doc, "Example Behaviors", data.get("example_behaviors", []))

        # Recommended feedback text
        doc.add_heading("Recommended Feedback Text", level=2)
        feedback_text = data.get("recommended_feedback_text", "")
        if feedback_text:
            p = doc.add_paragraph()
            p.add_run(feedback_text).italic = True

        # Anonymous version (if different)
        anonymous = data.get("anonymous_version", "")
        if anonymous and anonymous != feedback_text:
            doc.add_heading("Anonymous Version", level=2)
            p = doc.add_paragraph()
            p.add_run(anonymous).italic = True

        # Save document
        doc.save(filepath)
        return filepath

    def export_extraction_results(
        self,
        records: List[Union[Dict[str, Any], Any]],
        filename: Optional[str] = None
    ) -> Path:
        """
        Export extraction results to a Word document.

        Args:
            records: List of ExtractedRecord objects or dicts
            filename: Optional filename. Auto-generated if not provided.

        Returns:
            Path to the created document
        """
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"extraction_results_{timestamp}.docx"

        filepath = self.output_dir / filename

        # Create document
        doc = Document()
        self._setup_document_styles(doc)

        # Title
        title = doc.add_heading("Connect Activity & Feedback Intelligence", 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        subtitle = doc.add_heading("Activity Extraction Results", 1)
        subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        doc.add_paragraph(f"Total Records: {len(records)}")
        doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Add horizontal line
        doc.add_paragraph().add_run().add_break()

        # Process each record
        for i, record in enumerate(records, 1):
            # Convert to dict if needed
            if is_dataclass(record):
                data = asdict(record)
            elif isinstance(record, dict):
                data = record
            else:
                continue

            # Record header
            doc.add_heading(f"Record {i}", level=2)

            # Basic info
            doc.add_paragraph(f"Date: {data.get('date', 'N/A')}")
            doc.add_paragraph(f"Activity Type: {data.get('activity_type', 'N/A')}")
            doc.add_paragraph(f"Source: {data.get('source', 'N/A')}")

            # Summary
            if data.get("summary"):
                doc.add_paragraph(f"Summary: {data.get('summary')}")

            # Impact
            if data.get("impact"):
                doc.add_paragraph(f"Impact: {data.get('impact')}")

            # Follow-up
            if data.get("follow_up"):
                doc.add_paragraph(f"Follow-up: {data.get('follow_up')}")

            # Link
            if data.get("link_to_original"):
                doc.add_paragraph(f"Original Link: {data.get('link_to_original')}")

            # Separator
            if i < len(records):
                doc.add_paragraph().add_run().add_break()

        # Save document
        doc.save(filepath)
        return filepath

    def export_generic_data(
        self,
        data: Union[Dict[str, Any], Any],
        title: str = "Data Export",
        filename: Optional[str] = None
    ) -> Path:
        """
        Export generic structured data to a Word document.

        Args:
            data: Data to export (dict or dataclass)
            title: Document title
            filename: Optional filename. Auto-generated if not provided.

        Returns:
            Path to the created document
        """
        # Convert to dict if needed
        if is_dataclass(data):
            data_dict = asdict(data)
        elif isinstance(data, dict):
            data_dict = data
        else:
            data_dict = {"data": str(data)}

        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = title.replace(" ", "_").replace("/", "_")
            filename = f"{safe_title}_{timestamp}.docx"

        filepath = self.output_dir / filename

        # Create document
        doc = Document()
        self._setup_document_styles(doc)

        # Title
        doc_title = doc.add_heading("Connect Activity & Feedback Intelligence", 0)
        doc_title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        subtitle = doc.add_heading(title, 1)
        subtitle.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Add horizontal line
        doc.add_paragraph().add_run().add_break()

        # Add data recursively
        self._add_data_recursive(doc, data_dict)

        # Save document
        doc.save(filepath)
        return filepath

    def _setup_document_styles(self, doc: Document) -> None:
        """Set up document styles for consistent formatting."""
        # Set default font
        style = doc.styles['Normal']
        style.font.name = 'Calibri'
        style.font.size = Pt(11)

        # Heading styles
        for level in range(1, 4):
            style_name = f'Heading {level}'
            if style_name in doc.styles:
                style = doc.styles[style_name]
                style.font.name = 'Calibri'
                style.font.size = Pt(16 - level * 2)  # Smaller for higher levels

    def _add_section(self, doc: Document, title: str, items: List[str]) -> None:
        """Add a section with a title and bullet points."""
        if not items:
            return

        doc.add_heading(title, level=2)

        for item in items:
            if item.strip():
                p = doc.add_paragraph(style='List Bullet')
                p.add_run(item.strip())

    def _add_data_recursive(self, doc: Document, data: Any, level: int = 0) -> None:
        """Recursively add data to the document."""
        indent = "  " * level

        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (list, dict)):
                    doc.add_heading(f"{indent}{key}", level=min(level + 2, 3))
                    self._add_data_recursive(doc, value, level + 1)
                else:
                    doc.add_paragraph(f"{indent}{key}: {value}")
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, (list, dict)):
                    doc.add_heading(f"{indent}Item {i + 1}", level=min(level + 2, 3))
                    self._add_data_recursive(doc, item, level + 1)
                else:
                    doc.add_paragraph(f"{indent}• {item}")
        else:
            doc.add_paragraph(f"{indent}{data}")

    def open_document(self, filepath: Union[str, Path]) -> None:
        """
        Open the document in the default application (usually Microsoft Word).

        Args:
            filepath: Path to the document
        """
        filepath = Path(filepath)

        if not filepath.exists():
            raise FileNotFoundError(f"Document not found: {filepath}")

        system = platform.system().lower()

        try:
            if system == "windows":
                # Windows: Use start command
                subprocess.run(["start", "", str(filepath)], shell=True, check=True)
            elif system == "darwin":
                # macOS: Use open command
                subprocess.run(["open", str(filepath)], check=True)
            else:
                # Linux/Unix: Use xdg-open
                subprocess.run(["xdg-open", str(filepath)], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Warning: Could not open document automatically: {e}")
            print(f"Document saved to: {filepath}")


def export_to_word(
    data: Union[Dict[str, Any], Any],
    data_type: str = "generic",
    output_dir: Optional[str] = None,
    filename: Optional[str] = None,
    open_after_export: bool = True
) -> Path:
    """
    Convenience function to export data to Word and optionally open it.

    Args:
        data: Data to export
        data_type: Type of data ("feedback_packet", "extraction_results", or "generic")
        output_dir: Output directory
        filename: Optional filename
        open_after_export: Whether to open the document after creation

    Returns:
        Path to the created document
    """
    exporter = WordExporter(output_dir)

    if data_type == "feedback_packet":
        filepath = exporter.export_feedback_packet(data, filename)
    elif data_type == "extraction_results":
        filepath = exporter.export_extraction_results(data, filename)
    else:
        filepath = exporter.export_generic_data(data, filename=filename)

    if open_after_export:
        exporter.open_document(filepath)

    return filepath