"""Gates 1 and 2 of the test plan: does a method see changes, and does it lead the report?"""

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any, Final

import numpy as np
import pandas as pd
from romper_core.contracts import Event, Method, Split

SIDE: Final = {Event.START: 1, Event.STOP: -1}
DAYS_PER_YEAR: Final = 365.25


@dataclass(frozen=True)
class Limits:
    """Fixed in docs/test-plan.md before any results. Changing one needs a decision record."""

    early_days: int = 14  # an alert this long before an event still finds it
    late_days: int = 45
    product_lead_days: int = 90  # tailings can begin this long before first product
    settle_days_start: int = 180  # time after an event that is not quiet
    settle_days_stop: int = 90
    quiet_before_days: int = 90
    min_found: float = 0.7
    max_false_per_year: float = 1.0
    max_missed: int = 1  # how much worse than the best a slower step may be
    max_extra_delay_days: int = 14
    min_alerts: int = 30
    min_hit_rate: float = 0.6
    min_lift: float = 1.5
    news_days: int = 90  # news this long before the quarter began is still old news


LIMITS: Final = Limits()


@dataclass(frozen=True)
class Detection:
    events: int
    found: int
    false_alarms: int
    quiet_years: float
    delay_days: float | None
    lead_days: float | None  # days between the alert and the news, negative if the news was first

    @property
    def share(self) -> float:
        return self.found / self.events if self.events else 0.0

    @property
    def false_per_year(self) -> float:
        """Without quiet time there is no evidence of restraint, so it counts as endless."""
        return self.false_alarms / self.quiet_years if self.quiet_years else float("inf")

    def beats(self, rain: "Detection | None") -> bool:
        return (
            rain is not None
            and rain.events > 0
            and self.share >= LIMITS.min_found
            and self.false_per_year <= LIMITS.max_false_per_year
            and self.share > rain.share
        )


@dataclass(frozen=True)
class Lead:
    alerts: int
    right: int
    usual_rate: float | None  # how often the same surprise came with no alert

    @property
    def passed(self) -> bool:
        if self.alerts < LIMITS.min_alerts or self.usual_rate is None:
            return False
        rate = self.right / self.alerts
        return rate >= LIMITS.min_hit_rate and rate >= LIMITS.min_lift * self.usual_rate


@dataclass(frozen=True)
class Result:
    setup: dict[int, Detection] = field(default_factory=dict)
    step: int | None = None
    detection: Detection | None = None
    rain: Detection | None = None
    lead: Lead | None = None

    @property
    def detected(self) -> bool:
        return self.detection is not None and self.detection.beats(self.rain)

    @property
    def passed(self) -> bool:
        return self.detected and self.lead is not None and self.lead.passed


def _rows(table: pd.DataFrame) -> Iterator[Any]:
    """Rows as named tuples. The columns are checked when a table is read."""
    return iter(table.itertuples())


def _days(n: int) -> pd.Timedelta:
    return pd.Timedelta(days=n)


def windows(events: pd.DataFrame) -> pd.DataFrame:
    """When an alert counts as finding each event, and the time around it that is not quiet."""
    e = events.copy()
    for column in ("earliest", "latest", "published"):
        e[column] = pd.to_datetime(e[column])
    dated = e.earliest.notna()  # otherwise only first product is dated
    e["when"] = e.earliest.where(dated, e.latest)
    e["opens"] = e.when - _days(LIMITS.product_lead_days)
    e.loc[dated, "opens"] = e.when - _days(LIMITS.early_days)
    e["closes"] = e.latest + _days(LIMITS.late_days)
    settle = {Event.START: LIMITS.settle_days_start, Event.STOP: LIMITS.settle_days_stop}
    e["busy_from"] = e.when - _days(LIMITS.quiet_before_days)
    e["busy_to"] = e.latest + pd.to_timedelta(e.event.map(settle), unit="D")
    e["side"] = e.event.map(SIDE)
    return e


