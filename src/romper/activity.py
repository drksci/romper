"""Quarterly surface change from Sentinel-2 chips, compared with reported tonnages."""

from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from scipy import ndimage, stats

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


def composites(folder: Path) -> tuple[list[str], Floats]:
    """Median clear reflectance per quarter, shaped quarter, band, row, column."""
    groups: dict[str, list[Any]] = defaultdict(list)
    for f in sorted(folder.glob("20*.npz")):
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


def signals(folder: Path) -> tuple[pd.DataFrame, NDArray[np.bool_]]:
    """Changed and wet area inside the footprint, km2 per quarter."""
    quarters, cube = composites(folder)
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
