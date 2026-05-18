"""Base API client with shared retry, error handling, and logging logic."""

from abc import ABC, abstractmethod
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from logger import get_logger


logger = get_logger(__name__)


class ApiClientError(RuntimeError):
    """Raised when an API request fails."""


class BaseApiClient(ABC):
    """Abstract base for environment data API clients.

    Provides:
    - Automatic retries with exponential backoff
    - Timeout management
    - Structured error handling
    - Consistent logging
    - Session pooling for efficiency

    Subclasses should implement make_request() to define their specific
    API endpoint and parameter handling.
    """

    def __init__(
        self,
        timeout_seconds: int = 10,
        max_retries: int = 3,
        backoff_factor: float = 0.3,
    ) -> None:
        """Initialize the API client.

        Args:
            timeout_seconds: HTTP request timeout in seconds.
            max_retries: Number of retries for transient failures.
            backoff_factor: Exponential backoff multiplier between retries.
        """
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self._session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create a requests session with retry configuration."""
        session = requests.Session()

        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=self.backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    @abstractmethod
    def make_request(self) -> dict[str, Any]:
        """Fetch data from the API.

        Must be implemented by subclasses.

        Returns:
            The API response as a dictionary.

        Raises:
            ApiClientError: If the request fails.
        """

    def get(self, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute a GET request with error handling and logging.

        Args:
            url: The API endpoint URL.
            params: Query parameters for the request.

        Returns:
            The parsed JSON response.

        Raises:
            ApiClientError: If the request fails.
        """
        try:
            response = self._session.get(
                url,
                params=params,
                timeout=self.timeout_seconds,
            )

            if not response.ok:
                raise ApiClientError(
                    f"API request failed with status_code={response.status_code}, "
                    f"response={response.text}"
                )

            return response.json()

        except requests.Timeout as error:
            raise ApiClientError(f"Request timeout after {self.timeout_seconds}s") from error
        except requests.RequestException as error:
            raise ApiClientError(f"Request failed: {error}") from error
        except ValueError as error:
            raise ApiClientError(f"Invalid JSON response: {error}") from error

    def post(
        self,
        url: str,
        data: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Execute a POST request with error handling and logging.

        Args:
            url: The API endpoint URL.
            data: Form data for the request.
            json_data: JSON body for the request.

        Returns:
            The parsed JSON response.

        Raises:
            ApiClientError: If the request fails.
        """
        try:
            response = self._session.post(
                url,
                data=data,
                json=json_data,
                timeout=self.timeout_seconds,
            )

            if not response.ok:
                raise ApiClientError(
                    f"API request failed with status_code={response.status_code}, "
                    f"response={response.text}"
                )

            return response.json()

        except requests.Timeout as error:
            raise ApiClientError(f"Request timeout after {self.timeout_seconds}s") from error
        except requests.RequestException as error:
            raise ApiClientError(f"Request failed: {error}") from error
        except ValueError as error:
            raise ApiClientError(f"Invalid JSON response: {error}") from error
