from __future__ import annotations

from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .schemas import (
    Hazard,
    HealthResponse,
    LocationResponse,
    MapResponse,
    MetadataResponse,
    OverviewResponse,
    RankingsResponse,
    SearchResponse,
)
from .services.planton_service import PlantonService

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description="Public climate risk API for Planton Climate V2.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def get_service() -> PlantonService:
    return PlantonService(settings)


@app.get("/v1/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse.model_validate(get_service().health())


@app.get("/v1/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    return MetadataResponse.model_validate(get_service().metadata())


@app.get("/v1/overview", response_model=OverviewResponse)
def overview(hazard: Hazard = Query(default=Hazard.DROUGHT)) -> OverviewResponse:
    return OverviewResponse.model_validate(get_service().overview(hazard.value))


@app.get("/v1/map", response_model=MapResponse)
def map_points(
    hazard: Hazard = Query(default=Hazard.DROUGHT),
    selected_date: str | None = Query(default=None),
) -> MapResponse:
    return MapResponse.model_validate(
        get_service().map_points(hazard.value, selected_date)
    )


@app.get("/v1/rankings", response_model=RankingsResponse)
def rankings(
    hazard: Hazard = Query(default=Hazard.DROUGHT),
    scope: str = Query(default="city", pattern="^(city|country)$"),
    limit: int = Query(default=10, ge=1, le=20),
) -> RankingsResponse:
    return RankingsResponse.model_validate(
        get_service().rankings(hazard.value, scope, limit)
    )


@app.get("/v1/search", response_model=SearchResponse)
def search(q: str = Query(default="", min_length=0, max_length=64)) -> SearchResponse:
    return SearchResponse.model_validate(get_service().search(q))


@app.get("/v1/locations/{slug}", response_model=LocationResponse)
def location(
    slug: str,
    hazard: Hazard = Query(default=Hazard.DROUGHT),
) -> LocationResponse:
    try:
        return LocationResponse.model_validate(get_service().location(slug, hazard.value))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Location not found") from exc


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Planton Climate API", "docs": "/docs"}
