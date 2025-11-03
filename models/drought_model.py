from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from utils.helpers import save_dataframe


class DroughtTrendModel:
    """Simple linear trend model for drought dryness index."""

    def __init__(self) -> None:
        self._slope: Optional[float] = None
        self._intercept: Optional[float] = None

    def fit(self, dataset: pd.DataFrame) -> None:
        """Fit the regression on ordinal date to model dryness trend."""
        features, target = _prepare_features(dataset)
        # Fit slope and intercept using least squares: y = m * x + b
        x = features.squeeze()
        y = target
        x_mean = x.mean()
        y_mean = y.mean()
        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)
        if denominator == 0:
            raise ValueError("Cannot fit model: all date values are identical.")
        self._slope = numerator / denominator
        self._intercept = y_mean - self._slope * x_mean

    def forecast(self, history: pd.DataFrame, horizon: int = 15) -> pd.DataFrame:
        """Generate a linear trend forecast for the requested horizon."""
        if horizon <= 0:
            raise ValueError("horizon must be a positive integer")
        if self._slope is None or self._intercept is None:
            raise RuntimeError("Model must be fitted before forecasting.")

        last_date = history["date"].max()
        future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=horizon)

        future_ordinals = np.array([d.toordinal() for d in future_dates])
        predictions = self._slope * future_ordinals + self._intercept

        return pd.DataFrame({"date": future_dates, "prediction": predictions})


def _prepare_features(dataset: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Convert dataframe into regression-friendly arrays."""
    if "date" not in dataset.columns or "dryness_index" not in dataset.columns:
        raise KeyError("dataset must contain 'date' and 'dryness_index' columns")

    dataset = dataset.copy()
    dataset["date"] = pd.to_datetime(dataset["date"])
    X = np.array([[dt.toordinal()] for dt in dataset["date"]])
    y = dataset["dryness_index"].to_numpy()
    return X, y


def train_drought_model(
    data_path: str = "data/processed/drought_features.csv",
    save_path: Optional[str] = "data/models/drought_forecast.csv",
    forecast_horizon: int = 15,
) -> pd.DataFrame:
    """Train the drought trend model and optionally persist forecasts."""
    dataset = pd.read_csv(data_path, parse_dates=["date"])

    model = DroughtTrendModel()
    model.fit(dataset)

    forecast = model.forecast(dataset, horizon=forecast_horizon)
    for col in ("city", "country", "lat", "lon"):
        if col in dataset.columns:
            forecast[col] = dataset[col].iloc[-1]

    if save_path:
        save_dataframe(forecast, save_path)
        print(f"Forecast saved to {save_path}")

    return forecast


if __name__ == "__main__":
    output = train_drought_model()
    print(output.tail())
