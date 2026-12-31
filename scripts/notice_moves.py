"""Which between-report notices move the share price? A first look at ten companies.

Rule, fixed before any reaction was read:

- Notices are grouped by headline only, first matching group wins. Routine reports are a group
  of their own. Everything else is left out and counted.
- Reaction: close on the trading day before the notice to the close one trading day after it,
  less the S&P/ASX 200. The day after is included because the hour of release is not known.
- A big move is one beyond the 90th percentile of that share's own two-day moves.
  By chance 10% of notices would be followed by one.
- Corrected after the first run: "Pause in Trading" is a trading halt, so it is now skipped.
- A group is worth detecting if at least 30% are big moves and there are at least 10 of them.
- Notices of one company within 3 days are one event, kept under the first group in the list.

    python scripts/notice_moves.py ANNOUNCEMENTS_CSV
"""

import sys
from typing import Final

import numpy as np
import pandas as pd
import yfinance as yf

INDEX: Final = "^AXJO"
GROUPS: Final = {
    "stoppage or incident": r"suspen(?!sion from quot|sion from official|sion of trading)\w* (?:of )?(?:mining|operation|production|process)|care and maintenance|rockfall|\bfire\b|fatal|incident|outage|breakdown|wall (?:failure|slip)|flood|stoppage|force majeure|curtail|pause",  # noqa: E501
    "weather": r"cyclone|weather|rainfall|wet season",
    "guidance change": r"guidance|outlook|revis\w+ (?:plan|forecast)|downgrade|upgrade to (?:production|fy)",  # noqa: E501
    "restart": r"restart|resum(?:e|es|ed|ption)|recommenc",
    "start-up milestone": r"first (?:ore|production|concentrate|gold|shipment|spodumene|product|coal|sales)|commission|ramp.?up|commercial production|nameplate|commences? (?:production|mining|operations|processing)",  # noqa: E501
    "shipping or monthly output": r"shipment|shipping|monthly|production update|sales update|operations? update|operational update|record (?:production|shipment|month)",  # noqa: E501
    "routine report": r"quarterly (?:activities|report|production)|activities report|half.?year (?:report|results|accounts)|annual report|full year results",  # noqa: E501
}
SKIP: Final = r"pause in trading|presentation|webcast|webinar|appendix|conference|briefing|advisory|date|transcript|trading halt|teleconference|invitation|details"  # noqa: E501
BIG_SHARE, WORTH, ENOUGH, MERGE_DAYS = 0.90, 0.30, 10, 3


def main() -> None:
    a = pd.read_csv(sys.argv[1], header=None, names=["ticker", "date", "title", "id"], dtype=str)
    a["date"] = pd.to_datetime(a.date, errors="coerce")
    a = a.dropna(subset=["date", "title"]).drop_duplicates(["ticker", "date", "title"])
    text = a.title.str.lower()
    a["group"] = ""
    for name, words in GROUPS.items():
        a.loc[(a.group == "") & text.str.contains(words, regex=True), "group"] = name
    a.loc[text.str.contains(SKIP, regex=True), "group"] = ""
    print(
        len(a),
        "headlines,",
        (a.group != "").sum(),
        "grouped",
        a.date.min().date(),
        a.date.max().date(),
    )
    a = a[a.group != ""]
    a["rank"] = a.group.map({g: i for i, g in enumerate(GROUPS)})
    names = sorted(a.ticker.unique())
    close = yf.download(
        [f"{t}.AX" for t in names] + [INDEX], start="2017-12-01", auto_adjust=True, progress=False
    )["Close"]
    rows = []
    for t in names:
        if f"{t}.AX" not in close or close[f"{t}.AX"].notna().sum() < 100:
            print("no prices", t)
            continue
        p = close[[f"{t}.AX", INDEX]].dropna()
        two = p / p.shift(2) - 1  # close before to close after, labelled by the day after
        move = two.iloc[:, 0] - two.iloc[:, 1]
        size = move.abs().rolling(250, 100).quantile(BIG_SHARE).shift(2)
        g = a[a.ticker == t].sort_values(["date", "rank"])
        cluster = (g.date.diff().dt.days > MERGE_DAYS).cumsum()
        for _, c in g.groupby(cluster):
            r = c.sort_values("rank").iloc[0]
            i = p.index.searchsorted(c.date.min())
            if i + 1 >= len(p) or i < 1 or np.isnan(size.iloc[i + 1]):
                continue
            rows.append(
                (
                    t,
                    c.date.min().date(),
                    r.group,
                    r.title,
                    move.iloc[i + 1],
                    abs(move.iloc[i + 1]) > size.iloc[i + 1],
                )
            )
    d = pd.DataFrame(rows, columns=["ticker", "date", "group", "title", "move", "big"])
    rng = np.random.default_rng(1)
    for name in GROUPS:
        g = d[d.group == name]
        if g.empty:
            continue
        low, high = np.percentile(rng.choice(g.big, (5000, len(g))).mean(axis=1), [2.5, 97.5])
        worth = "WORTH DETECTING" if g.big.mean() >= WORTH and len(g) >= ENOUGH else ""
        print(
            f"{name:27} n {len(g):3} firms {g.ticker.nunique():2} big {g.big.mean():.0%} "
            f"[{low:.0%},{high:.0%}] typical size {g.move.abs().median():.1%} "
            f"average {g.move.mean():+.1%} {worth}"
        )
    pd.set_option("display.width", 200, "display.max_colwidth", 90)
    ops = d[d.big & (d.group != "routine report")]
    print(ops.sort_values("move").to_string(index=False, float_format=lambda v: f"{v:+.1%}"))


if __name__ == "__main__":
    main()
