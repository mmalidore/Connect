from __future__ import annotations

import json
import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional

from .config import AgentConfig
from .models import TrackerWriteResult
from .utils import ensure_directory, write_json_file


class TrackerWriter(ABC):
    def __init__(self, config: AgentConfig) -> None:
        self.config = config

    @abstractmethod
    def write(self, record: Dict[str, Any]) -> TrackerWriteResult:
        pass


class AirtableTracker(TrackerWriter):
    def write(self, record: Dict[str, Any]) -> TrackerWriteResult:
        message = "Airtable tracker stub wrote record locally as JSON."
        destination = "data/airtable_tracker_stub.json"
        write_json_file(destination, {"record": record})
        return TrackerWriteResult(success=True, message=message, record=record)


class NotionTracker(TrackerWriter):
    def write(self, record: Dict[str, Any]) -> TrackerWriteResult:
        message = "Notion tracker stub wrote record locally as JSON."
        destination = "data/notion_tracker_stub.json"
        write_json_file(destination, {"record": record})
        return TrackerWriteResult(success=True, message=message, record=record)


class SharePointExcelTracker(TrackerWriter):
    def write(self, record: Dict[str, Any]) -> TrackerWriteResult:
        message = "SharePoint Excel tracker stub wrote record locally as JSON."
        destination = "data/sharepoint_tracker_stub.json"
        write_json_file(destination, {"record": record})
        return TrackerWriteResult(success=True, message=message, record=record)


class SQLTracker(TrackerWriter):
    def __init__(self, config: AgentConfig) -> None:
        super().__init__(config)
        self.connection_string = Path(config.tracker_config.sql_connection_string)
        ensure_directory(str(self.connection_string))
        self.connection = sqlite3.connect(str(self.connection_string))
        self._ensure_table()

    def _ensure_table(self) -> None:
        with self.connection:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS extracted_records (
                    id TEXT PRIMARY KEY,
                    date TEXT,
                    activity_type TEXT,
                    summary TEXT,
                    impact TEXT,
                    follow_up TEXT,
                    source TEXT,
                    link_to_original TEXT,
                    feedback_type TEXT,
                    strengths_observed TEXT,
                    areas_for_growth TEXT,
                    example_behavior TEXT,
                    recommended_feedback_text TEXT,
                    INSERT OR REPLACE INTO extracted_records (
                        id, date, activity_type, summary, impact,
                        follow_up, source, link_to_original, feedback_type,
                        strengths_observed, areas_for_growth, example_behavior,
                        recommended_feedback_text, raw_record
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record["id"],
                        record["date"],
                        record["activity_type"],
                        record["summary"],
                        record.get("impact"),
                        record.get("follow_up"),
                        record["source"],
                        record.get("link_to_original"),
                        record["feedback"].get("type"),
                        record["feedback"].get("strengths_observed"),
                        record["feedback"].get("areas_for_growth"),
                        record["feedback"].get("example_behavior"),
                        record["feedback"].get("recommended_feedback_text"),
                        json.dumps(record, ensure_ascii=False),
                    ),
                )
            return TrackerWriteResult(success=True, message="SQL tracker wrote record successfully.", record=record)
        except Exception as exc:
            return TrackerWriteResult(success=False, message=f"SQL tracker failed: {exc}", record=None)


def create_tracker_writer(config: AgentConfig) -> TrackerWriter:
    tracker_type = config.tracker_type.strip().lower()
    if tracker_type == "airtable":
        return AirtableTracker(config)
    if tracker_type == "notion":
        return NotionTracker(config)
    if tracker_type == "sharepoint excel":
        return SharePointExcelTracker(config)
    return SQLTracker(config)
