"""
Central application configuration.
Reads from environment variables / .env file, with sane local-dev defaults.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    # General
    APP_NAME: str = "MarineGuard AI"
    ENV: str = os.getenv("ENV", "development")
    DEBUG: bool = True

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production-please")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h

    # Database - defaults to local SQLite for zero-config dev; swap DATABASE_URL
    # to a Postgres URI (e.g. postgresql://user:pass@localhost:5432/marineguard)
    # for production, no code changes required since SQLAlchemy handles both.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./marineguard.db")

    # Storage
    STORAGE_DIR: str = os.getenv("STORAGE_DIR", "./storage")
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./storage/uploads")
    PROCESSED_DIR: str = os.getenv("PROCESSED_DIR", "./storage/processed")
    REPORTS_DIR: str = os.getenv("REPORTS_DIR", "./storage/reports")
    MAX_UPLOAD_SIZE_MB: int = 500

    # AWS S3 (optional - falls back to local storage if not configured)
    USE_S3: bool = os.getenv("USE_S3", "false").lower() == "true"
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    AWS_BUCKET_NAME: str = os.getenv("AWS_BUCKET_NAME", "")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")

    # AI Model
    MODEL_PATH: str = os.getenv("MODEL_PATH", "./models_weights/vision_transfomer.pt")
    DEFAULT_CONFIDENCE: float = 0.25
    DEFAULT_IOU: float = 0.45
    DEVICE: str = os.getenv("DEVICE", "cpu")  # "cpu" or "cuda"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # Redis / Celery (optional async processing - falls back to sync if unavailable)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    USE_CELERY: bool = os.getenv("USE_CELERY", "false").lower() == "true"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

# Ensure storage directories exist on import
for d in [settings.STORAGE_DIR, settings.UPLOAD_DIR, settings.PROCESSED_DIR, settings.REPORTS_DIR]:
    os.makedirs(d, exist_ok=True)
