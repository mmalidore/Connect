import pytest

from src.agent.extractor import ExtractionPipeline
from src.agent.models import AgentryItem, FeedbackData


def test_extract_structured_data_with_feedback_and_follow_up() -> None:
    item = AgentryItem(
        id="test-001",
        timestamp="2026-05-07T12:00:00",
        source="Email",
        text="The customer requested a feature improvement. We need to follow up on pricing details. Impact to the roadmap is moderate.",
        link_to_original="mailto:feedback@example.com",
    )

    pipeline = ExtractionPipeline()
    record = pipeline.extract_structured_data(item)

    assert record.date == "2026-05-07"
    assert record.activity_type in ["Customer Interaction", "Follow-Up Needed", "Impact Statement", "General Work Activity", "Feedback Moment"]
    assert record.follow_up is not None
    assert record.impact is not None
    assert isinstance(record.feedback, FeedbackData)
    assert record.feedback.type is None  # No feedback keywords in this text


def test_normalize_source() -> None:
    pipeline = ExtractionPipeline()
    assert pipeline.normalize_source("Teams") == "Teams Chat"
    assert pipeline.normalize_source("email") == "Email"
    assert pipeline.normalize_source("Unknown") == "Other"
