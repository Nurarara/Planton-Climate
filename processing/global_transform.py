from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd


def load_raw(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Raw global features not found at {path}")
    df = pd.read_csv(path, parse_dates=["date"])
    return df


def compute_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(subset=["T2M", "PRECTOT", "RH2M"], how="all")
    df = df.drop_duplicates(subset=["date", "lat", "lon"])
    df.sort_values(["lat", "lon", "date"], inplace=True)

    numeric_cols = ["T2M", "PRECTOT", "RH2M"]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")

    df["dryness_index"] = df["T2M"] / (df["RH2M"].fillna(0) + 1e-5)

    rolling_mean = df.groupby(["lat", "lon"])["PRECTOT"].transform(
        lambda s: s.rolling(window=30, min_periods=1).mean()
    )
    df["rain_anomaly"] = df["PRECTOT"] - rolling_mean

    round_cols = numeric_cols + ["dryness_index", "rain_anomaly"]
    df[round_cols] = df[round_cols].round(4)
    return df


def save_parquet(df: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    today = date.today().strftime("%Y%m%d")
    output_path = output_dir / f"features_global_{today}.parquet"
    df.to_parquet(output_path, index=False)
    return output_path


def main() -> None:
    raw_path = Path("data/raw/global_features_raw.csv")
    processed_dir = Path("data/processed")
    df = load_raw(raw_path)
    transformed = compute_derived_features(df)
    output_path = save_parquet(transformed, processed_dir)
    print(f"Processed global features saved to {output_path}")


if __name__ == "__main__":
    main()
