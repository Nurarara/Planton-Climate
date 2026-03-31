# Planton Climate V2

Planton Climate V2 is a public climate risk explorer built around drought, flood, and heatwave signals. It keeps the original Python climate pipeline as the data engine, adds a FastAPI service for normalized access, and ships a modern Next.js frontend designed to explain the dashboard before asking users to interpret it.

## Project

Planton Climate is a climate intelligence product focused on making multi-hazard risk outputs understandable, usable, and visually clear for public exploration. The project combines open climate datasets, Python-based ingestion and modeling pipelines, a normalized API, and a modern web interface so users can move from raw climate signals to readable maps, rankings, trends, and location narratives.

## Goal

The goal of Planton Climate V2 is to turn the original prototype and Streamlit workflow into a higher-quality public product that:

- explains what the platform is before showing charts and maps
- helps users understand drought, flood, and heatwave signals in plain language
- provides a modern, climate-appropriate UI with consistent hazard color theory
- supports both cloud-backed live data access and local fallback mode
- creates a stronger foundation for scheduled refreshes and Cloud Run deployment

## What The Project Wants To Accomplish

Planton Climate V2 is intended to accomplish four things:

1. Make climate risk signals easier to read for non-technical users.
2. Give users a consistent way to compare hazards, places, and time windows.
3. Keep the existing Python climate pipeline useful while improving reliability and product quality.
4. Prepare the project for regular publishing, daily refresh jobs, and a public-facing deployment.

## Current Data Horizon

The checked-in fallback datasets currently cover the following exact dates:

- City-level risk outputs in `data/models/all_cities_risk.csv` run from **October 24, 2025** through **November 7, 2025**.
- Global hazard parquet outputs in `data/models/*_risk_global_*.parquet` run from **October 24, 2025** through **October 30, 2025**.

That means the local fallback mode in this branch is only as current as those checked-in files. If BigQuery and the daily refresh job are configured and run successfully, the cloud-backed mode is expected to move beyond those dates.

## Architecture

- `app/`, `ingestion/`, `models/`, `pipeline/`, `processing/`, `risk_engine/`, `sync/`, `upload/`: legacy Python and Streamlit code kept intact as the original pipeline and reference app.
- `apps/api`: FastAPI backend for the V2 product.
- `apps/web`: Next.js 16 public explorer frontend.
- `jobs`: daily refresh and snapshot generation scripts for scheduled execution.

## Product Surfaces

- `/`: onboarding-rich landing page explaining what the project is, what the dashboard shows, how to use it, and how to read the scores.
- `/explore`: live multi-hazard explorer with global field, rankings, trends, and location search.
- `/location/[slug]`: city profile with forecast, local history, and peer comparisons.
- `/methodology`: data sources, interpretation, limits, and pipeline explanation.

## API

The V2 API exposes:

- `GET /v1/health`
- `GET /v1/metadata`
- `GET /v1/overview`
- `GET /v1/map`
- `GET /v1/rankings`
- `GET /v1/search`
- `GET /v1/locations/{slug}`

It prefers BigQuery when configured, and falls back to the checked-in local model outputs when cloud access is unavailable.

## Local Development

### Frontend

```bash
npm install --prefix apps/web
npm run dev:web
```

### API

```bash
python -m pip install -e apps/api[dev]
npm run dev:api
```

### Tests

```bash
npm run test:web
python -m pytest apps/api/tests jobs/tests
```

## Daily Refresh

To dry-run the scheduled job:

```bash
python -m jobs.planton_jobs.run_daily_refresh --dry-run
```

To build a fallback JSON snapshot from the latest local outputs:

```bash
python -m jobs.planton_jobs.build_snapshot
```

## Deployment

Deployment guidance for Cloud Run and the scheduled job is in `deploy/cloud-run/README.md`.

## Notes

- `config/planton-bigquery-key.json`, `data_v2/`, and `planton_v2/` are treated as local-only reference material and are ignored by git.
- The V2 frontend uses a climate-specific visual palette: deep ocean and glacier tones for the base system, with stable hazard accents for drought, flood, and heatwave.
- This branch has been published to GitHub as `v2/planton-climate-public-explorer`.
