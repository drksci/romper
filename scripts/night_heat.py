"""Is there a warm patch on Telfer's dams at night when the plant runs, and none when it stops?

Grinding warms the slurry, so fresh tailings should reach the dam warmer than the land around it.
At Karlawinda a warm patch was clear on 6 of 12 nights, matched to fresh slurry by eye. This tests
the idea at a mine with a documented shutdown.

Rule, fixed after seeing colour images and the gas record, before any Telfer heat image was read:

- Reading: mean of the ten hottest pixels inside the two dams, less the median of natural ground
  to the south-west. Night is 20:00 to 06:00 local time. Pixels marked cloud are left out. A night
  counts if 90% of the dam and 70% of the natural ground are clear.
- Stopped: the two shutdowns confirmed by public sources, from seven days after the stop, so the
  dam can cool, to the restart in the gas record. Short dips in gas use that nobody has confirmed,
  April 2023 (cyclone) and the first seven days of each stop are left out. The rest is running.
- Weather: air temperature, humidity, wind at the time and over the six hours before, rain over
  three days, and time of year. Fitted on running nights only, then removed from every night. A
  running night's own month is left out of the fit that predicts it.
- Range: 95%, from 4,000 resamples of whole months, since nights close together are alike.
- Pass, all needed: at least 15 stopped nights; stopped nights cooler than weather predicts, with
  the whole range below zero; a running night outranks a stopped night at least 80% of the time;
  and the gap is wider than in the same months of every other year.

One mine and in effect one long shutdown: a pass allows a test elsewhere and proves nothing alone.

    python scripts/night_heat.py measure
    python scripts/night_heat.py score
"""

import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
import rasterio
import requests
from rasterio.features import geometry_mask
from rasterio.warp import transform
from rasterio.windows import from_bounds
from rasterio.windows import transform as window_transform

LONLAT: Final = (122.21, -21.73)
CENTRE: Final = (418300.0, 7596800.0)
GRID: Final = "EPSG:32751"
HALF: Final = 6000.0
# Metres east and north of CENTRE, drawn 100 m or more inside the walls.
ROUND_DAM: Final = (2900.0, -3150.0, 1050.0)
NEW_DAM: Final = [(1500, -1700), (2050, -1300), (2650, -950), (2980, -1450), (2900, -1780)]
NEW_DAM_END: Final = [(2100, -2000), (1650, -2350)]
LAND: Final = [(-4500, -2500), (-1200, -2500), (900, -4000), (900, -5700), (-4500, -5700)]
STOPS: Final = [("2023-12-25", "2024-02-12"), ("2024-04-15", "2024-09-16")]
UNSURE: Final = [
    ("2021-02-22", "2021-03-08"),
    ("2023-04-01", "2023-05-01"),
    ("2024-11-18", "2024-12-02"),
    ("2025-07-14", "2025-07-28"),
    ("2026-07-20", "2026-08-03"),
]
COOLING_DAYS: Final = 7
UTC_OFFSET: Final = 8
NIGHT_FROM: Final = 20
NIGHT_TO: Final = 6
HOTTEST: Final = 10
DAM_CLEAR: Final = 0.9
LAND_CLEAR: Final = 0.7
COLDEST_K: Final = 200
WORKERS: Final = 16
MIN_STOPPED: Final = 15
MIN_RANK: Final = 0.80
RESAMPLES: Final = 4000
PLACEBO: Final = ("04-22", "09-16")
CMR: Final = "https://cmr.earthdata.nasa.gov/search/granules.umm_json"
POWER: Final = "https://power.larc.nasa.gov/api/temporal/hourly/point"
OUT: Final = Path("data/measurements/night-heat.csv")
WEATHER: Final = ["air", "humidity", "wind", "wind_before", "rain", "sin", "cos"]


def passes() -> pd.DataFrame:
    query: dict[str, str | int] = {
        "short_name": "ECO_L2T_LSTE",
        "version": "002",
        "point": f"{LONLAT[0]},{LONLAT[1]}",
        "page_size": 2000,
    }
    reply = requests.get(CMR, params=query, timeout=60)
    reply.raise_for_status()
    rows = []
    for item in reply.json()["items"]:
        about = item["umm"]
        links = [u["URL"] for u in about["RelatedUrls"] if u["URL"].startswith("https")]
        heat = [u for u in links if u.endswith("_LST.tif")]
        if heat:
            start = about["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"]
            rows.append((pd.Timestamp(start), heat[0]))
    table = pd.DataFrame(rows, columns=["time", "url"]).sort_values("time")
    table = table.drop_duplicates("time")
    hour = (table.time.dt.hour + UTC_OFFSET) % 24
    night: pd.DataFrame = table[(hour >= NIGHT_FROM) | (hour < NIGHT_TO)]
    return night


