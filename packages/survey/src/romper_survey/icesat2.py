"""ICESat-2 ATL06 land heights from OpenAltimetry, which needs no login."""

import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import rasterio
import requests
from scipy.ndimage import map_coordinates

from romper_survey.sites import Site

URL = "https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2"
CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"
DEM = "https://copernicus-dem-30m.s3.amazonaws.com/{0}/{0}.tif"
COLUMNS = ["date", "track", "beam", "lon", "lat", "height_m"]


def _get(endpoint: str, params: dict[str, Any]) -> Any:
    r = requests.get(
        f"{URL}/{endpoint}",
        params={**params, "client": "jupyter", "outputFormat": "json"},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()


def parse(payload: dict[str, Any], date: str, track: int) -> pd.DataFrame:
    rows = [
        (date, track, s["beam"], lon, lat, h)
        for s in payload["series"]
        for lat, lon, h in s["lat_lon_elev"]
        if h is not None
    ]
    return pd.DataFrame(rows, columns=COLUMNS)


def clip(points: pd.DataFrame, bbox: tuple[float, float, float, float]) -> pd.DataFrame:
    w, s, e, n = bbox
    return points[points.lon.between(w, e) & points.lat.between(s, n)].reset_index(drop=True)


def heights(
    site: Site, date: str, half_deg: float = 0.045, search_deg: float = 0.15
) -> pd.DataFrame:
    """Heights inside the site box for one date.

    Tracks are searched in a wider box, then clipped, so an empty result means the
    beams returned for that date missed the site.
    """
    w, s, e, n = site.bbox(search_deg)
    box = {"minx": w, "miny": s, "maxx": e, "maxy": n, "date": date}
    tracks = _get("getTracks", box)["output"]["track"]
    parts = [parse(_get("atl06", {**box, "trackId": t}), date, t) for t in tracks]
    points = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLUMNS)
    return clip(points, site.bbox(half_deg))


def above_reference(points: pd.DataFrame) -> pd.DataFrame:
    """Add dh, the height above the Copernicus GLO-30 surface surveyed in 2011-2015.

    Each pass is shifted so that its median is zero, which removes the difference in
    height datum but assumes most of the pass crossed unchanged ground.
    """
    ground = np.full(len(points), np.nan)
    lats, lons = np.floor(points.lat).astype(int), np.floor(points.lon).astype(int)
    for lat, lon in set(zip(lats, lons, strict=True)):
        here = ((lats == lat) & (lons == lon)).to_numpy()
        ns, ew = "S" if lat < 0 else "N", "W" if lon < 0 else "E"
        name = f"Copernicus_DSM_COG_10_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM"
        with rasterio.open(DEM.format(name)) as src:
            cols, rows = ~src.transform @ (points.lon[here].to_numpy(), points.lat[here].to_numpy())
            at = [np.asarray(rows) - 0.5, np.asarray(cols) - 0.5]
            ground[here] = map_coordinates(src.read(1), at, order=1, mode="nearest")
    out = points.assign(dh=points.height_m - ground)
    out["dh"] -= out.groupby(["date", "track"]).dh.transform("median")
    return out


def pass_dates(site: Site) -> list[str]:
    w, s, e, n = site.bbox(0.045)
    query: dict[str, str | int] = {
        "short_name": "ATL06",
        "version": "007",
        "bounding_box": f"{w},{s},{e},{n}",
        "page_size": 300,
    }
    r = requests.get(CMR, params=query, timeout=60)
    r.raise_for_status()
    return sorted({g["time_start"][:10] for g in r.json()["feed"]["entry"]})


def fetch(site: Site, name: str, out: Path) -> tuple[int, int]:
    """Save every pass over a site, then one file of heights above the reference surface.

    Each date is saved as it arrives, so an interrupted download can resume. The service
    is slow, so allow about ten minutes for a new site. Returns points saved and failed dates.
    """
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)

    def one(date: str) -> bool:
        file = folder / f"{date}.csv"
        for attempt in range(3):
            if file.exists():
                return True
            try:
                tmp = file.with_suffix(".tmp")
                heights(site, date).to_csv(tmp, index=False)
                tmp.rename(file)
            except requests.RequestException:
                time.sleep(2 + 3 * attempt)
        return file.exists()

    with ThreadPoolExecutor(3) as pool:
        failed = list(pool.map(one, pass_dates(site))).count(False)
    passes = [pd.read_csv(f) for f in sorted(folder.glob("20*.csv"))]
    passes = [p for p in passes if len(p)]
    if not passes:
        return 0, failed
    points = above_reference(pd.concat(passes, ignore_index=True))
    points.to_csv(out / f"{name}.csv", index=False)
    return len(points), failed
