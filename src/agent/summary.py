from __future__ import annotations

from datetime import datetime
from typing import Iterable, List

from .models import ExtractedRecord, SummaryRecord


class SummaryGenerator:
    def generate_daily_summary(self, records: Iterable[ExtractedRecord]) -> SummaryRecord:
        today = datetime.utcnow().date().isoformat()
        records_list = list(records)
        summary = self._build_summary(records_list)
        return SummaryRecord(
            period=f"daily-{today}",
            generated_at=datetime.utcnow().isoformat() + "Z",
            summary=summary,
            item_count=len(records_list),
        )

    def generate_weekly_summary(self, records: Iterable[ExtractedRecord]) -> SummaryRecord:
        week_tag = datetime.utcnow().strftime("%Y-W%U")
        records_list = list(records)
        summary = self._build_summary(records_list)
        return SummaryRecord(
            period=f"weekly-{week_tag}",
            generated_at=datetime.utcnow().isoformat() + "Z",
            summary=summary,
            item_count=len(records_list),
        )

    def _build_summary(self, records: List[ExtractedRecord]) -> str:
        if not records:
            return "No new connect items were processed during this period."

        impact_items = [r for r in records if r.impact]
        follow_up_items = [r for r in records if r.follow_up]
        feedback_items = [r for r in records if r.feedback]

        lines: List[str] = [
            f"Processed {len(records)} items.",
            f"Impact statements detected: {len(impact_items)}.",
            f"Follow-up actions identified: {len(follow_up_items)}.",
            f"Feedback captures: {len(feedback_items)}.",
        ]

        lines.extend(
            [
                f"- {r.activity_type} ({r.source}): {r.summary}"
                for r in records[:5]
            ]
        )
        return "\n".join(lines)