def outline(points: list[tuple[int, int]], centre: tuple[float, float]) -> dict[str, object]:
    ring = [(centre[0] + e, centre[1] + n) for e, n in points]
    return {"type": "Polygon", "coordinates": [[*ring, ring[0]]]}


def circle() -> list[tuple[int, int]]:
    east, north, radius = ROUND_DAM
    turn = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    return [(int(east + radius * np.cos(a)), int(north + radius * np.sin(a))) for a in turn]


def read(url: str) -> tuple[float, float, float, float]:
    """Dam clear share, land clear share, hottest patch less land, land temperature in C."""
    with rasterio.open(f"/vsicurl/{url}") as image:
        x, y = (v[0] for v in transform(GRID, image.crs, [CENTRE[0]], [CENTRE[1]]))
        window = from_bounds(x - HALF, y - HALF, x + HALF, y + HALF, image.transform)
        window = window.round_offsets().round_lengths()
        heat = image.read(1, window=window, boundless=True, fill_value=0).astype(float)
        place = window_transform(window, image.transform)
    with rasterio.open(f"/vsicurl/{url.replace('_LST.tif', '_cloud.tif')}") as image:
        cloud = image.read(1, window=window, boundless=True, fill_value=1)
    heat[(heat < COLDEST_K) | (cloud == 1)] = np.nan
    size = heat.shape
    dams = [outline(circle(), (x, y)), outline(NEW_DAM + NEW_DAM_END, (x, y))]
    dam = heat[geometry_mask(dams, size, place, invert=True)]
    land = heat[geometry_mask([outline(LAND, (x, y))], size, place, invert=True)]
    seen, bare = float(np.isfinite(dam).mean()), float(np.isfinite(land).mean())
    if seen < DAM_CLEAR or bare < LAND_CLEAR:
        return seen, bare, np.nan, np.nan
    ground = float(np.nanmedian(land))
    hottest = np.sort(dam[np.isfinite(dam)])[-HOTTEST:].mean()
    return seen, bare, float(hottest - ground), ground - 273.15


def weather(years: range) -> pd.DataFrame:
    def one(year: int) -> pd.DataFrame:
        query: dict[str, str | float] = {
            "parameters": "T2M,RH2M,WS10M,PRECTOTCORR",
            "community": "AG",
            "longitude": LONLAT[0],
            "latitude": LONLAT[1],
            "start": f"{year}0101",
            "end": f"{year}1231" if year < years[-1] else f"{year}1215",
            "format": "JSON",
            "time-standard": "UTC",
        }
        reply = requests.get(POWER, params=query, timeout=90)
        reply.raise_for_status()
        return pd.DataFrame(reply.json()["properties"]["parameter"])

    with ThreadPoolExecutor(4) as pool:
        table = pd.concat(pool.map(one, years))
    table.index = pd.to_datetime(table.index, format="%Y%m%d%H", utc=True)
    table = table.sort_index().where(lambda t: t > -900)
    return pd.DataFrame(
        {
            "air": table.T2M,
            "humidity": table.RH2M,
            "wind": table.WS10M,
            "wind_before": table.WS10M.rolling(6).mean(),
            "rain": table.PRECTOTCORR.rolling(72).sum(),
        }
    )


def measure() -> None:
    table = passes()
    token = os.environ["EARTHDATA_TOKEN"]
    with tempfile.NamedTemporaryFile("w", delete=False) as header:
        header.write(f"Authorization: Bearer {token}")
    options = {
        "GDAL_HTTP_HEADER_FILE": header.name,
        "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
        "GDAL_HTTP_TIMEOUT": 25,
        "GDAL_HTTP_MAX_RETRY": 2,
    }

    def one(url: str) -> tuple[float, float, float, float] | None:
        try:
            with rasterio.Env(**options):
                return read(url)
        except rasterio.errors.RasterioError:
            return None

    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            read_all = list(pool.map(one, table.url))
    finally:
        Path(header.name).unlink()
    ok = [r is not None for r in read_all]
    done = table[ok].drop(columns="url")
    done[["dam_clear", "land_clear", "excess", "land"]] = [r for r in read_all if r is not None]
    sky = weather(range(done.time.dt.year.min(), done.time.dt.year.max() + 1))
    done = done.merge(sky, left_on=done.time.dt.floor("h"), right_index=True, how="left")
    done.drop(columns="key_0", errors="ignore").round(3).to_csv(OUT, index=False)
    print(f"{len(table)} night passes, {len(table) - sum(ok)} failed to download")


