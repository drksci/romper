"""The two published backtests. Their mines, quarters and settings are frozen."""

import json
from typing import Final

import pandas as pd

from romper_survey import activity, truth
from romper_survey.layout import Layout

FIRST_TEST_SITES: Final = ("karlawinda", "pilgangoora")
FIRST_TEST_END: Final = "2025Q3"
DAM_SIGNALS: Final = ("changed", "wet")
MIN_QUARTERS: Final = 6
ALL_SITES: Final = "all"


def footprint(layout: Layout) -> None:
    """Whole-mine footprint against reported tonnages."""
    layout.results.mkdir(exist_ok=True)
    sigs, scores = [], []
    reported = truth.load(layout.quarterly)
    first = reported.site.isin(FIRST_TEST_SITES) & (reported.quarter <= FIRST_TEST_END)
    for site, g in reported[first].groupby("site"):
        sig, mask = activity.signals(layout.images(str(site)), FIRST_TEST_END)
        print(f"{site}: footprint {mask.sum() * activity.PIXEL_KM2:.1f} km2")
        sigs.append(sig.assign(site=site))
        scores.append(activity.backtest(sig, g).assign(site=site))
    pd.concat(sigs).round(4).to_csv(layout.results / "signals.csv", index=False)
    result = pd.concat(scores).round(3)
    result.to_csv(layout.results / "backtest.csv", index=False)
    print(result.to_string(index=False))


def dams(layout: Layout) -> None:
    """Dam outlines against reported tonnages, as set in decision 3."""
    layout.results.mkdir(exist_ok=True)
    outlines = json.loads(layout.dam_outlines.read_text())
    reported = truth.load(layout.quarterly)
    parts = []
    for f in outlines["features"]:
        site = f["properties"]["site"]
        sig = activity.dam_signals(layout.images(site), f["geometry"]).assign(site=site)
        df = sig.merge(reported[["site", "quarter", "ore_milled_kt"]], on=["site", "quarter"])
        parts.append(df.dropna())
    rows = pd.concat(parts, ignore_index=True)
    rows = rows[rows.groupby("site").quarter.transform("size") >= MIN_QUARTERS]
    rows.round(4).to_csv(layout.results / "dam_signals.csv", index=False)
    scores = []
    for signal in DAM_SIGNALS:
        for site in (ALL_SITES, *rows.site.unique()):
            g = rows if site == ALL_SITES else rows[rows.site == site]
            rho, p = activity.pooled(g, signal)
            scores.append({"signal": signal, "site": site, "quarters": len(g), "rho": rho, "p": p})
    result = pd.DataFrame(scores).round(4)
    result.to_csv(layout.results / "dam_backtest.csv", index=False)
    print(result.to_string(index=False))
    errors = activity.forecast_errors(rows, DAM_SIGNALS[0])
    errors.round(4).to_csv(layout.results / "dam_forecast.csv", index=False)
    models = ["model", "last_quarter"]
    print(errors.groupby("site")[models].mean().round(3).to_string())
    print(errors[models].mean().round(3).to_string())
