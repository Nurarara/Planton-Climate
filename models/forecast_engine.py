from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Dict

import joblib
import numpy as np
import pandas as pd


MODELS_DIR = Path("data/models")
FEATURES_DIR = Path("data/processed")
FORECAST_DAYS = 7


def fetch_recent_snapshot() -> pd.DataFrame:
    candidates = sorted(FEATURES_DIR.glob("features_global_*.parquet"))
    if not candidates:
        raise FileNotFoundError(
            "No global feature parquet files found. Run processing/global_transform.py first."
        )
    latest = candidates[-1]
    df = pd.read_parquet(latest)
    df["date"] = pd.to_datetime(df["date"])
    df.sort_values(["lat", "lon", "date"], inplace=True)
    return df


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["dryness_index"] = df["T2M"] / (df["RH2M"].fillna(0) + 1e-5)
    df["heatwave_flag"] = (df["T2M"] > 35).astype(int)
    rolling_mean = df.groupby(["lat", "lon"])["PRECTOT"].transform(
        lambda s: s.rolling(window=30, min_periods=1).mean()
    )
    df["rain_anomaly"] = df["PRECTOT"] - rolling_mean
    df[["T2M", "PRECTOT", "RH2M", "rain_anomaly"]] = df[
        ["T2M", "PRECTOT", "RH2M", "rain_anomaly"]
    ].fillna(0.0)
    df["dryness_index"] = df["dryness_index"].fillna(0.0)
    df["lat"] = df["lat"].astype(float)
    df["lon"] = df["lon"].astype(float)
    latest = df.groupby(["lat", "lon"], as_index=False).tail(1)
    return latest


def normalize_scores(values: np.ndarray) -> np.ndarray:
    if values.size == 0:
        return values
    min_val = values.min()
    max_val = values.max()
    if max_val - min_val < 1e-6:
        return np.zeros_like(values)
    return (values - min_val) / (max_val - min_val)


def assign_levels(scores: np.ndarray) -> pd.Series:
    levels = []
    for score in scores:
        if score < 0.33:
            levels.append("Low")
        elif score < 0.66:
            levels.append("Medium")
        else:
            levels.append("High")
    return pd.Series(levels)


def forecast_drought(df: pd.DataFrame) -> pd.DataFrame:
    model = joblib.load(MODELS_DIR / "drought_model.pkl")
    X = df[["T2M", "PRECTOT", "RH2M", "rain_anomaly"]]
    preds = model.predict(X)
    scores = normalize_scores(preds)
    levels = assign_levels(scores)
    return build_forecast_frame(df, scores, levels, hazard="drought")


def forecast_flood(df: pd.DataFrame) -> pd.DataFrame:
    model = joblib.load(MODELS_DIR / "flood_model.pkl")
    X = df[["PRECTOT", "rain_anomaly", "RH2M"]]
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        if proba.shape[1] == 1:
            scores = np.zeros(len(X))
        else:
            scores = proba[:, 1]
    else:
        scores = model.predict(X)
        scores = normalize_scores(scores)
    levels = assign_levels(scores)
    return build_forecast_frame(df, scores, levels, hazard="flood")


def forecast_heatwave(df: pd.DataFrame) -> pd.DataFrame:
    model = joblib.load(MODELS_DIR / "heatwave_model.pkl")
    X = df[["T2M", "RH2M", "dryness_index"]]
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        if proba.shape[1] == 1:
            scores = np.zeros(len(X))
        else:
            scores = proba[:, 1]
    else:
        scores = model.predict(X)
        scores = normalize_scores(scores)
    levels = assign_levels(scores)
    return build_forecast_frame(df, scores, levels, hazard="heatwave")


def build_forecast_frame(
    df: pd.DataFrame, scores: np.ndarray, levels: pd.Series, hazard: str
) -> pd.DataFrame:
    base_date = df["date"].max().date() + timedelta(days=1)
    future_dates = [base_date + timedelta(days=i) for i in range(FORECAST_DAYS)]
    records = []
    for future_date in future_dates:
        tmp = df[["lat", "lon"]].copy()
        tmp["date"] = future_date
        tmp["risk_score"] = scores
        tmp["risk_level"] = levels.values
        tmp["hazard"] = hazard
        records.append(tmp)
    forecast_df = pd.concat(records, ignore_index=True)
    return forecast_df


def save_forecasts(dfs: Dict[str, pd.DataFrame]) -> Dict[str, Path]:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    today = date.today().strftime("%Y%m%d")
    outputs: Dict[str, Path] = {}
    for hazard, frame in dfs.items():
        path = MODELS_DIR / f"{hazard}_risk_global_{today}.parquet"
        frame.to_parquet(path, index=False)
        outputs[hazard] = path
        print(f"Saved {hazard} forecast to {path}")
    return outputs


def main() -> None:
    recent = fetch_recent_snapshot()
    latest = prepare_features(recent)
    drought_forecast = forecast_drought(latest)
    flood_forecast = forecast_flood(latest)
    heatwave_forecast = forecast_heatwave(latest)
    save_forecasts(
        {
            "drought": drought_forecast,
            "flood": flood_forecast,
            "heatwave": heatwave_forecast,
        }
    )


if __name__ == "__main__":
    main()
