"""Does a mine's daily gas use follow the ore its mill treats?

Source: Gas Bulletin Board (WA), published by AEMO seven days after each gas day.
https://gbbwa.aemo.com.au

Rule, fixed after seeing four single days of gas use and before any history or any tonnage:

- Main test, Telfer: average daily gas in a quarter against ore treated in that quarter.
  Proven: the direction of change is right in at least 70% of quarters, and the odds that the
  link is chance are below 5%. Promising: 60% and 10%. Otherwise not shown.
- Known shutdowns: gas over days 15 to 60 after the stop is at least 30% below the 90 days
  before it. Proven at 70% of shutdowns, promising at 50%.
- At least 8 quarters and 4 shutdowns are needed to give any grade.

    uv run python scripts/gas.py --fetch
"""

import argparse
import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Final

import pandas as pd
import requests

URL: Final = "https://gbbwa.aemo.com.au/api/v1/report/largeUserConsumption/{}.csv"
OUT: Final = Path("data/measurements/gas.csv")
START: Final = "2018-01-01"
DELAY_DAYS: Final = 8  # a gas day is published after seven
WORKERS: Final = 4
COLUMNS: Final = {"gasDay": "date", "facilityCode": "facility", "quantity": "value"}


def day(date: str) -> pd.DataFrame | None:
    for attempt in range(3):
        try:
            r = requests.get(URL.format(date), timeout=30)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text))[list(COLUMNS)].rename(columns=COLUMNS)
        except (requests.RequestException, KeyError, ValueError):
            time.sleep(2 * (attempt + 1))
    print(f"{date} failed", flush=True)
    return None


def fetch() -> None:
    saved = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=list(COLUMNS.values()))
    last = pd.Timestamp.today().normalize() - pd.Timedelta(days=DELAY_DAYS)
    have = set(saved.date)
    days = [str(d.date()) for d in pd.date_range(START, last)[::-1]]
    todo = [d for d in days if d not in have]
    for i in range(0, len(todo), 200):
        with ThreadPoolExecutor(WORKERS) as pool:
            found = [t for t in pool.map(day, todo[i : i + 200]) if t is not None]
        saved = pd.concat([saved, *found], ignore_index=True)
        saved.sort_values(["facility", "date"]).to_csv(OUT, index=False)
        print(f"{min(i + 200, len(todo))} of {len(todo)} days", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", action="store_true")
    if p.parse_args().fetch:
        fetch()
