from __future__ import annotations

from typing import Final

HAZARD_META: Final = {
    "drought": {
        "label": "Drought",
        "accent": "#C88A2D",
        "description": (
            "Drought risk reflects prolonged dryness, stressed moisture balance, "
            "and the likelihood of water stress conditions intensifying."
        ),
        "score_explainer": (
            "Higher drought scores indicate drier projected conditions relative to "
            "the current baseline. They are planning indicators, not emergency alerts."
        ),
        "value_column": "prediction",
        "value_label": "Projected dryness index",
        "history_column": "dryness_index",
        "history_label": "Historical dryness index",
    },
    "flood": {
        "label": "Flood",
        "accent": "#2389B8",
        "description": (
            "Flood risk highlights where rainfall intensity and moisture signals point "
            "to elevated inundation pressure over the forecast window."
        ),
        "score_explainer": (
            "Higher flood scores indicate wetter projected conditions and stronger "
            "rainfall anomalies. They are directional indicators, not flood warnings."
        ),
        "value_column": "rainfall_7d_prediction",
        "value_label": "Projected 7-day rainfall (mm)",
        "history_column": "rainfall",
        "history_label": "Observed rainfall (mm)",
    },
    "heatwave": {
        "label": "Heatwave",
        "accent": "#D96746",
        "description": (
            "Heatwave risk tracks sustained high-temperature conditions that can push "
            "people, infrastructure, and ecosystems into heat stress."
        ),
        "score_explainer": (
            "Higher heatwave scores indicate stronger projected heat stress potential. "
            "They are model-based indicators, not official heat advisories."
        ),
        "value_column": "max_temp_7d_prediction",
        "value_label": "Projected 7-day max temperature (C)",
        "history_column": "max_temp",
        "history_label": "Observed max temperature (C)",
    },
}

PROJECT_COPY: Final = {
    "name": "Planton Climate",
    "tagline": "A public climate risk explorer for drought, flood, and heatwave signals.",
    "description": (
        "Planton Climate turns open climate data and model outputs into a public-facing "
        "explorer for scanning hotspots, comparing locations, and understanding how "
        "climate risk is changing across places and hazards."
    ),
    "how_to_use": [
        "Choose a hazard to switch the explorer between drought, flood, and heatwave views.",
        "Scan the global map to see where modeled risk concentrates on the latest update.",
        "Use rankings and location pages to compare cities and countries over time.",
        "Read the methodology before acting on insights because scores are indicators, not warnings.",
    ],
    "sources": [
        "NASA POWER climate indicators",
        "Open-Meteo reanalysis and forecast signals",
        "Derived multi-hazard features and model outputs",
    ],
    "limits": [
        "Risk scores are relative model-based indicators and should not replace official hazard alerts.",
        "Coverage and recency depend on the availability of upstream open climate datasets.",
        "Location detail views are strongest where historical city features exist in the local pipeline.",
    ],
}
