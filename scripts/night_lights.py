"""Do a mine's lights change when its plant starts or stops? Monthly NASA Black Marble (VNP46A3).

Rule, fixed before any light was read:

- Light is the sum, over pixels within 5 km of the mine, of radiance above the median of
  pixels 10 to 20 km away. Negative totals count as zero.
- Before is the median of months 2 to 7 before the event. After is the same after it.
- A stop is found if after is at most half of before. A start is found if it is at least double.
- The same comparison between months 2 to 7 and 8 to 13 before the event is a false alarm if it
  passes either limit, because nothing was reported then.
- Before a start, or after a stop, the mine must have at least 4 usable months in each half.

    uv run --with h5py python scripts/night_lights.py --fetch
    uv run python scripts/night_lights.py

Fetching needs EARTHDATA_TOKEN in the environment.
"""

import argparse
import io
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Final

import numpy as np
import pandas as pd
import requests

CMR: Final = "https://cmr.earthdata.nasa.gov/search/granules.json"
COLLECTION: Final = "C3860061042-LAADS"
SERIES: Final = Path("data/results/night_lights.csv")
LAYER: Final = "AllAngle_Composite_Snow_Free"
TOKEN: Final = "EARTHDATA_TOKEN"  # noqa: S105
MINE_KM, INNER_KM, OUTER_KM = 5, 10, 20
KM_PER_DEGREE: Final = 111.32
NEAR, FAR, FARTHEST = 2, 7, 13  # months from the event
MIN_MONTHS: Final = 4
DARKER, BRIGHTER = 0.5, 2.0
# Longitude, latitude (Geoscience Australia mine points), event and month.
EVENTS: Final = {
    "bald_hill": (122.18115, -31.51333, "stop", "2024-11"),
    "dalgaranga": (117.2653, -27.84617, "stop", "2022-11"),
    "savannah": (128.02349, -17.34721, "stop", "2024-01"),
    "ngungaju": (118.8953, -21.0723, "stop", "2024-12"),
    "karlawinda": (120.0997, -23.7646, "start", "2021-06"),
    "gruyere": (123.8452, -27.9844, "start", "2019-06"),
    "king_of_the_hills": (121.163, -28.6715, "start", "2022-05"),
    "kathleen_valley": (120.5581, -27.4694, "start", "2024-07"),
    "bellevue": (120.5577, -27.6389, "start", "2023-10"),
}


def granules(lon: float, lat: float, event: pd.Period) -> list[tuple[str, str]]:
    first, last = (event - FARTHEST).start_time, (event + FAR).end_time
    query = {
        "collection_concept_id": COLLECTION,
        "point": f"{lon},{lat}",
        "temporal": f"{first:%Y-%m-%d},{last:%Y-%m-%d}",
        "page_size": "100",
    }
    r = requests.get(CMR, params=query, timeout=60)
    r.raise_for_status()
    out = {}
    for g in r.json()["feed"]["entry"]:
        link = next(x["href"] for x in g["links"] if x["href"].startswith("https"))
        out[pd.Timestamp(g["time_start"]).strftime("%Y-%m")] = link
    return sorted(out.items())


class RemoteFile(io.RawIOBase):
    """Reads parts of a file over HTTP. Every request has a time limit, so none can hang."""

    def __init__(self, url: str, headers: dict[str, str]) -> None:
        self.at = 0
        self.session = requests.Session()
        first = self.session.get(
            url, headers={**headers, "Range": "bytes=0-0"}, timeout=30
        )
        first.raise_for_status()
        self.url = first.url  # the signed link, so later reads skip the login step
        self.size = int(first.headers["Content-Range"].split("/")[1])

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.at

    def seek(self, offset: int, whence: int = 0) -> int:
        self.at = offset + (0, self.at, self.size)[whence]
        return self.at

    def readinto(self, buffer: Any) -> int:
        end = min(self.at + len(buffer), self.size)
        if end <= self.at:
            return 0
        part = {"Range": f"bytes={self.at}-{end - 1}"}
        r = self.session.get(self.url, headers=part, timeout=30)
        r.raise_for_status()
        buffer[: len(r.content)] = r.content
        self.at += len(r.content)
        return len(r.content)


