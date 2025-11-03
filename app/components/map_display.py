"""Map component for the Streamlit dashboard."""
from __future__ import annotations

from typing import Any

import streamlit as st


def render_map(data: Any) -> None:
    """Render a placeholder map component."""
    st.info("Map visualization placeholder.")
    if data is not None:
        st.json(data)
