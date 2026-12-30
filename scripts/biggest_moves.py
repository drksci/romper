"""Pick each company's largest share moves, and random days, for decision 8.

Choices left open there, settled before any price was read:

- A move runs from the close before a session to the close after the next one, so it covers
  two sessions. The peer's move over the same dates is subtracted.
- Sessions are the days on which both the company and its peer have a price.
- No two chosen windows may share a session, random ones included.

Prices are saved in data/cache, which is not published. Each symbol is looked up once.

    uv run python scripts/biggest_moves.py
"""

from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
from romper_trader import prices

COMPANIES: Final = "data/truth/biggest_moves_companies.csv"
SAVED: Final = Path("data/cache/prices")
KEY: Final = Path(
    "data/cache/biggest_moves_key.csv"
)  # holds the answers, so the reader never sees it
SHEET: Final = Path("data/truth/biggest_moves_days.csv")
EXCHANGE: Final = ".AU"
MAX_LOOKUPS: Final = 14
MIN_DAYS: Final = 100
PICKS: Final = 5
SEED: Final = 8


def closes(ticker: str) -> pd.Series:
    path = SAVED / f"{ticker}.csv"
    if not path.exists():
        if len(list(SAVED.glob("*.csv"))) >= MAX_LOOKUPS:
            raise RuntimeError("the agreed number of lookups is used up")
        try:
            found = prices.closes(ticker + EXCHANGE)
        except RuntimeError as error:
            print(f"{ticker}: {error}")
            found = pd.Series(dtype=float)
        found.rename("close").rename_axis("date").to_csv(path)
    return pd.read_csv(path, index_col="date", parse_dates=["date"]).close


def pick(order: np.ndarray, taken: set[int]) -> list[int]:
    chosen: list[int] = []
    for i in order:
        if len(chosen) < PICKS and not {i, i + 1} & taken:
            chosen.append(int(i))
            taken |= {i, i + 1}
    return chosen


def main() -> None:
    SAVED.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    rows = []
    for c in pd.read_csv(COMPANIES).itertuples():
        both = pd.DataFrame({"own": closes(c.ticker), "peer": closes(c.peer)}).dropna()
        if len(both) < MIN_DAYS:
            print(f"{c.ticker}: only {len(both)} days, needs a reserve")
            continue
        moves = both.shift(-1) / both.shift(1) - 1
        excess = (moves.own - moves.peer).iloc[1:-1]
        taken: set[int] = set()
        top = pick(np.argsort(-excess.abs().to_numpy()), taken)
        other = pick(rng.permutation(len(excess)), taken)
        for kind, days in (("top", top), ("random", other)):
            for i in days:
                first, second = both.index[i + 1], both.index[i + 2]
                rows.append(
                    (c.ticker, c.company, first.date(), second.date(), kind, excess.iloc[i])
                )
    names = ["ticker", "company", "first_session", "second_session", "kind", "move"]
    table = pd.DataFrame(rows, columns=names).sample(frac=1, random_state=SEED)
    table.insert(0, "id", range(1, len(table) + 1))
    table.to_csv(KEY, index=False)
    table.drop(columns=["kind", "move"]).to_csv(SHEET, index=False)
    size = table.assign(move=table.move.abs()).groupby("kind").move
    print(f"{len(table)} days at {table.ticker.nunique()} companies")
    print(size.describe()[["count", "min", "50%", "max"]].round(3).to_string())


if __name__ == "__main__":
    main()
