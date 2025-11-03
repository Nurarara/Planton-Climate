from __future__ import annotations

from pathlib import Path

import pandas as pd

from utils.helpers import save_dataframe

DEFAULT_DROUGHT_FORECAST = Path("data/models/drought_forecast.csv")
DEFAULT_DROUGHT_RISK = Path("data/models/drought_risk.csv")
DEFAULT_FLOOD_FORECAST = Path("data/models/flood_forecast.csv")
DEFAULT_FLOOD_RISK = Path("data/models/flood_risk.csv")
DEFAULT_HEATWAVE_FORECAST = Path("data/models/heatwave_forecast.csv")
DEFAULT_HEATWAVE_RISK = Path("data/models/heatwave_risk.csv")


def compute_drought_risk(
    forecast_path: Path | str = DEFAULT_DROUGHT_FORECAST,
    save_path: Path | str = DEFAULT_DROUGHT_RISK,
) -> pd.DataFrame:
    """Convert forecasted dryness index into risk categories."""
    forecast_file = Path(forecast_path)
    if not forecast_file.exists():
        raise FileNotFoundError(
            f"Missing drought forecast file at {forecast_file}. "
            "Run models.drought_model.train_drought_model() first."
        )

    df = pd.read_csv(forecast_file, parse_dates=["date"])
    if "prediction" not in df.columns:
        raise KeyError(
            "Forecast file must contain a 'prediction' column. "
            "Ensure it was produced by the current drought model."
        )

    min_pred = df["prediction"].min()
    max_pred = df["prediction"].max()
    if min_pred == max_pred:
        df["risk_score"] = 0.0
    else:
        df["risk_score"] = (df["prediction"] - min_pred) / (max_pred - min_pred)

    df["risk_level"] = df["risk_score"].apply(_classify_risk)

    save_dataframe(df, str(Path(save_path)))
    print(f"Drought risk saved to {save_path}")
    return df


def compute_flood_risk(
    forecast_path: Path | str = DEFAULT_FLOOD_FORECAST,
    save_path: Path | str = DEFAULT_FLOOD_RISK,
) -> pd.DataFrame:
    """Convert rainfall accumulation forecasts into flood risk categories."""
    forecast_file = Path(forecast_path)
    if not forecast_file.exists():
        raise FileNotFoundError(
            f"Missing flood forecast file at {forecast_file}. "
            "Run models.flood_model.train_flood_model() first."
        )

    df = pd.read_csv(forecast_file, parse_dates=["date"])
    if "rainfall_7d_prediction" not in df.columns:
        raise KeyError(
            "Forecast file must contain 'rainfall_7d_prediction'. "
            "Ensure it was produced by the current flood model."
        )

    min_pred = df["rainfall_7d_prediction"].min()
    max_pred = df["rainfall_7d_prediction"].max()
    if min_pred == max_pred:
        df["risk_score"] = 0.0
    else:
        df["risk_score"] = (df["rainfall_7d_prediction"] - min_pred) / (
            max_pred - min_pred
        )

    df["risk_level"] = df["risk_score"].apply(_classify_risk)

    save_dataframe(df, str(Path(save_path)))
    print(f"Flood risk saved to {save_path}")
    return df


def compute_heatwave_risk(
    forecast_path: Path | str = DEFAULT_HEATWAVE_FORECAST,
    save_path: Path | str = DEFAULT_HEATWAVE_RISK,
) -> pd.DataFrame:
    """Convert temperature forecasts into heatwave risk categories."""
    forecast_file = Path(forecast_path)
    if not forecast_file.exists():
        raise FileNotFoundError(
            f"Missing heatwave forecast file at {forecast_file}. "
            "Run models.heatwave_model.train_heatwave_model() first."
        )

    df = pd.read_csv(forecast_file, parse_dates=["date"])
    if "max_temp_7d_prediction" not in df.columns:
        raise KeyError(
            "Forecast file must contain 'max_temp_7d_prediction'. "
            "Ensure it was produced by the current heatwave model."
        )

    min_pred = df["max_temp_7d_prediction"].min()
    max_pred = df["max_temp_7d_prediction"].max()
    if min_pred == max_pred:
        df["risk_score"] = 0.0
    else:
        df["risk_score"] = (df["max_temp_7d_prediction"] - min_pred) / (
            max_pred - min_pred
        )

    df["risk_level"] = df["risk_score"].apply(_classify_risk)

    save_dataframe(df, str(Path(save_path)))
    print(f"Heatwave risk saved to {save_path}")
    return df


def _classify_risk(score: float) -> str:
    """Bucket a risk score into qualitative levels."""
    if score < 0.33:
        return "Low"
    if score < 0.66:
        return "Medium"
    return "High"


if __name__ == "__main__":
    compute_drought_risk()
