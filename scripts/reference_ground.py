"""Is the lidar steady over ground that should not move, and what does that say about each dam?

Rule, fixed before any result was seen:

- A reference patch is a 250 m square at least 500 m outside every outline in the site plan,
  flat enough that heights within it scatter by less than 0.5 m, and seen on at least 5 passes.
- Patches are chosen by place and flatness, never by how steady they turn out to be.
- Half the patches, at random, set each pass's correction: the median of how far they sit from
  their own usual height. The other half only test it, before and after the correction.
- A pass is trusted if at least 4 setting patches were seen and its correction is under 0.30 m.
- The correction is adopted at a mine only if it lowers the error of the test patches.
- Tailings outlines are then read on trusted passes, using all patches for the correction.

    python scripts/reference_ground.py LIDAR_FOLDER
"""

import json
import sys
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
from rasterio.crs import CRS
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom
from scipy import ndimage

PATCH, APART, CELL, PAD = 250, 500, 20, 1500
FLAT, MIN_POINTS, MIN_PASSES, MIN_PATCHES, LIMIT = 0.5, 3, 5, 4, 0.30


def spread(v: pd.Series) -> float:
    return 1.4826 * float(np.median(abs(v - v.median())))


def place(site: str, p: pd.DataFrame) -> pd.DataFrame:
    """Add metres, distance to the nearest outline, and the outline each point is in."""
    zone = int((p.lon.median() + 180) // 6) + 1
    utm = CRS.from_epsg((32700 if p.lat.median() < 0 else 32600) + zone)
    x, y = map(np.array, transform("EPSG:4326", utm, p.lon.tolist(), p.lat.tolist()))
    left, top = x.min() - PAD, y.max() + PAD
    shape = (int((top - y.min() + PAD) / CELL), int((x.max() + PAD - left) / CELL))
    grid = from_origin(left, top, CELL, CELL)
    features = json.loads(Path(f"data/plans/{site}.geojson").read_text())["features"]
    draw = [(transform_geom("EPSG:4326", utm, f["geometry"]), i) for i, f in enumerate(features, 1)]
    drawn = rasterize(draw, out_shape=shape, transform=grid, dtype="int16")
    apart = ndimage.distance_transform_edt(drawn == 0) * CELL
    r, c = ((top - y) / CELL).astype(int), ((x - left) / CELL).astype(int)
    names = np.array(["", *(f["properties"]["id"] for f in features)])
    labels = np.array(["", *(f["properties"]["label"] for f in features)])
    patch = pd.Series(x // PATCH).astype(int).astype(str) + "_"
    patch += pd.Series(y // PATCH).astype(int).astype(str)
    return p.assign(
        apart=apart[r, c], area=names[drawn[r, c]], label=labels[drawn[r, c]], patch=patch.values
    )


def patches(p: pd.DataFrame) -> pd.DataFrame:
    g = p[p.apart >= APART].groupby(["patch", "date"]).dh
    t = g.agg(["median", "size", spread]).reset_index()
    t = t[t["size"] >= MIN_POINTS]
    k = t.groupby("patch").agg(passes=("date", "nunique"), rough=("spread", "median"))
    t = t[t.patch.isin(k[(k.passes >= MIN_PASSES) & (k.rough < FLAT)].index)]
    return t.assign(off=t["median"] - t.groupby("patch")["median"].transform("median"))


def correction(t: pd.DataFrame) -> pd.Series:
    g = t.groupby("date").off.agg(["median", "size"])
    return g[(g["size"] >= MIN_PATCHES) & (g["median"].abs() < LIMIT)]["median"]


def main() -> None:
    folder = Path(sys.argv[1])
    out = []
    for path in sorted(folder.glob("*.csv")):
        site = path.stem
        p = place(site, pd.read_csv(path))
        t = patches(p)
        names = t.patch.unique()
        before, after = [], []
        for seed in range(50):
            half = np.random.default_rng(seed).permutation(names)[: len(names) // 2]
            fix = correction(t[t.patch.isin(half)])
            test = t[~t.patch.isin(half) & t.date.isin(fix.index)]
            before.append(spread(test.off))
            after.append(spread(test.off - test.date.map(fix)))
        fix = correction(t)
        b, a = np.median(before), np.median(after)
        use = a < b
        print(
            f"\n{site}: {len(names)} reference patches, {p.date.nunique()} passes, "
            f"{len(fix)} trusted; test patches {b:.3f} m before, {a:.3f} m after, "
            f"better in {np.mean(np.array(after) < before):.0%} of splits; adopt {use}; "
            f"largest correction {fix.abs().max():.2f} m"
        )
        q = p[p.date.isin(fix.index) & (p.label == "tailings")]
        q = q.assign(dh=q.dh - (q.date.map(fix) if use else 0.0))
        g = q.groupby(["area", "date"]).dh.agg(["median", "size"]).reset_index()
        for area, v in g[g["size"] >= 5].groupby("area"):
            years = (pd.to_datetime(v.date) - pd.Timestamp("2018-01-01")).dt.days / 365.25
            rate = np.polyfit(years, v["median"], 1) if len(v) > 2 else (np.nan, np.nan)
            left = v["median"] - np.polyval(rate, years)
            print(
                f"  {area:32} {len(v):2} passes {v.date.min()} to {v.date.max()}  "
                f"first {v['median'].iloc[0]:+6.2f}  last {v['median'].iloc[-1]:+6.2f}  "
                f"rise {rate[0]:+.2f} m a year, scatter {spread(left):.2f} m"
            )
            out.append(v.assign(site=site))
    if "--save" in sys.argv:
        pd.concat(out).round(3).to_csv("data/measurements/dam-heights.csv", index=False)


if __name__ == "__main__":
    main()
