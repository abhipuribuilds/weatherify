# Weatherify AI

## Climate & Disaster Intelligence Platform

Weatherify AI is a modern, scalable platform designed to collect, process, and analyze environmental and disaster-related data to improve public awareness and safety. Initially focused on **New Delhi and the Delhi NCR region**, the platform is architected for multi-city, multi-country expansion.

### Mission

Harness real-time environmental intelligence to:

- **Protect public health** by monitoring air quality and extreme weather conditions
- **Enable early warnings** for severe weather events (thunderstorms, heatwaves, rainfall intensity)
- **Empower communities** with accessible, actionable climate information
- **Support informed decisions** for individuals, organizations, and policy makers

### Platform Vision

Weatherify AI will evolve from raw data ingestion into an AI-powered intelligence platform that:

- Ingests multiple environmental signals (weather, air quality, alerts, seismic activity, flood risk)
- Detects patterns and anomalies in real-time
- Generates actionable insights and early warnings
- Provides APIs and dashboards for public access
- Integrates machine learning for predictive analytics

---

## Current Architecture

The platform is organized as a **microservices-style repository** where each service is independently runnable, testable, and deployable. Today we have the **ingestion service**. Future phases will add transformation, storage, intelligence, and API services.

```
weatherify-ai/
├── services/
│   └── ingestion-service/       # Multi-signal environmental data ingestion
│       ├── src/
│       │   ├── clients/         # Modular API clients (weather, AQI, alerts, ...)
│       │   ├── utils/           # Shared utilities (file ops, validation, ...)
│       │   ├── config.py        # Environment-based configuration
│       │   ├── logger.py        # Structured logging
│       │   └── main.py          # Orchestration logic
│       └── Dockerfile
├── data/
│   ├── raw/
│   │   ├── weather/             # Weather observations
│   │   ├── air_quality/         # AQI readings
│   │   └── alerts/              # Severe weather alerts
│   └── processed/               # Future: Cleaned & transformed data
├── docker-compose.yml           # Local multi-service orchestration
└── README.md
```

### Ingestion Service

**Responsibility**: Collect environmental signals from multiple sources and store raw data with rich metadata.

**Signals**:

- **Weather** – Temperature, humidity, wind, precipitation (OpenWeatherMap)
- **Air Quality** – AQI readings, pollutant concentrations (Future: OpenWeatherMap AQI, IQAir)
- **Alerts** – Severe weather warnings, thunderstorms, heatwaves, rainfall intensity (Future: WeatherAPI)

**Non-responsibilities** (handled by future services):

- Data transformation and cleaning
- Database storage
- Orchestration and scheduling
- Analytics and dashboards
- AI-generated insights

---

## Quick Start

### 1. Set Up Environment

```bash
cp services/ingestion-service/.env.example services/ingestion-service/.env
```

Edit `services/ingestion-service/.env`:

```bash
# Required: OpenWeatherMap API key
WEATHER_API_KEY=your_api_key_here

# Default city (New Delhi)
CITY_NAME=New Delhi
REGION=Delhi NCR

# Optional: Enable additional signals
INGEST_AQI=false          # Enable when ready
INGEST_ALERTS=false       # Enable when ready
```

### 2. Run Locally

```bash
cd services/ingestion-service
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

Raw data will be saved to `data/raw/weather/` with metadata.

### 3. Run with Docker

```bash
docker compose up --build ingestion-service
```

---

## Environment Variables

| Variable | Purpose | Default | Example |
|---|---|---|---|
| `WEATHER_API_KEY` | OpenWeatherMap API key | Required | `abc123...` |
| `WEATHER_API_BASE_URL` | Weather API endpoint | `https://api.openweathermap.org/data/2.5/weather` | |
| `CITY_NAME` | City to monitor | `New Delhi` | `Mumbai`, `Bangalore` |
| `REGION` | Geographic region | `Delhi NCR` | `Maharashtra`, `India` |
| `WEATHER_UNITS` | Temperature units | `metric` | `imperial` |
| `INGEST_AQI` | Enable AQI signal | `false` | `true` |
| `AQI_API_KEY` | AQI provider API key | (empty) | `key...` |
| `INGEST_ALERTS` | Enable severe weather alerts | `false` | `true` |
| `ALERTS_API_KEY` | Alerts provider API key | (empty) | `key...` |
| `REQUEST_TIMEOUT_SECONDS` | HTTP timeout | `10` | |
| `RAW_DATA_DIR` | Raw data storage directory | `../../data/raw` | |

