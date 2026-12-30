"""Quarterly surface change from Sentinel-2 chips, compared with reported tonnages."""

from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from typing import Any, Final

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from rasterio.warp import transform_geom
from scipy import ndimage, stats

WGS84: Final = "EPSG:4326"
LAST_QUARTER: Final = "9999Q4"  # sorts after every quarter
Floats = NDArray[np.float32]
CLEAR = (2, 4, 5, 6, 7, 11)  # Sentinel-2 scene classes kept
CHANGE = 0.05  # reflectance change counted as disturbance
MIN_REPEATS = 3  # quarters a pixel must change to seed the footprint
PIXEL_KM2 = 0.0004


def nanmedian(stack: Floats) -> Floats:
    """Median over the first axis ignoring NaN. Much faster than numpy's on short stacks."""
    ordered = np.sort(stack, axis=0)  # NaN sorts last
    n = np.isfinite(stack).sum(axis=0, keepdims=True)
    low = np.take_along_axis(ordered, np.maximum((n - 1) // 2, 0), axis=0)
    high = np.take_along_axis(ordered, np.minimum(n // 2, len(stack) - 1), axis=0)
    return np.asarray(np.where(n > 0, (low + high) / 2, np.nan)[0], dtype=np.float32)


def composites(folder: Path, last: str = LAST_QUARTER) -> tuple[list[str], Floats]:
    """Median clear reflectance per quarter, shaped quarter, band, row, column."""
    groups: dict[str, list[Any]] = defaultdict(list)
    for f in sorted(folder.glob("20*.npz")):
        if f.name[:6] > last:
            continue
        with np.load(f) as z:
            raw, offset = z["a"], int(z["offset"])
        refl = (raw[:4].astype("f4") - offset) / 1e4
        refl[:, (raw[:4] == 0).any(0) | ~np.isin(raw[4], CLEAR)] = np.nan
        groups[f.name[:6]].append(refl)
    if not groups:
        raise FileNotFoundError(f"no chips in {folder}")
    quarters = sorted(groups)
    return quarters, np.stack([nanmedian(np.stack(groups[q])) for q in quarters])


def changed(cube: Floats) -> NDArray[np.bool_]:
    """Pixels that changed between quarters, after removing the scene-wide shift."""
    delta = np.diff(cube, axis=0)
    delta = delta - np.nanmedian(delta, axis=(2, 3), keepdims=True)
    return np.asarray(np.nan_to_num(np.abs(delta)).max(axis=1) > CHANGE)


def footprint(change: NDArray[np.bool_]) -> NDArray[np.bool_]:
    """Largest connected patch of repeatedly changing ground."""
    seed = ndimage.binary_closing(change.sum(axis=0) >= MIN_REPEATS, iterations=3)
    labels, n = ndimage.label(seed)
    if n == 0:
        raise ValueError("no repeatedly changing ground")
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    return np.asarray(ndimage.binary_dilation(labels == sizes.argmax(), iterations=5))


def signals(folder: Path, last: str = LAST_QUARTER) -> tuple[pd.DataFrame, NDArray[np.bool_]]:
    """Changed and wet area inside the footprint, km2 per quarter."""
    quarters, cube = composites(folder, last)
    for a, b in pairwise(pd.PeriodIndex(quarters, freq="Q")):
        if b != a + 1:
            raise ValueError(f"missing quarter after {a}")
    change = changed(cube)
    mask = footprint(change)
    green, swir = cube[1:, 0], cube[1:, 3]
    wet = np.nan_to_num((green - swir) / (green + swir), nan=-1.0) > 0
    df = pd.DataFrame(
        {
            "quarter": quarters[1:],
            "changed_km2": (change & mask).sum(axis=(1, 2)) * PIXEL_KM2,
            "wet_km2": (wet & mask).sum(axis=(1, 2)) * PIXEL_KM2,
        }
    )
    return df, mask


def backtest(sig: pd.DataFrame, truth: pd.DataFrame) -> pd.DataFrame:
    """Rank correlation of every signal with every target, with a permutation p value."""
    df = truth.merge(sig, on="quarter", how="inner")
    rows = []
    rng = np.random.default_rng(0)
    for s in ("changed_km2", "wet_km2"):
        for t in ("ore_milled_kt", "total_moved"):
            x, y = df[s].rank().to_numpy(), df[t].rank().to_numpy()
            rho = float(stats.spearmanr(x, y).statistic)
            null = [np.corrcoef(x, rng.permutation(y))[0, 1] for _ in range(5000)]
            p = (1 + sum(abs(v) >= abs(rho) - 1e-12 for v in null)) / 5001
            rows.append({"signal": s, "target": t, "quarters": len(df), "rho": rho, "p": p})
    return pd.DataFrame(rows)


def chip_grid(folder: Path) -> tuple[tuple[float, float, float, float], str]:
    """Bounds and CRS shared by every chip in a folder."""
    grids = set()
    for f in folder.glob("20*.npz"):
        with np.load(f) as z:
            grids.add((tuple(float(v) for v in z["bounds"]), str(z["crs"])))
    if len(grids) != 1:
        raise ValueError(f"expected one pixel grid in {folder}, found {len(grids)}")
    bounds, crs = grids.pop()
    return (bounds[0], bounds[1], bounds[2], bounds[3]), crs


def rasterise(
    geometry: dict[str, Any], bounds: tuple[float, float, float, float], crs: str, size: int
) -> NDArray[np.bool_]:
    """Longitude and latitude polygon to a pixel mask."""
    shape = transform_geom(WGS84, crs, geometry)
    grid = from_bounds(*bounds, size, size)
    return np.asarray(rasterize([shape], out_shape=(size, size), transform=grid), dtype=bool)


def dam_signals(folder: Path, geometry: dict[str, Any]) -> pd.DataFrame:
    """Changed and wet share of the dam, less the same share on undisturbed ground."""
    quarters, cube = composites(folder)
    bounds, crs = chip_grid(folder)
    dam = rasterise(geometry, bounds, crs, cube.shape[-1])
    periods = pd.PeriodIndex(quarters, freq="Q")
    change = changed(cube)
    busy = dam | (change.sum(axis=0) >= MIN_REPEATS)
    control = ndimage.distance_transform_edt(~busy) * np.sqrt(PIXEL_KM2) > 0.5
    if not dam.any() or not control.any():
        raise ValueError(f"empty dam or control area in {folder}")
    clear = np.isfinite(cube).all(axis=1)
    green, swir = cube[:, 0], cube[:, 3]
    wet = np.nan_to_num((green - swir) / (green + swir), nan=-1.0) > 0

    def share(hit: NDArray[np.bool_], area: NDArray[np.bool_], ok: NDArray[np.bool_]) -> float:
        seen = area & ok
        return float((hit & seen).sum() / seen.sum()) if seen.sum() >= 0.5 * area.sum() else np.nan

    rows = []
    for i in range(1, len(quarters)):
        if periods[i] != periods[i - 1] + 1:
            continue  # no change measure across a missing quarter
        both = clear[i] & clear[i - 1]
        rows.append(
            {
                "quarter": quarters[i],
                "changed": share(change[i - 1], dam, both) - share(change[i - 1], control, both),
                "wet": share(wet[i], dam, clear[i]) - share(wet[i], control, clear[i]),
            }
        )
    return pd.DataFrame(rows, columns=["quarter", "changed", "wet"])


def pooled(df: pd.DataFrame, signal: str, shuffles: int = 10_000) -> tuple[float, float]:
    """Correlation of within-mine ranks, with a p value from shuffling within mines."""

    def scale(v: "pd.Series[float]") -> "pd.Series[float]":
        r = v.rank()
        sd = r.std(ddof=0)
        return (r - r.mean()) / sd if sd > 0 else r * 0.0

    groups = [
        (scale(g[signal]).to_numpy(), scale(g.ore_milled_kt).to_numpy())
        for _, g in df.groupby("site")
    ]
    n = sum(len(x) for x, _ in groups)
    rho = sum(float(x @ y) for x, y in groups) / n
    rng = np.random.default_rng(0)
    null = np.zeros(shuffles)
    for x, y in groups:
        null += np.array([x @ rng.permutation(y) for _ in range(shuffles)])
    p = (1 + int((np.abs(null / n) >= abs(rho) - 1e-12).sum())) / (shuffles + 1)
    return rho, p


def forecast_errors(df: pd.DataFrame, signal: str, warmup: int = 6) -> pd.DataFrame:
    """Walk-forward error of the signal model beside last quarter's tonnage."""
    rows = []
    for site, g in df.groupby("site"):
        s = g.sort_values("quarter").reset_index(drop=True)
        periods = pd.PeriodIndex(s.quarter, freq="Q")
        for i in range(warmup, len(s)):
            actual = float(s.ore_milled_kt[i])
            if periods[i] != periods[i - 1] + 1 or actual <= 0:
                continue
            slope, base = np.polyfit(s[signal][:i], s.ore_milled_kt[:i], 1)
            rows.append(
                {
                    "site": site,
                    "quarter": s.quarter[i],
                    "model": abs(base + slope * s[signal][i] - actual) / actual,
                    "last_quarter": abs(float(s.ore_milled_kt[i - 1]) - actual) / actual,
                }
            )
    return pd.DataFrame(rows, columns=["site", "quarter", "model", "last_quarter"])
