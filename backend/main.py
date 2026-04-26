"""
SafeWalk AI - Main FastAPI Application Entry Point
An AI-powered night walk safety application for women
"""

import logging
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import auth, journey, location, emergency
from app.core.config import settings
from app.core.pipeline import DataPipeline

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global state
app_state: Dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events for FastAPI application
    """
    # Startup: Initialize services
    logger.info("🚀 SafeWalk AI Backend Starting...")
    app_state["pipeline"] = DataPipeline()
    await app_state["pipeline"].initialize()
    logger.info("✅ Data Pipeline initialized")
    
    yield
    
    # Shutdown: Cleanup
    logger.info("🛑 SafeWalk AI Backend Shutting Down...")
    await app_state["pipeline"].cleanup()
    logger.info("✅ Cleanup complete")


# Create FastAPI app
app = FastAPI(
    title="SafeWalk AI Backend",
    description="AI-powered safety companion for women night walkers",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for React Native
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Routes ====================

# Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(journey.router, prefix="/api/journey", tags=["Journey"])
app.include_router(location.router, prefix="/api", tags=["Location"])
app.include_router(emergency.router, prefix="/api/emergency", tags=["Emergency"])


# ==================== Root Endpoints ====================

@app.get("/")
async def root():
    """Root endpoint - API status"""
    return {
        "status": "active",
        "service": "SafeWalk AI Backend",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }


# ==================== Error Handlers ====================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        workers=1 if settings.DEBUG else 4,
        log_level="info"
    )
