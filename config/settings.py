"""
Application settings and configuration management.
Uses Pydantic Settings for environment variable management.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Gemini API Configuration
    gemini_api_key: str

    # Database Configuration
    database_url: str = "sqlite:///./cooking_app.db"

    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # Application Settings
    environment: str = "development"
    log_level: str = "INFO"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Streamlit Configuration
    streamlit_port: int = 8501

    # File Upload Limits
    max_upload_size_mb: int = 10

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses LRU cache to avoid re-reading .env file on every call.
    """
    return Settings()


# Convenience function for common use
def get_api_key() -> str:
    """Get Gemini API key from settings."""
    return get_settings().gemini_api_key


def get_database_url() -> str:
    """Get database URL from settings."""
    return get_settings().database_url


def is_production() -> bool:
    """Check if running in production environment."""
    return get_settings().environment.lower() == "production"


def is_development() -> bool:
    """Check if running in development environment."""
    return get_settings().environment.lower() == "development"
