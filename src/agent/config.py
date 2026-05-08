from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class TrackerConfig:
    airtable_api_key: str
    airtable_base_id: str
    notion_api_key: str
    notion_database_id: str
    sharepoint_site_url: str
    sharepoint_excel_path: str
    sql_connection_string: str


@dataclass
class SummarySchedule:
    daily_hour: int
    weekly_day: str
    weekly_hour: int


@dataclass
class AgentConfig:
    agentry_snapshot_path: str
    processed_log_path: str
    summary_log_path: str
    tracker_type: str
    tracker_config: TrackerConfig
    summary_schedule: SummarySchedule


def load_config(path: str = "config.json") -> AgentConfig:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    raw = json.loads(config_path.read_text(encoding="utf-8"))
    tracker = raw.get("tracker_config", {})
    schedule = raw.get("summary_schedule", {})

    return AgentConfig(
        agentry_snapshot_path=raw["agentry_snapshot_path"],
        processed_log_path=raw["processed_log_path"],
        summary_log_path=raw["summary_log_path"],
        tracker_type=raw["tracker_type"],
        tracker_config=TrackerConfig(
            airtable_api_key=tracker.get("airtable_api_key", ""),
            airtable_base_id=tracker.get("airtable_base_id", ""),
            notion_api_key=tracker.get("notion_api_key", ""),
            notion_database_id=tracker.get("notion_database_id", ""),
            sharepoint_site_url=tracker.get("sharepoint_site_url", ""),
            sharepoint_excel_path=tracker.get("sharepoint_excel_path", "data/sharepoint_tracker.xlsx"),
            sql_connection_string=tracker.get("sql_connection_string", "data/connect_tracker.db"),
        ),
        summary_schedule=SummarySchedule(
            daily_hour=schedule.get("daily_hour", 18),
            weekly_day=schedule.get("weekly_day", "Friday"),
            weekly_hour=schedule.get("weekly_hour", 18),
        ),
    )
