"""Monthly light at the start-up mines and control sites of decision 9. Resumable.

python scripts/startup_lights.py --plan   # counts only, reads no light
python scripts/startup_lights.py          # needs EARTHDATA_TOKEN
"""

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from itertools import chain
from pathlib import Path
from types import SimpleNamespace
from typing import Final

import pandas as pd
from measure_lights import links, read

TRUTH: Final = Path("data/truth")
OUT: Final = Path("data/measurements/startup-lights.csv")
START, END = "2012-01-01", "2026-11-30"
CONTROLS, APART_DEGREES, WORKERS = 60, 0.12, 6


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


def main() -> None:
    p = places()
    print(p.kind.value_counts().to_dict())
    if "--plan" in sys.argv:
        return
    saved = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["site", "date", "value"])
    have = set(zip(saved.site, saved.date.astype(str).str[:7], strict=True))
    asks = [
        SimpleNamespace(site=r.site, lon=r.lon, lat=r.lat, start=START, end=END)
        for r in p.itertuples()
    ]
    with ThreadPoolExecutor(4) as pool:
        jobs = [j for j in chain.from_iterable(pool.map(links, asks)) if (j[0], j[3]) not in have]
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
