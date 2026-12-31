"""Dated plant models: what a site has, what flows where, and how much it can process.

One YAML file per site holds sources, elements, flows and facts. A fact says when it became
true (`from`) and its source says when that was published, so any past view can be rebuilt.
Facts are added, never overwritten.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from romper_core.registry import ALWAYS

BASES = ("planned", "assumed", "derived", "reported")  # later ones win over earlier ones
STREAMS = ("ore", "waste", "tailings", "water", "product")
GRAMS_PER_OUNCE = 31.1035
DAYS_A_YEAR = 365
DRAWS = 20_000
SEED = 1
BAND = (5, 50, 95)  # percentiles reported for every result

Values = dict[str, Any]  # one number or one array of draws for each input


@dataclass(frozen=True)
class Fact:
    element: str
    attribute: str
    value: Any
    start: str  # when it became true, ISO date
    basis: str
    source: str
    page: int
    published: str
    unit: str = ""
    note: str = ""


@dataclass(frozen=True)
class Estimate:
    """One uncertain input: its range, how good it is, and what could narrow it."""

    low: float
    mode: float
    high: float
    unit: str
    basis: str
    watch: str
    source: str = ""
    note: str = ""


@dataclass(frozen=True)
class Plant:
    site: str
    sources: dict[str, dict[str, str]]
    elements: dict[str, dict[str, str]]
    flows: list[dict[str, str]]
    facts: list[Fact]
    inputs: dict[str, Estimate]

    def current(self, on: str, known: str = ALWAYS) -> dict[tuple[str, str], Fact]:
        """The best fact for each attribute on a date, using only what was published by `known`.

        A reported fact beats a planned one however recent the plan is. Between facts of the
        same basis, the one that became true last wins, then the one published last.
        """
        best: dict[tuple[str, str], Fact] = {}
        for f in self.facts:
            if f.start > on or f.published > known:
                continue
            old = best.get((f.element, f.attribute))
            if old is None or _rank(f) >= _rank(old):
                best[f.element, f.attribute] = f
        return best


def _rank(f: Fact) -> tuple[int, str, str]:
    return BASES.index(f.basis), f.start, f.published


def load(folder: Path, site: str) -> Plant:
    raw = yaml.safe_load((folder / f"{site}.yaml").read_text())
    sources, elements = raw["sources"], raw["elements"]
    facts = []
    for f in raw["facts"]:
        if f["source"] not in sources or f["element"] not in elements:
            raise ValueError(f"{site}: unknown source or element in {f}")
        if f["basis"] not in BASES:
            raise ValueError(f"{site}: unknown basis {f['basis']}")
        published = str(sources[f["source"]]["published"])
        fields = {k: v for k, v in f.items() if k != "from"}
        facts.append(Fact(**fields, start=str(f["from"]), published=published))
    for flow in raw["flows"]:
        if flow["stream"] not in STREAMS or not {flow["from"], flow["to"]} <= set(elements):
            raise ValueError(f"{site}: bad flow {flow}")
    inputs = {name: Estimate(**e) for name, e in raw.get("inputs", {}).items()}
    for name, e in inputs.items():
        if not e.low <= e.mode <= e.high or e.basis not in BASES:
            raise ValueError(f"{site}: bad range or basis for {name}")
        if e.source and e.source not in sources:
            raise ValueError(f"{site}: unknown source for {name}")
    return Plant(site, sources, elements, raw["flows"], facts, inputs)


def quarter_days(quarter: str) -> list[str]:
    year, first = int(quarter[:4]), 3 * int(quarter[5]) - 2
    day, days = date(year, first, 1), []
    while (day.month - 1) // 3 == (first - 1) // 3:
        days.append(day.isoformat())
        day += timedelta(1)
    return days


def envelope(plant: Plant, quarter: str, known: str = ALWAYS) -> tuple[float, float]:
    """Thousand tonnes the mills could treat in a quarter: on hard ore, and at most.

    Only lines reported as running count, and only from the day they started. This is a
    limit on ore milled. Waste rock never passes through the plant, so it is not included.
    """
    hard = most = 0.0
    for day in quarter_days(quarter):
        now = plant.current(day, known)
        for name in plant.elements:
            low, high = (now.get((name, f"capacity_{k}")) for k in ("hard", "max"))
            if low and low.basis == "reported":
                hard += float(low.value) * 1000 / 365
                top = high if high and high.basis == "reported" else low
                most += float(top.value) * 1000 / 365
    return hard, most


def balance(v: Values, days: int, line2_days: int) -> Values:
    """Follow ore through the plant: tonnes milled, gold poured, and how far the dam rises.

    A gold plant turns nearly all its ore into tailings. The rise applies only while all
    tailings go to the first dam, so it is an upper limit once the second is in use.
    """
    blended = 1 / (
        (1 - v["oxide_share"]) / v["hard_capacity"] + v["oxide_share"] / v["soft_capacity"]
    )
    first = blended * v["running"] * days
    second = v["line2_capacity"] * v["line2_running"] * line2_days
    ore_kt = (first + second) * 1000 / DAYS_A_YEAR
    return {
        "ore_kt": ore_kt,
        "gold_koz": ore_kt * v["grade"] * v["recovery"] / GRAMS_PER_OUNCE,
        "rise_m": ore_kt / 1000 / v["dry_density"] / v["beach_area"],
    }


def draw(plant: Plant) -> Values:
    rng = np.random.default_rng(SEED)
    return {
        name: np.full(DRAWS, e.mode)
        if e.low == e.high
        else rng.triangular(e.low, e.mode, e.high, DRAWS)
        for name, e in plant.inputs.items()
    }


def simulate(plant: Plant, days: int, line2_days: int) -> dict[str, list[float]]:
    """Low, middle and high of each result: nine draws in ten fall between low and high."""
    results = balance(draw(plant), days, line2_days)
    return {name: [float(x) for x in np.percentile(r, BAND)] for name, r in results.items()}


def swings(plant: Plant, days: int, line2_days: int) -> dict[str, dict[str, float]]:
    """How far each result moves when one input goes from its low to its high."""
    middle = {name: e.mode for name, e in plant.inputs.items()}
    out: dict[str, dict[str, float]] = {}
    for name, e in plant.inputs.items():
        low, high = (balance(middle | {name: x}, days, line2_days) for x in (e.low, e.high))
        out[name] = {k: float(high[k] - low[k]) for k in low}
    return out
