from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import pandas as pd


@dataclass(frozen=True)
class City:
    name: str
    country: str
    latitude: float
    longitude: float

    @property
    def slug(self) -> str:
        return (
            self.name.lower()
            .replace(" ", "_")
            .replace("-", "_")
            .replace(",", "")
        )


def load_cities(path: Path | str = Path("config/cities.csv")) -> List[City]:
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"City configuration file not found at {csv_path}")

    df = pd.read_csv(csv_path)
    required = {"city", "country", "lat", "lon"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in city config: {', '.join(sorted(missing))}")

    cities = [
        City(
            name=row["city"],
            country=row["country"],
            latitude=float(row["lat"]),
            longitude=float(row["lon"]),
        )
        for _, row in df.iterrows()
    ]

    return cities
