from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from apps.api.app.config import ROOT_DIR
from apps.api.app.services.fallback_repository import FallbackRepository

SNAPSHOT_PATH = ROOT_DIR / "jobs" / "output" / "api_snapshot.json"


def build_snapshot(output_path: Path = SNAPSHOT_PATH) -> Path:
    repository = FallbackRepository(
        data_root=ROOT_DIR / "data",
        city_config_path=ROOT_DIR / "config" / "cities.csv",
    )

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metadata": repository.metadata(),
        "overviews": {
            hazard: repository.overview(hazard) for hazard in repository.global_frames
        },
        "maps": {
            hazard: repository.map_points(hazard) for hazard in repository.global_frames
        },
        "rankings": {
            hazard: {
                "city": repository.rankings(hazard, "city", limit=10),
                "country": repository.rankings(hazard, "country", limit=10),
            }
            for hazard in repository.global_frames
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


if __name__ == "__main__":
    path = build_snapshot()
    print(f"Snapshot written to {path}")
