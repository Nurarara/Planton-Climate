from __future__ import annotations

import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import train_test_split

FEATURES_PATH = Path("data/processed/drought_features_global.parquet")
MODELS_DIR = Path("data/models")


def load_features(path: Path = FEATURES_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Feature file not found: {path}")
    df = pd.read_parquet(path)
    numeric_cols = ["T2M", "PRECTOT", "RH2M", "dryness_index", "rain_anomaly"]
    df[numeric_cols] = df[numeric_cols].astype(float)
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
    df[numeric_cols] = df[numeric_cols].fillna(0.0)
    return df


def train_drought_model(df: pd.DataFrame) -> Path:
    X = df[["T2M", "PRECTOT", "RH2M", "rain_anomaly"]]
    y = df["dryness_index"]
    model = LinearRegression()
    model.fit(X, y)
    output_path = MODELS_DIR / "drought_model.pkl"
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)
    return output_path


def train_flood_model(df: pd.DataFrame) -> Path:
    X = df[["PRECTOT", "rain_anomaly", "RH2M"]]
    threshold = df["rain_anomaly"].mean()
    y = (df["rain_anomaly"] > threshold).astype(int)
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    output_path = MODELS_DIR / "flood_model.pkl"
    joblib.dump(model, output_path)
    return output_path


def train_heatwave_model(df: pd.DataFrame) -> Path:
    X = df[["T2M", "RH2M", "dryness_index"]]
    y = df["heatwave_flag"].astype(int)
    X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)
    model = LogisticRegression(max_iter=200)
    model.fit(X_train, y_train)
    output_path = MODELS_DIR / "heatwave_model.pkl"
    joblib.dump(model, output_path)
    return output_path


def main() -> None:
    df = load_features()
    drought_path = train_drought_model(df)
    flood_path = train_flood_model(df)
    heatwave_path = train_heatwave_model(df)
    print(f"Drought model saved to {drought_path}")
    print(f"Flood model saved to {flood_path}")
    print(f"Heatwave model saved to {heatwave_path}")


if __name__ == "__main__":
    main()
