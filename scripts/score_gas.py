"""Score gas use as a mill meter against the marks fixed in scripts/gas.py.

Choices left open there, settled before any gas history was read:

- Quarters without reported tonnes, and the part quarter 2024Q4, are left out. A change is
  counted only between two quarters next to each other.
- The odds of chance come from 10,000 shuffles of the rank link between gas and tonnes.
- A shutdown counts if it was full and lasted at least 60 days. A stop dated only to a month
  is taken as the last day of that month. The two stops with no known restart are left out.

    uv run python scripts/score_gas.py
"""

from typing import Final

import numpy as np
import pandas as pd

GAS: Final = "data/measurements/gas.csv"
TONNES: Final = "data/truth/telfer_quarterly.csv"
PART_QUARTERS: Final = ("2024Q4",)
STOPS: Final = {
    "Telfer Gold Mine": ("LU-TLFGOLD", "2024-04-14"),
    "Alcoa Kwinana refinery": ("LU-ALCOAKW", "2024-06-30"),
    "Kwinana Nickel Refinery": ("LU-KWINRF", "2024-10-31"),
    "Mount Keith": ("LU-MTKEITH", "2024-10-31"),
}
SHUFFLES: Final = 10_000


def link(gas: np.ndarray, ore: np.ndarray) -> tuple[float, float]:
    a, b = pd.Series(gas).rank().to_numpy(), pd.Series(ore).rank().to_numpy()
    rho = float(np.corrcoef(a, b)[0, 1])
    rng = np.random.default_rng(0)
    shuffled = [np.corrcoef(rng.permutation(a), b)[0, 1] for _ in range(SHUFFLES)]
    return rho, (1 + sum(s >= rho for s in shuffled)) / (SHUFFLES + 1)


def main() -> None:
    gas = pd.read_csv(GAS, parse_dates=["date"])
    daily = {f: g.set_index("date").value.sort_index() for f, g in gas.groupby("facility")}
    ore = pd.read_csv(TONNES).set_index("quarter").ore_milled_kt.dropna()
    ore = ore.drop(list(PART_QUARTERS), errors="ignore")
    telfer = daily[STOPS["Telfer Gold Mine"][0]]
    use = telfer.groupby(telfer.index.to_period("Q").astype(str)).mean()
    both = pd.DataFrame({"gas": use, "ore": ore}).dropna()
    periods = pd.PeriodIndex(both.index, freq="Q")
    steps = both.diff()[np.r_[False, np.diff(periods.asi8) == 1]]
    right = int((np.sign(steps.gas) == np.sign(steps.ore)).sum())
    print(both.round(1).to_string())
    print(f"quarters {len(both)}, direction right {right} of {len(steps)}")
    print(
        "link, levels: rho {:.2f}, chance {:.4f}".format(
            *link(both.gas.to_numpy(), both.ore.to_numpy())
        )
    )
    print(
        "link, changes: rho {:.2f}, chance {:.4f}".format(
            *link(steps.gas.to_numpy(), steps.ore.to_numpy())
        )
    )
    day = pd.Timedelta(days=1)
    for name, (code, stop) in STOPS.items():
        s, t = daily[code], pd.Timestamp(stop)
        before, after = s[t - 90 * day : t - day].mean(), s[t + 15 * day : t + 60 * day].mean()
        print(f"{name}: {before:.1f} to {after:.1f}, change {after / before - 1:+.0%}")


if __name__ == "__main__":
    main()
