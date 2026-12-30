"""Monthly light at every panel mine for the whole panel period. Resumable.

Uses the measure fixed in night_lights.py. A file covers many mines, so each is opened once.

    uv run --with h5py python scripts/measure_lights.py
"""

import signal
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests
from night_lights import CMR, COLLECTION, lights

OUT = Path("data/measurements/night-lights.csv")
WORKERS = 6
SECONDS = 90  # a stuck connection is dropped after this, and tried again


def links(p) -> list[tuple[str, float, float, str, str]]:
    query = {
        "collection_concept_id": COLLECTION,
        "point": f"{p.lon},{p.lat}",
        "temporal": f"{p.start},{p.end}",
        "page_size": "200",
    }
    r = requests.get(CMR, params=query, timeout=60)
    r.raise_for_status()
    out = {}
    for g in r.json()["feed"]["entry"]:
        month = pd.Timestamp(g["time_start"]).strftime("%Y-%m")
        out[month] = next(
            x["href"] for x in g["links"] if x["href"].startswith("https")
        )
    return [(p.site, p.lon, p.lat, m, url) for m, url in sorted(out.items())]


def give_up(*_) -> None:
    raise TimeoutError


def read(jobs):
    signal.signal(signal.SIGALRM, give_up)
    for _ in range(3):
        signal.alarm(SECONDS)
        try:
            return lights(jobs)
        except TimeoutError:
            continue
        finally:
            signal.alarm(0)
    print(f"{jobs[0][3]} {len(jobs)} mines failed: too slow")
    return []


def main() -> None:
    saved = (
        pd.read_csv(OUT)
        if OUT.exists()
        else pd.DataFrame(columns=["site", "date", "value"])
    )
    have = (
        set(zip(saved.site, saved.date.str[:7], strict=True)) if len(saved) else set()
    )
    todo = [
        j for p in pd.read_csv("data/truth/panel.csv").itertuples() for j in links(p)
    ]
    todo = [j for j in todo if (j[0], j[3]) not in have]
    by_file: dict[str, list] = {}
    for j in todo:
        by_file.setdefault(j[4], []).append(j)
    print(f"{len(todo)} months to read from {len(by_file)} files", flush=True)
    rows = saved.to_numpy().tolist()
    with ProcessPoolExecutor(WORKERS) as pool:
        futures = [pool.submit(read, jobs) for jobs in by_file.values()]
        for n, f in enumerate(as_completed(futures)):
            for site, month, value, _ in f.result():
                rows.append(
                    [site, str(pd.Period(month, freq="M").end_time.date()), value]
                )
            if n % 10 == 0 or n == len(futures) - 1:
                table = pd.DataFrame(rows, columns=["site", "date", "value"])
                table.sort_values(["site", "date"]).to_csv(OUT, index=False)
                print(n + 1, "files", flush=True)


if __name__ == "__main__":
    sys.exit(main())
