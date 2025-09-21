"""Application settings and configuration."""

import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    """Application settings."""

    # Temporal settings
    temporal_address: str = "localhost:7233"
    task_queue: str = "video-analysis-queue"

    # Gemini settings
    gemini_model: str = "gemini-2.5-flash"

    # Workflow settings
    upload_timeout_minutes: int = 5
    analysis_timeout_minutes: int = 10
    max_retry_attempts: int = 3

    # Environment
    environment: str = os.getenv("ENVIRONMENT", "development")

    class Config:
        """Pydantic config."""

        env_file = ".env"
