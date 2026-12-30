"""Measure outlined features each quarter and log what the numbers suggest they are."""

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from rasterio.transform import from_bounds, rowcol
from rasterio.warp import transform

from romper.activity import changed, chip_grid, composites, rasterise
from romper.ledger import Entry, Ledger, outlines

WINDOW = 4  # quarters looked back over
LIDAR_WINDOW = 8  # quarters of lidar passes used, because passes are rare
MIN_POINTS = 5

Mask = NDArray[np.bool_]
Support = dict[str, float]


def quarter_end(quarter: str) -> str:
    return str(pd.Period(quarter, freq="Q").end_time.date())


def surface_support(wet: float, dark: float, green: float) -> Support:
    if green > 0.2:
        return {"ground": 2.0}
    if wet > 0.6:
        return {"water": 2.0, "tailings": 0.5}
    if wet > 0.02:
        return {"tailings": 1.5, "pit": 0.5}
    return {"pit": 0.7, "dump": 0.7} if dark < 0.15 else {"ground": 0.5, "works": 0.5}


def texture_support(roughness: float) -> Support:
    if roughness < 0.12:
        return {"tailings": 0.7, "ground": 0.7, "water": 0.7}
    return {"pit": 1.0, "dump": 0.5, "works": 0.7} if roughness > 0.2 else {}


def activity_support(share: float) -> Support:
    if share > 0.3:
        return {"tailings": 1.0, "pit": 1.0, "dump": 0.7}
    return {"ground": 2.0} if share < 0.05 else {}


def height_support(metres: float) -> Support:
    if metres <= -5:
        return {"pit": 3.0, "tailings": -2.0, "dump": -2.0}
    if metres >= 5:
        return {"tailings": 1.5, "dump": 1.5, "pit": -2.0, "ground": -2.0}
    if abs(metres) <= 2:
        return {"ground": 0.5, "works": 0.5}  # may also be older than the reference surface
    return {}


def json_lists(v: Any) -> Any:
    """Tuples to lists, so an entry has the same id before and after saving."""
    return [json_lists(x) for x in v] if isinstance(v, (list, tuple)) else v


def measure(ledger: Ledger, folder: Path, heights: pd.DataFrame | None = None) -> None:
    """Log measurements for each quarter in which an outline was already known."""
    quarters, cube = composites(folder)
    bounds, crs = chip_grid(folder)
    size = cube.shape[-1]
    change = changed(cube)
    known_masks: dict[str, Mask] = {}

    def mask_of(e: Entry) -> Mask:
        if e.id not in known_masks:
            known_masks[e.id] = rasterise(e.value["geometry"], bounds, crs, size)
        return known_masks[e.id]

    rows = cols = np.empty(0, dtype=int)
    dates = np.empty(0, dtype=str)
    if heights is not None and len(heights):
        dates = heights.date.to_numpy(dtype=str)
        xs, ys = transform("EPSG:4326", crs, heights.lon.tolist(), heights.lat.tolist())
        r, c = rowcol(from_bounds(*bounds, size, size), xs, ys)
        rows, cols = np.asarray(r, dtype=int), np.asarray(c, dtype=int)

    for i in range(WINDOW, len(quarters)):
        q, known = quarters[i], quarter_end(quarters[i])
        window = slice(i - WINDOW, i)

        green_band, red, nir, swir = cube[i]
        with np.errstate(all="ignore"):
            wet = (green_band - swir) / (green_band + swir) > 0
            ndvi = (nir - red) / (nir + red)
        for feature, e in outlines(ledger.live(known)).items():
            m = mask_of(e)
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
                rounded["quarter"] = q
                ledger.add(Entry("evidence", feature, method, known, (e.id,), support, rounded))
            if heights is not None and len(rows):
                inside = (rows >= 0) & (rows < size) & (cols >= 0) & (cols < size)
                inside[inside] &= m[rows[inside], cols[inside]]
                start = quarter_end(str(pd.Period(q, freq="Q") - LIDAR_WINDOW))
                recent = inside & (dates > start) & (dates <= known)
                if recent.sum() >= MIN_POINTS:
                    metres = round(float(heights.dh[recent].median()), 1)
                    detail = {"height_m": metres, "points": int(recent.sum()), "quarter": q}
                    ledger.add(
                        Entry(
                            "evidence",
                            feature,
                            "height",
                            known,
                            (e.id,),
                            height_support(metres),
                            detail,
                        )
                    )
