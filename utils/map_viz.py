"""Utilities for map visualizations."""
from __future__ import annotations

from typing import Any, Dict


def style_geojson(feature: Dict[str, Any]) -> Dict[str, Any]:
    """Return a default style dictionary for GeoJSON features."""
    return {
        "fillColor": "#3182bd",
        "color": "#08519c",
        "weight": 1,
        "fillOpacity": 0.6,
    }
