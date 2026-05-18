"""Air Quality Index (AQI) API client.

FUTURE: Implement actual AQI ingestion from OpenWeatherMap, IQAir, or similar APIs.
For now, this is a placeholder showing the expected interface.
"""

from typing import Any

from clients.base_api_client import ApiClientError, BaseApiClient
from logger import get_logger


logger = get_logger(__name__)


class AqiApiClient(BaseApiClient):
    """Air Quality Index API client (placeholder).

    Future implementation will support:
    - OpenWeatherMap AQI endpoint
    - IQAir AQI endpoint
    - Regional AQI aggregation

    Inherits retry logic, error handling, and session management from BaseApiClient.
    """

    def __init__(self, api_key: str = "", timeout_seconds: int = 10) -> None:
        """Initialize the AQI client.

        Args:
            api_key: API key for the AQI provider.
            timeout_seconds: HTTP request timeout in seconds.
        """
        super().__init__(timeout_seconds=timeout_seconds)
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5/air_pollution"

    def make_request(self) -> dict[str, Any]:
        """Fetch AQI data for the configured location.

        PLACEHOLDER: Returns empty dict until real implementation is added.

        Returns:
            The AQI API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        logger.info("AQI ingestion not yet implemented", extra={"source": "aqi"})
        return {}

    def fetch_aqi(self, latitude: float, longitude: float) -> dict[str, Any]:
        """Fetch current AQI for a geographic location.

        Args:
            latitude: Geographic latitude.
            longitude: Geographic longitude.

        Returns:
            The AQI API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """
        logger.info(
            "Fetching AQI data",
            extra={"latitude": latitude, "longitude": longitude, "source": "aqi"},
        )

        if not self.api_key:
            logger.warning("AQI API key not configured, skipping AQI ingestion")
            return {}

        return self.make_request()
