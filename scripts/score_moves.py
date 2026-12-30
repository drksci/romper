"""Score the biggest moves test in decision 8.

uv run python scripts/score_moves.py
"""

from typing import Final

import pandas as pd

CODED: Final = "data/truth/biggest_moves_coded.csv"
SECOND: Final = "data/truth/biggest_moves_second_reading.csv"
KEY: Final = "data/cache/biggest_moves_key.csv"
SITE_EVENT: Final = "A"
MIN_SESSIONS: Final = 5


def main() -> None:
    coded, second = pd.read_csv(CODED), pd.read_csv(SECOND)
    both = coded.merge(second, on="id", suffixes=("", "_second"))
    print(f"readers agree on {(both.code == both.code_second).sum()} of {len(both)}")
    t = pd.read_csv(KEY).merge(coded.drop(columns="ticker"), on="id")
    onset = pd.to_datetime(t.onset, errors="coerce", format="mixed")
    sessions = [
        len(pd.bdate_range(o, a)) - 1 if pd.notna(o) else None
        for o, a in zip(onset, pd.to_datetime(t.first_session), strict=True)
    ]
    t["early"] = (t.code == SITE_EVENT) & (pd.Series(sessions) >= MIN_SESSIONS)
    print(pd.crosstab(t.code, t.kind).to_string())
    for kind, g in t.groupby("kind"):
        print(
            f"{kind}: site event {(g.code == SITE_EVENT).sum()}, early {g.early.sum()} of {len(g)}"
        )
    top = t[t.kind == "top"]
    print(top.assign(size=top.move.abs()).groupby("code")["size"].agg(["count", "median"]).round(3))
    print(pd.crosstab(top.ticker, top.code).to_string())


if __name__ == "__main__":
    main()
