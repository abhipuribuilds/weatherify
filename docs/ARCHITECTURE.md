# Weatherify AI Architecture

## Design Principles

1. **Modular Services**: Each service is independently deployable and testable
2. **Raw Data Immutability**: Original API responses stored untouched for compliance and replay
3. **Environment Configuration**: Runtime behavior controlled via environment variables
4. **Structured Logging**: All operations logged with context for debugging and monitoring
5. **Incremental Enhancement**: Build features in phases, avoid over-engineering
6. **API Client Abstraction**: Reusable, testable API boundaries with consistent error handling

---

## Current Architecture (Phase 1)

### Multi-Signal Ingestion Service

The ingestion service collects environmental data from multiple sources and stores raw payloads with rich metadata.

#### Design

```
┌─────────────────────────────────────────────────────────┐
│                  Ingestion Service                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  main.py (Orchestration)                               │
│    ├─> WeatherApiClient  (OpenWeatherMap)              │
│    ├─> AqiApiClient      (Future: IQAir, OpenWM)       │
│    └─> AlertsApiClient   (Future: WeatherAPI)          │
│                                                         │
│  BaseApiClient (Shared)                                │
│    ├─ Automatic retries (exponential backoff)          │
│    ├─ Error handling & logging                         │
│    ├─ Timeout management                               │
│    └─ Session pooling                                  │
│                                                         │
│  Utilities                                             │
│    ├─ file_operations: save_raw_payload()              │
│    ├─ file_operations: add_metadata()                  │
│    └─ validators: Configuration validation             │
│                                                         │
│  Configuration                                         │
│    ├─ Environment variable loading                     │
│    ├─ Default values (New Delhi)                       │
│    └─ Signal enablement flags                          │
└─────────────────────────────────────────────────────────┘
         │                  │                   │
         ↓                  ↓                   ↓
    ┌─────────┐      ┌──────────┐       ┌────────────┐
    │ Weather │      │   AQI    │       │   Alerts   │
    │  API    │      │   API    │       │    API     │
    └─────────┘      └──────────┘       └────────────┘
         │                  │                   │
         ↓                  ↓                   ↓
  ┌────────────────────────────────────────────────────┐
  │           Raw Data Storage (data/raw/)             │
  ├────────────────────────────────────────────────────┤
  │  weather/                                          │
  │    └─ weather_new_delhi_20260519T043000Z.json     │
  │  air_quality/                                      │
  │    └─ aqi_new_delhi_20260519T043000Z.json         │
  │  alerts/                                           │
  │    └─ alerts_new_delhi_20260519T043000Z.json      │
  └────────────────────────────────────────────────────┘
```

### Signal Types

#### Weather Signal (Implemented)

- **Source**: OpenWeatherMap Current Weather API
- **Data**: Temperature, humidity, wind, precipitation, cloud cover
- **Update Frequency**: On-demand (future: scheduled via Airflow)
- **Location**: New Delhi (28.7041°N, 77.1025°E)

#### AQI Signal (Placeholder)

- **Source**: Future implementation
  - OpenWeatherMap Air Pollution API (free tier)
  - IQAir AQI API (premium, higher accuracy)
- **Data**: PM2.5, PM10, O3, NO2, SO2, CO concentrations + AQI index
- **Update Frequency**: On-demand (future: scheduled)
- **Location**: New Delhi region (expandable to multiple points)

**Future AQI Integration**:

```python
# Planned structure
class AqiApiClient(BaseApiClient):
    def fetch_aqi(self, latitude: float, longitude: float) -> dict:
        # Implementation: Call IQAir or OpenWeatherMap AQI endpoint
        # Store raw response with metadata
        pass
```

#### Alerts Signal (Placeholder)

- **Source**: Future implementation
  - WeatherAPI Alerts endpoint
  - MeteoAlarm for European alerts
  - National Met Department APIs
- **Data**: Severe weather warnings, thunderstorm alerts, heatwaves, rainfall intensity
- **Update Frequency**: Real-time (future: push-based or polling)
- **Location**: New Delhi region + Delhi NCR

**Future Alerts Integration**:

```python
# Planned structure
class AlertsApiClient(BaseApiClient):
    def fetch_alerts(self, latitude: float, longitude: float) -> dict:
        # Implementation: Poll alert endpoints
        # Store raw response with metadata
        # Future: Push to message queue for real-time processing
        pass
```

---

## Raw Data Format

Every ingested record includes structured metadata for downstream processing:

