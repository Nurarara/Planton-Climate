"""Chart components for the Streamlit dashboard."""
from __future__ import annotations

from typing import Optional

import pandas as pd
import streamlit as st


def render_timeseries(df: Optional[pd.DataFrame]) -> None:
    """Render a placeholder time-series chart."""
    if df is None:
        st.warning("No data available for charting.")
        return

    st.line_chart(df)
