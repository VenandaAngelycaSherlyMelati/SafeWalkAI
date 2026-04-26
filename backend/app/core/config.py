"""
Application Configuration Module
Loads environment variables and provides app settings
"""

from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # ==================== Environment ====================
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:19006",
        "http://localhost:8081",
    ]
    
    # ==================== JWT ====================
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # ==================== Azure Credentials ====================
    AZURE_SUBSCRIPTION_ID: str = ""
    AZURE_TENANT_ID: str = ""
    AZURE_CLIENT_ID: str = ""
    AZURE_CLIENT_SECRET: str = ""
    
    # ==================== Azure AI Services ====================
    AZURE_SPEECH_KEY: str
    AZURE_SPEECH_REGION: str = "southeastasia"
    
    AZURE_VISION_KEY: str = ""
    AZURE_VISION_ENDPOINT: str = ""
    
    AZURE_OPENAI_KEY: str
    AZURE_OPENAI_ENDPOINT: str
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "gpt-4o"
    
    AZURE_MAPS_KEY: str = ""
    
    # ==================== Azure Databases ====================
    AZURE_COSMOS_CONNECTION_STRING: str
    AZURE_COSMOS_DATABASE: str = "safewalk_db"
    AZURE_COSMOS_CONTAINER_JOURNEYS: str = "journeys"
    AZURE_COSMOS_CONTAINER_LOCATIONS: str = "locations"
    AZURE_COSMOS_CONTAINER_USERS: str = "users"
    
    AZURE_SQL_CONNECTION_STRING: str = ""
    
    # ==================== Azure Communication ====================
    AZURE_COMM_CONNECTION_STRING: str = ""
    AZURE_COMM_PHONE_NUMBER: str = ""
    
    # ==================== Azure Notifications ====================
    AZURE_NOTIF_HUB_NAME: str = ""
    AZURE_NOTIF_HUB_CONNECTION_STRING: str = ""
    
    # ==================== Risk Engine ====================
    DANGER_THRESHOLD: float = 0.72
    WARNING_THRESHOLD: float = 0.50
    
    # ==================== Picovoice ====================
    PICOVOICE_ACCESS_KEY: str = ""
    PORCUPINE_MODEL_PATH: str = "./models/porcupine_model"
    
    # ==================== Business Logic ====================
    EMERGENCY_SMS_RECIPIENTS: str = "62812345678,62887654321"
    EMERGENCY_CALL_NUMBER: str = "112"
    RESPONSE_TIMEOUT_SECONDS: int = 30
    
    # ==================== Logging ====================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
