import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application configuration loaded from environment variables."""

    TG_BOT_TOKEN: str = os.getenv("TG_BOT_TOKEN", "")
    IG_USERNAME: str = os.getenv("IG_USERNAME", "")
    IG_PASSWORD: str = os.getenv("IG_PASSWORD", "")
    IG_SETTINGS_PATH: str = os.getenv("IG_SETTINGS_PATH", "./ig_settings.json")
    USE_REELS: bool = os.getenv("USE_REELS", "true").lower() in {
        "1",
        "true",
        "yes",
        "y",
    }

    @property
    def ig_settings_path(self) -> Path:
        """Returns the Path object for IG settings file."""
        return Path(self.IG_SETTINGS_PATH)


# Instantiate settings once and reuse across modules
settings = Settings()

# Validate critical configuration
if not settings.TG_BOT_TOKEN:
    raise SystemExit("Environment variable TG_BOT_TOKEN is missing.")
if not settings.IG_USERNAME or not settings.IG_PASSWORD:
    raise SystemExit("Instagram credentials (IG_USERNAME / IG_PASSWORD) are missing.")