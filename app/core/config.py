import os
from pathlib import Path

import dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
dotenv.load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", "5432"))
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "tasks")

    POLL_INTERVAL: float = float(os.getenv("POLL_INTERVAL", "3"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    STALE_TASK_TIMEOUT: int = int(os.getenv("STALE_TASK_TIMEOUT", "300"))
    RETRY_BACKOFF_BASE: int = int(os.getenv("RETRY_BACKOFF_BASE", "5"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    WORKER_CONCURRENCY: int = int(os.getenv("WORKER_CONCURRENCY", "10"))


settings = Settings()
