"""Severe Weather Alerts API client.

FUTURE: Implement actual alerts ingestion for thunderstorms, rainfall, heatwaves, etc.
For now, this is a placeholder showing the expected interface.
"""

from typing import Any

from clients.base_api_client import ApiClientError, BaseApiClient
from logger import get_logger


logger = get_logger(__name__)


class AlertsApiClient(BaseApiClient):
    """Severe Weather Alerts API client (placeholder).

    Future implementation will support:
    - Thunderstorm alerts (WeatherAPI, OpenWeatherMap)
    - Rainfall intensity alerts
    - Heatwave warnings
    - Regional alert aggregation

    Inherits retry logic, error handling, and session management from BaseApiClient.
    """

    def __init__(self, api_key: str = "", timeout_seconds: int = 10) -> None:
        """Initialize the alerts client.

        Args:
            api_key: API key for the alerts provider.
            timeout_seconds: HTTP request timeout in seconds.
        """
        super().__init__(timeout_seconds=timeout_seconds)
        self.api_key = api_key
        self.base_url = "https://api.weatherapi.com/v1/alerts.json"

    def make_request(self) -> dict[str, Any]:
        """Fetch severe weather alerts for the configured location.

        PLACEHOLDER: Returns empty dict until real implementation is added.

        Returns:
            The alerts API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        logger.info(
            "Alerts ingestion not yet implemented", extra={"source": "alerts"}
        )
        return {}

    def fetch_alerts(self, latitude: float, longitude: float) -> dict[str, Any]:
        """Fetch active weather alerts for a geographic location.

        Includes:
        - Thunderstorm warnings
        - Rainfall intensity alerts
        - Heatwave conditions

        Args:
            latitude: Geographic latitude.
            longitude: Geographic longitude.

        Returns:
            The alerts API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        logger.info(
            "Fetching weather alerts",
            extra={"latitude": latitude, "longitude": longitude, "source": "alerts"},
        )

        if not self.api_key:
            logger.warning("Alerts API key not configured, skipping alerts ingestion")
            return {}

        return self.make_request()
