"""ICESat-2 ATL06 land heights from OpenAltimetry, which needs no login."""

from typing import Any

import numpy as np
import pandas as pd
import rasterio
import requests
from scipy.ndimage import map_coordinates

from romper.sites import Site

URL = "https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2"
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
