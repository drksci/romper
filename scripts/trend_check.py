"""Exploratory check on the dam test: trend removed, and without Bellevue."""

import numpy as np
import pandas as pd
from romper_survey import activity

rows = pd.read_csv("data/results/dam_signals.csv")


def detrend(v: pd.Series) -> np.ndarray:
    ranks, t = v.rank().to_numpy(), np.arange(len(v))
    return ranks - np.polyval(np.polyfit(t, ranks, 1), t)


flat = rows.copy()
for column in ("changed", "wet", "ore_milled_kt"):
    flat[column] = rows.groupby("site")[column].transform(detrend)
for signal in ("changed", "wet"):
    for name, df in (
        ("as run", rows),
        ("trend removed", flat),
        ("without bellevue", rows[rows.site != "bellevue"]),
    ):
        rho, p = activity.pooled(df, signal)
        print(f"{signal:8} {name:17} rho {rho:.2f} p {p:.3f}")
