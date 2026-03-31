from __future__ import annotations

import os
from pathlib import Path


def resolve_credentials_path(explicit_path: Path | None = None) -> Path | None:
    if explicit_path and explicit_path.exists():
        return explicit_path

    env_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if env_path:
        candidate = Path(env_path)
        if candidate.exists():
            return candidate

    default_path = Path("config/planton-bigquery-key.json")
    if default_path.exists():
        return default_path

    return None


def get_bigquery_client(*, project: str | None = None, credentials_path: Path | None = None):
    from google.cloud import bigquery  # type: ignore[import-not-found]

    resolved = resolve_credentials_path(credentials_path)
    if resolved:
        return bigquery.Client.from_service_account_json(str(resolved), project=project)
    return bigquery.Client(project=project)


def get_storage_client(*, project: str | None = None, credentials_path: Path | None = None):
    from google.cloud import storage  # type: ignore[import-not-found]

    resolved = resolve_credentials_path(credentials_path)
    if resolved:
        return storage.Client.from_service_account_json(str(resolved), project=project)
    return storage.Client(project=project)