def within(day: pd.Series, spans: list[tuple[str, str]], skip: int = 0) -> pd.Series:
    inside = pd.Series(False, index=day.index)
    for start, end in spans:
        inside |= (day >= pd.Timestamp(start) + pd.Timedelta(days=skip)) & (day < end)
    return inside


def adjusted(nights: pd.DataFrame, fit_on: pd.Series) -> pd.Series:
    """Excess heat less what the weather predicts, never fitted on the same month."""
    sky = nights[WEATHER]
    x = np.column_stack([np.ones(len(sky)), (sky - sky.mean()) / sky.std()])
    y = nights.excess.to_numpy()
    left = np.empty(len(y))
    for month in nights.month.unique():
        own = (nights.month == month).to_numpy()
        use = fit_on.to_numpy() & ~own
        weights = np.linalg.lstsq(x[use], y[use], rcond=None)[0]
        left[own] = y[own] - x[own] @ weights
    return pd.Series(left, index=nights.index)


def outranks(run: np.ndarray, stop: np.ndarray) -> float:
    return float(np.mean((run[:, None] > stop) + 0.5 * (run[:, None] == stop)))


def ranges(nights: pd.DataFrame, stopped: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(0)
    groups = {
        flag: [g.left.to_numpy() for _, g in nights[stopped == flag].groupby("month")]
        for flag in (True, False)
    }
    gaps, ranks = [], []
    for _ in range(RESAMPLES):
        stop, run = (
            np.concatenate([groups[f][i] for i in rng.integers(0, len(groups[f]), len(groups[f]))])
            for f in (True, False)
        )
        gaps.append(stop.mean() - run.mean())
        ranks.append(outranks(run, stop))
    return np.percentile(gaps, [2.5, 97.5]), np.percentile(ranks, [2.5, 97.5])


def score() -> None:
    nights = pd.read_csv(OUT, parse_dates=["time"])
    total = len(nights)
    local = (nights.time + pd.Timedelta(hours=UTC_OFFSET)).dt.tz_localize(None)
    nights["day"], nights["month"] = local, local.dt.strftime("%Y-%m")
    turn = 2 * np.pi * local.dt.dayofyear / 365.25
    nights["sin"], nights["cos"] = np.sin(turn), np.cos(turn)
    nights = nights.dropna(subset=["excess", *WEATHER])
    cooling = within(nights.day, STOPS) & ~within(nights.day, STOPS, COOLING_DAYS)
    nights = nights[~cooling & ~within(nights.day, UNSURE)]
    stopped = within(nights.day, STOPS, COOLING_DAYS)
    nights["left"] = adjusted(nights, ~stopped)
    run, stop = nights.left[~stopped].to_numpy(), nights.left[stopped].to_numpy()
    print(f"{total} passes, {len(nights)} usable: {len(run)} running, {len(stop)} stopped")
    print(nights.groupby(stopped).excess.describe().round(2).to_string())
    raw = nights.excess[~stopped]
    explained = 1 - run.var() / raw.var()
    print(f"weather explains {explained:.0%} of running nights; spread {run.std():.2f}")
    gap, rank = stop.mean() - run.mean(), outranks(run, stop)
    gap_range, rank_range = ranges(nights, stopped)
    print(f"gap {gap:+.2f} C, 95% range {gap_range[0]:+.2f} to {gap_range[1]:+.2f}")
    low, high = rank_range
    print(f"running outranks stopped {rank:.0%}, 95% range {low:.0%} to {high:.0%}")
    before = outranks(raw.to_numpy(), nights.excess[stopped].to_numpy())
    print(f"without weather {before:.0%}")
    others = []
    running = nights[~stopped].copy()
    for year in sorted(running.day.dt.year.unique()):
        fake = within(running.day, [(f"{year}-{PLACEBO[0]}", f"{year}-{PLACEBO[1]}")])
        if fake.sum() < 5:
            continue
        left = adjusted(running, ~fake)
        others.append(float(left[fake].mean() - left[~fake].mean()))
        print(f"same months of {year}: {fake.sum()} nights, gap {others[-1]:+.2f}")
    marks = {
        "enough stopped nights": len(stop) >= MIN_STOPPED,
        "whole range below zero": gap_range[1] < 0,
        "outranks 80%": rank >= MIN_RANK,
        "wider than other years": bool(others) and gap < min(others),
    }
    print(marks, "PASS" if all(marks.values()) else "FAIL")


if __name__ == "__main__":
    {"measure": measure, "score": score}[sys.argv[1]]()
