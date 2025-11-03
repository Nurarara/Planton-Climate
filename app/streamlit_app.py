from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import streamlit as st  # type: ignore[import-not-found]

try:
    import altair as alt  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    alt = None

import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from pipeline.city_registry import City, load_cities

DATA_MODELS = Path("data/models")
DATA_PROCESSED = Path("data/processed")

RISK_COLOR_MAP = {"Low": "#6ddc6d", "Medium": "#ffd166", "High": "#ef476f"}
LINE_COLOR = "#1f77b4"

HAZARDS: Dict[str, Dict[str, str]] = {
    "Drought": {
        "key": "drought",
        "value_column": "prediction",
        "value_label": "Predicted Dryness",
        "history_column": "dryness_index",
        "history_label": "Historical Dryness Index",
    },
    "Flood": {
        "key": "flood",
        "value_column": "rainfall_7d_prediction",
        "value_label": "Projected 7-day Rainfall (mm)",
        "history_column": "rainfall",
        "history_label": "Daily Rainfall (mm)",
    },
    "Heatwave": {
        "key": "heatwave",
        "value_column": "max_temp_7d_prediction",
        "value_label": "Projected 7-day Max Temperature (°C)",
        "history_column": "max_temp",
        "history_label": "Daily Max Temperature (°C)",
    },
}


@st.cache_data(show_spinner=False)
def _load_csv(path: str) -> Optional[pd.DataFrame]:
    csv_path = Path(path)
    if not csv_path.exists():
        return None
    df = pd.read_csv(csv_path, parse_dates=["date"])
    return None if df.empty else df


@st.cache_data(show_spinner=False)
def load_risk_data() -> Optional[pd.DataFrame]:
    return _load_csv(str(DATA_MODELS / "all_cities_risk.csv"))


@st.cache_data(show_spinner=False)
def load_top_cities() -> Optional[pd.DataFrame]:
    path = DATA_MODELS / "top_cities_risk.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, parse_dates=["date"])
    return None if df.empty else df


@st.cache_data(show_spinner=False)
def load_country_summary() -> Optional[pd.DataFrame]:
    path = DATA_MODELS / "country_risk_summary.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, parse_dates=["date"])
    return None if df.empty else df


@st.cache_data(show_spinner=False)
def load_features(slug: str, hazard_key: str) -> Optional[pd.DataFrame]:
    path = DATA_PROCESSED / f"{slug}_{hazard_key}_features.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, parse_dates=["date"])
    return None if df.empty else df


def _render_risk_chart(df: pd.DataFrame, value_column: str, value_label: str) -> None:
    if df.empty:
        st.info("No records available for the selected filters.")
        return

    if alt:
        color_scale = alt.Scale(domain=list(RISK_COLOR_MAP.keys()), range=list(RISK_COLOR_MAP.values()))
        base = alt.Chart(df).encode(x=alt.X("date:T", title="Date"))
        line = base.mark_line(color=LINE_COLOR).encode(
            y=alt.Y(f"{value_column}:Q", title=value_label),
            tooltip=["date:T", alt.Tooltip(f"{value_column}:Q", title=value_label), "risk_level:N"],
        )
        points = base.mark_point(size=85, filled=True).encode(
            y=alt.Y(f"{value_column}:Q", title=value_label),
            color=alt.Color("risk_level:N", scale=color_scale, title="Risk Level"),
            tooltip=["date:T", f"{value_column}:Q", "risk_level:N"],
        )
        st.altair_chart((line + points).properties(height=340), use_container_width=True)
    else:
        st.line_chart(df.set_index("date")[value_column])


def _render_history_chart(df: pd.DataFrame, value_column: str, value_label: str) -> None:
    if df.empty:
        st.info("No history available for the selected filters.")
        return

    if alt:
        chart = (
            alt.Chart(df)
            .mark_line(color=LINE_COLOR)
            .encode(
                x=alt.X("date:T", title="Date"),
                y=alt.Y(f"{value_column}:Q", title=value_label),
            )
            .properties(height=280)
        )
        st.altair_chart(chart, use_container_width=True)
    else:
        st.line_chart(df.set_index("date")[value_column])


def _render_insights(df: pd.DataFrame, value_column: str, value_label: str) -> None:
    latest = df.iloc[-1]
    st.markdown(
        f"""
        - **Last forecast date:** {latest['date'].date()}
        - **{value_label}:** `{latest[value_column]:.2f}`
        - **Risk level:** **{latest['risk_level']}**
        - **Risk score:** `{latest['risk_score']:.2f}`
        """
    )


