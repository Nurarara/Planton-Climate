from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

from utils.gcp import get_storage_client


def _iter_files(directory: Path, pattern: str) -> Iterable[Path]:
    for entry in directory.glob(pattern):
        if entry.is_file():
            yield entry


def upload_to_gcs(
    processed_dir: Path = Path("data/processed"),
    models_dir: Path = Path("data/models"),
    bucket_name: str = os.getenv("PLANTON_BUCKET_NAME", "planton-global-data"),
    credentials_path: Path | None = None,
) -> None:
    if not processed_dir.exists():
        raise FileNotFoundError(f"Processed directory not found: {processed_dir}")

    client = get_storage_client(credentials_path=credentials_path)
    bucket = client.bucket(bucket_name)

    for filepath in _iter_files(processed_dir, "features_global_*.parquet"):
        blob_path = f"processed/{filepath.name}"
        blob = bucket.blob(blob_path)
        blob.upload_from_filename(str(filepath))
        print(f"Uploaded {filepath.name} -> gs://{bucket_name}/{blob_path}")

    if models_dir.exists():
        for filepath in _iter_files(models_dir, "country_summary_*.csv"):
            blob_path = f"summary/{filepath.name}"
            bucket.blob(blob_path).upload_from_filename(str(filepath))
            print(f"Uploaded {filepath.name} -> gs://{bucket_name}/{blob_path}")

        for filepath in _iter_files(models_dir, "drought_risk_global_*.parquet"):
            blob_path = f"models/{filepath.name}"
            bucket.blob(blob_path).upload_from_filename(str(filepath))
            print(f"Uploaded {filepath.name} -> gs://{bucket_name}/{blob_path}")


def main() -> None:
    upload_to_gcs()


if __name__ == "__main__":
    main()
