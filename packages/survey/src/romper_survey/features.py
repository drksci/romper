"""Measure outlined features each quarter and record what the numbers suggest they are."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from rasterio.transform import from_bounds, rowcol
from rasterio.warp import transform

from romper_survey.activity import WGS84, changed, chip_grid, composites, rasterise
from romper_survey.plan import Evidence, Label, Plan, Shape, Support

WINDOW = 4  # quarters looked back over
LIDAR_WINDOW = 8  # quarters of lidar passes used, because passes are rare
MIN_POINTS = 5
# Where one kind of ground gives way to another. Judgements, not calibrated.
VEGETATED = 0.2  # NDVI
MOSTLY_WET, PARTLY_WET = 0.6, 0.02  # share of pixels
DARK = 0.15  # shortwave infrared reflectance
SMOOTH, ROUGH = 0.12, 0.2  # spread of brightness over its mean
BUSY, IDLE = 0.3, 0.05  # share of pixels that changed
RAISED_M, LEVEL_M = 5, 2  # height from the reference surface

Mask = NDArray[np.bool_]


def quarter_end(quarter: str) -> str:
    return str(pd.Period(quarter, freq="Q").end_time.date())


def surface_support(wet: float, dark: float, green: float) -> Support:
    if green > VEGETATED:
        return {Label.GROUND: 2.0}
    if wet > MOSTLY_WET:
        return {Label.WATER: 2.0, Label.TAILINGS: 0.5}
    if wet > PARTLY_WET:
        return {Label.TAILINGS: 1.5, Label.PIT: 0.5}
    return (
        {Label.PIT: 0.7, Label.DUMP: 0.7} if dark < DARK else {Label.GROUND: 0.5, Label.WORKS: 0.5}
    )


def texture_support(roughness: float) -> Support:
    if roughness < SMOOTH:
        return {Label.TAILINGS: 0.7, Label.GROUND: 0.7, Label.WATER: 0.7}
    return {Label.PIT: 1.0, Label.DUMP: 0.5, Label.WORKS: 0.7} if roughness > ROUGH else {}


def activity_support(share: float) -> Support:
    if share > BUSY:
        return {Label.TAILINGS: 1.0, Label.PIT: 1.0, Label.DUMP: 0.7}
    return {Label.GROUND: 2.0} if share < IDLE else {}


def height_support(metres: float) -> Support:
    if metres <= -RAISED_M:
        return {Label.PIT: 3.0, Label.TAILINGS: -2.0, Label.DUMP: -2.0}
    if metres >= RAISED_M:
        return {Label.TAILINGS: 1.5, Label.DUMP: 1.5, Label.PIT: -2.0, Label.GROUND: -2.0}
    if abs(metres) <= LEVEL_M:
        return {Label.GROUND: 0.5, Label.WORKS: 0.5}  # may also be older than the reference surface
    return {}


def measure(plan: Plan, folder: Path, heights: pd.DataFrame | None = None) -> None:
    """Add measurements for each quarter in which an outline was already known."""
    quarters, cube = composites(folder)
    bounds, crs = chip_grid(folder)
    size = cube.shape[-1]
    change = changed(cube)
    known_masks: dict[str, Mask] = {}

    def mask_of(s: Shape) -> Mask:
        if s.id not in known_masks:
            known_masks[s.id] = rasterise(s.geometry, bounds, crs, size)
        return known_masks[s.id]

    rows = cols = np.empty(0, dtype=int)
    dates = np.empty(0, dtype=str)
    if heights is not None and len(heights):
        dates = heights.date.to_numpy(dtype=str)
        xs, ys = transform(WGS84, crs, heights.lon.tolist(), heights.lat.tolist())
        r, c = rowcol(from_bounds(*bounds, size, size), xs, ys)
        rows, cols = np.asarray(r, dtype=int), np.asarray(c, dtype=int)

    for i in range(WINDOW, len(quarters)):
        q, known = quarters[i], quarter_end(quarters[i])
        window = slice(i - WINDOW, i)

        green_band, red, nir, swir = cube[i]
        with np.errstate(all="ignore"):
            wet = (green_band - swir) / (green_band + swir) > 0
            ndvi = (nir - red) / (nir + red)
        for shape in plan.current(known).values():
            m = mask_of(shape)
            if not m.any():
                continue
            level = float(np.nanmean(swir[m]))
            measured: list[tuple[str, dict[str, float], Support]] = []
            w, g = float(wet[m].mean()), float(np.nanmean(ndvi[m]))
            measured.append(
                ("surface", {"wet": w, "swir": level, "ndvi": g}, surface_support(w, level, g))
            )
            rough = float(np.nanstd(swir[m]) / max(level, 1e-3))
            measured.append(("texture", {"roughness": rough}, texture_support(rough)))
            share = float(change[window][:, m].mean())
            measured.append(("activity", {"changed": share}, activity_support(share)))
            for method, numbers, support in measured:
                rounded: dict[str, Any] = {k: round(v, 3) for k, v in numbers.items()}
                shape.put(Evidence(method, known, support, rounded))
            if heights is not None and len(rows):
                inside = (rows >= 0) & (rows < size) & (cols >= 0) & (cols < size)
                inside[inside] &= m[rows[inside], cols[inside]]
                start = quarter_end(str(pd.Period(q, freq="Q") - LIDAR_WINDOW))
                recent = inside & (dates > start) & (dates <= known)
                if recent.sum() >= MIN_POINTS:
                    metres = round(float(heights.dh[recent].median()), 1)
                    detail = {"height_m": metres, "points": int(recent.sum())}
                    shape.put(Evidence("height", known, height_support(metres), detail))
