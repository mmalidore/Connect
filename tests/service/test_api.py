import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from ..service.api import app
from ..agent.feedback_packet import FeedbackPacketGenerator
from ..agent.extractor import ExtractionPipeline


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_feedback_generator():
    with patch('src.service.api.get_feedback_generator') as mock:
        generator = MagicMock(spec=FeedbackPacketGenerator)
        mock.return_value = generator
        yield generator


@pytest.fixture
def mock_extraction_pipeline():
    with patch('src.service.api.get_extraction_pipeline') as mock:
        pipeline = MagicMock(spec=ExtractionPipeline)
        mock.return_value = pipeline
        yield pipeline


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "connect-agent"}


def test_generate_feedback_packet_peer(client, mock_feedback_generator):
    # Mock the feedback packet
    mock_packet = MagicMock()
    mock_packet.to_dict.return_value = {
        "type": "peer",
        "strengths": "Great communication",
        "growth_areas": "Time management",
        "recommended_actions": "Take leadership roles"
    }
    mock_feedback_generator.generate.return_value = mock_packet

    payload = {"text": "Alice is great at communicating with the team."}
    response = client.post("/feedback/packet", json=payload, headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    data = response.json()
    assert "packet" in data
    assert data["packet"]["type"] == "peer"
    mock_feedback_generator.generate.assert_called_once_with(raw_text=payload["text"], person_name=None)


def test_generate_feedback_packet_for_other(client, mock_feedback_generator):
    mock_packet = MagicMock()
    mock_packet.to_dict.return_value = {
        "type": "feedback-for-other",
        "person_name": "Alice Johnson",
        "strengths": "Excellent leadership",
        "growth_areas": "Could delegate more",
        "recommended_actions": "Mentor junior team members"
    }
    mock_feedback_generator.generate.return_value = mock_packet

    payload = {
        "text": "Alice led the project successfully.",
        "person_name": "Alice Johnson"
    }
    response = client.post("/feedback/packet", json=payload, headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    data = response.json()
    assert data["packet"]["person_name"] == "Alice Johnson"
    mock_feedback_generator.generate.assert_called_once_with(
        raw_text=payload["text"],
        person_name=payload["person_name"]
    )


def test_generate_feedback_packet_missing_text(client):
    payload = {}  # Missing text
    response = client.post("/feedback/packet", json=payload, headers={"X-API-Key": "test-key"})

    # FastAPI should handle validation
    assert response.status_code == 422  # Validation error


def test_generate_feedback_packet_missing_api_key(client):
    payload = {"text": "Some feedback text"}
    response = client.post("/feedback/packet", json=payload)

    assert response.status_code == 401
    assert "API key required" in response.json()["detail"]


def test_extract_activities(client, mock_extraction_pipeline):
    mock_record = MagicMock()
    mock_record.to_dict.return_value = {
        "id": "test-record",
        "activity_type": "Feedback Moment",
        "description": "Positive feedback given",
        "timestamp": "2024-01-01T12:00:00"
    }
    mock_extraction_pipeline.extract_structured_data.return_value = mock_record

    payload = {
        "text": "Alice provided great feedback to Bob.",
        "source": "Teams Chat"
    }
    response = client.post("/activity/extract", json=payload, headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    data = response.json()
    assert "records" in data
    assert len(data["records"]) == 1
    assert data["records"][0]["activity_type"] == "Feedback Moment"


def test_batch_process_files(client, mock_feedback_generator):
    mock_packet = MagicMock()
    mock_packet.to_dict.return_value = {"type": "peer", "strengths": "Good work"}

    mock_feedback_generator.generate.return_value = mock_packet

    # Create test files
    files = [
        ("files", ("test1.txt", b"Alice did great work", "text/plain")),
        ("files", ("test2.txt", b"Bob helped the team", "text/plain"))
    ]

    response = client.post("/batch/process", files=files, headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["filename"] == "test1.txt"
    assert data["results"][1]["filename"] == "test2.txt"


def test_get_user_info(client):
    response = client.get("/user/me", headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "name" in data


def test_invalid_api_key(client):
    response = client.get("/user/me", headers={"X-API-Key": "invalid-key"})

    assert response.status_code == 401
    assert "Invalid API key" in response.json()["detail"]