from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import pandas as pd

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from ingestion.heatwave_api import save_heatwave_daily
from ingestion.nasa_api import save_nasa_power
from ingestion.openmeteo_api import save_openmeteo_daily
from models.drought_model import train_drought_model
from models.flood_model import train_flood_model
from models.heatwave_model import train_heatwave_model
from pipeline.city_registry import City, load_cities
from processing.compute_features import (
    compute_drought_features,
    compute_flood_features,
    compute_heatwave_features,
)
from risk_engine.climate_index import (
    compute_drought_risk,
    compute_flood_risk,
    compute_heatwave_risk,
)
from utils.helpers import save_dataframe

RAW_ROOT = Path("data/raw")
PROCESSED_ROOT = Path("data/processed")
MODELS_ROOT = Path("data/models")


def run_city_pipeline(city: City, days: int = 60) -> Dict[str, Path]:
    slug = city.slug
    raw_dir = RAW_ROOT / slug
    raw_dir.mkdir(parents=True, exist_ok=True)

    drought_raw = raw_dir / "nasa_power.csv"
    flood_raw = raw_dir / "flood_openmeteo.csv"
    heatwave_raw = raw_dir / "heatwave_openmeteo.csv"

    nasa_saved = save_nasa_power(city=city, output_path=drought_raw, days=days)
    if nasa_saved is None:
        raise RuntimeError(f"NASA POWER data unavailable for {city.name}")
    save_openmeteo_daily(city=city, output_path=flood_raw)
    save_heatwave_daily(city=city, output_path=heatwave_raw)

    drought_features_path = PROCESSED_ROOT / f"{slug}_drought_features.csv"
    flood_features_path = PROCESSED_ROOT / f"{slug}_flood_features.csv"
    heatwave_features_path = PROCESSED_ROOT / f"{slug}_heatwave_features.csv"

    compute_drought_features(str(drought_raw), str(drought_features_path))
    compute_flood_features(str(flood_raw), str(flood_features_path))
    compute_heatwave_features(str(heatwave_raw), str(heatwave_features_path))

    drought_forecast_path = MODELS_ROOT / f"{slug}_drought_forecast.csv"
    flood_forecast_path = MODELS_ROOT / f"{slug}_flood_forecast.csv"
    heatwave_forecast_path = MODELS_ROOT / f"{slug}_heatwave_forecast.csv"

    train_drought_model(
        data_path=str(drought_features_path),
        save_path=str(drought_forecast_path),
    )
    train_flood_model(
        data_path=str(flood_features_path),
        save_path=str(flood_forecast_path),
    )
    train_heatwave_model(
        data_path=str(heatwave_features_path),
        save_path=str(heatwave_forecast_path),
    )

    drought_risk_path = MODELS_ROOT / f"{slug}_drought_risk.csv"
    flood_risk_path = MODELS_ROOT / f"{slug}_flood_risk.csv"
    heatwave_risk_path = MODELS_ROOT / f"{slug}_heatwave_risk.csv"

    compute_drought_risk(
        forecast_path=drought_forecast_path,
        save_path=drought_risk_path,
    )
    compute_flood_risk(
        forecast_path=flood_forecast_path,
        save_path=flood_risk_path,
    )
    compute_heatwave_risk(
        forecast_path=heatwave_forecast_path,
        save_path=heatwave_risk_path,
    )

    return {
        "drought": drought_risk_path,
        "flood": flood_risk_path,
        "heatwave": heatwave_risk_path,
    }


def aggregate_risk_outputs(
    cities: Iterable[City],
    city_risk_paths: Dict[str, Dict[str, Path]],
) -> None:
    records: List[pd.DataFrame] = []
    city_map = {city.slug: city for city in cities}

    for slug, hazard_paths in city_risk_paths.items():
        city = city_map[slug]
        for hazard, risk_path in hazard_paths.items():
            if not risk_path.exists():
                continue
            df = pd.read_csv(risk_path, parse_dates=["date"])
            df["hazard"] = hazard
            if "city" not in df.columns and "location" in df.columns:
                df["city"] = df["location"]
            df["city"] = df.get("city", city.name)
            df["country"] = df.get("country", city.country)
            df["lat"] = df.get("lat", city.latitude)
            df["lon"] = df.get("lon", city.longitude)
            records.append(df)

    if not records:
        return

    all_risks = pd.concat(records, ignore_index=True)
    all_risks.sort_values(["hazard", "date", "city"], inplace=True)
    save_dataframe(all_risks, str(MODELS_ROOT / "all_cities_risk.csv"))
    today = date.today().strftime("%Y%m%d")
    all_risks.to_parquet(MODELS_ROOT / f"all_cities_risk_{today}.parquet", index=False)

    country_summary = (
        all_risks.groupby(["hazard", "country", "date"], as_index=False)["risk_score"]
        .mean()
        .rename(columns={"risk_score": "mean_risk_score"})
    )
    save_dataframe(country_summary, str(MODELS_ROOT / "country_risk_summary.csv"))
    country_summary.to_csv(
        MODELS_ROOT / f"country_summary_{today}.csv", index=False
    )

    all_risks["rank"] = (
        all_risks.groupby(["hazard", "date"])["risk_score"]
        .rank(method="first", ascending=False)
    )
    top_cities = all_risks[all_risks["rank"] <= 10].copy()
    top_cities.sort_values(["hazard", "date", "rank"], inplace=True)
    save_dataframe(top_cities, str(MODELS_ROOT / "top_cities_risk.csv"))

    drought_global = all_risks[all_risks["hazard"] == "drought"]
    if not drought_global.empty:
        drought_global.to_parquet(
            MODELS_ROOT / f"drought_risk_global_{today}.parquet", index=False
        )


def run_all_cities(max_workers: Optional[int] = None, days: int = 60) -> None:
    cities = load_cities()
    if not cities:
        raise RuntimeError("No cities configured. Populate config/cities.csv first.")

    results: Dict[str, Dict[str, Path]] = {}
    errors: Dict[str, Exception] = {}
    workers = max_workers or min(4, len(cities))

    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_map = {
            executor.submit(run_city_pipeline, city, days): city.slug for city in cities
        }
        for future in as_completed(future_map):
            slug = future_map[future]
            try:
                results[slug] = future.result()
            except Exception as exc:  # pragma: no cover - logging path
                errors[slug] = exc

    if errors:
        for slug, exc in errors.items():
            print(f"[WARN] Pipeline failed for {slug}: {exc}")

    aggregate_risk_outputs(cities, results)


if __name__ == "__main__":
    run_all_cities()
