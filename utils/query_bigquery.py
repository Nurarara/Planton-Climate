from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

CREDENTIALS_PATH = Path("config/planton-bigquery-key.json")


@lru_cache(maxsize=4)
def _client():
    from google.cloud import bigquery  # type: ignore[import-not-found]

    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(f"BigQuery credentials missing at {CREDENTIALS_PATH}")
    return bigquery.Client.from_service_account_json(str(CREDENTIALS_PATH))


def query_bigquery(sql: str) -> pd.DataFrame:
    client = _client()
    job = client.query(sql)
    return job.result().to_dataframe()
