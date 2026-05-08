"""
Connect Activity & Feedback Intelligence Agent - Notification Service
Supports Slack and Microsoft Teams outbound notifications
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import requests
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class NotificationConfig:
    """Configuration for notification services"""
    slack_webhook_url: Optional[str] = None
    slack_bot_token: Optional[str] = None
    slack_channel: Optional[str] = None
    teams_webhook_url: Optional[str] = None

    @classmethod
    def from_env(cls) -> 'NotificationConfig':
        """Load configuration from environment variables"""
        return cls(
            slack_webhook_url=os.getenv('SLACK_WEBHOOK_URL'),
            slack_bot_token=os.getenv('SLACK_BOT_TOKEN'),
            slack_channel=os.getenv('SLACK_CHANNEL', '#general'),
            teams_webhook_url=os.getenv('TEAMS_WEBHOOK_URL')
        )

class NotificationService:
    """Service for sending notifications to Slack and Microsoft Teams"""

    def __init__(self, config: Optional[NotificationConfig] = None):
        self.config = config or NotificationConfig.from_env()
        self.session = requests.Session()
        self.session.timeout = 10  # 10 second timeout

    def _send_slack_webhook(self, message: str, blocks: Optional[List[Dict]] = None) -> bool:
        """Send message via Slack Incoming Webhook"""
        if not self.config.slack_webhook_url:
            logger.warning("Slack webhook URL not configured")
            return False

        payload = {"text": message}
        if blocks:
            payload["blocks"] = blocks

        try:
            response = self.session.post(
                self.config.slack_webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            logger.info("Slack webhook notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Slack webhook: {e}")
            return False

    def _send_slack_bot(self, message: str, blocks: Optional[List[Dict]] = None) -> bool:
        """Send message via Slack Bot Token"""
        if not self.config.slack_bot_token or not self.config.slack_channel:
            logger.warning("Slack bot token or channel not configured")
            return False

        payload = {
            "channel": self.config.slack_channel,
            "text": message
        }
        if blocks:
            payload["blocks"] = blocks

        try:
            response = self.session.post(
                "https://slack.com/api/chat.postMessage",
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.config.slack_bot_token}"
                }
            )
            response.raise_for_status()
            result = response.json()
            if not result.get("ok"):
                logger.error(f"Slack API error: {result.get('error')}")
                return False
            logger.info("Slack bot notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Slack bot message: {e}")
            return False

    def _send_teams_webhook(self, message: str, title: Optional[str] = None) -> bool:
        """Send message via Microsoft Teams Webhook"""
        if not self.config.teams_webhook_url:
            logger.warning("Teams webhook URL not configured")
            return False

        payload = {
            "@type": "MessageCard",
            "@context": "http://schema.org/extensions",
            "summary": title or "Connect Agent Notification",
            "title": title or "Connect Agent Notification",
            "text": message
        }

        try:
            response = self.session.post(
                self.config.teams_webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            logger.info("Teams webhook notification sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to send Teams webhook: {e}")
            return False

    def send_feedback_notification(self, feedback_data: Dict[str, Any]) -> Dict[str, bool]:
        """Send feedback notification to all configured services"""
        person = feedback_data.get('person', 'Unknown')
        time_range = feedback_data.get('time_range', 'Unknown period')

        # Create rich message
        title = f"📋 New Feedback Generated - {person}"
        message = f"""
*Feedback Generated for {person}*

*Time Period:* {time_range}
*Strengths:* {len(feedback_data.get('strengths', []))} items
*Growth Opportunities:* {len(feedback_data.get('growth_opportunities', []))} items
*Example Behaviors:* {len(feedback_data.get('example_behaviors', []))} items