```json
{
  "__metadata": {
    "ingestion_timestamp": "2026-05-19T04:30:00Z",
    "city": "New Delhi",
    "region": "Delhi NCR",
    "source": "weather",
    "event_type": "current_observation"
  },
  "coord": {"lon": 77.1025, "lat": 28.7041},
  "weather": [{"main": "Haze", "description": "haze"}],
  "main": {
    "temp": 28.5,
    "feels_like": 32.1,
    "temp_min": 27.2,
    "temp_max": 29.8,
    "humidity": 65
  },
  "wind": {"speed": 3.5, "deg": 210},
  "clouds": {"all": 20},
  "dt": 1716110400,
  "sys": {...},
  "timezone": 19800,
  "name": "New Delhi"
}
```

### Metadata Fields

| Field | Purpose |
|-------|---------|
| `__metadata.ingestion_timestamp` | When data was collected (ISO 8601) |
| `__metadata.city` | Target city for ingestion |
| `__metadata.region` | Geographic region (helps with multi-region queries) |
| `__metadata.source` | Signal type (weather, aqi, alerts, ...) |
| `__metadata.event_type` | Specific observation type (for classification) |

---

## Future Architecture Components

### Phase 2: Storage Service

Transform raw data into structured tables:

```
Raw Data → PostgreSQL
├── weather_observations (ts, city, temp, humidity, pressure, wind_speed, ...)
├── aqi_readings (ts, city, aqi_index, pm25, pm10, o3, no2, so2, co)
└── weather_alerts (ts, city, alert_type, severity, description, ...)
```

**Placeholder Service Structure**:

```python
# services/storage-service/src/loaders/weather_loader.py
class WeatherDataLoader:
    def load(self, raw_payload: dict) -> None:
        # Parse __metadata
        # Extract relevant weather fields
        # Insert into weather_observations table
        pass
```

### Phase 3: Orchestration

Airflow DAGs for scheduled ingestion and processing:

```
services/orchestration-service/
├── dags/
│   ├── ingest_weather_daily.py      # Fetch weather every hour
│   ├── ingest_aqi_daily.py          # Fetch AQI every 30 mins
│   ├── ingest_alerts_realtime.py    # Stream severe weather alerts
│   └── aggregate_signals.py         # Combine all signals for analysis
├── sensors/
│   └── weather_api_sensor.py        # Monitor API health
└── operators/
    └── ingest_operator.py           # Reusable ingestion task
```

### Phase 4: Transformation Service

PySpark jobs for large-scale processing:

```python
# services/transformation-service/src/jobs/weather_aggregation.py

class WeatherAggregationJob(PySpark):
    def run(self) -> None:
        # Read raw weather from data/raw/weather/
        # Group by city, hour
        # Calculate: min, max, avg temp, humidity
        # Write to data/processed/weather_hourly/
        pass
```

### Phase 5: Intelligence Service

AI-powered anomaly detection and predictions:

```python
# services/intelligence-service/src/modules/anomaly_detector.py

class AnomalyDetector:
    def detect(self, historical_data: pd.DataFrame, current_reading: dict) -> bool:
        # Statistical anomaly detection (IQR, z-score)
        # ML-based detection (Isolation Forest, Autoencoders)
        # Return: True if anomaly detected
        pass

# services/intelligence-service/src/modules/heatwave_predictor.py

class HeatwavePredictor:
    def predict_next_72h(self, city: str) -> dict:
        # Input: Recent temp, humidity, AQI trends
        # Output: Heatwave probability for next 72 hours
        # Used for: Public health warnings, resource allocation
        pass
```

### Phase 6: API Service

Public REST API and dashboards:

```python
# services/api-service/src/routes/weather.py

@app.get("/api/v1/weather/{city}")
def get_current_weather(city: str):
    # Return latest weather observation from PostgreSQL
    # Include: Current conditions, 24h forecast, anomaly indicators
    return {...}

@app.get("/api/v1/alerts/{city}")
def get_active_alerts(city: str):
    # Return active severe weather alerts
    # Filter by: Alert type, severity, time window
    return {...}

@app.websocket("/api/v1/alerts/stream/{city}")
async def stream_alerts(websocket: WebSocket, city: str):
    # Real-time alert streaming for public dashboards
    pass
```

### Future Data Sources (TBD)

**Earthquake Detection**:

```python
# USGS Earthquake API
class EarthquakeApiClient(BaseApiClient):
    def fetch_recent_earthquakes(self, latitude: float, longitude: float, radius_km: int) -> dict:
        # Fetch from: https://earthquake.usgs.gov/fdsnws/event/1/query
        # Store raw seismic data
        pass
```

**Flood Risk**:

```python
# Flood risk APIs (national met agencies)
class FloodRiskApiClient(BaseApiClient):
    def fetch_flood_risk(self, latitude: float, longitude: float) -> dict:
        # Fetch from: National Flood Forecasting Service (India)
        # Or: Global Flood Monitoring System
        # Store risk levels and forecasts
        pass
```

**Lightning & Severe Weather**:

