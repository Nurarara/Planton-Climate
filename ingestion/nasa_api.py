from __future__ import annotations

import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable, Optional, Tuple, Union

# Ensure local imports resolve when the module is executed as a script.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

import pandas as pd

from pipeline.city_registry import City
from utils.helpers import fetch_json, save_dataframe


DateLike = Union[str, date, datetime]


def _normalize_dates(
    start: Optional[DateLike], end: Optional[DateLike], window_days: int = 7
) -> Tuple[str, str]:
    """Convert input dates to the NASA POWER YYYYMMDD format with sensible defaults."""
    if end is None:
        end_dt = date.today() - timedelta(days=1)
    else:
        end_dt = _as_date(end)

    if start is None:
        start_dt = end_dt - timedelta(days=window_days - 1)
    else:
        start_dt = _as_date(start)

    if start_dt > end_dt:
        raise ValueError("start date must be on or before end date")

    return start_dt.strftime("%Y%m%d"), end_dt.strftime("%Y%m%d")


def _as_date(value: DateLike) -> date:
    """Convert supported date-like inputs to a date object."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return datetime.strptime(value, "%Y%m%d").date()
        except ValueError as exc:
            raise ValueError(
                f"Date string '{value}' must be in YYYYMMDD format."
            ) from exc
    raise TypeError(f"Unsupported date value: {value!r}")


def fetch_nasa_power(
    city: City,
    start: Optional[DateLike] = None,
    end: Optional[DateLike] = None,
    days: int = 60,
    parameters: Iterable[str] = ("T2M", "PRECTOT", "RH2M"),
) -> Optional[pd.DataFrame]:
    """Fetch daily NASA POWER data for given coordinates and time range."""
    if start is None and end is None:
        end_date = date.today() - timedelta(days=1)
        start_date = end_date - timedelta(days=days - 1)
        start_str, end_str = _normalize_dates(
            start=start_date.strftime("%Y%m%d"),
            end=end_date.strftime("%Y%m%d"),
        )
    else:
        start_str, end_str = _normalize_dates(start, end)

    params = ",".join(parameters)

    url = (
        "https://power.larc.nasa.gov/api/temporal/daily/point?"
        f"parameters={params}&community=AG"
        f"&longitude={city.longitude}&latitude={city.latitude}&start={start_str}&end={end_str}&format=JSON"
    )

    payload = fetch_json(url)
    if not payload:
        return None

    data_params = payload.get("properties", {}).get("parameter", {})
    missing = [p for p in parameters if p not in data_params]
    if missing:
        print(
            f"Missing parameters from response: {', '.join(missing)}. "
            "Trying fallback community=RE."
        )
        url = (
            "https://power.larc.nasa.gov/api/temporal/daily/point?"
            f"parameters={params}&community=RE"
            f"&longitude={city.longitude}&latitude={city.latitude}&start={start_str}&end={end_str}&format=JSON"
        )
        payload = fetch_json(url)
        if not payload:
            return None
        data_params = payload.get("properties", {}).get("parameter", {})

    if not data_params:
        print("NASA POWER response contained no parameter data.")
        return None

    parameter_map = {"temp": "T2M", "rain": "PRECTOT", "humidity": "RH2M"}
    # Collect all available date keys across returned parameters to build a consistent dataframe.
    date_keys = sorted(
        {day for series in data_params.values() for day in series.keys()}
    )
    if not date_keys:
        print("NASA POWER response contained empty parameter series.")
        return None

    frame = pd.DataFrame({"date": date_keys})
    for column, parameter_name in parameter_map.items():
        series = data_params.get(parameter_name, {})
        if not series:
            print(f"Parameter '{parameter_name}' missing; filling {column} with NA values.")
        frame[column] = [series.get(day, pd.NA) for day in date_keys]

    frame["lat"] = city.latitude
    frame["lon"] = city.longitude
    frame["city"] = city.name
    frame["country"] = city.country
    return frame


def save_nasa_power(city: City, output_path: Path, days: int = 60) -> Optional[Path]:
    """Fetch NASA POWER data for a city and persist to the provided path."""
    df = fetch_nasa_power(city=city, days=days)
    if df is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        save_dataframe(df, str(output_path))
        return output_path
    return None


if __name__ == "__main__":
    sample_city = City(name="Delhi", country="India", latitude=28.6, longitude=77.2)
    output = save_nasa_power(
        city=sample_city, output_path=Path("data/raw/sample/nasa_delhi_daily.csv")
    )
    if output:
        print(f"Saved NASA POWER data to {output}")
    else:
        print("No data returned.")
