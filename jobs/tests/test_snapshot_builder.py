from __future__ import annotations

import json
from pathlib import Path

from jobs.planton_jobs.build_snapshot import build_snapshot


def test_snapshot_builder(tmp_path: Path) -> None:
    output = build_snapshot(tmp_path / "snapshot.json")
    payload = json.loads(output.read_text(encoding="utf-8"))

    assert output.exists()
    assert "metadata" in payload
    assert "overviews" in payload
    assert "drought" in payload["maps"]
