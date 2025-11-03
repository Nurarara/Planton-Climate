from __future__ import annotations

from pathlib import Path
from typing import Dict

from google.api_core.exceptions import NotFound  # type: ignore[import-not-found]

DATASET_ID = "planton-476021.planton_global"
CREDENTIALS_PATH = Path("config/planton-bigquery-key.json")
BUCKET_NAME = "planton-global-data"

TABLE_URIS: Dict[str, str] = {
    "drought_risk_ext": f"gs://{BUCKET_NAME}/models/drought_risk_global_*.parquet",
    "flood_risk_ext": f"gs://{BUCKET_NAME}/models/flood_risk_global_*.parquet",
    "heatwave_risk_ext": f"gs://{BUCKET_NAME}/models/heatwave_risk_global_*.parquet",
}


def _get_bigquery_client():
    from google.cloud import bigquery  # type: ignore[import-not-found]

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(f"BigQuery credentials not found at {CREDENTIALS_PATH}")
    return bigquery.Client.from_service_account_json(str(CREDENTIALS_PATH))


def ensure_dataset(client) -> None:
    from google.cloud import bigquery  # type: ignore[import-not-found]

    try:
        client.get_dataset(DATASET_ID)
    except NotFound:
        dataset = bigquery.Dataset(DATASET_ID)
        client.create_dataset(dataset, exists_ok=True)


def sync_external_tables() -> None:
    from google.cloud import bigquery  # type: ignore[import-not-found]

    client = _get_bigquery_client()
    ensure_dataset(client)

    for table_id, uri in TABLE_URIS.items():
        external_config = bigquery.ExternalConfig("PARQUET")
        external_config.autodetect = True
        external_config.source_uris = [uri]

        table_ref = f"{DATASET_ID}.{table_id}"
        table = bigquery.Table(table_ref)
        table.external_data_configuration = external_config

        client.create_table(table, exists_ok=True)
        print(f"External table synced: {table_ref}")


def main() -> None:
    sync_external_tables()


if __name__ == "__main__":
    main()
