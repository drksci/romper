import pandas as pd
from romper_survey import alerts


def series(values, freq="7D"):
    return pd.Series(values, index=pd.date_range("2022-01-31", periods=len(values), freq=freq))


def test_dam_water_needs_three_looks_and_reports_only_changes():
    found = list(alerts.dam_water(series([0, 0, 0, 0.1, 0, 0.1, 0.1, 0.1, 0.1])))
    assert [(str(d.date()), side) for d, side in found] == [("2022-03-21", 1)]


def test_lights_are_judged_only_against_the_past():
    steady = [200.0] * 12
    dark = series([*steady, 90.0, 80.0, 70.0], "ME")
    assert [(d.month, side) for d, side in alerts.night_lights(dark)] == [(1, -1)]
    changed_later = series([*steady, 90.0, 900.0, 900.0], "ME")
    assert next(alerts.night_lights(changed_later)) == next(alerts.night_lights(dark))


def test_small_lights_are_ignored():
    assert not list(alerts.night_lights(series([1.0] * 12 + [40.0], "ME")))


def test_thinning_keeps_the_gap():
    kept = alerts.thin(series([1.0] * 10), 14)
    assert len(kept) == 5
