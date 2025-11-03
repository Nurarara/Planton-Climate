from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Dict, Tuple
import sys

import altair as alt
import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from utils.query_bigquery import query_bigquery

DATASET = "planton-476021.planton_global"
TABLE_MAP: Dict[str, str] = {
    "Drought": "drought_risk_ext",
    "Flood": "flood_risk_ext",
    "Heatwave": "heatwave_risk_ext",
}
COLOR_MAP = {"Low": [82, 190, 128], "Medium": [244, 208, 63], "High": [231, 76, 60]}


def to_date_expr(column: str) -> str:
    return (
        f"CASE "
        f"WHEN SAFE_CAST({column} AS INT64) IS NOT NULL "
        f"THEN DATE_FROM_UNIX_DATE(SAFE_CAST({column} AS INT64)) "
        f"ELSE SAFE_CAST(CAST({column} AS STRING) AS DATE) "
        f"END"
    )


@st.cache_data(ttl=1800)
def get_risk_data(hazard: str, start_date: date, end_date: date) -> pd.DataFrame:
    table = TABLE_MAP[hazard]
    date_expr = to_date_expr("date")
    start = start_date.isoformat()
    end = end_date.isoformat()
    sql = f"""
        SELECT
            {date_expr} AS date,
            CAST(lat AS FLOAT64) AS lat,
            CAST(lon AS FLOAT64) AS lon,
            CAST(risk_score AS FLOAT64) AS risk_score,
            risk_level
        FROM `{DATASET}.{table}`
        WHERE {date_expr} BETWEEN DATE '{start}' AND DATE '{end}'
    """
    df = query_bigquery(sql)
    df["date"] = pd.to_datetime(df["date"])
    return df


@st.cache_data(ttl=1800)
def get_country_summary(hazard: str, start_date: date, end_date: date) -> pd.DataFrame:
    start = start_date.isoformat()
    end = end_date.isoformat()
    sql = f"""
        SELECT country, AVG(mean_risk_score) AS avg_risk
        FROM `{DATASET}.country_summary_ext`
        WHERE hazard = '{hazard.lower()}'
          AND date BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY country
        ORDER BY avg_risk DESC
        LIMIT 20
    """
    return query_bigquery(sql)


def render_map(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("No data available for the selected filters.")
        return
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df.assign(color=df["risk_level"].map(COLOR_MAP)),
        get_position=["lon", "lat"],
        get_radius=60000,
        get_fill_color="color",
        pickable=True,
    )
    view_state = pdk.ViewState(latitude=0, longitude=0, zoom=1.5, pitch=0)
    tooltip = {
        "html": "<b>{risk_level}</b><br/>Score: {risk_score:.2f}<br/>Lat: {lat}<br/>Lon: {lon}<br/>Date: {date}",
        "style": {"color": "white"},
    }
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip=tooltip))


def render_trend(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("No data to plot.")
        return
    chart = (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("mean(risk_score):Q", title="Average Risk Score"),
            color=alt.Color(
                "risk_level:N",
                scale=alt.Scale(
                    domain=list(COLOR_MAP.keys()),
                    range=["#52be80", "#f4d03f", "#e74c3c"],
                ),
            ),
        )
        .properties(height=320)
    )
    st.altair_chart(chart, use_container_width=True)


def render_country_bar(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("No country data available.")
        return
    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("avg_risk:Q", title="Average Risk Score"),
            y=alt.Y("country:N", sort="-x", title="Country"),
            color=alt.value("#e67e22"),
        )
        .properties(height=400)
    )
    st.altair_chart(chart, use_container_width=True)


def render_insights(df: pd.DataFrame) -> None:
    st.markdown("### 🌡️ Latest Insights")
    if df.empty:
        st.write("No risk data to summarize.")
        return
    latest_date = df["date"].max()
    latest_slice = df[df["date"] == latest_date]
    if latest_slice.empty:
        st.write("No recent records to summarize.")
        return
    peak = latest_slice.loc[latest_slice["risk_score"].idxmax()]
    mean_risk = df["risk_score"].mean()
    high_ratio = np.mean(df["risk_level"] == "High") * 100
    st.markdown(
        f"""
- **Peak risk** on *{peak['date'].date()}* at **({peak['lat']:.2f}, {peak['lon']:.2f})** with score `{peak['risk_score']:.2f}`
- Current global mean risk: **{mean_risk:.2f}**
- High-risk share: **{high_ratio:.1f}%**
"""
    )


def download_section(df: pd.DataFrame) -> None:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, "planton_global_risk.csv", "text/csv")


def main() -> None:
    st.set_page_config(
        page_title="Planton — Global Climate Risk Intelligence",
        layout="wide",
    )
    st.title("Planton — Global Climate Risk Intelligence")

    st.sidebar.header("Filters")
    hazard = st.sidebar.selectbox("Risk Type", list(TABLE_MAP.keys()))
    today = date.today()
    default_range: Tuple[date, date] = (today - timedelta(days=14), today)
    date_selection = st.sidebar.date_input("Date range", default_range)
    if isinstance(date_selection, tuple):
        if len(date_selection) == 2:
            start_date, end_date = date_selection
        elif len(date_selection) == 1:
            start_date = end_date = date_selection[0]
        else:
            start_date = end_date = today
    else:
        start_date = end_date = date_selection
    if start_date > end_date:
        start_date, end_date = end_date, start_date

    show_map = st.sidebar.checkbox("Show global map", True)
    show_trend = st.sidebar.checkbox("Show trend chart", True)
    show_table = st.sidebar.checkbox("Show data table", False)

    df = get_risk_data(hazard, start_date, end_date)

    if show_map:
        st.subheader(f"{hazard} Risk Map")
        render_map(df)

    if show_trend:
        st.subheader(f"{hazard} Risk Trend")
        render_trend(df)

    st.subheader("Top High-Risk Countries")
    country_df = get_country_summary(hazard, start_date, end_date)
    render_country_bar(country_df)

    st.subheader("Data Overview")
    if show_table:
        st.dataframe(df)
    download_section(df)

    render_insights(df)


if __name__ == "__main__":
    main()
