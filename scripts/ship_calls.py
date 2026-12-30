"""Do bulk ship calls at a one-company port tell us what the company will report as shipped?

Rule, fixed before any ship count was read:

- Ports: Port Latta for Grange Resources (GRR), Koolan for Mount Gibson (MGX).
- Signal: calls by dry bulk ships in the first 75 days of the quarter, from IMF PortWatch.
  The full quarter is a second result, because reports come 16 to 29 days after it ends.
- Compared with shipped tonnes, as the change from the quarter before (log ratio, half a call
  added to each count).
- Pass: rank correlation of the changes at least 0.6, and the direction right at least 65% of
  the time where shipments moved 10% or more. Both ports together, and each port shown.
- Compared with: always guessing the opposite of the last change, since shipments swing back.
- Odds of luck: changes shuffled within each port, 10,000 times.
- Fewer than 49 changes can only be a first look. It decides whether to collect more quarters.

    python scripts/ship_calls.py SHIPMENTS_CSV
"""

import sys
import time
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
import requests

URL: Final = (
    "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/"
    "Daily_Ports_Data/FeatureServer/0/query"
)
PORTS: Final = {"GRR": "port962", "MGX": "port591"}
OUT: Final = Path("data/measurements/ship-calls.csv")
FIELDS: Final = "date,portid,portcalls_dry_bulk,export_dry_bulk"
EARLY_DAYS, PAGE, SHUFFLES, BIG = 75, 1000, 10_000, 0.10


def fetch() -> pd.DataFrame:
    rows = []
    for port in PORTS.values():
        start = 0
        while True:
            query = {
                "where": f"portid='{port}'",
                "outFields": FIELDS,
                "orderByFields": "date",
                "resultOffset": str(start),
                "resultRecordCount": str(PAGE),
                "f": "json",
            }
            answer = requests.get(URL, params=query, timeout=60).json()
            if answer.get("error", {}).get("code") == 429:
                time.sleep(20)
                continue
            page = [f["attributes"] for f in answer["features"]]
            rows += page
            start += len(page)
            if not page:
                break
    table = pd.DataFrame(rows)
    if pd.api.types.is_numeric_dtype(table.date):
        table["date"] = pd.to_datetime(table.date, unit="ms")
    table["date"] = pd.to_datetime(table.date).dt.date
    return table.sort_values(["portid", "date"])


def changes(shipped: pd.DataFrame, calls: pd.DataFrame, days: int | None) -> pd.DataFrame:
    out = []
    for ticker, port in PORTS.items():
        c = calls[calls.portid == port].copy()
        c["date"] = pd.to_datetime(c.date)
        quarter = c.date.dt.to_period("Q")
        if days:
            c = c[(c.date - quarter.dt.start_time).dt.days < days]
        n = c.groupby(c.date.dt.to_period("Q")).portcalls_dry_bulk.sum()
        s = shipped[shipped.ticker == ticker].set_index("quarter").shipped_kt
        s.index = pd.PeriodIndex(s.index, freq="Q")
        t = pd.DataFrame({"kt": s, "calls": n}).dropna().sort_index()
        t["d_kt"], t["d_calls"] = np.log(t.kt).diff(), np.log(t.calls + 0.5).diff()
        t["before"] = t.d_kt.shift()
        out.append(
            t.assign(ticker=ticker)[
                t.index.to_series()
                .diff()
                .map(lambda d: d is not pd.NaT and getattr(d, "n", 0) == 1)
            ]
        )
    return pd.concat(out)


def right(d: pd.DataFrame, by: str, sign: int = 1) -> str:
    big = d[(d.d_kt.abs() >= np.log(1 + BIG)) & d[by].notna()]
    ok = int((np.sign(big[by]) * sign == np.sign(big.d_kt)).sum())
    return f"{ok} of {len(big)} ({ok / len(big):.0%})"


def main() -> None:
    if not OUT.exists():
        fetch().to_csv(OUT, index=False)
    calls, shipped = pd.read_csv(OUT), pd.read_csv(sys.argv[1])
    print("ship data", calls.groupby("portid").date.agg(["min", "max", "size"]).to_string())
    rng = np.random.default_rng(1)
    for name, days in (("first 75 days", EARLY_DAYS), ("full quarter", None)):
        d = changes(shipped, calls, days)
        rho = d.d_kt.corr(d.d_calls, method="spearman")
        luck = 0
        for _ in range(SHUFFLES // 5 if days is None else SHUFFLES):
            mixed = d.groupby("ticker").d_calls.transform(lambda v: rng.permutation(v.to_numpy()))
            luck += d.d_kt.corr(mixed, method="spearman") >= rho
        tries = SHUFFLES // 5 if days is None else SHUFFLES
        print(
            f"\n{name}: {len(d)} changes, rho {rho:.2f}, odds of luck {(luck + 1) / (tries + 1):.4f}"
        )
        print("  direction right on big changes:", right(d, "d_calls"))
        print("  opposite of last change:       ", right(d, "before", -1))
        for ticker, g in d.groupby("ticker"):
            r = g.d_kt.corr(g.d_calls, method="spearman")
            print(f"  {ticker}: {len(g)} changes, rho {r:.2f}, direction {right(g, 'd_calls')}")
        if days is None:
            print(d[["ticker", "kt", "calls"]].to_string())


if __name__ == "__main__":
    main()
