import dotenv
import os
from pathlib import Path

dotenv.load_dotenv(Path(__file__).parent.parent / '.env')

class Settings:
    POLL_INTERVAL: float = float(os.getenv("POLL_INTERVAL", "3"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "2"))


settings = Settings()