from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Optional

import pandas as pd

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from pipeline.city_registry import City
from utils.helpers import fetch_json, save_dataframe


def fetch_openmeteo_daily(
    city: City,
    days: int = 60,
    include_soil_moisture: bool = False,
) -> pd.DataFrame:
    """Fetch recent daily climate series from the Open-Meteo ERA5 archive."""
    end_date = date.today() - timedelta(days=1)
    start_date = end_date - timedelta(days=days - 1)

    metrics = ["precipitation_sum", "temperature_2m_max"]
    if include_soil_moisture:
        metrics.append("soil_moisture_0_to_7cm")

    daily_query = ",".join(metrics)
    url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={city.latitude}&longitude={city.longitude}"
        f"&start_date={start_date.isoformat()}&end_date={end_date.isoformat()}"
        f"&daily={daily_query}&timezone=UTC"
    )

    payload = fetch_json(url)
    if not payload:
        if include_soil_moisture:
            # Retry without soil moisture which is unavailable for some regions.
            return fetch_openmeteo_daily(
                city=city,
                days=days,
                include_soil_moisture=False,
            )
        raise RuntimeError("Failed to retrieve data from Open-Meteo archive.")

    daily = payload.get("daily")
    if not daily:
        raise ValueError("Open-Meteo response did not contain daily metrics.")

    frame = pd.DataFrame(daily)
    if "time" not in frame.columns:
        raise KeyError("Open-Meteo response missing 'time' column.")

    frame.rename(columns={"time": "date"}, inplace=True)
    frame["date"] = pd.to_datetime(frame["date"])
    frame["lat"] = city.latitude
    frame["lon"] = city.longitude
    frame["city"] = city.name
    frame["country"] = city.country

    return frame


def save_openmeteo_daily(
    city: City,
    output_path: Path,
) -> Path:
    """Fetch and persist the most recent Open-Meteo daily series."""
    dataframe = fetch_openmeteo_daily(city=city)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save_dataframe(dataframe, str(output_path))
    return output_path


if __name__ == "__main__":
    sample_city = City(name="Delhi", country="India", latitude=28.6, longitude=77.2)
    csv_path = save_openmeteo_daily(
        city=sample_city, output_path=Path("data/raw/sample/openmeteo_delhi_daily.csv")
    )
    print(f"Saved Open-Meteo daily data to {csv_path}")
