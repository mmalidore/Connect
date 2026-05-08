import pytest
from unittest.mock import patch, MagicMock
from ..agent.sync_services import NotionSyncService, AirtableSyncService, create_sync_service, SyncResult


@pytest.fixture
def sample_packets():
    return [
        {
            "id": "packet-1",
            "person_name": "Alice Johnson",
            "type": "peer",
            "strengths": "Great communication",
            "growth_areas": "Time management",
            "recommended_actions": "Lead next project"
        }
    ]


def test_notion_sync_missing_credentials(sample_packets):
    sync = NotionSyncService(database_id=None, api_key=None)
    result = sync.sync_feedback_packets(sample_packets)

    assert result.success is False
    assert "required" in result.message.lower()
    assert len(result.errors) > 0


@patch('src.agent.sync_services.requests.post')
def test_notion_sync_success(mock_post, sample_packets):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_post.return_value = mock_response

    sync = NotionSyncService(database_id="test-db-123", api_key="test-key")
    result = sync.sync_feedback_packets(sample_packets)

    assert result.success is True
    assert result.records_synced == len(sample_packets)
    assert len(result.errors) == 0
    mock_post.assert_called_once()


@patch('src.agent.sync_services.requests.post')
def test_notion_sync_failure(mock_post, sample_packets):
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.text = "Invalid request"
    mock_post.return_value = mock_response

    sync = NotionSyncService(database_id="test-db-123", api_key="test-key")
    result = sync.sync_feedback_packets(sample_packets)

    assert result.success is False
    assert result.records_synced == 0
    assert len(result.errors) > 0


def test_airtable_sync_missing_credentials(sample_packets):
    sync = AirtableSyncService(base_id=None, api_key=None)
    result = sync.sync_feedback_packets(sample_packets)

    assert result.success is False
    assert "required" in result.message.lower()
    assert len(result.errors) > 0


@patch('src.agent.sync_services.requests.post')
def test_airtable_sync_success(mock_post, sample_packets):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_post.return_value = mock_response

    sync = AirtableSyncService(base_id="test-base-123", api_key="test-key")
    result = sync.sync_feedback_packets(sample_packets)

    assert result.success is True
    assert result.records_synced == len(sample_packets)
    assert len(result.errors) == 0


def test_create_sync_service_notion():
    service = create_sync_service("notion", database_id="test", api_key="test")
    assert isinstance(service, NotionSyncService)


def test_create_sync_service_airtable():
    service = create_sync_service("airtable", base_id="test", api_key="test")
    assert isinstance(service, AirtableSyncService)


def test_create_sync_service_invalid():
    with pytest.raises(ValueError):
        create_sync_service("invalid_service")


def test_notion_packet_conversion():
    sync = NotionSyncService()
    packet = {
        "person_name": "Alice",
        "type": "peer",
        "strengths": "Great",
        "growth_areas": "Time management",
        "recommended_actions": "Lead"
    }

    page_data = sync._convert_packet_to_notion_page(packet)

    assert page_data["parent"]["database_id"] is not None
    assert "properties" in page_data
    assert page_data["properties"]["Name"]["title"][0]["text"]["content"] == "Alice"


def test_airtable_record_conversion():
    sync = AirtableSyncService()
    packet = {
        "person_name": "Alice",
        "type": "peer",
        "strengths": "Great",
        "growth_areas": "Time management",
        "recommended_actions": "Lead"
    }

    record = sync._convert_packet_to_airtable_record(packet)

    assert record["Person Name"] == "Alice"
    assert record["Type"] == "peer"
    assert record["Strengths"] == "Great"


def test_sync_result_with_errors():
    result = SyncResult(
        success=False,
        message="Some errors occurred",
        records_synced=5,
        errors=["Error 1", "Error 2"]
    )

    assert result.success is False
    assert result.records_synced == 5
    assert len(result.errors) == 2


def test_sync_result_defaults():
    result = SyncResult(success=True, message="Success")

    assert result.records_synced == 0
    assert result.errors == []