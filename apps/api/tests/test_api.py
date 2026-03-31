from __future__ import annotations

from fastapi.testclient import TestClient

from apps.api.app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/v1/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "drought" in payload["available_hazards"]


def test_metadata_endpoint() -> None:
    response = client.get("/v1/metadata")
    assert response.status_code == 200
    payload = response.json()
    assert payload["project_name"] == "Planton Climate"
    assert len(payload["how_to_use"]) >= 3


def test_overview_endpoint() -> None:
    response = client.get("/v1/overview", params={"hazard": "drought"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["hazard"] == "drought"
    assert payload["trend"]
    assert payload["top_locations"]


def test_map_endpoint() -> None:
    response = client.get("/v1/map", params={"hazard": "flood"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["hazard"] == "flood"
    assert payload["points"]


def test_rankings_endpoint() -> None:
    response = client.get(
        "/v1/rankings",
        params={"hazard": "heatwave", "scope": "city", "limit": 3},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["scope"] == "city"
    assert len(payload["items"]) == 3


def test_search_endpoint() -> None:
    response = client.get("/v1/search", params={"q": "lon"})
    assert response.status_code == 200
    payload = response.json()
    assert any(item["slug"] == "london" for item in payload["items"])


def test_location_endpoint() -> None:
    response = client.get("/v1/locations/london", params={"hazard": "drought"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["location"]["slug"] == "london"
    assert payload["forecast"]


def test_location_not_found() -> None:
    response = client.get("/v1/locations/not-real", params={"hazard": "drought"})
    assert response.status_code == 404
