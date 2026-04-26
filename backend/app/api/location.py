"""
Location Tracking API Endpoints
WebSocket-based GPS tracking and real-time location updates
"""

import asyncio
import json
import logging
from typing import Dict, Set
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()

# ==================== Models ====================

class LocationUpdate(BaseModel):
    """Location update data"""
    user_id: str
    latitude: float
    longitude: float
    accuracy: float
    timestamp: datetime


# ==================== WebSocket Connection Manager ====================

class ConnectionManager:
    """Manage WebSocket connections for location tracking"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_locations: Dict[str, Dict] = {}
        self.family_subscriptions: Dict[str, Set[str]] = {}  # user -> family members
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Register new WebSocket connection"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        logger.info(f"✅ WebSocket connected for user {user_id}")
    
    def disconnect(self, user_id: str):
        """Remove WebSocket connection"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        if user_id in self.user_locations:
            del self.user_locations[user_id]
        logger.info(f"❌ WebSocket disconnected for user {user_id}")
    
    async def send_location_to_family(self, user_id: str, location_data: dict):
        """Broadcast location update to family members"""
        if user_id not in self.family_subscriptions:
            return
        
        family_ids = self.family_subscriptions[user_id]
        
        for family_id in family_ids:
            if family_id in self.active_connections:
                try:
                    await self.active_connections[family_id].send_json({
                        "type": "location_update",
                        "user_id": user_id,
                        "data": location_data
                    })
                except Exception as e:
                    logger.error(f"Failed to send location to {family_id}: {str(e)}")
    
    def subscribe_family_member(self, user_id: str, family_member_id: str):
        """Subscribe family member to user location updates"""
        if user_id not in self.family_subscriptions:
            self.family_subscriptions[user_id] = set()
        self.family_subscriptions[user_id].add(family_member_id)
        logger.info(f"Family member {family_member_id} subscribed to {user_id} location")


# Global connection manager
manager = ConnectionManager()


# ==================== WebSocket Endpoint ====================

@router.websocket("/ws/location/{user_id}")
async def websocket_location_tracker(websocket: WebSocket, user_id: str):
    """
    WebSocket endpoint for real-time GPS tracking
    
    Client sends location updates every ~1 second
    Server stores in Cosmos DB and forwards to family members
    
    Args:
        websocket: WebSocket connection
        user_id: User identifier
    """
    await manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive GPS coordinates from mobile client
            data = await websocket.receive_json()
            
            logger.debug(f"📍 Location update from {user_id}: {data}")
            
            # Parse location data
            try:
                location = LocationUpdate(
                    user_id=user_id,
                    latitude=data.get("latitude"),
                    longitude=data.get("longitude"),
                    accuracy=data.get("accuracy", 10.0),
                    timestamp=datetime.utcnow()
                )
            except Exception as e:
                logger.warning(f"Invalid location data: {str(e)}")
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid location data"
                })
                continue
            
            # Store location
            location_data = {
                "user_id": location.user_id,
                "latitude": location.latitude,
                "longitude": location.longitude,
                "accuracy": location.accuracy,
                "timestamp": location.timestamp.isoformat()
            }
            manager.user_locations[user_id] = location_data
            
            # TODO: Save to Cosmos DB
            # await db_service.save_location(location_data)
            
            # Forward to family dashboard
            await manager.send_location_to_family(user_id, location_data)
            
            # Send acknowledgment
            await websocket.send_json({
                "type": "ack",
                "status": "ok",
                "timestamp": datetime.utcnow().isoformat()
            })
            
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        logger.info(f"User {user_id} disconnected from location tracking")
    except Exception as e:
        logger.error(f"WebSocket error for {user_id}: {str(e)}")
        manager.disconnect(user_id)


# ==================== REST Endpoints ====================

@router.get("/location/{user_id}")
async def get_current_location(user_id: str):
    """
    Get current location of user
    
    Args:
        user_id: User identifier
        
    Returns:
        Latest GPS coordinates
    """
    if user_id in manager.user_locations:
        return {
            "status": "success",
            "location": manager.user_locations[user_id]
        }
    else:
        return {
            "status": "no_location",
            "message": "User location not available"
        }


@router.post("/location/subscribe")
async def subscribe_to_location(user_id: str, family_member_id: str):
    """
    Subscribe family member to user's location updates
    
    Args:
        user_id: User to track
        family_member_id: Family member receiving updates
        
    Returns:
        Subscription confirmation
    """
    manager.subscribe_family_member(user_id, family_member_id)
    
    return {
        "status": "subscribed",
        "user_id": user_id,
        "family_member": family_member_id
    }


@router.post("/location/unsubscribe")
async def unsubscribe_from_location(user_id: str, family_member_id: str):
    """
    Unsubscribe family member from location updates
    
    Args:
        user_id: User to stop tracking
        family_member_id: Family member to unsubscribe
        
    Returns:
        Unsubscription confirmation
    """
    if user_id in manager.family_subscriptions:
        manager.family_subscriptions[user_id].discard(family_member_id)
        logger.info(f"Family member {family_member_id} unsubscribed from {user_id}")
    
    return {
        "status": "unsubscribed",
        "user_id": user_id,
        "family_member": family_member_id
    }


@router.get("/location/history/{user_id}")
async def get_location_history(user_id: str, limit: int = 100):
    """
    Get location history for a user
    
    Args:
        user_id: User identifier
        limit: Max records to return
        
    Returns:
        List of past GPS coordinates
    """
    try:
        # TODO: Fetch from Cosmos DB
        
        return {
            "user_id": user_id,
            "locations": [],
            "total": 0
        }
        
    except Exception as e:
        logger.error(f"Failed to fetch location history: {str(e)}")
        return {
            "status": "error",
            "message": "Failed to fetch history"
        }
