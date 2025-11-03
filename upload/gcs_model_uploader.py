from __future__ import annotations

import glob
from pathlib import Path


def upload_model_forecasts(
    models_dir: Path = Path("data/models"),
    bucket_name: str = "planton-global-data",
    credentials_path: Path = Path("config/planton-bigquery-key.json"),
) -> None:
    from google.cloud import storage  # type: ignore[import-not-found]

    if not models_dir.exists():
        raise FileNotFoundError(f"Models directory not found: {models_dir}")
    if not credentials_path.exists():
        raise FileNotFoundError(f"GCS credentials not found: {credentials_path}")

    client = storage.Client.from_service_account_json(str(credentials_path))
    bucket = client.bucket(bucket_name)

    pattern = str(models_dir / "*_risk_global_*.parquet")
    for filepath in glob.glob(pattern):
        path = Path(filepath)
        blob_path = f"models/{path.name}"
        bucket.blob(blob_path).upload_from_filename(str(path))
        print(f"Uploaded forecast {path.name} -> gs://{bucket_name}/{blob_path}")


def main() -> None:
    upload_model_forecasts()


if __name__ == "__main__":
    main()
