from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

CREDENTIALS_PATH = Path("config/planton-bigquery-key.json")
INPUT_DIR = Path("data/processed")
TRAINING_OUTPUT = Path("data/processed/drought_features_global.parquet")
GCS_PROCESSED_PREFIX = "processed/features_for_training"
BUCKET_NAME = "planton-global-data"


def find_latest_global_features(directory: Path = INPUT_DIR) -> Optional[Path]:
    candidates = sorted(directory.glob("features_global_*.parquet"))
    return candidates[-1] if candidates else None


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "dryness_index" not in df.columns:
        df["dryness_index"] = df["T2M"] / (df["RH2M"].fillna(0) + 1e-5)
    if "rain_anomaly" not in df.columns:
        rolling_mean = df.groupby(["lat", "lon"])["PRECTOT"].transform(
            lambda s: s.rolling(window=30, min_periods=1).mean()
        )
        df["rain_anomaly"] = df["PRECTOT"] - rolling_mean
    df["heatwave_flag"] = (df["T2M"] > 35).astype(int)
    float_cols = ["T2M", "PRECTOT", "RH2M", "dryness_index", "rain_anomaly"]
    for col in float_cols:
        if col in df:
            df[col] = df[col].astype(float).round(4)
    return df


def save_local(df: pd.DataFrame, path: Path = TRAINING_OUTPUT) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return path


def upload_to_gcs(local_path: Path) -> None:
    from google.cloud import storage  # type: ignore[import-not-found]

    client = storage.Client.from_service_account_json(str(CREDENTIALS_PATH))
    bucket = client.bucket(BUCKET_NAME)
    blob_path = f"{GCS_PROCESSED_PREFIX}/{local_path.name}"
    bucket.blob(blob_path).upload_from_filename(str(local_path))
    print(f"Uploaded training features -> gs://{BUCKET_NAME}/{blob_path}")


def main() -> None:
    latest = find_latest_global_features()
    if latest is None:
        raise FileNotFoundError(
            "No global feature parquet files found. Run processing/global_transform.py first."
        )
    df = pd.read_parquet(latest)
    engineered = engineer_features(df)
    local_path = save_local(engineered, TRAINING_OUTPUT)
    upload_to_gcs(local_path)
    print(f"Feature set saved to {local_path}")


if __name__ == "__main__":
    main()
