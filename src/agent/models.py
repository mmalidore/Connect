from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Optional

ActivityType = Literal[
    "Customer Interaction",
    "Task Completed",
    "Issue Resolution",
    "ICM Work",
    "Internal Collaboration",
    "Escalation",
    "Follow-Up Needed",
    "Impact Statement",
    "General Work Activity",
    "Feedback Moment"
]

SourceType = Literal["Teams Chat", "Email", "ICM", "Work Item", "Other"]


@dataclass
class FeedbackData:
    type: Optional[Literal["Positive", "Constructive"]]
    strengths_observed: Optional[str]
    areas_for_growth: Optional[str]
    example_behavior: Optional[str]
    recommended_feedback_text: Optional[str]


@dataclass
class AgentryItem:
    id: str
    timestamp: str
    source: SourceType
    text: str
    link_to_original: Optional[str] = None


@dataclass
class ExtractedRecord:
    id: str
    date: str
    activity_type: ActivityType
    summary: str
    impact: Optional[str]
    follow_up: Optional[str]
    source: SourceType
    link_to_original: Optional[str]
    feedback: FeedbackData

    def to_dict(self) -> dict:
        output = {
            "id": self.id,
            "date": self.date,
            "activity_type": self.activity_type,
            "summary": self.summary,
            "impact": self.impact,
            "follow_up": self.follow_up,
            "source": self.source,
            "link_to_original": self.link_to_original,
            "feedback": {
                "type": self.feedback.type,
                "strengths_observed": self.feedback.strengths_observed,
                "areas_for_growth": self.feedback.areas_for_growth,
                "example_behavior": self.feedback.example_behavior,
                "recommended_feedback_text": self.feedback.recommended_feedback_text,
            },
        }
        return output


@dataclass
class SummaryRecord:
    period: str
    generated_at: str
    summary: str
    item_count: int


@dataclass
class TrackerWriteResult:
    success: bool
    message: str
    record: Optional[dict] = None
