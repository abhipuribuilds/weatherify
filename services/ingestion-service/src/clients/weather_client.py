"""Weather API client using OpenWeatherMap."""

from typing import Any

from config import Settings
from clients.base_api_client import ApiClientError, BaseApiClient
from logger import get_logger


logger = get_logger(__name__)


class WeatherApiClient(BaseApiClient):
    """OpenWeatherMap current weather API client.

    Inherits retry logic, error handling, and session management from BaseApiClient.
    """

    def __init__(self, settings: Settings) -> None:
        """Initialize the weather client.

        Args:
            settings: Application configuration.

        Raises:
            ValueError: If WEATHER_API_KEY is not configured.
        """
        if not settings.weather_api_key:
            raise ValueError(
                "WEATHER_API_KEY is required. Copy .env.example to .env and set it."
            )

        super().__init__(timeout_seconds=settings.request_timeout_seconds)
        self.settings = settings

    def make_request(self) -> dict[str, Any]:
        """Fetch current weather data for the configured city.

        Returns:
            The raw API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        logger.info(
            "Fetching weather data",
            extra={"city": self.settings.city, "source": "weather"},
        )

        params = {
            "q": self.settings.city,
            "appid": self.settings.weather_api_key,
            "units": self.settings.units,
        }

        return self.get(self.settings.weather_api_base_url, params=params)

    def fetch_current_weather(self) -> dict[str, Any]:
        """Convenience method for fetching weather (backwards compatibility).

        Returns:
            The raw API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        return self.make_request()
