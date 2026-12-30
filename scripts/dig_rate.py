"""Does visible ground change in the pit and dump follow the material a mine reports moving?

Rule, fixed before any result was seen:

- Mines: Karlawinda and Gruyere, every quarter with reported material moved.
- Area: the pit and dump outlines in the site plan, plus 200 m, less tailings and plant.
- Two clear images 20 to 45 days apart are compared. Each band is first divided by its median
  over undisturbed ground, at least 500 m from every outline, so light and haze cancel.
- A pixel has changed if its log ratio in red or shortwave infrared moves by more than four
  times the usual scatter of that same undisturbed ground, and by at least 0.10.
- Signal: hectares changed per 30 days, the median over all pairs centred in the quarter. At
  least three pairs are needed.
- Compared as the change from the quarter before (log ratio), with material moved, and as a
  second result with ore mined and ore milled.
- Pass for a first look: rank correlation at least 0.5 over both mines, and above zero at each.
  There are too few quarters to prove it. A pass means adding mines, a miss means the measure
  is changed or dropped.

    python scripts/dig_rate.py CUBE_FOLDER
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
from rasterio.crs import CRS
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom
from scipy import ndimage

SITES: Final = ("karlawinda", "gruyere")
PIXEL, HALF, N = 20, 4000, 400
CLEAR: Final = (4, 5, 6, 7)
NEAR_DAYS, FAR_DAYS, MIN_PAIRS, SCATTERS, FLOOR = 20, 45, 3, 4.0, 0.10
FIRST: Final = "2022-09"


def masks(site: str) -> tuple[np.ndarray, np.ndarray]:
    p = pd.read_csv("data/truth/panel.csv").set_index("site").loc[site]
    utm = CRS.from_epsg((32700 if p.lat < 0 else 32600) + int((p.lon + 180) // 6) + 1)
    x, y = (v[0] for v in transform("EPSG:4326", utm, [p.lon], [p.lat]))
    x, y = round(x / PIXEL) * PIXEL, round(y / PIXEL) * PIXEL
    grid = from_origin(x - HALF, y + HALF, PIXEL, PIXEL)
    shapes: dict[bool, list] = {True: [], False: []}
    for f in json.loads(Path(f"data/plans/{site}.geojson").read_text())["features"]:
        shape = transform_geom("EPSG:4326", utm, f["geometry"])
        shapes[f["properties"]["label"] in ("pit", "dump")].append((shape, 1))
    draw = {k: rasterize(v, out_shape=(N, N), transform=grid) > 0 for k, v in shapes.items()}
    dig = ndimage.binary_dilation(draw[True], iterations=200 // PIXEL) & ~draw[False]
    apart = ndimage.distance_transform_edt(~(draw[True] | draw[False])) * PIXEL
    return dig, apart >= 500


def bands(path: Path) -> tuple[np.ndarray, np.ndarray]:
    with np.load(path) as z:
        red = z["B04"].astype(float).reshape(N, 2, N, 2).mean(axis=(1, 3))
        stack = np.stack([red, z["B11"].astype(float), z["B12"].astype(float)])
        return stack, np.isin(z["SCL"], CLEAR) & (stack > 0).all(axis=0)


def site_pairs(job: tuple[str, str]) -> pd.DataFrame:
    folder, site = job
    dig, still = masks(site)
    files = [f for f in sorted(Path(folder, site).glob("20*.npz")) if f.stem >= FIRST]
    seen = {f.stem: bands(f) for f in files}
    dates = pd.to_datetime(list(seen))
    rows = []
    for i, a in enumerate(dates):
        gaps = (dates - a).days
        later = np.flatnonzero((gaps >= NEAR_DAYS) & (gaps <= FAR_DAYS))
        if not len(later):
            continue
        j = later[np.argmin(abs(gaps[later] - 30))]
        (one, ok1), (two, ok2) = seen[str(a.date())], seen[str(dates[j].date())]
        ok = ok1 & ok2
        if ok[dig].mean() < 0.8 or ok[still].mean() < 0.5:
            continue
        ratio = np.log(np.where(ok, two, 1) / np.where(ok, one, 1))
        ratio -= np.median(ratio[:, ok & still], axis=1)[:, None, None]
        scatter = 1.4826 * np.median(abs(ratio[:, ok & still]), axis=1)
        limit = np.maximum(SCATTERS * scatter, FLOOR)[:, None, None]
        moved = (abs(ratio) > limit).any(axis=0) & ok
        share, false = moved[dig & ok].mean(), moved[still & ok].mean()
        area = dig.sum() * PIXEL**2 / 1e4
        middle = a + (dates[j] - a) / 2
        rows.append((site, middle, gaps[j], share * area * 30 / gaps[j], false))
    return pd.DataFrame(rows, columns=["site", "middle", "gap", "hectares", "false"])


def main() -> None:
    with ProcessPoolExecutor(2) as pool:
        pairs = pd.concat(pool.map(site_pairs, [(sys.argv[1], s) for s in SITES]))
    pairs["quarter"] = pairs.middle.dt.to_period("Q").astype(str)
    q = pairs.groupby(["site", "quarter"]).agg(
        pairs=("gap", "size"), hectares=("hectares", "median"), false=("false", "median")
    )
    q = q[q.pairs >= MIN_PAIRS].reset_index()
    truth = pd.read_csv("data/truth/quarterly.csv")
    t = truth[truth.site.isin(SITES)].merge(q, on=["site", "quarter"], how="left")
    t = t.sort_values(["site", "quarter"])
    print(t.drop(columns=["source", "ticker"]).round(3).to_string(index=False))
    names = ["hectares", "total_moved", "ore_mined_kt", "ore_milled_kt"]
    for n in names:
        t[f"d_{n}"] = t.groupby("site")[n].transform(lambda v: np.log(v.astype(float)).diff())
    for n in names[1:]:
        d = t.dropna(subset=["d_hectares", f"d_{n}"])
        rho = d.d_hectares.corr(d[f"d_{n}"], method="spearman")
        each = {
            s: round(g.d_hectares.corr(g[f"d_{n}"], method="spearman"), 2)
            for s, g in d.groupby("site")
        }
        print(f"{n:14} changes {len(d):2}  rho {rho:+.2f}  by mine {each}")


if __name__ == "__main__":
    main()
