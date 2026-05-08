from __future__ import annotations

import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from datetime import datetime
import requests
from pathlib import Path


@dataclass
class SyncResult:
    """Result of a sync operation."""
    success: bool
    message: str
    records_synced: int = 0
    errors: List[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class SyncService(ABC):
    """Abstract base class for sync services."""

    @abstractmethod
    def sync_feedback_packets(self, packets: List[Dict[str, Any]]) -> SyncResult:
        """Sync feedback packets to the external service."""
        pass

    @abstractmethod
    def sync_activity_records(self, records: List[Dict[str, Any]]) -> SyncResult:
        """Sync activity records to the external service."""
        pass

    @abstractmethod
    def get_last_sync_timestamp(self) -> Optional[datetime]:
        """Get the timestamp of the last successful sync."""
        pass


class NotionSyncService(SyncService):
    """
    Sync service for Notion databases.

    Requires NOTION_API_KEY and NOTION_DATABASE_ID environment variables.
    """

    def __init__(self, database_id: Optional[str] = None, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("NOTION_API_KEY")
        self.database_id = database_id or os.getenv("NOTION_DATABASE_ID")
        self.base_url = "https://api.notion.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }

    def sync_feedback_packets(self, packets: List[Dict[str, Any]]) -> SyncResult:
        """Sync feedback packets to Notion database."""
        if not self.api_key or not self.database_id:
            return SyncResult(
                success=False,
                message="Notion API key and database ID required",
                errors=["Missing NOTION_API_KEY or NOTION_DATABASE_ID"]
            )

        synced = 0
        errors = []

        for packet in packets:
            try:
                page_data = self._convert_packet_to_notion_page(packet)
                response = requests.post(
                    f"{self.base_url}/pages",
                    headers=self.headers,
                    json=page_data
                )

                if response.status_code == 200:
                    synced += 1
                else:
                    errors.append(f"Failed to sync packet {packet.get('id', 'unknown')}: {response.text}")

            except Exception as e:
                errors.append(f"Error syncing packet {packet.get('id', 'unknown')}: {str(e)}")

        return SyncResult(
            success=len(errors) == 0,
            message=f"Synced {synced} feedback packets to Notion",
            records_synced=synced,
            errors=errors
        )

    def sync_activity_records(self, records: List[Dict[str, Any]]) -> SyncResult:
        """Sync activity records to Notion database."""
        # Similar implementation for activity records
        return SyncResult(
            success=True,
            message="Activity record sync not implemented for Notion",
            records_synced=0
        )

    def get_last_sync_timestamp(self) -> Optional[datetime]:
        """Get last sync timestamp from Notion database."""
        # This would require querying the database for the most recent entry
        return None

    def _convert_packet_to_notion_page(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        """Convert feedback packet to Notion page format."""
        return {
            "parent": {"database_id": self.database_id},
            "properties": {
                "Name": {
                    "title": [{"text": {"content": packet.get("person_name", "Anonymous Feedback")}}]
                },
                "Type": {
                    "select": {"name": packet.get("type", "peer")}
                },
                "Strengths": {
                    "rich_text": [{"text": {"content": packet.get("strengths", "")}}]
                },
                "Growth Areas": {
                    "rich_text": [{"text": {"content": packet.get("growth_areas", "")}}]
                },
                "Recommended Actions": {
                    "rich_text": [{"text": {"content": packet.get("recommended_actions", "")}}]
                },
                "Created": {
                    "date": {"start": datetime.now().isoformat()}
                }
            }
        }


class AirtableSyncService(SyncService):
    """
    Sync service for Airtable bases.

    Requires AIRTABLE_API_KEY and AIRTABLE_BASE_ID environment variables.
    """

    def __init__(self, base_id: Optional[str] = None, api_key: Optional[str] = None, table_name: str = "Feedback"):
        self.api_key = api_key or os.getenv("AIRTABLE_API_KEY")
        self.base_id = base_id or os.getenv("AIRTABLE_BASE_ID")
        self.table_name = table_name
        self.base_url = f"https://api.airtable.com/v0/{self.base_id}"

    def sync_feedback_packets(self, packets: List[Dict[str, Any]]) -> SyncResult:
        """Sync feedback packets to Airtable."""
        if not self.api_key or not self.base_id:
            return SyncResult(
                success=False,
                message="Airtable API key and base ID required",
                errors=["Missing AIRTABLE_API_KEY or AIRTABLE_BASE_ID"]
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        synced = 0
        errors = []

        # Airtable allows batch creation of up to 10 records
        batch_size = 10
        for i in range(0, len(packets), batch_size):
            batch = packets[i:i + batch_size]
            records = []

            for packet in batch:
                try:
                    record = self._convert_packet_to_airtable_record(packet)
                    records.append({"fields": record})
                except Exception as e:
                    errors.append(f"Error converting packet {packet.get('id', 'unknown')}: {str(e)}")

            if records:
                try:
                    response = requests.post(
                        f"{self.base_url}/{self.table_name}",
                        headers=headers,
                        json={"records": records}
                    )

                    if response.status_code == 200:
                        synced += len(records)
                    else:
                        errors.append(f"Failed to sync batch: {response.text}")

                except Exception as e:
                    errors.append(f"Error syncing batch: {str(e)}")

        return SyncResult(
            success=len(errors) == 0,
            message=f"Synced {synced} feedback packets to Airtable",
            records_synced=synced,
            errors=errors
        )

    def sync_activity_records(self, records: List[Dict[str, Any]]) -> SyncResult:
        """Sync activity records to Airtable."""
        # Similar implementation for activity records
        return SyncResult(
            success=True,
            message="Activity record sync not implemented for Airtable",
            records_synced=0
        )

    def get_last_sync_timestamp(self) -> Optional[datetime]:
        """Get last sync timestamp from Airtable."""
        # This would require querying the table for the most recent record
        return None

    def _convert_packet_to_airtable_record(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        """Convert feedback packet to Airtable record format."""
        return {
            "Person Name": packet.get("person_name", "Anonymous"),
            "Type": packet.get("type", "peer"),
            "Strengths": packet.get("strengths", ""),
            "Growth Areas": packet.get("growth_areas", ""),
            "Recommended Actions": packet.get("recommended_actions", ""),
            "Created": datetime.now().isoformat()
        }


def create_sync_service(service_type: str, **kwargs) -> SyncService:
    """
    Factory function to create sync services.

    Args:
        service_type: "notion" or "airtable"
        **kwargs: Additional configuration parameters

    Returns:
        Configured sync service instance
    """
    if service_type.lower() == "notion":
        return NotionSyncService(**kwargs)
    elif service_type.lower() == "airtable":
        return AirtableSyncService(**kwargs)
    else:
        raise ValueError(f"Unknown sync service type: {service_type}")


# Example usage and testing
if __name__ == "__main__":
    # Test with sample data
    sample_packets = [
        {
            "id": "packet-1",
            "person_name": "Alice Johnson",
            "type": "peer",
            "strengths": "Great communication skills, excellent problem solver",
            "growth_areas": "Could improve time management",
            "recommended_actions": "Take on more leadership roles"
        }
    ]

    # Test Notion sync (would need real credentials)
    notion_sync = NotionSyncService()
    result = notion_sync.sync_feedback_packets(sample_packets)
    print(f"Notion sync result: {result.message}")

    # Test Airtable sync (would need real credentials)
    airtable_sync = AirtableSyncService()
    result = airtable_sync.sync_feedback_packets(sample_packets)
    print(f"Airtable sync result: {result.message}")