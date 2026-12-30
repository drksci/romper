"""Water on the main dam of every panel mine, for the whole panel period. Resumable.

Each mine and year is saved when it finishes, so a stopped run carries on where it left off.

    uv run python scripts/measure_water.py
"""

import json
from pathlib import Path

import pandas as pd
from dam_water import OUTLINES, fetch

OUT = Path("data/measurements/dam-wetness.csv")
PARTS = Path("data/cache/dam-wetness")


def main() -> None:
    PARTS.mkdir(parents=True, exist_ok=True)
    shapes = {f["properties"]["dam"]: f for f in json.loads(OUTLINES.read_text())["features"]}
    panel = pd.read_csv("data/truth/panel.csv")
    for p in panel[panel.site.isin(list(shapes))].itertuples():
        for year in pd.period_range(p.start, p.end, freq="Y"):
            part = PARTS / f"{p.site}_{year}.csv"
            if part.exists():
                continue
            last = min(str(year.end_time.date()), p.end)
            try:
                table = fetch(p.site, shapes[p.site]["geometry"], f"{year}-01-01", last)
            except Exception as error:  # one bad year should not stop the rest
                print(f"{p.site} {year} failed: {type(error).__name__}", flush=True)
                continue
            table.to_csv(part, index=False)
            print(f"{p.site} {year}: {len(table)} images", flush=True)
    table = pd.concat(pd.read_csv(f) for f in sorted(PARTS.glob("*.csv")))
    table = table.rename(columns={"dam": "site", "water": "value"}).sort_values(["site", "date"])
    table.to_csv(OUT, index=False)
    print(f"done, {len(table)} images", flush=True)


if __name__ == "__main__":
    main()
