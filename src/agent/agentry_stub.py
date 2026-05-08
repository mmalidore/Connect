from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from .models import AgentryItem
from .utils import load_json_file


class AgentrySnapshotSource:
    def __init__(self, snapshot_path: str) -> None:
        self.snapshot_path = Path(snapshot_path)

    def fetch_items(self) -> List[AgentryItem]:
        raw_items = load_json_file(str(self.snapshot_path), [])
        items: List[AgentryItem] = []
        for entry in raw_items:
            items.append(
                AgentryItem(
                    id=str(entry.get("id", entry.get("message_id", ""))),
                    timestamp=str(entry.get("timestamp", entry.get("created_at", ""))),
                    source=str(entry.get("source", "Other")),
                    text=str(entry.get("text", entry.get("body", ""))),
                    link_to_original=entry.get("link_to_original"),
                )
            )
        return items


def create_sample_snapshot(path: str) -> None:
    sample = [
        {
            "id": "msg-001",
            "timestamp": "2026-05-07T14:24:00",
            "source": "Teams Chat",
            "text": "Customer called about a permission issue and we resolved the login error. Follow up with the identity team tomorrow.",
            "link_to_original": "https://teams.microsoft.com/l/message/001",
        },
        {
            "id": "email-002",
            "timestamp": "2026-05-07T15:10:00",
            "source": "Email",
            "text": "The client provided feedback that our deployment document is unclear. We have scheduled a review meeting.",
            "link_to_original": "mailto:user@example.com",
        },
        {
            "id": "icm-003",
            "timestamp": "2026-05-07T16:05:00",
            "source": "ICM",
            "text": "Investigated the incident and identified a root cause in the backend service. Impact to customer SLA is expected to be minimal.",
            "link_to_original": None,
        },
    ]
    snapshot_path = Path(path)
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    with open(snapshot_path, "w", encoding="utf-8") as handle:
        json.dump(sample, handle, indent=2, ensure_ascii=False)
