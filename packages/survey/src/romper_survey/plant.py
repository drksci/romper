"""Dated plant models: what a site has, what flows where, and how much it can process.

One YAML file per site holds sources, elements, flows and facts. A fact says when it became
true (`from`) and its source says when that was published, so any past view can be rebuilt.
Facts are added, never overwritten.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import yaml
from romper_core.registry import ALWAYS

BASES = ("planned", "assumed", "derived", "reported")  # later ones win over earlier ones
STREAMS = ("ore", "waste", "tailings", "water", "product")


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
class Plant:
    site: str
    sources: dict[str, dict[str, str]]
    elements: dict[str, dict[str, str]]
    flows: list[dict[str, str]]
    facts: list[Fact]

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
    return Plant(site, sources, elements, raw["flows"], facts)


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
