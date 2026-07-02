from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    adzuna_app_id: str = os.getenv("ADZUNA_APP_ID", "")
    adzuna_app_key: str = os.getenv("ADZUNA_APP_KEY", "")
    adzuna_country: str = os.getenv("ADZUNA_COUNTRY", "au")
    target_location: str = os.getenv("TARGET_LOCATION", "Sydney")
    target_country: str = os.getenv("TARGET_COUNTRY", "Australia")
    min_match_score: int = int(os.getenv("MIN_MATCH_SCORE", "65"))

settings = Settings()
