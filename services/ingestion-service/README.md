# Ingestion Service

The ingestion service is the foundational microservice in Weatherify AI. Its responsibility is focused: collect environmental signals from multiple APIs and store the untouched responses in the raw data zone with rich metadata.

## Why This Service Exists

In a scalable data platform, ingestion should be separated from transformation, storage, orchestration, and analytics. This keeps the first step easy to reason about and lets future services evolve independently.

## Architecture

```
main.py (Orchestration)
    ├─> WeatherApiClient      (OpenWeatherMap)
    ├─> AqiApiClient          (Future: IQAir, OpenWeatherMap AQI)
    └─> AlertsApiClient       (Future: WeatherAPI, severe weather alerts)

BaseApiClient (Shared)
    ├─ Automatic retries
    ├─ Error handling
    ├─ Timeout management
    └─ Session pooling

Utilities
    ├─ file_operations: save_raw_payload(), add_metadata()
    ├─ validators: Configuration validation
    └─ config.py: Environment variable loading

Raw Output:
    data/raw/weather/          → Weather observations
    data/raw/air_quality/      → AQI readings (future)
    data/raw/alerts/           → Severe weather alerts (future)
```

## Files

```text
src/
├── main.py                 # Orchestration logic for multi-signal ingestion
├── config.py               # Environment variable parsing and defaults
├── logger.py               # Shared logging setup
├── clients/
│   ├── base_api_client.py  # Base class with retries, error handling
│   ├── weather_client.py   # OpenWeatherMap integration
│   ├── aqi_client.py       # Air quality API (placeholder)
│   └── alerts_client.py    # Severe weather alerts (placeholder)
└── utils/
    ├── __init__.py         # File operations (save_raw_payload, add_metadata)
    └── validators.py       # Configuration validation helpers
```

## Environment Variables

| Variable | Purpose | Default | Example |
|---|---|---|---|
| `WEATHER_API_KEY` | OpenWeatherMap API key | Required | `abc123...` |
| `CITY_NAME` | Target city for ingestion | `New Delhi` | `Mumbai` |
| `REGION` | Geographic region | `Delhi NCR` | `Maharashtra` |
| `WEATHER_UNITS` | Temperature units | `metric` | `imperial` |
| `INGEST_AQI` | Enable AQI signal | `false` | `true` |
| `AQI_API_KEY` | AQI API key (optional) | - | `key...` |
| `INGEST_ALERTS` | Enable alerts signal | `false` | `true` |
| `ALERTS_API_KEY` | Alerts API key (optional) | - | `key...` |
| `REQUEST_TIMEOUT_SECONDS` | HTTP timeout | `10` | |
| `RAW_DATA_DIR` | Raw data output directory | `../../data/raw` | |

## Local Usage

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

Set `WEATHER_API_KEY` in `.env` before running. The default city is New Delhi.

## Docker Usage

From the repository root:

```bash
docker compose up --build ingestion-service
```

The service writes JSON files to the root `data/raw/` folder through a Docker volume mount, organized by signal type:

```
data/raw/
├── weather/                  ← Weather observations
├── air_quality/              ← AQI readings (when enabled)
└── alerts/                   ← Severe weather alerts (when enabled)
```

## Raw Data Format

Each ingested record includes structured metadata:

```json
{
  "__metadata": {
    "ingestion_timestamp": "2026-05-19T04:30:00Z",
    "city": "New Delhi",
    "region": "Delhi NCR",
    "source": "weather",
    "event_type": "current_observation"
  },
  "coord": {...},
  "main": {...},
  ...
}
```

## Signal Types

### Weather (Implemented)

- **Source**: OpenWeatherMap Current Weather API
- **Data**: Temperature, humidity, wind, precipitation, cloud cover
- **Always enabled**

### AQI (Placeholder)

- **Source**: Future implementation (OpenWeatherMap AQI, IQAir)
- **Data**: PM2.5, PM10, O3, NO2, SO2, CO, AQI index
- **Enable via**: `INGEST_AQI=true`

### Alerts (Placeholder)

- **Source**: Future implementation (WeatherAPI, MeteoAlarm)
- **Data**: Thunderstorm warnings, heatwaves, rainfall intensity
- **Enable via**: `INGEST_ALERTS=true`

## Error Handling

- **Transient Failures**: Automatic retries with exponential backoff (429, 500-504 errors)
- **Configuration Errors**: Fail fast with helpful messages (missing API key, invalid timeout)
- **Optional Signals**: Skip gracefully if AQI or Alerts ingestion fails; weather is required

## Future Scaling Path

This service will later gain:

- **Provider-Specific Logic**: Swap weather providers without changing core logic
- **Multi-City Ingestion**: Parallel ingestion for multiple cities
- **Real-Time Alerts**: Push-based alert streaming instead of polling
- **Message Publishing**: Send ingested data to Kafka/RabbitMQ for downstream processing
- **Scheduled Execution**: Integration with Airflow DAGs (Phase 3)
- **Database Loading**: Direct PostgreSQL ingestion (Phase 2)

For Phase 1, it performs a single fetch-and-save run for each enabled signal.
