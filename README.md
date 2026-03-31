# Planton Climate V2

Planton Climate V2 is a public climate risk explorer built around drought, flood, and heatwave signals. It keeps the original Python climate pipeline as the data engine, adds a FastAPI service for normalized access, and ships a modern Next.js frontend designed to explain the dashboard before asking users to interpret it.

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
