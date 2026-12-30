"""Geoscience Australia mine locations."""

import json
from pathlib import Path
from typing import Any

import requests

URL = "https://services.ga.gov.au/gis/rest/services/AustralianOperatingMines/MapServer"
LAYERS = {"operating": 0, "developing": 1, "care_maintenance": 2}


def fetch(status: str) -> dict[str, Any]:
    r = requests.get(
        f"{URL}/{LAYERS[status]}/query",
        params={"where": "1=1", "outFields": "*", "outSR": "4326", "f": "geojson"},
        timeout=60,
    )
    r.raise_for_status()
    data: dict[str, Any] = r.json()
    if not data.get("features") or data.get("exceededTransferLimit"):
        raise RuntimeError(f"incomplete response for {status}")
    return data


def refresh(out: Path) -> dict[str, int]:
    out.mkdir(parents=True, exist_ok=True)
    data = {status: fetch(status) for status in LAYERS}
    for status, d in data.items():
        (out / f"{status}_mines.geojson").write_text(json.dumps(d))
    return {status: len(d["features"]) for status, d in data.items()}
