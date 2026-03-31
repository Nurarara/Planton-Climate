from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import Any

import pandas as pd

from ..constants import HAZARD_META, PROJECT_COPY
from ..schemas import SourceMode


def slugify(value: str) -> str:
    return value.lower().replace(" ", "_").replace("-", "_").replace(",", "")


@dataclass
class FallbackRepository:
    data_root: Path
    city_config_path: Path

    @cached_property
    def all_cities_risk(self) -> pd.DataFrame:
        path = self.data_root / "models" / "all_cities_risk.csv"
        frame = pd.read_csv(path, parse_dates=["date"])
        frame["slug"] = frame["city"].map(slugify)
        return frame.sort_values(["hazard", "city", "date"]).reset_index(drop=True)

    @cached_property
    def top_cities(self) -> pd.DataFrame:
        path = self.data_root / "models" / "top_cities_risk.csv"
        frame = pd.read_csv(path, parse_dates=["date"])
        frame["slug"] = frame["city"].map(slugify)
        return frame.sort_values(["hazard", "date", "rank"]).reset_index(drop=True)

    @cached_property
    def country_summary(self) -> pd.DataFrame:
        path = self.data_root / "models" / "country_risk_summary.csv"
        frame = pd.read_csv(path, parse_dates=["date"])
        return frame.sort_values(
            ["hazard", "date", "mean_risk_score"],
            ascending=[True, True, False],
        ).reset_index(drop=True)

    @cached_property
    def city_config(self) -> pd.DataFrame:
        frame = pd.read_csv(self.city_config_path)
        frame["slug"] = frame["city"].map(slugify)
        return frame

    @cached_property
    def global_frames(self) -> dict[str, pd.DataFrame]:
        frames: dict[str, pd.DataFrame] = {}
        for hazard in HAZARD_META:
            candidates = sorted(
                (self.data_root / "models").glob(f"{hazard}_risk_global_*.parquet")
            )
            if not candidates:
                continue
            frame = pd.read_parquet(candidates[-1])
            frame["date"] = pd.to_datetime(frame["date"])
            frames[hazard] = frame.sort_values(
                ["date", "risk_score"],
                ascending=[True, False],
            ).reset_index(drop=True)
        return frames

    def _history_frame(self, slug: str, hazard: str) -> pd.DataFrame:
        path = self.data_root / "processed" / f"{slug}_{hazard}_features.csv"
        if not path.exists():
            return pd.DataFrame(columns=["date", "value"])

        history_column = HAZARD_META[hazard]["history_column"]
        frame = pd.read_csv(path, parse_dates=["date"])
        if history_column not in frame.columns:
            return pd.DataFrame(columns=["date", "value"])

        history = frame[["date", history_column]].copy()
        history.rename(columns={history_column: "value"}, inplace=True)
        history["value"] = pd.to_numeric(history["value"], errors="coerce").fillna(0.0)
        return history.tail(30).reset_index(drop=True)

    def latest_date(self, hazard: str | None = None) -> pd.Timestamp:
        if hazard and hazard in self.global_frames:
            return self.global_frames[hazard]["date"].max()

        all_dates = [self.all_cities_risk["date"].max()]
        all_dates.extend(frame["date"].max() for frame in self.global_frames.values())
        return max(all_dates)

    def metadata(self) -> dict[str, Any]:
        last_updated = self.latest_date().date().isoformat()
        hazards = [
            {
                "id": hazard,
                "label": meta["label"],
                "accent": meta["accent"],
                "description": meta["description"],
                "score_explainer": meta["score_explainer"],
            }
            for hazard, meta in HAZARD_META.items()
        ]
        return {
            "project_name": PROJECT_COPY["name"],
            "tagline": PROJECT_COPY["tagline"],
            "description": PROJECT_COPY["description"],
            "refresh": {
                "cadence": "Daily refresh",
                "last_updated": last_updated,
                "source_mode": SourceMode.FALLBACK,
            },
            "hazards": hazards,
            "sources": PROJECT_COPY["sources"],
            "limits": PROJECT_COPY["limits"],
            "how_to_use": PROJECT_COPY["how_to_use"],
        }

    def map_points(self, hazard: str, selected_date: str | None = None) -> dict[str, Any]:
        frame = self.global_frames[hazard]
        target_date = (
            pd.to_datetime(selected_date) if selected_date else frame["date"].max()
        )
        points = frame[frame["date"] == target_date].copy()
        points["risk_score"] = pd.to_numeric(points["risk_score"], errors="coerce").fillna(0.0)
        payload = points[["date", "lat", "lon", "risk_score", "risk_level"]].copy()
        payload["date"] = payload["date"].dt.date.astype(str)
        return {
            "hazard": hazard,
            "source_mode": SourceMode.FALLBACK,
            "last_updated": frame["date"].max().date().isoformat(),
            "selected_date": target_date.date().isoformat(),
            "points": payload.to_dict(orient="records"),
        }

    def rankings(self, hazard: str, scope: str, limit: int = 10) -> dict[str, Any]:
        if scope == "country":
            frame = self.country_summary[self.country_summary["hazard"] == hazard].copy()
            latest_date = frame["date"].max()
            current = frame[frame["date"] == latest_date].nlargest(limit, "mean_risk_score")
            items = [
                {
                    "name": row["country"],
                    "country": row["country"],
                    "slug": None,
                    "risk_score": float(row["mean_risk_score"]),
                    "risk_level": None,
                    "description": (
                        f"Average national {HAZARD_META[hazard]['label'].lower()} "
                        "signal on the latest refresh."
                    ),
                }
                for _, row in current.iterrows()
            ]
        else:
            frame = self.top_cities[self.top_cities["hazard"] == hazard].copy()
            latest_date = frame["date"].max()
            current = frame[frame["date"] == latest_date].nsmallest(limit, "rank")
            items = [
                {
                    "name": row["city"],
                    "country": row["country"],
                    "slug": row["slug"],
                    "risk_score": float(row["risk_score"]),
                    "risk_level": row["risk_level"],
                    "description": (
                        f"{row['city']} is currently one of the strongest city-level "
                        f"{HAZARD_META[hazard]['label'].lower()} signals in the local pipeline."
                    ),
                }
                for _, row in current.iterrows()
            ]

        return {
            "hazard": hazard,
            "scope": scope,
            "source_mode": SourceMode.FALLBACK,
            "last_updated": latest_date.date().isoformat(),
            "items": items,
        }

    def overview(self, hazard: str) -> dict[str, Any]:
        global_frame = self.global_frames[hazard].copy()
        latest_date = global_frame["date"].max()
        current_map = global_frame[global_frame["date"] == latest_date].copy()
        current_map["risk_score"] = pd.to_numeric(
            current_map["risk_score"], errors="coerce"
        ).fillna(0.0)
        current_map["risk_level"] = current_map["risk_level"].fillna("Low")

        peak = current_map.loc[current_map["risk_score"].idxmax()]
        high_share = float((current_map["risk_level"] == "High").mean() * 100)
        avg_risk = float(current_map["risk_score"].mean())
        hot_spots = int(
            (current_map["risk_score"] >= current_map["risk_score"].quantile(0.85)).sum()
        )

        trend = (
            global_frame.groupby("date", as_index=False)
            .agg(
                mean_risk=("risk_score", "mean"),
                high_risk_share=(
                    "risk_level",
                    lambda s: float((s == "High").mean() * 100),
                ),
            )
            .sort_values("date")
        )
        top_countries = self.rankings(hazard, "country", limit=5)["items"]
        top_locations = self.rankings(hazard, "city", limit=5)["items"]

        lead_city = top_locations[0]["name"] if top_locations else "No city data"
        lead_country = top_countries[0]["name"] if top_countries else "No country data"
        latest_signals = [
            {
                "title": "Peak hotspot",
                "metric": f"{peak['risk_score']:.2f}",
                "detail": f"Strongest current signal near {peak['lat']:.1f}, {peak['lon']:.1f}.",
                "href": f"/explore?hazard={hazard}",
            },
            {
                "title": "Leading country",
                "metric": lead_country,
                "detail": (
                    f"Highest country-level mean {HAZARD_META[hazard]['label'].lower()} "
                    "score in the latest snapshot."
                ),
                "href": f"/explore?hazard={hazard}",
            },
            {
                "title": "Leading city",
                "metric": lead_city,
                "detail": (
                    f"Highest city-level {HAZARD_META[hazard]['label'].lower()} signal "
                    "in the current local model run."
                ),
                "href": f"/explore?hazard={hazard}",
            },
        ]

        return {
            "hazard": hazard,
            "source_mode": SourceMode.FALLBACK,
            "last_updated": latest_date.date().isoformat(),
            "insight_cards": [
                {
                    "title": "Mean global risk",
                    "value": f"{avg_risk:.2f}",
                    "detail": (
                        f"Average modeled {HAZARD_META[hazard]['label'].lower()} score "
                        "across the latest global grid."
                    ),
                    "tone": "calm",
                },
                {
                    "title": "High-risk share",
                    "value": f"{high_share:.1f}%",
                    "detail": "Share of latest grid points currently classified as High risk.",
                    "tone": "urgent",
                },
                {
                    "title": "Active hotspots",
                    "value": str(hot_spots),
                    "detail": "Grid cells above the 85th percentile of the latest risk distribution.",
                    "tone": "watch",
                },
            ],
            "trend": [
                {
                    "date": row["date"].date().isoformat(),
                    "mean_risk": float(row["mean_risk"]),
                    "high_risk_share": float(row["high_risk_share"]),
                }
                for _, row in trend.iterrows()
            ],
            "top_countries": top_countries,
            "top_locations": top_locations,
            "latest_signals": latest_signals,
        }

    def search(self, query: str) -> dict[str, Any]:
        normalized = query.strip().lower()
        if not normalized:
            return {"query": query, "items": []}

        city_hits = self.city_config[
            self.city_config["city"].str.lower().str.contains(normalized)
            | self.city_config["country"].str.lower().str.contains(normalized)
        ].copy()
        city_hits = city_hits.drop_duplicates(subset=["slug"]).head(8)

        items = [
            {
                "name": row["city"],
                "slug": row["slug"],
                "country": row["country"],
                "kind": "city",
            }
            for _, row in city_hits.iterrows()
        ]
        return {"query": query, "items": items}

    def location(self, slug: str, hazard: str) -> dict[str, Any]:
        city_match = self.city_config[self.city_config["slug"] == slug]
        if city_match.empty:
            raise KeyError(slug)

        location = city_match.iloc[0]
        forecast = self.all_cities_risk[
            (self.all_cities_risk["slug"] == slug)
            & (self.all_cities_risk["hazard"] == hazard)
        ].copy()
        forecast.sort_values("date", inplace=True)
        latest = forecast.iloc[-1]

        hazard_meta = HAZARD_META[hazard]
        value_column = hazard_meta["value_column"]
        metric_label = hazard_meta["value_label"]
        history = self._history_frame(slug, hazard)

        peers_frame = self.top_cities[
            (self.top_cities["hazard"] == hazard)
            & (self.top_cities["date"] == forecast["date"].max())
        ].copy()
        peers_frame = peers_frame[peers_frame["slug"] != slug].head(4)
        peers = [
            {
                "name": row["city"],
                "slug": row["slug"],
                "country": row["country"],
                "risk_score": float(row["risk_score"]),
                "risk_level": row["risk_level"],
                "description": (
                    f"Peer city currently showing comparable "
                    f"{HAZARD_META[hazard]['label'].lower()} pressure."
                ),
            }
            for _, row in peers_frame.iterrows()
        ]

        forecast_payload = []
        for _, row in forecast.iterrows():
            metric_value = row.get(value_column)
            metric_float = None if pd.isna(metric_value) else float(metric_value)
            forecast_payload.append(
                {
                    "date": row["date"].date().isoformat(),
                    "risk_score": float(row["risk_score"]),
                    "risk_level": row["risk_level"],
                    "metric_label": metric_label,
                    "metric_value": metric_float,
                }
            )

        history_payload = [
            {"date": row["date"].date().isoformat(), "value": float(row["value"])}
            for _, row in history.iterrows()
        ]

        latest_metric = latest.get(value_column)
        latest_metric_value = "n/a" if pd.isna(latest_metric) else f"{float(latest_metric):.2f}"
        headline = (
            f"{location['city']} is currently rated {latest['risk_level']} for "
            f"{HAZARD_META[hazard]['label'].lower()} with a score of "
            f"{float(latest['risk_score']):.2f}."
        )

        return {
            "hazard": hazard,
            "source_mode": SourceMode.FALLBACK,
            "last_updated": forecast["date"].max().date().isoformat(),
            "location": {
                "slug": slug,
                "name": location["city"],
                "country": location["country"],
                "lat": float(location["lat"]),
                "lon": float(location["lon"]),
            },
            "headline": headline,
            "hazard_description": hazard_meta["description"],
            "score_explainer": hazard_meta["score_explainer"],
            "summary_cards": [
                {
                    "title": "Latest risk score",
                    "value": f"{float(latest['risk_score']):.2f}",
                    "detail": (
                        f"The latest model output classifies {location['city']} as "
                        f"{latest['risk_level']}."
                    ),
                    "tone": "watch",
                },
                {
                    "title": "Forecast metric",
                    "value": latest_metric_value,
                    "detail": metric_label,
                    "tone": "calm",
                },
                {
                    "title": "Forecast horizon",
                    "value": f"{len(forecast)} days",
                    "detail": "Current city forecast records available from the local pipeline snapshot.",
                    "tone": "steady",
                },
            ],
            "forecast": forecast_payload,
            "history": history_payload,
            "peers": peers,
        }
