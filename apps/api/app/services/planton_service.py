from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..config import Settings
from ..schemas import SourceMode
from .cloud_repository import BigQueryRepository
from .fallback_repository import FallbackRepository


@dataclass
class PlantonService:
    settings: Settings

    def __post_init__(self) -> None:
        self.fallback = FallbackRepository(
            data_root=self.settings.data_root,
            city_config_path=self.settings.city_config_path,
        )
        self.cloud = BigQueryRepository(self.settings)
        self._cloud_available: bool | None = None

    def cloud_available(self) -> bool:
        if self._cloud_available is None:
            self._cloud_available = self.cloud.available()
        return self._cloud_available

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "source_mode": SourceMode.CLOUD if self.cloud_available() else SourceMode.FALLBACK,
            "version": self.settings.api_version,
            "available_hazards": list(self.fallback.global_frames.keys()),
            "last_updated": self.fallback.latest_date().date().isoformat(),
        }

    def metadata(self) -> dict[str, Any]:
        metadata = self.fallback.metadata()
        metadata["refresh"]["source_mode"] = (
            SourceMode.CLOUD if self.cloud_available() else SourceMode.FALLBACK
        )
        return metadata

    def map_points(self, hazard: str, selected_date: str | None = None) -> dict[str, Any]:
        if self.cloud_available():
            try:
                return self.cloud.map_points(hazard, selected_date)
            except Exception:
                self._cloud_available = False
        return self.fallback.map_points(hazard, selected_date)

    def rankings(self, hazard: str, scope: str, limit: int = 10) -> dict[str, Any]:
        if scope == "country" and self.cloud_available():
            try:
                return self.cloud.country_rankings(hazard, limit)
            except Exception:
                self._cloud_available = False
        return self.fallback.rankings(hazard, scope, limit)

    def overview(self, hazard: str) -> dict[str, Any]:
        overview = self.fallback.overview(hazard)
        if self.cloud_available():
            try:
                country_rankings = self.cloud.country_rankings(hazard, limit=5)
                map_payload = self.cloud.map_points(hazard)
                overview["top_countries"] = country_rankings["items"]
                overview["source_mode"] = SourceMode.CLOUD
                overview["last_updated"] = (
                    map_payload["last_updated"] or overview["last_updated"]
                )
            except Exception:
                self._cloud_available = False
        return overview

    def search(self, query: str) -> dict[str, Any]:
        return self.fallback.search(query)

    def location(self, slug: str, hazard: str) -> dict[str, Any]:
        return self.fallback.location(slug, hazard)
