"""Does ground newly covered in waste areas predict how much waste a mine moved?

Rule, fixed before any result of this script was seen. The change over the whole mine, and the
reported waste, had been seen: the whole-mine measure failed.

- Waste areas: dumps and dam walls built from waste, in data/reference/waste_areas.geojson, drawn
  by eye from images. The pit, plant, ore piles and tailings are left out. Not moved afterwards.
- Change is measured exactly as in dig_rate.py, on image pairs about 30 days apart.
- Forecast for a quarter: last quarter's waste, times the change in area covered to a power. The
  power is fitted on earlier quarters of both mines only, and held between 0 and 1. At least six
  earlier changes are needed. A power of zero is the same as repeating last quarter.
- Pass, both needed: mean error below repeating last quarter, with the whole 95% range of the
  difference below zero (10,000 resamples of quarters); and lower error at each mine.

    python scripts/dump_test.py CUBE_FOLDER
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Final

import dig_rate
import numpy as np
import pandas as pd
from rasterio.crs import CRS
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom

AREAS: Final = Path("data/reference/waste_areas.geojson")
WASTE: Final = Path("data/truth/waste.csv")
FIRST: Final = "2021-06"
MIN_PAST: Final = 6
RESAMPLES: Final = 10000


def waste_mask(site: str) -> tuple[np.ndarray, np.ndarray]:
    p = pd.read_csv("data/truth/panel.csv").set_index("site").loc[site]
    utm = CRS.from_epsg((32700 if p.lat < 0 else 32600) + int((p.lon + 180) // 6) + 1)
    x, y = (v[0] for v in transform("EPSG:4326", utm, [p.lon], [p.lat]))
    size, half = dig_rate.PIXEL, dig_rate.HALF
    grid = from_origin(round(x / size) * size - half, round(y / size) * size + half, size, size)
    shapes = [
        (transform_geom("EPSG:4326", utm, f["geometry"]), 1)
        for f in json.loads(AREAS.read_text())["features"]
        if f["properties"]["site"] == site
    ]
    inside = rasterize(shapes, out_shape=(dig_rate.N, dig_rate.N), transform=grid) > 0
    return inside, still_ground(site)


STILL: Final = dig_rate.masks


def still_ground(site: str) -> np.ndarray:
    return STILL(site)[1]


def pairs(job: tuple[str, str]) -> pd.DataFrame:
    dig_rate.masks = waste_mask
    dig_rate.FIRST = FIRST  # type: ignore[misc]
    return dig_rate.site_pairs(job)


def main() -> None:
    with ProcessPoolExecutor(2) as pool:
        found = pd.concat(pool.map(pairs, [(sys.argv[1], s) for s in dig_rate.SITES]))
    found["quarter"] = found.middle.dt.to_period("Q").astype(str)
    q = found.groupby(["site", "quarter"]).agg(pairs=("gap", "size"), area=("hectares", "median"))
    t = pd.read_csv(WASTE).merge(q[q.pairs >= dig_rate.MIN_PAIRS].reset_index(), how="left")
    t["when"] = pd.PeriodIndex(t.quarter, freq="Q")
    t = t.sort_values(["site", "when"])
    print(t.drop(columns=["when", "basis"]).round(1).to_string(index=False))
    by = t.groupby("site")
    next_to = by.when.transform(lambda w: w.astype("int64").diff()) == 1
    for name in ("waste", "area"):
        t[f"d_{name}"] = by[name].transform(lambda v: np.log(v.astype(float)).diff()).where(next_to)
    d = t.dropna(subset=["d_waste", "d_area"]).sort_values("when")
    rho = d.d_waste.corr(d.d_area, method="spearman")
    print(f"changes {len(d)}, rho {rho:+.2f}")
    for site, g in d.groupby("site"):
        print(f"  {site} {len(g)}, rho {g.d_waste.corr(g.d_area, method='spearman'):+.2f}")
    rows = []
    for r in d.itertuples():
        past = d[d.when < r.when]
        if len(past) < MIN_PAST:
            continue
        power = float(np.clip((past.d_waste @ past.d_area) / (past.d_area @ past.d_area), 0, 1))
        miss, repeat = abs(np.expm1(power * r.d_area - r.d_waste)), abs(np.expm1(-r.d_waste))
        rows.append((r.site, r.quarter, power, miss, repeat))
    e = pd.DataFrame(rows, columns=["site", "quarter", "power", "error", "repeat"])
    print(e.round(3).to_string(index=False))
    gain = (e.error - e["repeat"]).to_numpy()
    draws = np.random.default_rng(0).choice(gain, (RESAMPLES, len(gain))).mean(axis=1)
    low, high = np.percentile(draws, [2.5, 97.5])
    each = e.groupby("site")[["error", "repeat"]].mean()
    print(each.round(3).to_string())
    print(f"{len(e)} forecasts: error {e.error.mean():.1%}, repeating {e['repeat'].mean():.1%}")
    print(f"difference {gain.mean():+.1%}, 95% range {low:+.1%} to {high:+.1%}")
    print("PASS" if high < 0 and (each.error < each["repeat"]).all() else "FAIL")


if __name__ == "__main__":
    main()
