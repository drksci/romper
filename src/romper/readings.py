"""Turn a reader's description of a site into log entries.

A reader is a person or a vision model. Both fill in the same JSON, so either can
be swapped for the other. Rings are in image pixels.
"""

import json
import math
from pathlib import Path
from typing import Any

from rasterio.transform import from_bounds
from rasterio.warp import transform_geom

from romper.activity import chip_grid
from romper.features import json_lists, quarter_end
from romper.ledger import LABELS, Entry, Ledger, outlines

SIZE = 500  # pixels along one side of a site image
MAX_CONFIDENCE = 0.97


def support(label: str, confidence: float) -> dict[str, float]:
    """Log weight that gives this label the stated confidence when nothing else is known."""
    if label not in LABELS:
        raise ValueError(f"unknown label {label}")
    if not 0 < confidence < 1:
        raise ValueError(f"confidence must be between 0 and 1, got {confidence}")
    p = min(confidence, MAX_CONFIDENCE)
    return {label: round(math.log(p * (len(LABELS) - 1) / (1 - p)), 3)}


def add(ledger: Ledger, reading: dict[str, Any], folder: Path) -> None:
    """Log a reading, dated by the latest image the reader saw so backtests cannot peek."""
    bounds, crs = chip_grid(folder)
    grid = from_bounds(*bounds, SIZE, SIZE)
    known = quarter_end(max(reading["quarters"]))
    current = outlines(ledger.live(known))
    for f in reading["features"]:
        weight = support(f["label"], f["confidence"])
        name = f"{reading['site']}/{f['name']}"
        ring = [grid @ tuple(point) for point in [*f["ring"], f["ring"][0]]]
        shape = {"type": "Polygon", "coordinates": [ring]}
        warped: Any = transform_geom(crs, "EPSG:4326", shape, precision=5)
        geometry = {"type": "Polygon", "coordinates": json_lists(warped["coordinates"])}
        xs, ys = zip(*f["ring"], strict=True)
        pairs = zip(xs, ys, xs[1:] + xs[:1], ys[1:] + ys[:1], strict=True)
        pixels = abs(sum(x0 * y1 - x1 * y0 for x0, y0, x1, y1 in pairs)) / 2
        pixel_km2 = grid.a * -grid.e / 1e6
        value: dict[str, Any] = {
            "area_km2": round(pixels * pixel_km2, 3),
            "geometry": geometry,
            "reader": reading["reader"],
        }
        old = current.get(name)
        if old is not None and old.value["geometry"] == geometry:
            basis = old.id
        else:
            value["replaces"] = [old.id] if old else []
            basis = ledger.add(Entry("outline", name, "reading", known, (), {}, value))
        seen = {k: f[k] for k in ("state", "why", "confidence")}
        seen |= {"reader": reading["reader"], "quarters": reading["quarters"]}
        ledger.add(Entry("evidence", name, "reading", known, (basis,), weight, seen))


def load(path: Path) -> dict[str, Any]:
    reading: dict[str, Any] = json.loads(path.read_text())
    return reading