*Recommended Text:*
{feedback_data.get('recommended_feedback_text', 'N/A')[:200]}...
        """.strip()

        # Slack blocks for rich formatting
        slack_blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"📋 New Feedback Generated - {person}"
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Time Period:*\n{time_range}"},
                    {"type": "mrkdwn", "text": f"*Strengths:*\n{len(feedback_data.get('strengths', []))} items"},
                    {"type": "mrkdwn", "text": f"*Growth Areas:*\n{len(feedback_data.get('growth_opportunities', []))} items"},
                    {"type": "mrkdwn", "text": f"*Examples:*\n{len(feedback_data.get('example_behaviors', []))} items"}
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Recommended Feedback:*\n{feedback_data.get('recommended_feedback_text', 'N/A')[:300]}..."
                }
            }
        ]

        results = {}

        # Send to Slack (try both methods)
        if self.config.slack_webhook_url:
            results['slack_webhook'] = self._send_slack_webhook(message, slack_blocks)
        if self.config.slack_bot_token:
            results['slack_bot'] = self._send_slack_bot(message, slack_blocks)

        # Send to Teams
        if self.config.teams_webhook_url:
            results['teams'] = self._send_teams_webhook(message, title)

        return results

    def send_batch_completion_notification(self, batch_info: Dict[str, Any]) -> Dict[str, bool]:
        """Send batch processing completion notification"""
        processed_count = batch_info.get('processed_count', 0)
        total_count = batch_info.get('total_count', 0)
        output_dir = batch_info.get('output_dir', 'Unknown')

        title = f"🔄 Batch Processing Complete"
        message = f"""
*Batch Processing Complete*

*Files Processed:* {processed_count}/{total_count}
*Output Directory:* {output_dir}
*Status:* ✅ Complete

All feedback packets have been generated and saved.
        """.strip()

        slack_blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "🔄 Batch Processing Complete"
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Files Processed:*\n{processed_count}/{total_count}"},
                    {"type": "mrkdwn", "text": f"*Output Directory:*\n{output_dir}"},
                    {"type": "mrkdwn", "text": f"*Status:*\n✅ Complete"}
                ]
            }
        ]

        results = {}

        if self.config.slack_webhook_url:
            results['slack_webhook'] = self._send_slack_webhook(message, slack_blocks)
        if self.config.slack_bot_token:
            results['slack_bot'] = self._send_slack_bot(message, slack_blocks)
        if self.config.teams_webhook_url:
            results['teams'] = self._send_teams_webhook(message, title)

        return results

    def send_custom_notification(self, message: str, title: Optional[str] = None) -> Dict[str, bool]:
        """Send custom notification message"""
        title = title or "Connect Agent Notification"

        results = {}

        slack_blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": message
                }
            }
        ]

        if self.config.slack_webhook_url:
            results['slack_webhook'] = self._send_slack_webhook(message, slack_blocks)
        if self.config.slack_bot_token:
            results['slack_bot'] = self._send_slack_bot(message, slack_blocks)
        if self.config.teams_webhook_url:
            results['teams'] = self._send_teams_webhook(message, title)

        return results

    def test_notifications(self) -> Dict[str, bool]:
        """Test all configured notification channels"""
        test_message = "🧪 Connect Agent - Notification Test\n\nThis is a test message to verify notification setup."
        test_title = "Connect Agent - Notification Test"

        return self.send_custom_notification(test_message, test_title)

# Convenience functions
def notify_feedback(feedback_data: Dict[str, Any]) -> Dict[str, bool]:
    """Convenience function to send feedback notification"""
    service = NotificationService()
    return service.send_feedback_notification(feedback_data)

def notify_batch_complete(batch_info: Dict[str, Any]) -> Dict[str, bool]:
    """Convenience function to send batch completion notification"""
    service = NotificationService()
    return service.send_batch_completion_notification(batch_info)

def notify_custom(message: str, title: Optional[str] = None) -> Dict[str, bool]:
    """Convenience function to send custom notification"""
    service = NotificationService()
    return service.send_custom_notification(message, title)

def test_notifications() -> Dict[str, bool]:
    """Test all notification channels"""
    service = NotificationService()
    return service.test_notifications()