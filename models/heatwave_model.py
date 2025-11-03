from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from utils.helpers import save_dataframe


@dataclass
class HeatwaveTrendModel:
    """Simple linear model for forecasting max temperature anomalies."""

    slope: Optional[float] = None
    intercept: Optional[float] = None

    def fit(self, dataset: pd.DataFrame) -> None:
        if "max_temp_7d_avg" not in dataset.columns:
            raise KeyError("Dataset must contain 'max_temp_7d_avg'.")

        features, target = _prepare_features(
            dataset["date"],
            dataset["max_temp_7d_avg"],
        )
        x = features.squeeze()
        y = target

        x_mean = x.mean()
        y_mean = y.mean()
        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)
        if denominator == 0:
            raise ValueError("Cannot fit model: insufficient variance in date values.")

        self.slope = numerator / denominator
        self.intercept = y_mean - self.slope * x_mean

    def forecast(self, history: pd.Series, horizon: int = 7) -> pd.DataFrame:
        if self.slope is None or self.intercept is None:
            raise RuntimeError("Model must be fitted before forecasting.")
        if horizon <= 0:
            raise ValueError("horizon must be a positive integer.")

        final_date = history.max()
        future_dates = pd.date_range(start=final_date + pd.Timedelta(days=1), periods=horizon)
        future_ordinals = np.array([d.toordinal() for d in future_dates])
        predictions = self.slope * future_ordinals + self.intercept

        return pd.DataFrame(
            {
                "date": future_dates,
                "max_temp_7d_prediction": predictions,
            }
        )


def train_heatwave_model(
    data_path: str = "data/processed/heatwave_features.csv",
    save_path: str = "data/models/heatwave_forecast.csv",
    forecast_horizon: int = 7,
) -> pd.DataFrame:
    dataset = pd.read_csv(data_path, parse_dates=["date"]).sort_values("date")

    model = HeatwaveTrendModel()
    model.fit(dataset)

    forecast = model.forecast(dataset["date"], horizon=forecast_horizon)
    for col in ("city", "country", "lat", "lon"):
        if col in dataset.columns:
            forecast[col] = dataset[col].iloc[-1]

    save_dataframe(forecast, save_path)
    print(f"Heatwave forecast saved to {save_path}")
    return forecast


def _prepare_features(dates: pd.Series, target: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    date_ordinals = np.array([[d.toordinal()] for d in pd.to_datetime(dates)])
    target_array = target.to_numpy()
    return date_ordinals, target_array


if __name__ == "__main__":
    result = train_heatwave_model()
    print(result.head())
