"""Turn measurements into alerts, in the one form the trader scores.

Every method has the same shape: a table of site, date and value goes in, and alerts and
coverage come out. Limits here are chosen on setup mines only.
"""

from collections.abc import Callable, Iterator
from typing import Final

import pandas as pd
from romper_core.contracts import COVERAGE, Method

from romper_survey.layout import Layout

Change = tuple[pd.Timestamp, int]  # when, and 1 for more output or -1 for less
Detector = Callable[["pd.Series[float]"], Iterator[Change]]
ALERT_COLUMNS: Final = ["method", "step", "site", "known_at", "side", "source"]

WET_SHARE: Final = 0.03  # share of the dam under water
WET_RUN: Final = 3  # images in a row

LIGHT_HISTORY: Final = 12  # months that say what is normal
LIGHT_GAP: Final = 1  # months left out just before, while a change may be under way
LIGHT_MIN_MONTHS: Final = 6
DARKER, BRIGHTER = 0.5, 2.0
LIGHT_FLOOR: Final = 50.0  # smaller changes than this are noise

RAIN_WET_MM, RAIN_WET_DAYS = 25.0, 30
RAIN_DRY_MM, RAIN_DRY_DAYS = 5.0, 60

STEPS: Final = {
    Method.DAM_WETNESS: (0, 7, 14, 30, 91),
    Method.NIGHT_LIGHTS: (30, 91),
    Method.RAIN: (0,),
}


def thin(values: "pd.Series[float]", days: int) -> "pd.Series[float]":
    """Keep looks at least this far apart, as if the rest had never been taken."""
    kept: list[pd.Timestamp] = []
    for when in values.index:
        if not kept or (when - kept[-1]).days >= days:
            kept.append(when)
    return values.loc[kept]


def switches(states: "pd.Series[int]") -> Iterator[Change]:
    """Each change between 1 and -1. Zero means neither, and changes nothing."""
    now = 0
    for when, state in states.items():
        if state and state != now:
            if now:
                yield pd.Timestamp(str(when)), int(state)
            now = int(state)


def dam_water(share: "pd.Series[float]") -> Iterator[Change]:
    wet = (share > WET_SHARE).astype(int).rolling(WET_RUN).sum()
    yield from switches((wet == WET_RUN).astype(int) - (wet == 0).astype(int))


def night_lights(light: "pd.Series[float]") -> Iterator[Change]:
    """A month far from normal, on the first month it is so."""
    normal = light.shift(1 + LIGHT_GAP).rolling(LIGHT_HISTORY, LIGHT_MIN_MONTHS).median()
    big = (light - normal).abs() >= LIGHT_FLOOR
    state = (big & (light >= BRIGHTER * normal)).astype(int)
    state -= (big & (light <= DARKER * normal)).astype(int)
    first = state[(state != 0) & (state != state.shift(fill_value=0))]
    for when, side in first.items():
        yield pd.Timestamp(str(when)), int(side)


def rain(mm: "pd.Series[float]") -> Iterator[Change]:
    """What an alert would be if it only followed the weather."""
    wet = (mm.rolling(RAIN_WET_DAYS).sum() >= RAIN_WET_MM).astype(int)
    dry = (mm.rolling(RAIN_DRY_DAYS).sum() < RAIN_DRY_MM).astype(int)
    yield from switches(wet - dry)


DETECTORS: Final[dict[Method, Detector]] = {
    Method.DAM_WETNESS: dam_water,
    Method.NIGHT_LIGHTS: night_lights,
    Method.RAIN: rain,
}


def raise_all(layout: Layout) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run every method that has measurements, on every site and at every step."""
    alerts, coverage = [], []
    for method, detector in DETECTORS.items():
        file = layout.measurements / f"{method}.csv"
        if not file.exists():
            continue
        table = pd.read_csv(file, parse_dates=["date"]).dropna()
        for site, g in table.groupby("site"):
            series = g.sort_values("date").set_index("date")["value"]
            for step in STEPS[method]:
                seen = thin(series, step - 3 if method == Method.NIGHT_LIGHTS else step)
                start, end = (str(d.date()) for d in (seen.index[0], seen.index[-1]))
                coverage.append((method.value, step, site, start, end))
                alerts += [
                    (method.value, step, site, str(when.date()), side, file.name)
                    for when, side in detector(seen)
                ]
    return (
        pd.DataFrame(alerts, columns=ALERT_COLUMNS),
        pd.DataFrame(coverage, columns=list(COVERAGE.columns)),
    )


def write(layout: Layout) -> None:
    alerts, coverage = raise_all(layout)
    alerts.to_csv(layout.alerts, index=False)
    coverage.to_csv(layout.coverage, index=False)
    print(f"{len(alerts)} alerts from {coverage.method.nunique()} methods")
