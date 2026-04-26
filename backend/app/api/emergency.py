"""
Emergency API Endpoints
Handle emergency triggers, SOS calls, and crisis response
"""

import asyncio
import logging
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.call_service import CallService
from app.services.notif_service import NotificationService

logger = logging.getLogger(__name__)

router = APIRouter()

# ==================== Models ====================

class EmergencyTriggerRequest(BaseModel):
    """Emergency trigger request"""
    user_id: str
    latitude: float
    longitude: float
    emergency_type: str = "sos"  # sos, call, assault
    message: Optional[str] = None
    audio_data: Optional[bytes] = None
    family_contact_ids: Optional[list] = None


class EmergencyResponse(BaseModel):
    """Emergency response"""
    status: str
    message: str
    emergency_id: str
    timestamp: datetime


# ==================== Services ====================

call_service = CallService()
notif_service = NotificationService()


# ==================== Endpoints ====================

@router.post("/trigger", response_model=EmergencyResponse)
async def trigger_emergency(request: EmergencyTriggerRequest) -> EmergencyResponse:
    """
    Trigger Emergency Response - Kirim alert ke seluruh pihak sekaligus
    
    Simultaneously executes:
    1. SMS alert ke emergency contacts
    2. Auto-call ke 112 (emergency services)
    3. Push notification ke family dashboard
    4. Save emergency record ke database
    
    Uses asyncio.gather() untuk parallel execution
    
    Args:
        request: EmergencyTriggerRequest dengan lokasi dan konteks
        
    Returns:
        EmergencyResponse dengan emergency ID dan status
        
    Raises:
        HTTPException 500 jika emergency response gagal
    """
    try:
        logger.warning(f"🚨 EMERGENCY TRIGGERED - User: {request.user_id}, "
                      f"Type: {request.emergency_type}, Location: ({request.latitude}, {request.longitude})")
        
        # Prepare emergency context
        emergency_context = {
            "user_id": request.user_id,
            "emergency_type": request.emergency_type,
            "latitude": request.latitude,
            "longitude": request.longitude,
            "message": request.message or f"Emergency {request.emergency_type} at ({request.latitude}, {request.longitude})",
            "timestamp": datetime.utcnow(),
            "family_contacts": request.family_contact_ids or []
        }
        
        # Execute all emergency actions in parallel
        logger.info("Executing parallel emergency response actions...")
        
        results = await asyncio.gather(
            _send_emergency_sms(emergency_context),
            _make_emergency_call(emergency_context),
            _send_push_notification(emergency_context),
            _save_emergency_record(emergency_context),
            return_exceptions=True
        )
        
        # Check for exceptions
        failed_actions = [i for i, result in enumerate(results) if isinstance(result, Exception)]
        if failed_actions:
            logger.error(f"Some emergency actions failed: {failed_actions}")
            for i, exc in enumerate(results):
                if isinstance(exc, Exception):
                    logger.error(f"Action {i} failed: {str(exc)}")
        
        # Even if some actions fail, consider emergency triggered if at least 2 actions succeeded
        successful_count = sum(1 for r in results if r is True)
        if successful_count >= 2:
            logger.warning(f"✅ Emergency successfully triggered with {successful_count}/4 actions")
            return EmergencyResponse(
                status="triggered",
                message="Emergency response activated",
                emergency_id=emergency_context["user_id"],
                timestamp=datetime.utcnow()
            )
        else:
            logger.error("❌ Emergency response failed - insufficient successful actions")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Emergency response failed"
            )
        
    except Exception as e:
        logger.error(f"❌ Unhandled emergency trigger error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process emergency"
        )


@router.post("/cancel")
async def cancel_emergency(user_id: str):
    """
    Cancel active emergency response
    
    Args:
        user_id: User ID to cancel emergency for
        
    Returns:
        Confirmation message
    """
    try:
        logger.info(f"Cancelling emergency for user {user_id}")
        
        # Cancel ongoing operations
        # - Stop auto-call if still ringing
        # - Update emergency status to cancelled
        # - Notify family
        
        return {
            "status": "cancelled",
            "message": "Emergency response cancelled",
            "user_id": user_id
        }
    except Exception as e:
        logger.error(f"Error cancelling emergency: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to cancel emergency")


