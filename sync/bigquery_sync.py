from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional
from urllib.parse import urlparse

from google.api_core.exceptions import NotFound  # type: ignore[import-not-found]

DATASET_ID = "planton-476021.planton_global"
BUCKET_NAME = "planton-global-data"
CREDENTIALS_PATH = Path("config/planton-bigquery-key.json")
DATASET_LOCATION: Optional[str] = None  # Set if you plan to create the dataset automatically

TABLE_DEFINITIONS: Dict[str, Dict[str, str]] = {
    "grid_features_daily_ext": {
        "format": "PARQUET",
        "uri": f"gs://{BUCKET_NAME}/processed/features_global_*.parquet",
    },
    "country_summary_ext": {
        "format": "CSV",
        "uri": f"gs://{BUCKET_NAME}/summary/country_summary_*.csv",
    },
    "drought_risk_ext": {
        "format": "PARQUET",
        "uri": f"gs://{BUCKET_NAME}/models/drought_risk_global_*.parquet",
    },
}


def _get_bigquery_client():
    from google.cloud import bigquery  # type: ignore[import-not-found]

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(f"BigQuery credentials not found at {CREDENTIALS_PATH}")
    return bigquery.Client.from_service_account_json(str(CREDENTIALS_PATH))


def _get_storage_client():
    from google.cloud import storage  # type: ignore[import-not-found]

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(f"GCS credentials not found at {CREDENTIALS_PATH}")
    return storage.Client.from_service_account_json(str(CREDENTIALS_PATH))


def ensure_dataset(client) -> None:
    from google.cloud import bigquery  # type: ignore[import-not-found]

    try:
        client.get_dataset(DATASET_ID)
    except NotFound:
        dataset = bigquery.Dataset(DATASET_ID)
        if DATASET_LOCATION:
            dataset.location = DATASET_LOCATION
        client.create_dataset(dataset, exists_ok=True)


def _gcs_prefix(uri: str) -> tuple[str, str]:
    parsed = urlparse(uri)
    bucket = parsed.netloc
    path = parsed.path.lstrip("/")
    if "*" in path:
        path = path.split("*", 1)[0]
    return bucket, path


def _objects_exist(storage_client, uri: str) -> bool:
    bucket_name, prefix = _gcs_prefix(uri)
    bucket = storage_client.bucket(bucket_name)
    blobs = list(bucket.list_blobs(prefix=prefix, max_results=1))
    return bool(blobs)


def create_or_update_external_tables() -> None:
    from google.cloud import bigquery  # type: ignore[import-not-found]

    bq_client = _get_bigquery_client()
    storage_client = _get_storage_client()
    ensure_dataset(bq_client)

    for table_id, cfg in TABLE_DEFINITIONS.items():
        uri = cfg["uri"]
        if not _objects_exist(storage_client, uri):
            print(f"Skipping {table_id}: no objects matched {uri}")
            continue

        external_config = bigquery.ExternalConfig(cfg["format"])
        external_config.source_uris = [uri]
        external_config.autodetect = True

        table_ref = f"{DATASET_ID}.{table_id}"
        table = bigquery.Table(table_ref)
        table.external_data_configuration = external_config

        bq_client.create_table(table, exists_ok=True)
        print(f"External table ensured: {table_ref}")


def main() -> None:
    create_or_update_external_tables()


if __name__ == "__main__":
    main()
