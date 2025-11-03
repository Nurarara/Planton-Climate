from __future__ import annotations

from pathlib import Path

import pandas as pd


def compute_drought_features(
    csv_path: str, save_path: str = "data/processed/drought_features.csv"
) -> pd.DataFrame:
    """Compute derived features like temperature anomaly and dryness index."""
    df = pd.read_csv(csv_path, parse_dates=["date"]).sort_values("date")

    humidity_mean = df["humidity"].mean()
    df["humidity"] = df["humidity"].fillna(humidity_mean)
    if "rain" in df.columns:
        df["rain"] = df["rain"].fillna(0)

    df["temp_rolling"] = df["temp"].rolling(window=7, min_periods=1).mean()
    df["temp_anomaly"] = df["temp"] - df["temp"].mean()
    df["dryness_index"] = (
        df["temp_anomaly"].clip(lower=0) * (100 - df["humidity"])
    ) / 100

    _persist_dataframe(df, save_path)
    print(f"Processed dataset saved to {save_path}")
    return df


def compute_flood_features(
    csv_path: str, save_path: str = "data/processed/flood_features.csv"
) -> pd.DataFrame:
    """Derive rainfall accumulation and anomaly metrics for flood modeling."""
    df = pd.read_csv(csv_path, parse_dates=["date"]).sort_values("date")

    if "precipitation_sum" not in df.columns:
        raise KeyError("Expected 'precipitation_sum' column in flood raw data.")

    df.rename(columns={"precipitation_sum": "rainfall"}, inplace=True)
    df["rainfall"] = df["rainfall"].fillna(0)

    df["rainfall_3d_total"] = df["rainfall"].rolling(window=3, min_periods=1).sum()
    df["rainfall_7d_total"] = df["rainfall"].rolling(window=7, min_periods=1).sum()

    rolling_mean = df["rainfall"].rolling(window=30, min_periods=1).mean()
    rolling_std = df["rainfall"].rolling(window=30, min_periods=1).std().fillna(0)

    safe_std = rolling_std.replace(0, 1e-6)
    df["rainfall_zscore"] = (df["rainfall"] - rolling_mean) / safe_std

    _persist_dataframe(df, save_path)
    print(f"Flood feature dataset saved to {save_path}")
    return df


def compute_heatwave_features(
    csv_path: str, save_path: str = "data/processed/heatwave_features.csv"
) -> pd.DataFrame:
    """Extract temperature-based features for heatwave projections."""
    df = pd.read_csv(csv_path, parse_dates=["date"]).sort_values("date")

    required = {
        "temperature_2m_max": "max_temp",
        "temperature_2m_min": "min_temp",
        "apparent_temperature_max": "apparent_temp",
        "relative_humidity_2m_max": "humidity_max",
    }
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {', '.join(missing)}")

    df = df.rename(columns=required)
    df["humidity_max"] = df["humidity_max"].fillna(df["humidity_max"].mean())

    df["max_temp_3d_avg"] = df["max_temp"].rolling(window=3, min_periods=1).mean()
    df["max_temp_7d_avg"] = df["max_temp"].rolling(window=7, min_periods=1).mean()

    baseline_mean = df["max_temp"].rolling(window=30, min_periods=7).mean()
    baseline_std = df["max_temp"].rolling(window=30, min_periods=7).std().fillna(0)
    safe_std = baseline_std.replace(0, 1e-6)
    df["temp_zscore"] = (df["max_temp"] - baseline_mean) / safe_std

    df["heatwave_index"] = (
        df["temp_zscore"].clip(lower=0) * (100 - df["humidity_max"]) / 100
    )

    _persist_dataframe(df, save_path)
    print(f"Heatwave feature dataset saved to {save_path}")
    return df


def _persist_dataframe(df: pd.DataFrame, output_path: str) -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


if __name__ == "__main__":
    drought = compute_drought_features("data/raw/nasa_delhi_sample.csv")
    print(drought.head(5))

    flood = compute_flood_features("data/raw/openmeteo_delhi_daily.csv")
    print(flood.head(5))

    heatwave = compute_heatwave_features("data/raw/heatwave_delhi_daily.csv")
    print(heatwave.head(5))
