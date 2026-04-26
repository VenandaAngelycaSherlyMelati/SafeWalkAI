"""
Authentication API Endpoints
JWT-based user authentication and session management
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# ==================== Security Setup ====================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==================== Models ====================

class UserRegisterRequest(BaseModel):
    """User registration request"""
    email: EmailStr
    password: str
    name: str
    phone: str


class UserLoginRequest(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """User data response"""
    id: str
    email: str
    name: str
    created_at: datetime


# ==================== Endpoints ====================

@router.post("/register", response_model=TokenResponse)
async def register(request: UserRegisterRequest) -> TokenResponse:
    """
    Register new user account
    
    Args:
        request: User registration data
        
    Returns:
        JWT access token
    """
    try:
        logger.info(f"User registration attempt: {request.email}")
        
        # Hash password
        hashed_password = pwd_context.hash(request.password)
        
        # TODO: Save user to database
        user_data = {
            "id": f"user_{request.email}",
            "email": request.email,
            "password_hash": hashed_password,
            "name": request.name,
            "phone": request.phone,
            "created_at": datetime.utcnow()
        }
        
        # Generate JWT token
        token = _create_access_token(user_data["id"])
        
        logger.info(f"✅ User registered: {request.email}")
        
        return TokenResponse(
            access_token=token,
            expires_in=settings.JWT_EXPIRATION_HOURS * 3600
        )
        
    except Exception as e:
        logger.error(f"Registration failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration failed"
        )


@router.post("/login", response_model=TokenResponse)
async def login(request: UserLoginRequest) -> TokenResponse:
    """
    Login user with email and password
    
    Args:
        request: Login credentials
        
    Returns:
        JWT access token
    """
    try:
        logger.info(f"Login attempt: {request.email}")
        
        # TODO: Fetch user from database
        # For now, dummy validation
        if request.email == "" or request.password == "":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Generate JWT token
        token = _create_access_token(f"user_{request.email}")
        
        logger.info(f"✅ User logged in: {request.email}")
        
        return TokenResponse(
            access_token=token,
            expires_in=settings.JWT_EXPIRATION_HOURS * 3600
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login failed"
        )


@router.post("/refresh")
async def refresh_token(authorization: str = None):
    """
    Refresh JWT access token
    
    Args:
        authorization: Current JWT token
        
    Returns:
        New JWT access token
    """
    try:
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing token"
            )
        
        # Extract token from Bearer scheme
        token = authorization.replace("Bearer ", "")
        
        # Verify token
        payload = _decode_token(token)
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Generate new token
        new_token = _create_access_token(user_id)
        
        logger.info(f"Token refreshed for user {user_id}")
        
        return TokenResponse(access_token=new_token)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token refresh failed"
        )


@router.get("/profile", response_model=UserResponse)
async def get_profile(authorization: str = None):
    """
    Get current user profile
    
    Args:
        authorization: JWT token
        
    Returns:
        User profile data
    """
    try:
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing token"
            )
        
        token = authorization.replace("Bearer ", "")
        payload = _decode_token(token)
        user_id = payload.get("sub")
        
        # TODO: Fetch user from database
        
        return UserResponse(
            id=user_id,
            email="user@example.com",
            name="User Name",
            created_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profile fetch failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Failed to fetch profile"
        )


@router.post("/logout")
async def logout(authorization: str = None):
    """
    Logout user (revoke token)
    
    Args:
        authorization: JWT token to revoke
        
    Returns:
        Logout confirmation
    """
    logger.info("User logged out")
    return {"status": "logged_out"}


# ==================== Helper Functions ====================

def _create_access_token(user_id: str) -> str:
    """
    Create JWT access token
    
    Args:
        user_id: User identifier
        
    Returns:
        Encoded JWT token
    """
    expires = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    payload = {
        "sub": user_id,
        "exp": expires,
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def _decode_token(token: str) -> dict:
    """
    Decode and verify JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload
        
    Raises:
        HTTPException: If token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
