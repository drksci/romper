"""Add a reader's description of a site to its plan.

A reader is a person or a vision model. Both fill in the same JSON, so either can
be swapped for the other. Rings are in image pixels, because that is what a reader
sees, and are stored in the plan as longitude and latitude.
"""

import json
import math
from pathlib import Path
from typing import Any, Final

from rasterio.transform import from_bounds
from rasterio.warp import transform_geom

from romper_survey.activity import WGS84, chip_grid
from romper_survey.features import quarter_end
from romper_survey.plan import LABELS, Evidence, Plan, Shape

READING: Final = "reading"  # method name of this kind of evidence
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


def add(plan: Plan, reading: dict[str, Any], folder: Path) -> None:
    """Add a reading, dated by the latest image the reader saw so backtests cannot peek."""
    bounds, crs = chip_grid(folder)
    grid = from_bounds(*bounds, SIZE, SIZE)
    known = quarter_end(max(reading["quarters"]))
    for f in reading["features"]:
        weight = support(f["label"], f["confidence"])
        name = f"{reading['site']}/{f['name']}"
        ring = [grid @ tuple(point) for point in [*f["ring"], f["ring"][0]]]
        shape = {"type": "Polygon", "coordinates": [ring]}
        warped: Any = transform_geom(crs, WGS84, shape, precision=5)
        geometry = {
            "type": "Polygon",
            "coordinates": [[list(xy) for xy in warped["coordinates"][0]]],
        }
        xs, ys = zip(*f["ring"], strict=True)
        pairs = zip(xs, ys, xs[1:] + xs[:1], ys[1:] + ys[:1], strict=True)
        pixels = abs(sum(x0 * y1 - x1 * y0 for x0, y0, x1, y1 in pairs)) / 2
        pixel_km2 = grid.a * -grid.e / 1e6
        added = plan.draw(Shape(name, known, geometry, round(pixels * pixel_km2, 3)))
        seen = {k: f[k] for k in ("state", "why", "confidence")}
        seen |= {"reader": reading["reader"], "quarters": reading["quarters"]}
        added.put(Evidence(READING, known, weight, seen))


def load(path: Path) -> dict[str, Any]:
    reading: dict[str, Any] = json.loads(path.read_text())
    return reading
