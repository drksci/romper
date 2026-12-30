"""ICESat-2 ATL06 land heights from OpenAltimetry, which needs no login."""

from typing import Any

import pandas as pd
import requests

from romper.sites import Site

URL = "https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2"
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