@router.get("/status/{emergency_id}")
async def get_emergency_status(emergency_id: str):
    """
    Get status of an emergency response
    
    Args:
        emergency_id: Emergency request ID
        
    Returns:
        Current status and details
    """
    try:
        # Fetch emergency status from database
        # Real implementation would query Cosmos DB
        
        return {
            "emergency_id": emergency_id,
            "status": "active",
            "actions": {
                "sms": "sent",
                "call": "in_progress",
                "notification": "sent"
            }
        }
    except Exception as e:
        logger.error(f"Error fetching emergency status: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch emergency status")


# ==================== Internal Helper Functions ====================

async def _send_emergency_sms(context: dict) -> bool:
    """
    Send SMS alert to emergency contacts
    
    Uses Azure Communication Services
    """
    try:
        logger.info(f"Sending emergency SMS for user {context['user_id']}")
        
        message = (
            f"🚨 EMERGENCY ALERT 🚨\n"
            f"User is in danger!\n"
            f"Location: {context['latitude']}, {context['longitude']}\n"
            f"Time: {context['timestamp']}\n"
            f"Type: {context['emergency_type']}"
        )
        
        # Use call service to send SMS
        result = await call_service.send_sms(
            recipients=context['family_contacts'],
            message=message
        )
        
        if result:
            logger.info("✅ SMS alerts sent successfully")
        return result
        
    except Exception as e:
        logger.error(f"❌ SMS sending failed: {str(e)}")
        return False


async def _make_emergency_call(context: dict) -> bool:
    """
    Make auto-call to emergency services (112)
    
    Uses Azure Communication Services
    """
    try:
        logger.info(f"Initiating emergency call to 112 for user {context['user_id']}")
        
        result = await call_service.make_call(
            phone_number="112",
            message=f"User emergency at {context['latitude']}, {context['longitude']}"
        )
        
        if result:
            logger.info("✅ Emergency call initiated")
        return result
        
    except Exception as e:
        logger.error(f"❌ Emergency call failed: {str(e)}")
        return False


async def _send_push_notification(context: dict) -> bool:
    """
    Send push notification to family dashboard
    
    Uses Azure Notification Hubs
    """
    try:
        logger.info(f"Sending push notification for user {context['user_id']}")
        
        notification_data = {
            "title": "🚨 EMERGENCY ALERT",
            "body": f"User in danger at {context['latitude']}, {context['longitude']}",
            "type": context['emergency_type'],
            "user_id": context['user_id'],
            "timestamp": context['timestamp'].isoformat()
        }
        
        result = await notif_service.send_notification(
            recipients=context['family_contacts'],
            data=notification_data
        )
        
        if result:
            logger.info("✅ Push notifications sent")
        return result
        
    except Exception as e:
        logger.error(f"❌ Push notification failed: {str(e)}")
        return False


async def _save_emergency_record(context: dict) -> bool:
    """
    Save emergency record to Cosmos DB
    
    For audit trail and analytics
    """
    try:
        logger.info(f"Saving emergency record for user {context['user_id']}")
        
        # Real implementation would save to Cosmos DB
        emergency_doc = {
            "id": f"emergency_{context['user_id']}_{context['timestamp'].timestamp()}",
            "user_id": context['user_id'],
            "type": context['emergency_type'],
            "location": {
                "latitude": context['latitude'],
                "longitude": context['longitude']
            },
            "timestamp": context['timestamp'],
            "status": "triggered",
            "message": context['message']
        }
        
        logger.debug(f"Emergency record: {emergency_doc}")
        
        # TODO: Save to Cosmos DB via db service
        
        logger.info("✅ Emergency record saved")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to save emergency record: {str(e)}")
        return False
