# Plankton1 — Global Climate Risk Intelligence Platform

AI-assisted pipelines that ingest worldwide climate signals, engineer features, train drought/flood/heatwave models, publish forecasts to Google Cloud, and surface the results through interactive Streamlit dashboards.

---

## Contents

- [Project Map](#project-map)
- [Phase Highlights](#phase-highlights)
- [Quick Start](#quick-start)
- [Core Pipelines](#core-pipelines)
- [Cloud Integration](#cloud-integration)
- [Global Dashboard](#global-dashboard)
- [Automation Hints](#automation-hints)
- [Troubleshooting](#troubleshooting)

---

## Project Map

```
untitledX/
├── app/
│   ├── streamlit_app.py            # Phase 1 drought dashboard (local CSVs)
│   └── global_dashboard.py         # Phase 5 multi-hazard BigQuery dashboard
├── config/
│   ├── cities.csv                  # Phase 3A city registry
│   └── planton-bigquery-key.json   # Service account for GCS/BigQuery
├── data/
│   ├── models/                     # Per-city + global forecasts & risk parquet
│   ├── processed/                  # Engineered features (city/global)
│   └── raw/                        # Raw API pulls
├── ingestion/                      # NASA POWER & Open-Meteo clients
├── models/                         # Training + forecasting modules
├── pipeline/                       # Multi-city orchestrator
├── processing/                     # Feature engineering
├── risk_engine/                    # Risk scoring utilities
├── sync/                           # BigQuery external table sync tools
├── upload/                         # GCS upload helpers
└── utils/                          # Shared helpers (caching, requests, BQ)
```

---

## Phase Highlights

| Phase | Summary | Key Artifacts |
|-------|---------|---------------|
| **1 – Seed Scaffold** | Baseline directory layout, placeholder ingestion/models/utilities. | `app/streamlit_app.py`, `ingestion/nasa_api.py`, `processing/compute_features.py` |
| **2 – Drought Module** | Real NASA ingest, drought features, model, risk engine, Streamlit prototype. | `models/drought_model.py`, `risk_engine/climate_index.py` |
| **3A – Multi-city Expansion** | Iterate over cities, write per-city features/forecasts/risk outputs; aggregate summaries. | `config/cities.csv`, `pipeline/run_phase3a.py` |
| **3B – Global Grid** | Grid-based ingestion (5°), global feature parquet, upload + external tables. | `ingestion/global_ingest.py`, `processing/global_transform.py`, `upload/gcs_uploader.py`, `sync/bigquery_sync.py` |
| **4 – AI Forecasting** | Feature pipeline from BigQuery, ML training, global forecasts, synced risk tables. | `models/feature_engineering.py`, `models/train_models.py`, `models/forecast_engine.py`, `upload/gcs_model_uploader.py`, `sync/bq_models_sync.py` |
| **5 – Live Dashboard** | Streamlit app that reads BigQuery risk tables, shows global map/trend/country stats, insights. | `app/global_dashboard.py`, `utils/query_bigquery.py` |

---

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate              # Windows
pip install -r requirements.txt

# Local drought dashboard (Phase 1 prototype)
streamlit run app/streamlit_app.py

# Global dashboard (Phase 5)
set GOOGLE_APPLICATION_CREDENTIALS=config\planton-bigquery-key.json
streamlit run app/global_dashboard.py
```

> **Note**: Streamlit’s caching prints “No runtime found” when invoked from plain Python (`python -c`); this is harmless. Use `streamlit run` during normal operation.

---

## Core Pipelines

### Single-city drought pipeline
```bash
python ingestion/nasa_api.py                     # Fetch NASA POWER sample
python processing/compute_features.py            # Produce drought_features.csv
python models/drought_model.py                   # Train + forecast drought dryness
python -c "from risk_engine.climate_index import compute_drought_risk; compute_drought_risk()"
```
Outputs land in `data/raw/`, `data/processed/`, and `data/models/`.

### Multi-city automation (Phase 3A)
```bash
python pipeline/run_phase3a.py
```
What it does:
- Pulls NASA/Open-Meteo & heatwave data per city in `config/cities.csv`.
- Computes drought/flood/heatwave features and forecasts per city.
- Writes:
  - `data/models/<city>_<hazard>_forecast.csv`
  - `data/models/<city>_<hazard>_risk.csv`
- Aggregates to:
  - `data/models/all_cities_risk.csv`
  - `data/models/country_summary.csv` + dated parquet/CSV snapshots.
  - `data/models/top_cities_risk.csv`

### Global grid ingestion (Phase 3B)
```bash
python ingestion/global_ingest.py                 # 1,476 grid points (5°)
python processing/global_transform.py             # Compute dryness & rainfall anomalies
python upload/gcs_uploader.py                     # Upload parquet + summaries
python sync/bigquery_sync.py                      # Ensure BQ external tables
```
Generated resources:
- `data/raw/global_features_raw.csv`
- `data/processed/features_global_YYYYMMDD.parquet`
- BigQuery external tables:
  - `planton-476021.planton_global.grid_features_daily_ext`
  - `planton-476021.planton_global.country_summary_ext`
  - `planton-476021.planton_global.top_cities_risk.csv` (via CSV uploaded to `summary/`)

### Global ML training & forecasting (Phase 4)
```bash
python models/feature_engineering.py              # Build training feature parquet + upload
python models/train_models.py                     # Train drought/flood/heatwave models
python models/forecast_engine.py                  # 7-day forecasts for each hazard
python upload/gcs_model_uploader.py               # Upload *_risk_global_*.parquet
python sync/bq_models_sync.py                     # Sync BQ external tables
```
Resulting objects:
- `data/models/drought_model.pkl`, `flood_model.pkl`, `heatwave_model.pkl`
- `data/models/{hazard}_risk_global_YYYYMMDD.parquet`
- `gs://planton-global-data/models/...` (forecasts)
- BigQuery external tables:
  - `planton-476021.planton_global.drought_risk_ext`
  - `planton-476021.planton_global.flood_risk_ext`
  - `planton-476021.planton_global.heatwave_risk_ext`

---

## Cloud Integration

| Component | Bucket / Dataset | Purpose |
|-----------|------------------|---------|
| Raw & processed uploads | `gs://planton-global-data/raw/`, `processed/`, `summary/` | Phase 3B data lake |
| Model outputs | `gs://planton-global-data/models/` | Phase 4 forecasts for BQ |
| BigQuery dataset | `planton-476021.planton_global` | All external tables (grid features, summaries, risk) |
| Credentials | `config/planton-bigquery-key.json` | Service account consumed by every BigQuery/GCS client |

> **Security tip**: Use environment variable `GOOGLE_APPLICATION_CREDENTIALS` for production environments instead of passing the path directly in code.

---

## Global Dashboard

`app/global_dashboard.py` renders a live multi-hazard interface:

- **Filters**: risk type, date range (single day or span), map/trend/table toggles.
- **Visuals**:
  - PyDeck scatter map (color-coded risk levels).
  - Altair trend plot (mean risk per day).
  - Top 20 high-risk countries (bar chart from `country_summary_ext`).
- **Insight panel**: peak risk location/date, global mean, high-risk share.
- **Data export**: downloadable filtered CSV.

Run with:
```bash
streamlit run app/global_dashboard.py
```

Common warnings such as “BigQuery Storage module not found” simply indicate the client is falling back to REST queries (acceptable for development). Install `google-cloud-bigquery-storage` if you prefer the optimized path.

---

## Automation Hints

- **Nightly global refresh**
  ```bash
  0 6 * * * \
    python ingestion/global_ingest.py && \
    python processing/global_transform.py && \
    python upload/gcs_uploader.py && \
    python sync/bigquery_sync.py && \
    python models/feature_engineering.py && \
    python models/train_models.py && \
    python models/forecast_engine.py && \
    python upload/gcs_model_uploader.py && \
    python sync/bq_models_sync.py && \
    python pipeline/run_phase3a.py
  ```
- Use Cloud Scheduler or GitHub Actions for managed runs.
- Monitor BigQuery table sizes; consider partitioned tables if growth increases.

---

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---------|--------------|------------|
| `ModuleNotFoundError: No module named 'utils'` | Streamlit run from different working directory | `cd` into repo root or ensure `app/global_dashboard.py` remains as shipped (adds project root to `sys.path`). |
| `No matching signature for operator BETWEEN` | Mixing INT64 date columns with string comparisons | Phase 5 update applies safe casts; re-run scripts to ensure latest app version. |
| `Parquet column 'lat' has type INT64` | Older forecast parquet generated before float cast | Rerun `python models/forecast_engine.py` + upload/sync; new Parquet uses float lat/lon. |
| `ValueError: not enough values to unpack` on date picker | Single-day selection in Streamlit sidebar | Phase 5 patch now handles single date; pull latest README/app files. |
| BigQuery “Storage module not found” warning | Optional dependency missing | `pip install google-cloud-bigquery-storage` (optional). |

---

## License & Attribution

This project is a composite exercise around open climate datasets (NASA POWER, Open-Meteo ERA5). Respect upstream data usage policies when deploying the system. README and codebase authored as part of Codex Phase 1–5 automation. Enjoy building with it! 🎯
