"""Survey plans: one GeoJSON file per site, and the only saved state.

Each feature is one outline with the evidence for what it is. Git supplies versions,
branches and undo. Dates inside the file say when data became available, which Git
cannot know and backtests need.
"""

import json
import math
from collections import defaultdict
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Final

from romper_core.registry import ALWAYS


class Label(StrEnum):
    """What an outlined feature can be."""

    TAILINGS = "tailings"
    PIT = "pit"
    DUMP = "dump"
    WATER = "water"
    WORKS = "works"
    GROUND = "ground"


LABELS: Final = tuple(label.value for label in Label)
Support = dict[str, float]


@dataclass
class Evidence:
    method: str
    known: str  # ISO date the underlying data became available
    support: Support  # log weight per label
    value: dict[str, Any]  # what was measured or seen


@dataclass
class Shape:
    name: str
    known: str
    geometry: dict[str, Any]  # longitude and latitude, with optional height
    area_km2: float
    replaces: list[str] = field(default_factory=list)  # ids of outlines this one supersedes
    evidence: list[Evidence] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"{self.name}@{self.known}"

    def put(self, new: Evidence) -> None:
        """Add evidence, updating any from the same method and date."""
        if unknown := set(new.support) - set(LABELS):
            raise ValueError(f"unknown labels {sorted(unknown)}")
        key = (new.method, new.known)
        self.evidence = [e for e in self.evidence if (e.method, e.known) != key] + [new]
        self.evidence.sort(key=lambda e: (e.known, e.method))

    def odds(self, as_of: str = ALWAYS) -> dict[str, float]:
        """Probability of each label.

        Repeats of one method are averaged, so confidence grows only when different
        kinds of evidence agree.
        """
        methods: dict[str, list[Support]] = defaultdict(list)
        for e in self.evidence:
            if e.known <= as_of:
                methods[e.method].append(e.support)
        score = {
            label: sum(sum(s.get(label, 0.0) for s in m) / len(m) for m in methods.values())
            for label in LABELS
        }
        top = max(score.values())
        weight = {label: math.exp(v - top) for label, v in score.items()}
        total = sum(weight.values())
        return {label: w / total for label, w in weight.items()}


@dataclass
class Plan:
    site: str
    shapes: list[Shape] = field(default_factory=list)

    def current(self, as_of: str = ALWAYS) -> dict[str, Shape]:
        """Outlines in force on a date. If a newer one is removed, those it replaced return."""
        drawn = [s for s in self.shapes if s.known <= as_of]
        replaced = {old for s in drawn for old in s.replaces}
        return {s.name: s for s in drawn if s.id not in replaced}

    def draw(self, new: Shape) -> Shape:
        """Add an outline. An unchanged one is kept, along with its evidence."""
        old = self.current(new.known).get(new.name)
        if old is not None and old.geometry == new.geometry:
            return old
        if old is not None and old.id == new.id:
            new.replaces = old.replaces
            self.shapes.remove(old)
        elif old is not None:
            new.replaces = sorted({*new.replaces, old.id})
        self.shapes.append(new)
        self.shapes.sort(key=lambda s: (s.name, s.known))
        return new


def dumps(plan: Plan) -> str:
    """GeoJSON with one line per piece of evidence, so Git shows clear differences.

    The label and odds are written for people and map viewers. They are recalculated
    from the evidence whenever the plan is used.
    """
    features = []
    for s in plan.shapes:
        odds = {k: round(v, 3) for k, v in s.odds().items()}
        head = {
            "name": s.name,
            "label": max(odds, key=lambda k: odds[k]),
            "odds": odds,
            "known": s.known,
            "area_km2": s.area_km2,
            "replaces": s.replaces,
        }
        lines = [f"    {json.dumps(k)}: {json.dumps(v)}," for k, v in head.items()]
        evidence = ",\n".join(f"     {json.dumps(vars(e))}" for e in s.evidence)
        features.append(
            f'  {{"type": "Feature", "id": {json.dumps(s.id)},\n'
            f'   "geometry": {json.dumps(s.geometry)},\n'
            '   "properties": {\n' + "\n".join(lines) + "\n"
            f'    "evidence": [\n{evidence}\n    ]}}}}'
        )
    body = ",\n".join(features)
    site = json.dumps(plan.site)
    return f'{{"type": "FeatureCollection", "name": {site}, "features": [\n{body}\n]}}\n'


def loads(text: str) -> Plan:
    raw = json.loads(text)
    shapes = []
    for f in raw["features"]:
        p = f["properties"]
        evidence = [Evidence(**e) for e in p["evidence"]]
        shapes.append(
            Shape(p["name"], p["known"], f["geometry"], p["area_km2"], p["replaces"], evidence)
        )
    return Plan(raw["name"], shapes)


def path(data: Path, site: str) -> Path:
    return data / "plans" / f"{site}.geojson"


def load(data: Path, site: str) -> Plan:
    file = path(data, site)
    return loads(file.read_text()) if file.exists() else Plan(site)


def save(data: Path, plan: Plan) -> None:
    file = path(data, plan.site)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(dumps(plan))
