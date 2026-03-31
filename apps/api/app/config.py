from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="PLANTON_",
        extra="ignore",
    )

    app_name: str = "Planton Climate API"
    environment: str = "development"
    api_version: str = "2.0.0"
    cloud_preferred: bool = True
    data_root: Path = ROOT_DIR / "data"
    city_config_path: Path = ROOT_DIR / "config" / "cities.csv"
    bigquery_dataset: str = "planton-476021.planton_global"
    bigquery_project: str | None = None
    google_application_credentials: str | None = None
    allowed_origins: list[str] = Field(default_factory=lambda: ["*"])


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
