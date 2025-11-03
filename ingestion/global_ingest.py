from __future__ import annotations

import itertools
import math
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

import pandas as pd

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from utils.helpers import fetch_json  # noqa: E402

DEFAULT_PARAMETERS: Tuple[str, ...] = ("T2M", "PRECTOT", "RH2M")
DEFAULT_GRID_LATITUDES = range(-60, 61, 5)
DEFAULT_GRID_LONGITUDES = range(-180, 181, 5)
DEFAULT_DAYS = 30
REQUESTS_PER_PAUSE = 25
PAUSE_SECONDS = 5.0


@dataclass(frozen=True)
class GridConfig:
    latitudes: Sequence[int] = tuple(DEFAULT_GRID_LATITUDES)
    longitudes: Sequence[int] = tuple(DEFAULT_GRID_LONGITUDES)
    parameters: Tuple[str, ...] = DEFAULT_PARAMETERS
    days: int = DEFAULT_DAYS
    requests_per_pause: int = REQUESTS_PER_PAUSE
    pause_seconds: float = PAUSE_SECONDS


def _normalize_dates(days: int, end: Optional[date] = None) -> Tuple[str, str]:
    if end is None:
        end = date.today() - timedelta(days=1)
    start = end - timedelta(days=max(days, 1) - 1)
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


def _fetch_nasa_power_point(
    lat: float,
    lon: float,
    start: str,
    end: str,
    parameters: Iterable[str],
) -> Optional[pd.DataFrame]:
    params = ",".join(parameters)
    base_url = (
        "https://power.larc.nasa.gov/api/temporal/daily/point?"
        f"parameters={params}&community=AG"
        f"&longitude={lon}&latitude={lat}&start={start}&end={end}&format=JSON"
    )

    payload = fetch_json(base_url)
    if not payload:
        return None

    parameter_data = payload.get("properties", {}).get("parameter", {})
    if not parameter_data:
        return None

    date_keys = sorted(
        {day for series in parameter_data.values() for day in series.keys()}
    )
    if not date_keys:
        return None

    frame = pd.DataFrame({"date": date_keys})
    for param in parameters:
        series = parameter_data.get(param, {})
        frame[param] = [series.get(day, pd.NA) for day in date_keys]

    frame["lat"] = lat
    frame["lon"] = lon
    return frame


def build_grid(latitudes: Iterable[int], longitudes: Iterable[int]) -> List[Tuple[int, int]]:
    return list(itertools.product(latitudes, longitudes))


def ingest_global_grid(output_path: Path, config: GridConfig = GridConfig()) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    start, end = _normalize_dates(config.days)
    grid = build_grid(config.latitudes, config.longitudes)

    frames: List[pd.DataFrame] = []
    for idx, (lat, lon) in enumerate(grid, start=1):
        frame = _fetch_nasa_power_point(
            lat=lat,
            lon=lon,
            start=start,
            end=end,
            parameters=config.parameters,
        )
        if frame is not None:
            frames.append(frame)

        if config.requests_per_pause > 0 and idx % config.requests_per_pause == 0:
            time.sleep(config.pause_seconds)

    if not frames:
        raise RuntimeError("No data retrieved from NASA POWER for the configured grid.")

    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"])
    df.sort_values(["date", "lat", "lon"], inplace=True)
    df.reset_index(drop=True, inplace=True)
    df.to_csv(output_path, index=False)
    return output_path


def main() -> None:
    output_path = Path("data/raw/global_features_raw.csv")
    path = ingest_global_grid(output_path=output_path)
    print(f"Global raw features saved to {path}")


if __name__ == "__main__":
    main()
