"""If we knew next quarter's ore milled perfectly, would it have paid? The ceiling for any method.

Rule, fixed before prices were read:

- Quarters whose report date is confirmed and falls inside the price history.
- Side is the sign of the change in ore milled from the quarter before, if it is 5% or more.
- Buy (or sell short) at the close 20 sessions before the report. Leave at the close one
  session after it. Return is measured against a larger producer of the same metal.
- Costs are 0.4% for the round trip.
- Worth pursuing if the mean return after costs is above 2% and at least 60% of trades win.

Needs EODHD_API_KEY.  uv run python scripts/oracle.py
"""

import numpy as np
import pandas as pd
from romper_survey.signals import published
from romper_trader import prices

SITES = {
    "karlawinda": ("CMM.AU", "NST.AU"),
    "bellevue": ("BGL.AU", "NST.AU"),
    "pilgangoora": ("PLS.AU", "MIN.AU"),
    "kathleen_valley": ("LTR.AU", "MIN.AU"),
}
MIN_CHANGE, EARLY, COSTS = 0.05, 20, 0.004
MAX_REPORT_DAYS = 31


def main() -> None:
    symbols = sorted({s for pair in SITES.values() for s in pair})
    close = {s: prices.closes(s) for s in symbols}
    table = pd.read_csv("data/truth/quarterly.csv").sort_values(["site", "quarter"])
    table["change"] = table.groupby("site").ore_milled_kt.pct_change()
    rows = []
    for r in table[table.site.isin(SITES)].itertuples():
        day = published(r.source)
        end = pd.Period(r.quarter, freq="Q").end_time.normalize()
        if day is None or (pd.Timestamp(day) - end).days > MAX_REPORT_DAYS:
            continue
        own, peer = (close[s] for s in SITES[r.site])
        at = int(own.index.searchsorted(pd.Timestamp(day)))
        if at < EARLY or at + 1 >= len(own):
            continue
        first, last = own.index[at - EARLY], own.index[at + 1]
        eve = own.index[at - 1]

        def gain(a, b, own=own, peer=peer):
            return own[b] / own[a] - peer.asof(b) / peer.asof(a)

        side = int(np.sign(r.change)) if abs(r.change) >= MIN_CHANGE else 0
        rows.append((r.site, r.quarter, day, r.change, side, gain(first, last), gain(eve, last)))
    out = pd.DataFrame(
        rows, columns=["site", "quarter", "report", "change", "side", "month", "on_report"]
    )
    out["profit"] = (out.side * out.month - COSTS).where(out.side != 0)
    print(out.round(3).to_string(index=False))
    p = out.profit.dropna()
    if len(p):
        print(f"{len(p)} trades, mean {p.mean():.1%}, won {(p > 0).mean():.0%}")
    print(f"typical move on the report: {out.on_report.abs().median():.1%}")


if __name__ == "__main__":
    main()