```python
# Real-time lightning strike and severe weather detection
class LightningApiClient(BaseApiClient):
    def fetch_lightning_data(self, latitude: float, longitude: float, radius_km: int) -> dict:
        # Fetch from: Earth Networks, Vaisala, or OpenWeather
        # Real-time strike counts, storm tracking
        pass
```

---

## Configuration Strategy

### Environment Variables

All configuration is loaded from environment at runtime:

```bash
# Weather ingestion
WEATHER_API_KEY=xxx
WEATHER_API_BASE_URL=https://api.openweathermap.org/data/2.5/weather
CITY_NAME=New Delhi
REGION=Delhi NCR
WEATHER_UNITS=metric

# Optional signals
INGEST_AQI=false
AQI_API_KEY=xxx

INGEST_ALERTS=false
ALERTS_API_KEY=xxx

# Runtime
REQUEST_TIMEOUT_SECONDS=10
RAW_DATA_DIR=/app/data/raw
```

### Default Values

- **City**: New Delhi (supports override via `CITY_NAME`)
- **Region**: Delhi NCR (supports override via `REGION`)
- **Units**: Metric (Celsius, m/s, hPa)
- **Signals Enabled**: Weather only (AQI and Alerts disabled by default)

### Future Phases

- Phase 3: Airflow DAG parameters
- Phase 5: ML model parameters (anomaly detection thresholds, etc.)
- Phase 6: API rate limits, caching policies

---

## Error Handling & Retries

### BaseApiClient Retry Strategy

```python
retry_strategy = Retry(
    total=3,                          # Max 3 attempts
    backoff_factor=0.3,              # Exponential backoff: 0.3s, 0.6s, 1.2s
    status_forcelist=[429, 500, 502, 503, 504],  # Retry on these HTTP codes
    allowed_methods=["GET", "POST"],
)
```

**Behavior**:

- 429 (Rate Limit): Retry with backoff
- 500-504 (Server Errors): Retry with backoff
- 400, 401, 403: Fail immediately (config/auth issues)
- Network timeout: Fail with descriptive error

### Graceful Degradation

Optional signals (AQI, Alerts) fail gracefully:

```python
if settings.aqi_enabled:
    try:
        aqi_data = aqi_client.fetch_aqi(lat, lon)
    except ApiClientError as e:
        logger.warning("AQI ingestion failed (non-fatal): %s", e)
        # Continue with other signals
```

---

## Logging Strategy

### Structured Logging

All logs include context for easy filtering and alerting:

```python
logger.info(
    "Ingesting weather data",
    extra={"city": "New Delhi", "source": "weather"}
)

# Output: 2026-05-19 04:30:00 INFO Ingesting weather data city=New Delhi source=weather
```

### Log Levels

- `DEBUG`: Detailed flow information (API params, retries)
- `INFO`: High-level events (ingestion started, data saved)
- `WARNING`: Recoverable issues (optional signal failed, skipping)
- `ERROR`: Critical failures (API key missing, network unreachable)

---

## Testing Strategy (Future)

```
tests/
├── unit/
│   ├── clients/
│   │   ├── test_base_api_client.py       # Retry logic, error handling
│   │   ├── test_weather_client.py        # Mocked API responses
│   │   ├── test_aqi_client.py
│   │   └── test_alerts_client.py
│   └── utils/
│       ├── test_file_operations.py
│       └── test_validators.py
├── integration/
│   ├── test_ingestion_workflow.py        # End-to-end, real API (or mocked)
│   └── test_storage_integration.py       # Raw data → PostgreSQL (Phase 2)
└── e2e/
    └── test_full_pipeline.py             # Docker-based, real services
```

---

## Deployment Targets

### Local Development

```bash
cd services/ingestion-service
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

### Docker Compose

```bash
docker compose up --build ingestion-service
```

### Future Targets

- **Kubernetes** (Phase 6+): CronJobs for scheduled ingestion, Deployments for API
- **Cloud Functions** (Phase 5): Serverless ingestion for cost efficiency
- **Managed Services** (Phase 6+): Cloud Workflows, Step Functions

---

## Data Privacy & Compliance

- Raw data stored with `__metadata` for compliance audits
- API keys managed via environment variables (never in code)
- Logs redacted of sensitive information
- Future: Data retention policies, GDPR compliance

---

## Performance Targets

| Component | Target | Notes |
|-----------|--------|-------|
| Weather ingestion | < 5s | Depends on API latency |
| AQI ingestion | < 5s | Optional, can be skipped |
| Alerts ingestion | < 2s | Real-time updates preferred (Phase 5+) |
| Raw data write | < 500ms | Local file I/O |
| Retry backoff | < 10s total | Max wait for transient failures |

---

## Future Enhancements (TBD)

- Multi-city parallel ingestion
- Real-time alert streaming (WebSocket)
- Data compression for raw storage
- Cloud storage backends (S3, GCS)
- Change Data Capture (CDC) for PostgreSQL
- ML model serving (Phase 5+)
