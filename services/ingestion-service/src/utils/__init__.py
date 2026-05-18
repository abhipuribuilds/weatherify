"""Utilities for file operations."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from logger import get_logger


logger = get_logger(__name__)


def save_raw_payload(
    payload: dict[str, Any],
    raw_data_dir: Path,
    city: str,
    source: str,
    event_type: str,
) -> Path:
    """Persist the untouched API response with rich metadata.

    Raw data is immutable and traceable, useful for replay, debugging, and compliance.

    Args:
        payload: The API response to store.
        raw_data_dir: Base directory for raw data storage (e.g., data/raw).
        city: City name for organizing storage.
        source: Data source (weather, aqi, alerts, etc.).
        event_type: Event type identifier (e.g., temperature_observation, aqi_reading).

    Returns:
        Path to the saved file.
    """
    signal_dir = raw_data_dir / source
    signal_dir.mkdir(parents=True, exist_ok=True)

    safe_city = city.lower().replace(" ", "_")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = signal_dir / f"{source}_{safe_city}_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)

    logger.info(
        "Saved raw payload",
        extra={"file": str(output_path), "source": source, "city": city},
    )

    return output_path


def add_metadata(
    payload: dict[str, Any],
    city: str,
    source: str,
    event_type: str,
    region: str = "Delhi NCR",
) -> dict[str, Any]:
    """Enrich API payload with structured metadata.

    Metadata is added to the payload before storage, enabling downstream processing
    to identify signal type, time, location, and source.

    Args:
        payload: Original API response.
        city: City name.
        source: Data source identifier.
        event_type: Event type for classification.
        region: Geographic region.

    Returns:
        Enriched payload with metadata.
    """
    enriched = {
        "__metadata": {
            "ingestion_timestamp": datetime.now(timezone.utc).isoformat(),
            "city": city,
            "region": region,
            "source": source,
            "event_type": event_type,
        },
        **payload,
    }
    return enriched
