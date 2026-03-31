from __future__ import annotations

import glob
import os
from pathlib import Path

from utils.gcp import get_storage_client


def upload_model_forecasts(
    models_dir: Path = Path("data/models"),
    bucket_name: str = os.getenv("PLANTON_BUCKET_NAME", "planton-global-data"),
    credentials_path: Path | None = None,
) -> None:
    if not models_dir.exists():
        raise FileNotFoundError(f"Models directory not found: {models_dir}")

    client = get_storage_client(credentials_path=credentials_path)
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
