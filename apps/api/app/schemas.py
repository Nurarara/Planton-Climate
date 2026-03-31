from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel


class Hazard(StrEnum):
    DROUGHT = "drought"
    FLOOD = "flood"
    HEATWAVE = "heatwave"


class RiskLevel(StrEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class SourceMode(StrEnum):
    CLOUD = "cloud"
    FALLBACK = "fallback"


class RefreshMetadata(BaseModel):
    cadence: str
    last_updated: str
    source_mode: SourceMode


class HazardMetadata(BaseModel):
    id: Hazard
    label: str
    accent: str
    description: str
    score_explainer: str


class MetadataResponse(BaseModel):
    project_name: str
    tagline: str
    description: str
    refresh: RefreshMetadata
    hazards: list[HazardMetadata]
    sources: list[str]
    limits: list[str]
    how_to_use: list[str]


class InsightCard(BaseModel):
    title: str
    value: str
    detail: str
    tone: str


class TrendPoint(BaseModel):
    date: str
    mean_risk: float
    high_risk_share: float


class MapPoint(BaseModel):
    date: str
    lat: float
    lon: float
    risk_score: float
    risk_level: RiskLevel


class RankingItem(BaseModel):
    name: str
    slug: str | None = None
    country: str | None = None
    risk_score: float
    risk_level: RiskLevel | None = None
    description: str


class SignalItem(BaseModel):
    title: str
    metric: str
    detail: str
    href: str


class OverviewResponse(BaseModel):
    hazard: Hazard
    source_mode: SourceMode
    last_updated: str
    insight_cards: list[InsightCard]
    trend: list[TrendPoint]
    top_countries: list[RankingItem]
    top_locations: list[RankingItem]
    latest_signals: list[SignalItem]


class MapResponse(BaseModel):
    hazard: Hazard
    source_mode: SourceMode
    last_updated: str
    selected_date: str
    points: list[MapPoint]


class RankingsResponse(BaseModel):
    hazard: Hazard
    scope: str
    source_mode: SourceMode
    last_updated: str
    items: list[RankingItem]


class SearchResult(BaseModel):
    name: str
    slug: str
    country: str
    kind: str


class SearchResponse(BaseModel):
    query: str
    items: list[SearchResult]


class ForecastPoint(BaseModel):
    date: str
    risk_score: float
    risk_level: RiskLevel
    metric_label: str
    metric_value: float | None = None


class HistoryPoint(BaseModel):
    date: str
    value: float


class LocationProfile(BaseModel):
    slug: str
    name: str
    country: str
    lat: float
    lon: float


class LocationResponse(BaseModel):
    hazard: Hazard
    source_mode: SourceMode
    last_updated: str
    location: LocationProfile
    headline: str
    hazard_description: str
    score_explainer: str
    summary_cards: list[InsightCard]
    forecast: list[ForecastPoint]
    history: list[HistoryPoint]
    peers: list[RankingItem]


class HealthResponse(BaseModel):
    status: str
    source_mode: SourceMode
    version: str
    available_hazards: list[Hazard]
    last_updated: str
