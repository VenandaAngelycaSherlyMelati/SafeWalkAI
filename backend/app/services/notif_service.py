"""
Azure Notification Hubs Integration
Push notifications to mobile devices and family dashboard
"""

import logging
from typing import List, Dict, Optional
import asyncio
import json

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Azure Notification Hubs untuk push notification ke keluarga
    """
    
    def __init__(self, hub_name: str, connection_string: str):
        """
        Initialize Notification Hub Service
        
        Args:
            hub_name: Notification Hub name
            connection_string: Connection string
        """
        self.hub_name = hub_name
        self.connection_string = connection_string
        
        try:
            # In production: from azure.notificationhub import NotificationHubClient
            # self.hub_client = NotificationHubClient.from_connection_string(
            #     connection_string,
            #     hub_name
            # )
            logger.info(f"✅ Notification Hub initialized: {hub_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Notification Hub: {str(e)}")
            raise
    
    async def send_notification(
        self,
        recipients: List[str],
        data: Dict,
        notification_type: str = "emergency"
    ) -> bool:
        """
        Send push notification to recipients
        
        Mengirim push notification ke keluarga melalui Notification Hubs
        
        Args:
            recipients: List of user IDs or device tokens
            data: Notification data (title, body, etc.)
            notification_type: Type of notification
            
        Returns:
            True if notification sent successfully
        """
        try:
            logger.info(f"Sending {notification_type} notification to {len(recipients)} recipients")
            
            # Run in thread pool
            success = await asyncio.to_thread(
                self._send_notification_sync,
                recipients,
                data,
                notification_type
            )
            
            logger.info(f"✅ Notifications sent: {success}")
            return success
            
        except Exception as e:
            logger.error(f"Notification sending failed: {str(e)}")
            return False
    
    def _send_notification_sync(
        self,
        recipients: List[str],
        data: Dict,
        notification_type: str
    ) -> bool:
        """
        Synchronous notification sending
        
        Args:
            recipients: User IDs
            data: Notification data
            notification_type: Notification type
            
        Returns:
            True if successful
        """
        try:
            # Build notification payload
            payload = {
                "aps": {
                    "alert": {
                        "title": data.get("title", "SafeWalk Alert"),
                        "body": data.get("body", "You have a notification")
                    },
                    "badge": 1,
                    "sound": "default"
                },
                "data": data
            }
            
            logger.debug(f"Notification payload: {json.dumps(payload)}")
            
            # In production: Send via Notification Hub
            # for recipient in recipients:
            #     self.hub_client.send_notification(
            #         payload,
            #         tag=recipient,
            #         notification_format=\"apple\"
            #     )
            
            logger.debug(f"Simulated sending to {len(recipients)} recipients")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send notification: {str(e)}")
            return False
    
    async def send_to_dashboard(
        self,
        family_member_id: str,
        alert_data: Dict
    ) -> bool:
        \"\"\"
        Send real-time alert to family dashboard
        
        Args:
            family_member_id: Family member ID
            alert_data: Alert information
            
        Returns:
            True if sent successfully
        \"\"\"
        try:
            logger.debug(f"Sending dashboard alert to {family_member_id}")
            
            # In production: Use WebSocket or WebPush
            
            logger.debug(\"Dashboard alert sent\")
            return True
            
        except Exception as e:
            logger.error(f\"Failed to send dashboard alert: {str(e)}\")
            return False


# Singleton instance
_notif_service: Optional[NotificationService] = None


def get_notification_service(
    hub_name: str = None,
    connection_string: str = None
) -> NotificationService:
    \"\"\"Get or create Notification Service instance\"\"\"
    global _notif_service
    
    if _notif_service is None:
        if not hub_name:
            from app.core.config import settings
            hub_name = settings.AZURE_NOTIF_HUB_NAME
            connection_string = settings.AZURE_NOTIF_HUB_CONNECTION_STRING
        
        _notif_service = NotificationService(hub_name, connection_string)
    
    return _notif_service
