"""Test utilities and fixtures."""

import pytest
from pathlib import Path


@pytest.fixture
def temp_output_dir(tmp_path):
    """Provide a temporary output directory for tests."""
    return tmp_path / "output"


@pytest.fixture
def sample_feedback_packet():
    """Provide a sample feedback packet."""
    return {
        "id": "packet-test-001",
        "person_name": "Alice Johnson",
        "type": "peer",
        "strengths": "Excellent communication skills, great at problem solving, very reliable",
        "growth_areas": "Could improve time management, take on more leadership roles",
        "recommended_actions": "Mentor junior team members, lead the next project kickoff",
        "example_behavior": "Helped team navigate through the critical bug with clear steps",
        "anonymous_version": "A team member demonstrated excellent communication skills..."
    }


@pytest.fixture
def sample_activity_record():
    """Provide a sample activity record."""
    return {
        "id": "record-test-001",
        "date": "2024-05-07",
        "activity_type": "Feedback Moment",
        "summary": "Provided feedback during team meeting",
        "impact": "Positive impact on team collaboration",
        "source": "Teams Chat",
        "feedback": {
            "type": "Positive",
            "strengths_observed": "Clear communication",
            "areas_for_growth": None,
            "example_behavior": "Explained technical concept well",
            "recommended_feedback_text": "Your explanations are always clear and well-structured"
        }
    }


@pytest.fixture
def sample_text_for_extraction():
    """Provide sample text for extraction tests."""
    return """
    In today's meeting, Alice provided excellent feedback to Bob about his presentation.
    She clearly explained the technical issues and suggested practical solutions.
    Bob appreciated her constructive approach and implemented her recommendations.
    This collaboration resulted in a 30% improvement in the feature performance.
    """