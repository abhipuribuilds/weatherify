import json
from datetime import datetime, timezone
from pathlib import Path

from clients.weather_client import WeatherApiClient
from clients.aqi_client import AqiApiClient
from clients.alerts_client import AlertsApiClient
from config import get_settings
from logger import get_logger
from utils import add_metadata, save_raw_payload


logger = get_logger(__name__)


def run() -> None:
    """Main ingestion workflow.

    Ingest multiple environmental signals (weather, AQI, alerts) based on configuration.
    Add rich metadata and organize by signal type in data/raw/.
    """
    settings = get_settings()

    try:
        logger.info(
            "Starting Weatherify AI ingestion",
            extra={"city": settings.city, "region": settings.region},
        )

        # Weather ingestion (always enabled)
        if not settings.weather_api_key:
            raise ValueError(
                "WEATHER_API_KEY is required. Copy .env.example to .env and set it."
            )

        logger.info("Ingesting weather data", extra={"source": "weather"})
        weather_client = WeatherApiClient(settings)
        weather_payload = weather_client.fetch_current_weather()
        weather_enriched = add_metadata(
            weather_payload,
            city=settings.city,
            source="weather",
            event_type="current_observation",
            region=settings.region,
        )
        weather_path = save_raw_payload(
            weather_enriched,
            settings.raw_data_dir,
            settings.city,
            source="weather",
            event_type="current_observation",
        )
        logger.info("Saved weather data", extra={"file": str(weather_path)})

        # AQI ingestion (optional, if enabled)
        if settings.aqi_enabled:
            logger.info("Ingesting AQI data", extra={"source": "aqi"})
            aqi_client = AqiApiClient(settings.aqi_api_key, settings.request_timeout_seconds)
            aqi_payload = aqi_client.fetch_aqi(
                latitude=28.7041,  # New Delhi default
                longitude=77.1025,
            )
            if aqi_payload:
                aqi_enriched = add_metadata(
                    aqi_payload,
                    city=settings.city,
                    source="aqi",
                    event_type="aqi_reading",
                    region=settings.region,
                )
                aqi_path = save_raw_payload(
                    aqi_enriched,
                    settings.raw_data_dir,
                    settings.city,
                    source="aqi",
                    event_type="aqi_reading",
                )
                logger.info("Saved AQI data", extra={"file": str(aqi_path)})

        # Alerts ingestion (optional, if enabled)
        if settings.alerts_enabled:
            logger.info("Ingesting weather alerts", extra={"source": "alerts"})
            alerts_client = AlertsApiClient(
                settings.alerts_api_key, settings.request_timeout_seconds
            )
            alerts_payload = alerts_client.fetch_alerts(
                latitude=28.7041,  # New Delhi default
                longitude=77.1025,
            )
            if alerts_payload:
                alerts_enriched = add_metadata(
                    alerts_payload,
                    city=settings.city,
                    source="alerts",
                    event_type="severe_weather_alert",
                    region=settings.region,
                )
                alerts_path = save_raw_payload(
                    alerts_enriched,
                    settings.raw_data_dir,
                    settings.city,
                    source="alerts",
                    event_type="severe_weather_alert",
                )
                logger.info("Saved alerts data", extra={"file": str(alerts_path)})

        logger.info("Weatherify AI ingestion completed successfully")

    except ValueError as error:
        logger.error("Configuration error: %s", error)
        raise SystemExit(1) from error
    except Exception as error:
        logger.error("Ingestion failed: %s", error)
        raise SystemExit(1) from error


if __name__ == "__main__":
    run()
