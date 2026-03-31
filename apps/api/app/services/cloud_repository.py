from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

from ..config import Settings

DATE_EXPR = (
    "CASE "
    "WHEN SAFE_CAST(date AS INT64) IS NOT NULL THEN DATE_FROM_UNIX_DATE(SAFE_CAST(date AS INT64)) "
    "ELSE SAFE_CAST(CAST(date AS STRING) AS DATE) "
    "END"
)


@dataclass
class BigQueryRepository:
    settings: Settings

    @cached_property
    def client(self):
        from google.cloud import bigquery

        credentials_path = self.settings.google_application_credentials
        if credentials_path:
            path = Path(credentials_path)
            if path.exists():
                return bigquery.Client.from_service_account_json(
                    str(path),
                    project=self.settings.bigquery_project or None,
                )
        return bigquery.Client(project=self.settings.bigquery_project or None)

    def available(self) -> bool:
        if not self.settings.cloud_preferred:
            return False
        try:
            self.client.query("SELECT 1").result()
            return True
        except Exception:
            return False

    def _table_name(self, hazard: str) -> str:
        return {
            "drought": "drought_risk_ext",
            "flood": "flood_risk_ext",
            "heatwave": "heatwave_risk_ext",
        }[hazard]

    def map_points(self, hazard: str, selected_date: str | None = None) -> dict[str, Any]:
        table = self._table_name(hazard)
        date_filter = (
            f"WHERE risk_date = DATE '{selected_date}'"
            if selected_date
            else "WHERE risk_date = latest_date"
        )
        sql = f"""
        WITH normalized AS (
            SELECT
                {DATE_EXPR} AS risk_date,
                CAST(lat AS FLOAT64) AS lat,
                CAST(lon AS FLOAT64) AS lon,
                CAST(risk_score AS FLOAT64) AS risk_score,
                CAST(risk_level AS STRING) AS risk_level
            FROM `{self.settings.bigquery_dataset}.{table}`
        ),
        max_date AS (
            SELECT MAX(risk_date) AS latest_date FROM normalized
        )
        SELECT
            risk_date AS date,
            lat,
            lon,
            risk_score,
            risk_level
        FROM normalized, max_date
        {date_filter}
        ORDER BY risk_score DESC
        LIMIT 2500
        """
        frame = self.client.query(sql).result().to_dataframe()
        frame["date"] = frame["date"].astype(str)
        points = frame.to_dict(orient="records")
        selected = points[0]["date"] if points else (selected_date or "")
        return {
            "hazard": hazard,
            "source_mode": "cloud",
            "last_updated": selected,
            "selected_date": selected,
            "points": points,
        }

    def country_rankings(self, hazard: str, limit: int = 10) -> dict[str, Any]:
        sql = f"""
        WITH normalized AS (
            SELECT
                country,
                CAST(hazard AS STRING) AS hazard,
                {DATE_EXPR} AS risk_date,
                CAST(mean_risk_score AS FLOAT64) AS mean_risk_score
            FROM `{self.settings.bigquery_dataset}.country_summary_ext`
        ),
        latest AS (
            SELECT MAX(risk_date) AS latest_date
            FROM normalized
            WHERE hazard = '{hazard}'
        )
        SELECT country, mean_risk_score, risk_date
        FROM normalized, latest
        WHERE hazard = '{hazard}' AND risk_date = latest_date
        ORDER BY mean_risk_score DESC
        LIMIT {limit}
        """
        frame = self.client.query(sql).result().to_dataframe()
        latest_date = frame["risk_date"].astype(str).iloc[0] if not frame.empty else ""
        items = [
            {
                "name": row["country"],
                "slug": None,
                "country": row["country"],
                "risk_score": float(row["mean_risk_score"]),
                "risk_level": None,
                "description": "Average national signal from the latest BigQuery-backed snapshot.",
            }
            for _, row in frame.iterrows()
        ]
        return {
            "hazard": hazard,
            "scope": "country",
            "source_mode": "cloud",
            "last_updated": latest_date,
            "items": items,
        }
