"""Date plant stops and restarts from daily gas use, as truth for the satellite methods.

Rule, fixed before any satellite data was read at these sites:

- Weekly mean gas is compared with the median of the eight weeks before it.
- Stop: at least 50% below that median for two weeks or more. The median is then held.
- Restart: back above 50% of the held median for two weeks or more.
- Every user the bulletin board lists as mining is included. At least 15 events are needed.

A power station can stop while the mine it serves runs on grid power, so each event is a
stop in gas use until a public source confirms that the plant stopped.

    uv run python scripts/gas_events.py
"""

from typing import Final

import pandas as pd

GAS: Final = "data/measurements/gas.csv"
OUT: Final = "data/truth/gas_events.csv"
MINING: Final = "MINING"
CATEGORIES: Final = "data/reference/gas_users.csv"
PRIOR_WEEKS: Final = 8
SHARE: Final = 0.5
WEEKS: Final = 2


def events(weekly: pd.Series) -> list[tuple[str, str]]:
    found, held = [], None
    for i in range(PRIOR_WEEKS, len(weekly) - WEEKS + 1):
        ahead = weekly.iloc[i : i + WEEKS]
        if held is None:
            usual = weekly.iloc[i - PRIOR_WEEKS : i].median()
            if usual > 0 and (ahead <= SHARE * usual).all():
                held = usual
                found.append(("stop", str(weekly.index[i].date())))
        elif (ahead > SHARE * held).all():
            held = None
            found.append(("start", str(weekly.index[i].date())))
    return found


def main() -> None:
    gas = pd.read_csv(GAS, parse_dates=["date"])
    users = pd.read_csv(CATEGORIES)
    rows = []
    for user in users[users.category == MINING].itertuples():
        daily = gas[gas.facility == user.facility].set_index("date").value.sort_index()
        weekly = daily.resample("W-MON", label="left", closed="left").mean().dropna()
        rows += [(user.facility, user.name, kind, week) for kind, week in events(weekly)]
    table = pd.DataFrame(rows, columns=["facility", "name", "event", "week"])
    table.to_csv(OUT, index=False)
    print(table.groupby(["name", "event"]).size().unstack(fill_value=0).to_string())
    print(f"{len(table)} events at {table.facility.nunique()} users")
    print(table[table.facility == "LU-TLFGOLD"].to_string(index=False))


if __name__ == "__main__":
    main()