def detect(alerts: pd.DataFrame, events: pd.DataFrame, coverage: pd.DataFrame) -> Detection:
    """Score one method at one step. Only time it was watching a mine is counted."""
    e = windows(events)
    a = alerts.assign(known_at=pd.to_datetime(alerts.known_at))
    delays: list[int] = []
    leads: list[int] = []
    tried = false = quiet_days = 0
    for c in _rows(coverage):
        first, last = pd.Timestamp(str(c.start)), pd.Timestamp(str(c.end))
        here = e[e.site == c.site]
        mine = a[(a.site == c.site) & a.known_at.between(first, last)]
        calendar = pd.date_range(first, last)
        quiet = np.ones(len(calendar), dtype=bool)
        for x in _rows(here):
            quiet &= ~((calendar >= x.busy_from) & (calendar <= x.busy_to))
            if x.opens < first or x.closes > last:
                continue
            tried += 1
            hits = mine[(mine.side == x.side) & mine.known_at.between(x.opens, x.closes)]
            if len(hits):
                delays.append((hits.known_at.min() - x.when).days)
                leads.append((x.published - hits.known_at.min()).days)
        quiet_days += int(quiet.sum())
        false += int(mine.known_at.isin(calendar[quiet]).sum())
    return Detection(
        events=tried,
        found=len(delays),
        false_alarms=false,
        quiet_years=round(quiet_days / DAYS_PER_YEAR, 2),
        delay_days=float(np.median(delays)) if delays else None,
        lead_days=float(np.median(leads)) if leads else None,
    )


def sweet_spot(steps: dict[int, Detection]) -> int | None:
    """The longest gap between looks that is no worse than the best, within the limits."""
    usable = [
        (step, d, d.delay_days)
        for step, d in steps.items()
        if d.delay_days is not None and d.quiet_years
    ]
    if not usable:
        return None
    _, best, delay = min(usable, key=lambda u: (-u[1].found, u[1].false_per_year, u[2]))
    return max(
        step
        for step, d, late in usable
        if d.found >= best.found - LIMITS.max_missed
        and d.false_per_year <= best.false_per_year
        and late <= delay + LIMITS.max_extra_delay_days
    )


def lead(alerts: pd.DataFrame, surprises: pd.DataFrame, events: pd.DataFrame) -> Lead:
    """Did alerts call the next report? Anything after the freeze date is not used."""
    a = alerts.assign(known_at=pd.to_datetime(alerts.known_at)).sort_values("known_at")
    news = windows(events)
    called: list[tuple[int, int]] = []
    silent: list[int] = []
    for o in _rows(surprises):
        began = pd.Period(str(o.quarter), freq="Q").start_time
        seen = a[(a.site == o.site) & a.known_at.between(began, pd.Timestamp(str(o.freeze)))]
        old = news[(news.site == o.site) & (news.published > began - _days(LIMITS.news_days))]
        fresh = [
            int(x.side)
            for x in _rows(seen)
            if not ((old.side == x.side) & (old.published <= x.known_at)).any()
        ]
        if fresh:
            called.append((fresh[-1], int(o.surprise)))
        elif seen.empty:
            silent.append(int(o.surprise))
    usual = [np.mean([s == side for s in silent]) for side, _ in called] if silent else []
    return Lead(
        alerts=len(called),
        right=sum(side == surprise for side, surprise in called),
        usual_rate=round(float(np.mean(usual)), 3) if usual else None,
    )


def run(
    alerts: pd.DataFrame, coverage: pd.DataFrame, events: pd.DataFrame, surprises: pd.DataFrame
) -> dict[Method, Result]:
    """Both gates for every method that has been run.

    The step is chosen on the setup mines, then scored once on the others. Gate 2 is not
    worked out unless gate 1 is passed.
    """
    # An alert has a row for each owner, and is still one alert.
    alerts = alerts.drop_duplicates(["method", "step", "site", "known_at", "side"])

    def score(method: Method, step: int, split: Split) -> Detection:
        sites = events[events.split == split].site
        c = coverage[(coverage.method == method) & (coverage.step == step)]
        a = alerts[(alerts.method == method) & (alerts.step == step)]
        return detect(a, events, c[c.site.isin(sites)])

    def judge(method: Method) -> Result:
        steps = sorted({int(s) for s in coverage[coverage.method == method].step})
        setup = {s: score(method, s, Split.SETUP) for s in steps}
        step = sweet_spot(setup)
        if step is None:
            return Result(setup)
        rain_steps = coverage[coverage.method == Method.RAIN].step
        rain = score(Method.RAIN, int(rain_steps.min()), Split.SCORE) if len(rain_steps) else None
        result = Result(setup, step, score(method, step, Split.SCORE), rain)
        if not result.detected:
            return result
        mine = alerts[(alerts.method == method) & (alerts.step == step)]
        unseen = surprises[surprises.split == Split.SCORE]
        return Result(setup, step, result.detection, rain, lead(mine, unseen, events))

    ran = [Method(m) for m in sorted(coverage.method.unique()) if m != Method.RAIN]
    return {method: judge(method) for method in ran}
