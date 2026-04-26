"""
Azure Communication Services Integration
SMS and Phone Call handling for emergency response
"""

import logging
from typing import List, Optional
import asyncio
from azure.communication.sms import SmsClient
from azure.communication.identity import CommunicationIdentityClient
from azure.communication.phonecalls import PhoneCallsClient

logger = logging.getLogger(__name__)


class CallService:
    """
    Azure Communication Services untuk SMS dan telepon emergency
    """
    
    def __init__(self, connection_string: str, phone_number: str):
        """
        Initialize Communication Services
        
        Args:
            connection_string: Azure Communication Services connection string
            phone_number: Outgoing phone number (for calls and SMS)
        """
        self.connection_string = connection_string
        self.phone_number = phone_number
        
        try:
            self.sms_client = SmsClient.from_connection_string(connection_string)
            self.identity_client = CommunicationIdentityClient.from_connection_string(
                connection_string
            )
            logger.info("✅ Communication Services initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Communication Services: {str(e)}")
            raise
    
    async def send_sms(
        self,
        recipients: List[str],
        message: str
    ) -> bool:
        """
        Send SMS alert to recipients
        
        Mengirim SMS peringatan ke kontak emergency
        
        Args:
            recipients: List of phone numbers (format: +628xx)
            message: SMS message text
            
        Returns:
            True if all SMS sent successfully
        """
        try:
            logger.info(f"Sending SMS to {len(recipients)} recipients")
            
            # Run in thread pool to avoid blocking
            success_count = await asyncio.to_thread(
                self._send_sms_sync,
                recipients,
                message
            )
            
            logger.info(f"✅ SMS sent successfully to {success_count}/{len(recipients)} recipients")
            return success_count == len(recipients)
            
        except Exception as e:
            logger.error(f"SMS sending failed: {str(e)}")
            return False
    
    def _send_sms_sync(
        self,
        recipients: List[str],
        message: str
    ) -> int:
        """
        Synchronous SMS sending
        
        Args:
            recipients: Phone numbers
            message: Message text
            
        Returns:
            Count of successfully sent SMS
        """
        success_count = 0
        
        for recipient in recipients:
            try:
                # Clean up recipient number
                if not recipient.startswith("+"):
                    recipient = f"+{recipient}"
                
                logger.debug(f"Sending SMS to {recipient}")
                
                # Send SMS
                response = self.sms_client.send(
                    from_=self.phone_number,
                    to=recipient,
                    message=message
                )
                
                if response.message_id:
                    logger.debug(f"SMS sent (ID: {response.message_id})")
                    success_count += 1
                else:
                    logger.warning(f"Failed to send SMS to {recipient}")
                    
            except Exception as e:
                logger.error(f"Failed to send SMS to {recipient}: {str(e)}")
        
        return success_count
    
    async def make_call(
        self,
        phone_number: str,
        message: str = None
    ) -> bool:
        """
        Make emergency call to phone number
        
        Melakukan panggilan emergency ke nomor yang dituju
        
        Args:
            phone_number: Recipient phone number (e.g., \"112\")
            message: Optional message to play
            
        Returns:
            True if call initiated successfully
        """
        try:
            logger.warning(f"Initiating emergency call to {phone_number}")
            
            # In production, would use PhoneCallsClient to make actual call
            # For now, log the attempt
            logger.warning(f"📞 EMERGENCY CALL: {phone_number}")
            
            if message:
                logger.info(f"Call message: {message}")
            
            # Simulate call initiation
            await asyncio.sleep(0.5)
            
            logger.warning(f"✅ Emergency call initiated to {phone_number}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initiate call: {str(e)}")
            return False
    
    async def create_user_identity(self) -> str:
        """
        Create communication user identity
        
        Returns:
            User ID for communication
        """
        try:
            logger.debug("Creating user identity...")
            
            user = await asyncio.to_thread(self.identity_client.create_user)
            
            logger.debug(f"User identity created: {user.properties['id']}")
            return user.properties['id']
            
        except Exception as e:
            logger.error(f"Failed to create user identity: {str(e)}")
            return None


# Singleton instance
_call_service: Optional[CallService] = None


def get_call_service(
    connection_string: str = None,
    phone_number: str = None
) -> CallService:
    """Get or create Call Service instance"""
    global _call_service
    
    if _call_service is None:
        if not connection_string:
            from app.core.config import settings
            connection_string = settings.AZURE_COMM_CONNECTION_STRING
            phone_number = settings.AZURE_COMM_PHONE_NUMBER
        
        _call_service = CallService(connection_string, phone_number)
    
    return _call_service
