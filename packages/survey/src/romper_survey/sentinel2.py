"""Resumable Sentinel-2 chips: 10 km box, 20 m pixels, one file per scene."""

import concurrent.futures as cf
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
import requests
from rasterio.enums import Resampling
from rasterio.warp import transform
from rasterio.windows import from_bounds

from romper_survey.activity import WGS84
from romper_survey.sites import Site

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-2-l2a"  # noqa: S105
BANDS = ("B03", "B04", "B08", "B11", "SCL")
PIXELS = 500
HALF_M = 5000
Item = dict[str, Any]


def quarter(date: str) -> str:
    return f"{date[:4]}Q{(int(date[5:7]) + 2) // 3}"


def tile(item_id: str) -> str:
    m = re.search(r"_T(\d\d[A-Z]{3})_", item_id)
    if m is None:
        raise ValueError(f"no MGRS tile in {item_id}")
    return m.group(1)


def pick(items: list[Item], per_quarter: int) -> list[tuple[str, str, Item]]:
    """Clearest dates per quarter, keeping the newest processing of each date."""
    by_quarter: dict[str, dict[str, Item]] = defaultdict(dict)
    for i in items:
        p = i["properties"]
        date = p["datetime"][:10]
        old = by_quarter[quarter(date)].get(date)
        newer = old is None or float(p["s2:processing_baseline"]) > float(
            old["properties"]["s2:processing_baseline"]
        )
        if newer:
            by_quarter[quarter(date)][date] = i
    return [
        (q, d, i)
        for q in sorted(by_quarter)
        for d, i in sorted(
            by_quarter[q].items(), key=lambda kv: kv[1]["properties"]["eo:cloud_cover"]
        )[:per_quarter]
    ]


def search(site: Site, start: str, end: str, max_cloud: int = 30) -> list[Item]:
    items: list[Item] = []
    body: dict[str, Any] = {
        "collections": ["sentinel-2-l2a"],
        "intersects": {"type": "Point", "coordinates": [site.lon, site.lat]},
        "datetime": f"{start}/{end}",
        "limit": 250,
        "query": {"eo:cloud_cover": {"lt": max_cloud}},
    }
    while True:
        r = requests.post(STAC, json=body, timeout=60)
        r.raise_for_status()
        page = r.json()
        items += page["features"]
        nxt = next((ln for ln in page.get("links", []) if ln["rel"] == "next"), None)
        if nxt is None:
            return items
        body = {**body, **nxt.get("body", {})}


def fetch(
    site: Site, start: str, end: str, out: Path, per_quarter: int = 3, workers: int = 8
) -> tuple[int, int]:
    """Download missing chips. Returns (saved, failed)."""
    items = search(site, start, end)
    r = requests.get(TOKEN, timeout=30)
    r.raise_for_status()
    token = r.json()["token"]
    out.mkdir(parents=True, exist_ok=True)

    def href(item: Item, band: str) -> str:
        return f"{item['assets'][band]['href']}?{token}"

    # One tile only, so every date shares a pixel grid.
    for name, _ in Counter(tile(i["id"]) for i in items).most_common():
        chosen = [i for i in items if tile(i["id"]) == name]
        with rasterio.open(href(chosen[0], "B11")) as d:
            xs, ys = transform(WGS84, d.crs, [site.lon], [site.lat])
            x, y = round(xs[0] / 20) * 20, round(ys[0] / 20) * 20
            box = (x - HALF_M, y - HALF_M, x + HALF_M, y + HALF_M)
            b, crs = d.bounds, str(d.crs)
        if box[0] >= b.left and box[1] >= b.bottom and box[2] <= b.right and box[3] <= b.top:
            break
    else:
        raise RuntimeError(f"no single tile contains the box around {site.key}")

    def read(item: Item, band: str) -> Any:
        resampling = Resampling.nearest if band == "SCL" else Resampling.average
        for attempt in range(3):
            try:
                with rasterio.open(href(item, band)) as d:
                    return d.read(
                        1,
                        window=from_bounds(*box, d.transform),
                        out_shape=(PIXELS, PIXELS),
                        resampling=resampling,
                    )
            except rasterio.errors.RasterioError:
                if attempt == 2:
                    raise
                time.sleep(1 + attempt)
        raise AssertionError("unreachable")

    def save(q: str, date: str, item: Item) -> None:
        # Baseline 04.00 onwards stores reflectance with a 1000-count offset.
        offset = 1000 if float(item["properties"]["s2:processing_baseline"]) >= 4 else 0
        tmp = out / f"tmp_{q}_{date}.npz"
        chip = np.stack([read(item, band) for band in BANDS])
        np.savez_compressed(tmp, a=chip, bounds=box, crs=crs, offset=offset)
        tmp.rename(out / f"{q}_{date}.npz")

    todo = [p for p in pick(chosen, per_quarter) if not (out / f"{p[0]}_{p[1]}.npz").exists()]
    failed = 0
    with (
        rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="25"),
        cf.ThreadPoolExecutor(workers) as pool,
    ):
        jobs = {pool.submit(save, *p): p for p in todo}
        for job in cf.as_completed(jobs):
            if (err := job.exception()) is not None:
                failed += 1
                print(f"{site.key} {jobs[job][1]} failed: {type(err).__name__}")
    return len(todo) - failed, failed
