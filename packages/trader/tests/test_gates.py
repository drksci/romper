import pandas as pd
import pytest
from romper_core.contracts import COVERAGE, EVENTS, SITE_ALERTS, SURPRISES, Method
from romper_trader import gates

WET, RAIN = Method.DAM_WETNESS, Method.RAIN


def events(*rows):
    table = [(s, "AU", split, e, a, b, p, "x") for s, split, e, a, b, p in rows]
    return pd.DataFrame(table, columns=list(EVENTS.columns))


def alerts(*rows, method=WET, step=0):
    table = [
        {"method": method, "step": step, "site": s, "known_at": d, "side": side, "entity": owner}
        for s, d, side, owner in rows
    ]
    return pd.DataFrame(table, columns=list(SITE_ALERTS.columns))


def coverage(*sites, method=WET, step=0):
    rows = [(method, step, s, "2022-01-01", "2024-12-31") for s in sites]
    return pd.DataFrame(rows, columns=list(COVERAGE.columns))


STOP = ("a", "score", "stop", "2023-06-01", "2023-06-10", "2023-06-20")


@pytest.mark.parametrize(
    ("day", "side", "found", "false"),
    [
        ("2023-05-18", -1, 1, 0),  # 14 days before the earliest date
        ("2023-05-17", -1, 0, 0),
        ("2023-07-25", -1, 1, 0),  # 45 days after the latest date
        ("2023-07-26", -1, 0, 0),
        ("2023-06-01", 1, 0, 0),  # wrong way
        ("2022-06-01", -1, 0, 1),  # quiet
        ("2021-06-01", -1, 0, 0),  # not watching
    ],
)
def test_what_counts_as_found_or_false(day, side, found, false):
    d = gates.detect(alerts(("a", day, side, "x")), events(STOP), coverage("a"))
    assert (d.events, d.found, d.false_alarms) == (1, found, false)


def test_first_product_opens_the_window_early():
    e = events(("a", "score", "start", None, "2023-06-10", "2023-06-10"))
    d = gates.detect(alerts(("a", "2023-03-12", 1, "x")), e, coverage("a"))
    assert (d.found, d.delay_days, d.lead_days) == (1, -90, 90)


def test_events_outside_the_images_are_not_misses():
    e = events(("a", "score", "stop", "2025-06-01", "2025-06-01", "2025-06-01"))
    assert gates.detect(alerts(), e, coverage("a")).events == 0


def score(found, false=0, delay=5.0):
    return gates.Detection(10, found, false, 5.0, delay, 0.0)


def test_sweet_spot_is_the_longest_gap_that_is_no_worse():
    assert gates.sweet_spot({0: score(9), 7: score(9), 14: score(8), 30: score(7)}) == 14
    assert gates.sweet_spot({0: score(9), 7: score(9, false=1)}) == 0
    assert gates.sweet_spot({0: score(9), 7: score(9, delay=19.0), 14: score(9, delay=20.0)}) == 7
    assert gates.sweet_spot({0: gates.Detection(10, 0, 0, 5.0, None, None)}) is None


def test_no_quiet_time_or_no_rain_control_cannot_pass():
    assert score(9).beats(score(1))
    assert not score(9).beats(None)
    assert not score(9).beats(score(9))
    assert not gates.Detection(10, 9, 0, 0.0, 5.0, 0.0).beats(score(1))


def surprises(*rows):
    table = [(s, q, "score", freeze, 0.0, surprise) for s, q, freeze, surprise in rows]
    return pd.DataFrame(table, columns=list(SURPRISES.columns))


def test_lead_ignores_alerts_after_the_freeze_and_old_news():
    s = surprises(
        ("a", "2023Q2", "2023-07-20", -1),
        ("b", "2023Q2", "2023-07-20", -1),
        ("c", "2023Q2", "2023-07-20", 0),
        ("d", "2023Q2", "2023-07-20", -1),
    )
    a = alerts(
        ("a", "2023-06-15", -1, "x"),  # before the news on 20 June
        ("b", "2023-07-21", -1, "x"),  # after the freeze, so b counts as silent
        ("d", "2023-06-25", -1, "x"),  # after the news
    )
    e = events(STOP, ("d", "score", "stop", "2023-06-01", "2023-06-10", "2023-06-20"))
    assert gates.lead(a, s, e) == gates.Lead(alerts=1, right=1, usual_rate=0.5)


def test_both_gates_end_to_end():
    setup, unseen = [f"s{i}" for i in range(3)], [f"t{i}" for i in range(30)]
    day = "2023-06-05"
    e = events(
        *[
            (s, split, "stop", "2023-06-01", "2023-06-10", "2023-07-25")
            for split, sites in (("setup", setup), ("score", unseen))
            for s in sites
        ]
    )
    # Two owners make two rows and still one alert.
    a = alerts(*[(s, day, -1, owner) for s in setup + unseen for owner in ("x", "y")])
    c = pd.concat([coverage(*setup, *unseen), coverage(*unseen, method=RAIN)])
    quarters = [("2023Q2", "2023-07-20", -1), ("2022Q2", "2022-07-20", 0)]
    s = surprises(*[(site, *q) for site in unseen for q in quarters])
    result = gates.run(a, c, e, s)[WET]
    assert result.passed
    assert (result.step, result.lead) == (0, gates.Lead(30, 30, 0.0))
    no_rain = gates.run(a, coverage(*setup, *unseen), e, s)[WET]
    assert not no_rain.detected
    assert no_rain.lead is None
    assert gates.run(alerts(), coverage(), e, s) == {}
