"""
Journey Data Models
Pydantic models for journey-related data
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class LocationPoint(BaseModel):
    """GPS location point"""
    latitude: float
    longitude: float
    accuracy: float = 10.0
    timestamp: datetime


class JourneyCreate(BaseModel):
    """Journey creation request"""
    user_id: str
    destination_lat: float
    destination_lng: float
    emergency_contacts: Optional[List[str]] = None
    note: Optional[str] = None


class Journey(BaseModel):
    """Journey data model"""
    id: str
    user_id: str
    status: str  # active, completed, cancelled
    started_at: datetime
    ended_at: Optional[datetime] = None
    
    destination: LocationPoint
    
    locations: List[LocationPoint] = []
    
    risk_events: List[dict] = []
    
    distance_km: Optional[float] = None
    duration_minutes: Optional[int] = None
    
    emergency_triggered: bool = False
    
    class Config:
        from_attributes = True


class JourneyStats(BaseModel):
    """Journey statistics"""
    journey_id: str
    duration_minutes: int
    distance_km: float
    avg_risk_score: float
    max_risk_score: float
    incidents_count: int
    emergency_events: List[dict] = []