def main() -> None:
    st.set_page_config(
        page_title="GaiaSense - Climate Risk AI",
        page_icon=":globe_with_meridians:",
        layout="wide",
    )

    st.title("GaiaSense Climate Risk Dashboard")
    st.caption("Multi-hazard, multi-city forecasts powered by open data pipelines.")

    risk_df = load_risk_data()
    if risk_df is None:
        st.error("Run the Phase 3A pipeline to generate risk outputs before launching the dashboard.")
        return

    cities = load_cities()
    city_lookup = {city.name: city for city in cities}

    st.sidebar.header("Controls")
    hazard_label = st.sidebar.selectbox("Hazard", list(HAZARDS.keys()))
    hazard_cfg = HAZARDS[hazard_label]
    hazard_df = risk_df[risk_df["hazard"] == hazard_cfg["key"]].copy()

    available_cities = sorted(hazard_df["city"].dropna().unique())
    if not available_cities:
        st.warning("No city data available for the selected hazard.")
        return

    selected_city_name = st.sidebar.selectbox("City", available_cities, index=0)
    selected_city = city_lookup.get(selected_city_name)

    date_min = hazard_df["date"].min().date()
    date_max = hazard_df["date"].max().date()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
    )

    if isinstance(date_range, (tuple, list)):
        start_date, end_date = date_range
    else:
        start_date = end_date = date_range
    if start_date > end_date:
        start_date, end_date = end_date, start_date

    start_ts = pd.to_datetime(start_date)
    end_ts = pd.to_datetime(end_date)

    city_risk = hazard_df[
        (hazard_df["city"] == selected_city_name)
        & (hazard_df["date"] >= start_ts)
        & (hazard_df["date"] <= end_ts)
    ].copy()

    st.sidebar.markdown("---")
    show_forecast_table = st.sidebar.checkbox("Show forecast table", value=False)
    show_history_chart = st.sidebar.checkbox("Show historical chart", value=False)

    st.subheader(f"{hazard_label} Risk Forecast — {selected_city_name}")
    if city_risk.empty:
        st.info("No forecast data matches the selected filters.")
    else:
        _render_risk_chart(
            city_risk,
            value_column=hazard_cfg["value_column"],
            value_label=hazard_cfg["value_label"],
        )
        _render_insights(
            city_risk,
            value_column=hazard_cfg["value_column"],
            value_label=hazard_cfg["value_label"],
        )

    if show_history_chart and selected_city:
        features = load_features(selected_city.slug, hazard_cfg["key"])
        if features is None:
            st.warning("Historical features not found for this city and hazard.")
        else:
            history = features[
                (features["date"] >= start_ts) & (features["date"] <= end_ts)
            ].copy()
            st.subheader(hazard_cfg["history_label"])
            _render_history_chart(
                history,
                value_column=hazard_cfg["history_column"],
                value_label=hazard_cfg["history_label"],
            )

    if show_forecast_table and not city_risk.empty:
        st.subheader("Forecast Table")
        st.dataframe(city_risk)

    st.markdown("---")
    st.subheader("All Cities Overview")
    top_cities = load_top_cities()
    if top_cities is None:
        st.info("Top cities data unavailable. Run the pipeline to refresh aggregated metrics.")
    else:
        hazard_top = top_cities[top_cities["hazard"] == hazard_cfg["key"]].copy()
        if hazard_top.empty:
            st.info("No ranked risk data for this hazard yet.")
        else:
            latest_date = hazard_top["date"].max()
            latest_slice = hazard_top[hazard_top["date"] == latest_date].copy()
            latest_slice = latest_slice.sort_values("rank")
            st.markdown(f"**Top 10 High-Risk Cities — {hazard_label} ({latest_date.date()})**")
            display_cols = ["rank", "city", "country", "risk_level", "risk_score"]
            extra_value = hazard_cfg["value_column"]
            if extra_value in latest_slice.columns:
                display_cols.append(extra_value)
            st.dataframe(latest_slice[display_cols])

    country_summary = load_country_summary()
    if country_summary is not None:
        hazard_summary = country_summary[country_summary["hazard"] == hazard_cfg["key"]].copy()
        if not hazard_summary.empty:
            latest_date = hazard_summary["date"].max()
            latest_country = hazard_summary[hazard_summary["date"] == latest_date]
            st.markdown(f"**Country Mean Risk — {hazard_label} ({latest_date.date()})**")
            st.dataframe(
                latest_country.sort_values("mean_risk_score", ascending=False)[
                    ["country", "mean_risk_score"]
                ]
            )


if __name__ == "__main__":
    main()