def glow(
    field: Any, job: tuple[str, float, float, str, str]
) -> tuple[str, str, float, int]:
    """Light of one mine above its surroundings, from an open file."""
    mine, lon, lat, month, _ = job
    lats, lons = field["lat"], field["lon"]
    reach = OUTER_KM / KM_PER_DEGREE * 1.3
    rows = np.flatnonzero(abs(lats - lat) < reach)
    cols = np.flatnonzero(abs(lons - lon) < reach)
    box = np.s_[rows[0] : rows[-1] + 1, cols[0] : cols[-1] + 1]
    data = field["data"]
    raw = data[box].astype(float)
    raw[raw == float(np.ravel(data.attrs["_FillValue"])[0])] = np.nan
    scale = float(np.ravel(data.attrs.get("scale_factor", 1.0))[0])
    north = (lats[rows] - lat)[:, None] * KM_PER_DEGREE
    east = (lons[cols] - lon)[None, :] * KM_PER_DEGREE * np.cos(np.radians(lat))
    km = np.hypot(north, east)
    near, ring = km <= MINE_KM, (km >= INNER_KM) & (km <= OUTER_KM)
    if np.isfinite(raw[near]).mean() < 0.8 or np.isfinite(raw[ring]).mean() < 0.5:
        return mine, month, float("nan"), int(near.sum())
    extra = (raw[near] - np.nanmedian(raw[ring])) * scale
    return mine, month, round(max(float(np.nansum(extra)), 0.0), 2), int(near.sum())


def lights(
    jobs: list[tuple[str, float, float, str, str]],
) -> list[tuple[str, str, float, int]]:
    """Every mine in one file, which is opened once."""
    import h5py

    headers = {"Authorization": f"Bearer {os.environ[TOKEN]}"}
    for attempt in range(3):
        try:
            with h5py.File(
                io.BufferedReader(RemoteFile(jobs[0][4], headers), 2**18)
            ) as f:
                grid: Any = f["HDFEOS/GRIDS/VIIRS_Grid_DNB_2d/Data Fields"]
                field = {
                    "lat": grid["lat"][:],
                    "lon": grid["lon"][:],
                    "data": grid[LAYER],
                }
                return [glow(field, job) for job in jobs]
        except (OSError, ValueError, requests.RequestException) as error:
            if attempt == 2:
                print(f"{jobs[0][3]} {len(jobs)} mines failed: {type(error).__name__}")
    return []


def light(
    job: tuple[str, float, float, str, str],
) -> tuple[str, str, float, int] | None:
    return next(iter(lights([job])), None)


def fetch() -> None:
    jobs = []
    for mine, (lon, lat, _, month) in EVENTS.items():
        found = granules(lon, lat, pd.Period(month, freq="M"))
        jobs += [(mine, lon, lat, m, url) for m, url in found]
    with ProcessPoolExecutor(8) as pool:
        rows = [r for r in pool.map(light, jobs) if r]
    table = pd.DataFrame(rows, columns=["mine", "month", "light", "pixels"])
    table.sort_values(["mine", "month"]).to_csv(SERIES, index=False)
    print(f"{len(rows)} of {len(jobs)} months read")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", action="store_true")
    if p.parse_args().fetch:
        fetch()
    series = pd.read_csv(SERIES)
    for mine, (_, _, event, month) in EVENTS.items():
        g = series[series.mine == mine].dropna()
        ago = (
            pd.PeriodIndex(g.month, freq="M").astype("int64")
            - pd.Period(month, freq="M").ordinal
        )
        parts = {
            "earlier": g.light[(ago >= -FARTHEST) & (ago < -FAR)],
            "before": g.light[(ago >= -FAR) & (ago <= -NEAR)],
            "after": g.light[(ago >= NEAR) & (ago <= FAR)],
        }
        if min(map(len, parts.values())) < MIN_MONTHS:
            print(f"{mine:18} too few months {[len(v) for v in parts.values()]}")
            continue
        old, before, after = (float(v.median()) for v in parts.values())
        change = after / before if before else float("inf")
        drift = before / old if old else float("inf")
        found = change <= DARKER if event == "stop" else change >= BRIGHTER
        false = drift <= DARKER or drift >= BRIGHTER
        print(
            f"{mine:18}{event:6}{old:8.1f}{before:8.1f}{after:8.1f}  x{change:.2f} "
            f"{'found' if found else 'missed':7} before event x{drift:.2f}"
            f"{' FALSE ALARM' if false else ''}"
        )


if __name__ == "__main__":
    main()
