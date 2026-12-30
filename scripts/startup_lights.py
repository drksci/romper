"""Monthly light at the start-up mines and control sites of decision 9. Resumable.

python scripts/startup_lights.py --plan   # counts only, reads no light
python scripts/startup_lights.py          # needs EARTHDATA_TOKEN
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from itertools import chain
from pathlib import Path
from types import SimpleNamespace
from typing import Final

import pandas as pd
import requests
from measure_lights import links, read

TRUTH: Final = Path("data/truth")
OUT: Final = Path("data/measurements/startup-lights.csv")
LINKS: Final = Path("data/cache/startup_links.csv")
START, END = "2012-01-01", "2026-11-30"
CONTROLS, APART_DEGREES, WORKERS = 60, 0.12, 12


def places() -> pd.DataFrame:
    sites = pd.read_csv(TRUTH / "startup_sites.csv").dropna(subset=["lon", "lat"])
    pool = pd.read_csv(TRUTH / "startup_controls.csv").sort_values("order")
    far = [
        max((abs(sites.lon - c.lon)).combine(abs(sites.lat - c.lat), max).min(), 0) > APART_DEGREES
        for c in pool.itertuples()
    ]
    pool = pool[far].head(CONTROLS).assign(site=lambda t: "control_" + t.ga_id.astype(str))
    both = [sites.assign(kind="start-up"), pool.assign(kind="control")]
    return pd.concat(both)[["site", "kind", "lon", "lat"]].reset_index(drop=True)


def ask(place: SimpleNamespace) -> list:
    """The file list for one place, tried again if the connection drops."""
    for wait in (5, 20, 60, 120):
        try:
            return links(place)
        except requests.RequestException:
            time.sleep(wait)
    return links(place)


def wanted(p: pd.DataFrame) -> list[tuple]:
    if not LINKS.exists():
        asks = [
            SimpleNamespace(site=r.site, lon=r.lon, lat=r.lat, start=START, end=END)
            for r in p.itertuples()
        ]
        with ThreadPoolExecutor(3) as pool:
            jobs = list(chain.from_iterable(pool.map(ask, asks)))
        LINKS.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(jobs, columns=["site", "lon", "lat", "month", "url"]).to_csv(
            LINKS, index=False
        )
    return list(pd.read_csv(LINKS).itertuples(index=False, name=None))


def main() -> None:
    p = places()
    print(p.kind.value_counts().to_dict())
    if "--plan" in sys.argv:
        return
    saved = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["site", "date", "value"])
    have = set(zip(saved.site, saved.date.astype(str).str[:7], strict=True))
    jobs = [j for j in wanted(p) if (j[0], j[3]) not in have]
    files: dict[str, list] = {}
    for j in jobs:
        files.setdefault(j[4], []).append(j)
    print(f"{len(jobs)} months to read from {len(files)} files", flush=True)
    rows = saved.to_numpy().tolist()
    with ProcessPoolExecutor(WORKERS) as pool:
        futures = [pool.submit(read, f) for f in files.values()]
        for n, f in enumerate(as_completed(futures), 1):
            rows += [
                [s, str(pd.Period(m, freq="M").end_time.date()), v] for s, m, v, _ in f.result()
            ]
            if n % 25 == 0 or n == len(futures):
                table = pd.DataFrame(rows, columns=["site", "date", "value"])
                table.sort_values(["site", "date"]).to_csv(OUT, index=False)
                print(n, "files", flush=True)


if __name__ == "__main__":
    main()
