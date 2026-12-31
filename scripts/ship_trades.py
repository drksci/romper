"""Would ship counts have made money at one-company ports? A first look at two companies.

Rule, fixed before any price was read for it:

- Estimate shipped tonnes as full-quarter ship calls times the median tonnes per call in all
  earlier quarters. At least four earlier quarters are needed.
- Compare with the average of the last four reported quarters. Buy if the estimate is at least
  10% higher, sell short if at least 10% lower, otherwise do nothing.
- Enter at the first close at least 7 days after the quarter ends, when the ship data is out.
  Leave at the first close after the day of the first release. Skip if that is not later.
- Return is the share's less the S&P/ASX 200's, less 1% for costs.
- Pass: at least 60% of trades gain and the average is above 2%. The low end of its 95% range
  must be above zero. With about 40 trades a miss is not proof of no value, because about 200
  are needed to confirm a 2% gain.
- Second result: the same trades using the tonnes later reported, which is perfect knowledge.
  If that does not pay, no ship count can.

    python scripts/ship_trades.py SHIPMENTS_CSV TRADES_CSV
"""

import sys
from typing import Final

import numpy as np
import pandas as pd
import yfinance as yf
from ship_calls import OUT, PORTS

INDEX: Final = "^AXJO"
GAP, COST, WAIT_DAYS, HISTORY = 0.10, 0.01, 7, 4


def table(path: str) -> pd.DataFrame:
    s = pd.read_csv(path)
    s = s[s.ticker.isin(PORTS)].copy()
    koolan = s.ticker == "MGX"
    s.loc[koolan, "shipped_kt"] = s.koolan_kt  # only Koolan uses that port
    s["quarter"] = pd.PeriodIndex(s.quarter, freq="Q")
    s["out"] = pd.to_datetime(s.first_release_date)
    calls = pd.read_csv(OUT, parse_dates=["date"])
    rows = []
    for ticker, port in PORTS.items():
        c = calls[calls.portid == port]
        n = c.groupby(c.date.dt.to_period("Q")).portcalls_dry_bulk.sum()
        k = s[s.ticker == ticker].set_index("quarter").sort_index()
        for i in range(HISTORY, len(k)):
            past = k.shipped_kt.iloc[:i]
            per_call = (past / n.reindex(past.index).replace(0, np.nan)).median()
            usual = past.iloc[-HISTORY:].mean()
            q = k.index[i]
            ships, real = per_call * n[q] / usual - 1, k.shipped_kt.iloc[i] / usual - 1
            rows.append((ticker, q, k.out.iloc[i], ships, real))
    return pd.DataFrame(rows, columns=["ticker", "quarter", "out", "ships", "real"])


def main() -> None:
    t = table(sys.argv[1])
    names = [f"{x}.AX" for x in PORTS]
    prices = yf.download([*names, INDEX], start="2019-12-01", auto_adjust=True, progress=False)
    close = prices["Close"]
    print(close.notna().sum().to_dict(), close.index.min().date(), close.index.max().date())
    got = []
    for r in t.itertuples():
        p = close[[f"{r.ticker}.AX", INDEX]].dropna()
        enter = p.index[p.index >= r.quarter.end_time.normalize() + pd.Timedelta(days=WAIT_DAYS)]
        leave = p.index[p.index > r.out]
        if len(enter) and len(leave) and leave[0] > enter[0]:
            move = p.loc[leave[0]] / p.loc[enter[0]] - 1
            got.append(float(move.iloc[0] - move.iloc[1]))
        else:
            got.append(np.nan)
    t["move"] = got
    print("reports", len(t), "with a usable window", t.move.notna().sum())
    rng = np.random.default_rng(1)
    for name in ("ships", "real"):
        d = t[(t[name].abs() >= GAP) & t.move.notna()]
        for who, g in [("both", d), *d.groupby("ticker")]:
            gain = np.sign(g[name]) * g.move - COST
            means = rng.choice(gain, (10_000, len(gain))).mean(axis=1)
            low, high = np.percentile(means, [2.5, 97.5])
            print(
                f"{name:6}{who:5} trades {len(g):3}  gained {(gain > 0).mean():.0%}  "
                f"average {gain.mean():+.1%} [{low:+.1%}, {high:+.1%}]  median {gain.median():+.1%}"
            )
    print("link between surprise and move", t[["ships", "real", "move"]].corr("spearman").round(2))
    t.round(3).to_csv(sys.argv[2], index=False)


if __name__ == "__main__":
    main()
