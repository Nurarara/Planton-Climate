from __future__ import annotations

from functools import lru_cache

import pandas as pd

from utils.gcp import get_bigquery_client


@lru_cache(maxsize=4)
def _client():
    return get_bigquery_client()


def query_bigquery(sql: str) -> pd.DataFrame:
    client = _client()
    job = client.query(sql)
    return job.result().to_dataframe()
