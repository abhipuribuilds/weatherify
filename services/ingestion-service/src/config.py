from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Runtime configuration loaded from environment variables.

    Keeping configuration outside the application code makes the service easier
    to run locally, in Docker, and later in CI/CD or orchestration platforms.

    Default city is New Delhi (Weatherify AI focuses on Delhi NCR region).
    Signal ingestion can be controlled via INGEST_* environment variables.
    """

    # Weather signal configuration
    weather_api_key: str
    weather_api_base_url: str
    city: str
    region: str
    units: str

    # AQI signal configuration (optional, future)
    aqi_api_key: str
    aqi_enabled: bool

    # Alerts signal configuration (optional, future)
    alerts_api_key: str
    alerts_enabled: bool

    # Storage and runtime
    raw_data_dir: Path
    request_timeout_seconds: int


def get_settings() -> Settings:
    return Settings(
        # Weather signal
        weather_api_key=os.getenv("WEATHER_API_KEY", ""),
        weather_api_base_url=os.getenv(
            "WEATHER_API_BASE_URL",
            "https://api.openweathermap.org/data/2.5/weather",
        ),
        city=os.getenv("CITY_NAME", "New Delhi"),
        region=os.getenv("REGION", "Delhi NCR"),
        units=os.getenv("WEATHER_UNITS", "metric"),
        # AQI signal (optional, disabled by default)
        aqi_api_key=os.getenv("AQI_API_KEY", ""),
        aqi_enabled=os.getenv("INGEST_AQI", "false").lower() in ("true", "1", "yes"),
        # Alerts signal (optional, disabled by default)
        alerts_api_key=os.getenv("ALERTS_API_KEY", ""),
        alerts_enabled=os.getenv("INGEST_ALERTS", "false").lower() in (
            "true",
            "1",
            "yes",
        ),
        # Storage and runtime
        raw_data_dir=Path(
            os.getenv("RAW_DATA_DIR", str(Path.cwd() / "data" / "raw"))
        ),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "10")),
    )
