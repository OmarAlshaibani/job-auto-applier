from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "Job Auto Applier"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite+aiosqlite:///./job_applier.db"
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    OPENAI_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    AI_PROVIDER: str = "ollama"  # "openai" or "ollama"

    UPLOAD_DIR: str = str(Path(__file__).parent / "uploads")
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    ENCRYPTION_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()

# Generate secrets automatically if not provided via .env
import secrets as _secrets
if not settings.SECRET_KEY:
    settings.SECRET_KEY = _secrets.token_urlsafe(64)
if not settings.ENCRYPTION_KEY:
    settings.ENCRYPTION_KEY = _secrets.token_urlsafe(32)