---

## Data Organization

Raw data is stored in subdirectories by signal type for traceability and replay:

```
data/raw/
├── weather/
│   ├── weather_new_delhi_20260519T043000Z.json
│   └── ...
├── air_quality/
│   ├── aqi_new_delhi_20260519T043000Z.json
│   └── ...
└── alerts/
    ├── alerts_new_delhi_20260519T043000Z.json
    └── ...
```

Each file includes metadata:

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
  "weather": [...],
  ...
}
```

---

## Future Microservices

As the platform evolves, new services will be added:

### Storage Service (Phase 2)

- Load raw data into PostgreSQL
- Define schemas for weather, AQI, alerts
- Enable SQL queries and dashboards

### Transformation Service (Phase 4)

- Clean and normalize raw data
- Aggregate by time windows
- Prepare for analytics

### Intelligence Service (Phase 5)

- Anomaly detection
- Predictive analytics
- AI summarization of environmental events
- Risk scoring for public health

### API Service (Phase 5+)

- REST API for accessing data
- Public dashboards
- Real-time subscriptions for alerts

### Orchestration (Phase 3)

- Airflow DAGs for scheduled ingestion
- Retry and backfill workflows
- Multi-service coordination

---

## Roadmap

### Phase 1: Foundation ✓

- [x] Microservices repository structure
- [x] Multi-signal ingestion (weather, AQI placeholder, alerts placeholder)
- [x] Modular API client architecture
- [x] Docker-ready runtime
- [x] Environment-based configuration
- [x] Structured logging and metadata

### Phase 2: Data Storage

- [ ] PostgreSQL with weather, AQI, alerts schemas
- [ ] Raw data loading pipeline
- [ ] Data quality checks

### Phase 3: Orchestration

- [ ] Airflow DAGs for scheduled ingestion
- [ ] Retry and backfill workflows
- [ ] Alert notifications

### Phase 4: Transformation & Analytics

- [ ] PySpark jobs for large-scale processing
- [ ] Time-series aggregation
- [ ] Data warehouse (processed zone)

### Phase 5: Intelligence & Insights

- [ ] Anomaly detection (statistical & ML-based)
- [ ] Predictive models (heatwaves, rainfall, AQI)
- [ ] AI summarization service
- [ ] Risk scoring for public safety

### Phase 6: APIs & Dashboards

- [ ] REST API for public access
- [ ] Real-time alert subscriptions
- [ ] Web dashboard and visualizations
- [ ] Mobile-friendly interfaces

### Phase 7: Scale & Intelligence

- [ ] Multi-city deployment
- [ ] International expansion
- [ ] Advanced ML models
- [ ] Integration with emergency response systems

---

## Engineering Principles

1. **Keep services small and focused** – Each service does one thing well
2. **Raw data is immutable** – Store untouched API responses for compliance and replay
3. **Configuration via environment** – Enable deployment in any environment (local, Docker, CI/CD, cloud)
4. **Structured logging** – Enable debugging, monitoring, and auditing
5. **Add infrastructure intentionally** – Don't deploy Spark/Airflow/K8s until needed
6. **Modular clients** – Reusable, testable, easy to swap providers

---

## Contributing

Weatherify AI welcomes contributions! Areas where help is needed:

- [ ] Implement real AQI ingestion (OpenWeatherMap AQI, IQAir)
- [ ] Implement severe weather alerts (WeatherAPI, MeteoAlarm)
- [ ] Add earthquake and flood risk APIs
- [ ] Build PostgreSQL schema and loader
- [ ] Create Airflow orchestration
- [ ] Develop anomaly detection
- [ ] Build dashboards and API endpoints

---

## License

[Specify your license]

---

## Related Resources

- [OpenWeatherMap API Docs](https://openweathermap.org/api)
- [IQAir AQI API](https://www.iqair.com/air-quality-api)
- [Weather API](https://www.weatherapi.com/)
- [Earthquake USGS API](https://earthquake.usgs.gov/fdsnws/event/1/)
