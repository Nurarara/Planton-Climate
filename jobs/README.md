# Jobs

`jobs/` contains the operational scripts for Planton Climate V2.

- `build_snapshot.py` normalizes the latest local pipeline outputs into a portable JSON snapshot.
- `run_daily_refresh.py` orchestrates the legacy Python ingestion/training flow and then rebuilds the snapshot used by fallback mode.

These jobs are designed to run as a Cloud Run Job on a daily schedule.
