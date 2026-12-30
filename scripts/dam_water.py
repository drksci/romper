"""First look at method A: does water on a dam appear or vanish when a plant starts or stops?

Exploratory, on setup mines only. The rule is one threshold, the same everywhere:
an alert is raised on the third image in a row on the other side of WET.

    uv run python scripts/dam_water.py                    # score the saved series
    uv run python scripts/dam_water.py --fetch bald_hill  # download one mine again, about a minute
"""

import argparse
import concurrent.futures as cf
import json
from pathlib import Path
from typing import Any, Final

import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_bounds as grid
from rasterio.warp import transform_geom
from rasterio.windows import from_bounds
from romper_survey import sentinel2
from romper_survey.activity import CLEAR, WGS84
from romper_survey.sites import Site

OUTLINES: Final = Path("data/reference/event_dams.geojson")
SERIES: Final = Path("data/results/dam_water.csv")
BANDS: Final = ("B03", "B11", "SCL")
PIXEL_M: Final = 20
MARGIN_M: Final = 600
MIN_CLEAR: Final = 0.8  # share of the dam that has to be free of cloud
MAX_CLOUD: Final = 50
WET: Final = 0.03  # share of the dam under water
RUN: Final = 3  # images in a row


def corners(shape: dict[str, Any]) -> np.ndarray:
    parts = [shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"]
    return np.vstack([np.array(p[0])[:, :2] for p in parts])


def water_share(item: dict[str, Any], geometry: dict[str, Any], token: str) -> float | None:
    bands = []
    for band in BANDS:
        with rasterio.open(f"{item['assets'][band]['href']}?{token}") as f:
            dam = transform_geom(WGS84, f.crs, geometry)
            xy = corners(dam) / PIXEL_M
            west, south = np.floor(xy.min(0)) * PIXEL_M - MARGIN_M
            east, north = np.ceil(xy.max(0)) * PIXEL_M + MARGIN_M
            size = (int((north - south) / PIXEL_M), int((east - west) / PIXEL_M))
            how = Resampling.nearest if band == "SCL" else Resampling.average
            window = from_bounds(west, south, east, north, f.transform)
            bands.append(f.read(1, window=window, out_shape=size, boundless=True, resampling=how))
    late = float(item["properties"]["s2:processing_baseline"]) >= 4
    green, swir = (b.astype(float) - (1000 if late else 0) for b in bands[:2])
    box = grid(west, south, east, north, size[1], size[0])
    inside = rasterize([dam], out_shape=size, transform=box).astype(bool)
    seen = inside & np.isin(bands[2], CLEAR) & (bands[0] > 0) & (bands[1] > 0)
    if seen.sum() < MIN_CLEAR * inside.sum():
        return None
    return float((green > swir)[seen].mean())


def fetch(name: str, geometry: dict[str, Any], start: str, end: str) -> pd.DataFrame:
    lon, lat = corners(geometry).mean(0)
    found = sentinel2.search(Site(name, float(lon), float(lat)), start, end, MAX_CLOUD)
    tiles = pd.Series([sentinel2.tile(i["id"]) for i in found])
    best = [i for i in found if sentinel2.tile(i["id"]) == tiles.mode()[0]]
    chosen = [i for _, _, i in sentinel2.pick(best, len(best))]
    token = requests.get(sentinel2.TOKEN, timeout=30).json()["token"]
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), cf.ThreadPoolExecutor(12) as pool:
        shares = list(pool.map(lambda i: water_share(i, geometry, token), chosen))
    dates = [i["properties"]["datetime"][:10] for i in chosen]
    rows = [(name, d, round(s, 4)) for d, s in zip(dates, shares, strict=True) if s is not None]
    return pd.DataFrame(rows, columns=["dam", "date", "water"]).sort_values("date")


def switches(g: pd.DataFrame) -> list[tuple[str, str]]:
    """Dates on which the dam is first called wet or dry, having been the other."""
    wet = (g.water > WET).to_numpy()
    state, out = None, []
    for i in range(RUN - 1, len(wet)):
        last = wet[i - RUN + 1 : i + 1]
        if last.all() or not last.any():
            if state is not None and state != bool(wet[i]):
                out.append((str(g.date.iloc[i]), "wet" if wet[i] else "dry"))
            state = bool(wet[i])
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", metavar="DAM")
    a = p.parse_args()
    series = pd.read_csv(SERIES)
    for f in json.loads(OUTLINES.read_text())["features"]:
        q = f["properties"]
        g = series[series.dam == q["dam"]].sort_values("date")
        if a.fetch == q["dam"]:
            new = fetch(q["dam"], f["geometry"], q["from"], q["to"]).merge(g, on=["dam", "date"])
            gap = (new.water_x - new.water_y).abs().max()
            print(f"{q['dam']}: {len(new)} of {len(g)} saved images match, largest gap {gap:.4f}")
        elif a.fetch is None:
            print(f"{q['dam']:26}{q['event']:6}{q['date']}  images {len(g):4}  {switches(g)}")


if __name__ == "__main__":
    main()
