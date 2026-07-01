from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "TravelGenie"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    GOOGLE_API_KEY: str = Field(default="", description="Google Gemini API key")
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", description="Application secret key")

    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:8501", "http://localhost:8000"]
    )

    RATE_LIMIT_PER_MINUTE: int = 60
    LOG_LEVEL: str = "INFO"

    EXCHANGERATE_API_KEY: str = Field(default="", description="ExchangeRate API key (free)")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
