from __future__ import annotations

import json
import os
import socket
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def fetch_json(url: str, *, timeout: float = 10.0) -> Optional[Any]:
    """Fetch JSON data safely from an HTTP endpoint using stdlib only."""
    headers = {"Accept": "application/json"}
    request = Request(url, headers=headers)

    try:
        with urlopen(request, timeout=timeout) as response:  # nosec B310 - controlled URL
            charset = response.headers.get_content_charset() or "utf-8"
            payload = response.read().decode(charset)
            return json.loads(payload)
    except (HTTPError, URLError, json.JSONDecodeError, socket.timeout) as exc:
        print(f"Error fetching {url}: {exc}")
        return None


def save_to_json(data: Any, path: str) -> None:
    """Persist an object as pretty-printed JSON."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)


def save_dataframe(df: Any, path: str) -> None:
    """Save a DataFrame-like object to CSV without index."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
