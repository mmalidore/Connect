from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from .models import SummaryRecord
from .utils import ensure_directory, load_json_file, write_json_file


class ProcessLogger:
    def __init__(self, processed_log_path: str, summary_log_path: str) -> None:
        self.processed_log_path = processed_log_path
        self.summary_log_path = summary_log_path
        self._processed = load_json_file(processed_log_path, [])
        self._summaries = load_json_file(summary_log_path, [])

    def has_processed(self, item_id: str) -> bool:
        return any(entry.get("id") == item_id for entry in self._processed)

    def mark_processed(self, item_id: str, metadata: Dict[str, Any]) -> None:
        entry = {
            "id": item_id,
            "processed_at": datetime.utcnow().isoformat() + "Z",
            "metadata": metadata,
        }
        self._processed.append(entry)
        self._persist_processed()

    def log_summary(self, summary: SummaryRecord) -> None:
        self._summaries.append(summary.__dict__)
        self._persist_summary()

    def get_processed_ids(self) -> List[str]:
        return [entry.get("id") for entry in self._processed]

    def _persist_processed(self) -> None:
        ensure_directory(self.processed_log_path)
        write_json_file(self.processed_log_path, self._processed)

    def _persist_summary(self) -> None:
        ensure_directory(self.summary_log_path)
        write_json_file(self.summary_log_path, self._summaries)
