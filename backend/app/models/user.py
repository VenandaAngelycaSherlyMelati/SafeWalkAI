"""
User Data Models
Pydantic models for user-related data
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """User creation request"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: str
    phone: str
    emergency_contacts: Optional[List[str]] = None


class UserUpdate(BaseModel):
    """User update request"""
    name: Optional[str] = None
    phone: Optional[str] = None
    emergency_contacts: Optional[List[str]] = None


class User(BaseModel):
    """User data model"""
    id: str
    email: EmailStr
    name: str
    phone: str
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    emergency_contacts: Optional[List[str]] = None
    
    class Config:
        from_attributes = True


class UserProfile(BaseModel):
    """User profile for dashboard"""
    id: str
    name: str
    email: EmailStr
    emergency_contacts: List[str] = []
    active_journey: Optional[str] = None
    last_login: Optional[datetime] = None
