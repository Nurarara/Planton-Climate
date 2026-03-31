from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from jobs.planton_jobs.build_snapshot import build_snapshot

ROOT_DIR = Path(__file__).resolve().parents[2]

LEGACY_COMMANDS = [
    ["python", "ingestion/global_ingest.py"],
    ["python", "processing/global_transform.py"],
    ["python", "upload/gcs_uploader.py"],
    ["python", "sync/bigquery_sync.py"],
    ["python", "models/feature_engineering.py"],
    ["python", "models/train_models.py"],
    ["python", "models/forecast_engine.py"],
    ["python", "upload/gcs_model_uploader.py"],
    ["python", "sync/bq_models_sync.py"],
    ["python", "pipeline/run_phase3a.py"],
]


def run_refresh(dry_run: bool = False) -> None:
    for command in LEGACY_COMMANDS:
        print(" ".join(command))
        if dry_run:
            continue
        subprocess.run(command, check=True, cwd=ROOT_DIR)

    build_snapshot()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the daily Planton Climate refresh job.")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without executing them.")
    args = parser.parse_args()
    run_refresh(dry_run=args.dry_run)
