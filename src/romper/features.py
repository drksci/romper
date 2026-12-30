"""Find ground features each quarter and log the evidence for what they are."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from rasterio.features import shapes
from rasterio.transform import from_bounds, rowcol
from rasterio.warp import transform, transform_geom
from scipy import ndimage
from scipy.cluster.vq import kmeans2

from romper.activity import MIN_REPEATS, PIXEL_KM2, changed, chip_grid, composites, rasterise
from romper.ledger import Entry, Ledger, outlines

WINDOW = 4  # quarters looked back over
CLUSTERS = 6
MIN_KM2 = 0.1
SAME = 0.5  # overlap needed to be the same feature
STABLE = 0.85  # overlap above which the outline is not redrawn
COVERED = 0.5  # share of an old outline inside a new one for it to be replaced

Mask = NDArray[np.bool_]
Support = dict[str, float]


def quarter_end(quarter: str) -> str:
    return str(pd.Period(quarter, freq="Q").end_time.date())


def overlap(a: Mask, b: Mask) -> float:
    union = int((a | b).sum())
    return int((a & b).sum()) / union if union else 0.0


def segment(cube: NDArray[np.float32], change: Mask) -> list[Mask]:
    """Patches of alike ground among all that has been disturbed so far."""
    active = change.sum(axis=0) >= MIN_REPEATS
    disturbed = ndimage.binary_opening(ndimage.binary_closing(active, iterations=2), iterations=1)
    if disturbed.sum() * PIXEL_KM2 < MIN_KM2:
        return []
    recent = np.nan_to_num(np.median(cube[-WINDOW:], axis=0))
    smooth_bands = [ndimage.median_filter(band, size=5) for band in recent]
    look = np.stack(smooth_bands)[:, disturbed].T
    look = (look - look.mean(axis=0)) / (look.std(axis=0) + 1e-6)
    _, group = kmeans2(look, CLUSTERS, minit="++", rng=np.random.default_rng(0))
    painted = np.zeros(disturbed.shape, dtype=np.int16)
    painted[disturbed] = group + 1
    patches = []
    for k in range(1, CLUSTERS + 1):
        smooth = ndimage.binary_opening(ndimage.binary_closing(painted == k), iterations=1)
        labels, n = ndimage.label(smooth)
        sizes = np.bincount(labels.ravel(), minlength=n + 1)
        keep = [i for i in range(1, n + 1) if sizes[i] * PIXEL_KM2 >= MIN_KM2]
        patches += [ndimage.binary_fill_holes(labels == i) for i in keep]
    return sorted(patches, key=lambda m: -int(m.sum()))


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
        return {"ground": 1.0, "works": 0.5, "pit": -2.0, "dump": -1.5}
    return {}


def polygon(mask: Mask, bounds: tuple[float, float, float, float], crs: str) -> dict[str, Any]:
    grid = from_bounds(*bounds, mask.shape[1], mask.shape[0])
    rings = [g["coordinates"] for g, v in shapes(mask.astype("u1"), mask, transform=grid) if v]
    shape = {"type": "MultiPolygon", "coordinates": rings}
    out: dict[str, Any] = transform_geom(crs, "EPSG:4326", shape, precision=5)
    return {"type": out["type"], "coordinates": json_lists(out["coordinates"])}


def json_lists(v: Any) -> Any:
    """Tuples to lists, so an entry has the same id before and after saving."""
    return [json_lists(x) for x in v] if isinstance(v, (list, tuple)) else v


def redraw(
    ledger: Ledger,
    site: str,
    patches: list[Mask],
    quarter: str,
    mask_of: Callable[[Entry], Mask],
    bounds: tuple[float, float, float, float],
    crs: str,
) -> None:
    """Log new outlines. A patch keeps an old name if it covers mostly the same ground."""
    known = quarter_end(quarter)
    current = outlines(ledger.live(known))
    count = len({e.feature for e in ledger.entries if e.kind == "outline"})
    taken: set[str] = set()
    for patch in patches:
        scored = [(overlap(patch, mask_of(e)), f) for f, e in current.items() if f not in taken]
        best, feature = max(scored, default=(0.0, ""))
        if best < SAME:
            count += 1
            feature = f"{site}/{count:03d}"
        taken.add(feature)
        if best >= STABLE:
            continue
        old = [
            e.id
            for f, e in current.items()
            if f == feature or (patch & mask_of(e)).sum() >= COVERED * mask_of(e).sum()
        ]
        value = {
            "quarter": quarter,
            "area_km2": round(float(patch.sum() * PIXEL_KM2), 3),
            "geometry": polygon(patch, bounds, crs),
            "replaces": old,
        }
        ledger.add(Entry("outline", feature, "segment", known, (), {}, value))


def update(ledger: Ledger, site: str, folder: Path, heights: pd.DataFrame | None = None) -> None:
    """Log every quarter in turn, using only data available by then."""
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
        if (i - WINDOW) % WINDOW == 0:
            redraw(ledger, site, segment(cube[: i + 1], change[:i]), q, mask_of, bounds, crs)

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
                start = quarter_end(quarters[i - 1])
                recent = inside & (dates > start) & (dates <= known)
                if recent.sum() >= 5:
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
