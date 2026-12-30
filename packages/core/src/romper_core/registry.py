"""Listed companies, operating sites, and who owned how much of each, and when."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import yaml

BEFORE_RECORDS: Final = "0000"  # sorts before every ISO date
ALWAYS: Final = "9999"  # sorts after every ISO date
ROUNDING: Final = 1e-4


@dataclass(frozen=True)
class Interest:
    entity: str
    share: float
    start: str = BEFORE_RECORDS
    end: str = ALWAYS


@dataclass(frozen=True)
class Entity:
    id: str
    name: str
    eodhd: str | None = None
    note: str = ""
    covered: bool = True  # False if the registry holds only some of its producing sites


@dataclass(frozen=True)
class Operation:
    id: str
    name: str
    commodity: str
    interests: tuple[Interest, ...]
    note: str = ""
    source: str = ""

    @property
    def key(self) -> str:
        return self.id.split("/")[1]

    def owners(self, date: str) -> dict[str, float]:
        shares: dict[str, float] = {}
        for i in self.interests:
            if i.start <= date <= i.end:
                shares[i.entity] = shares.get(i.entity, 0.0) + i.share
        return shares


@dataclass(frozen=True)
class Registry:
    entities: dict[str, Entity]
    sites: dict[str, Operation]


def _interest(raw: dict[str, Any]) -> Interest:
    return Interest(
        raw["entity"], raw["share"], raw.get("from", BEFORE_RECORDS), raw.get("to", ALWAYS)
    )


def load(folder: Path) -> Registry:
    entities = [Entity(**e) for e in yaml.safe_load((folder / "entities.yaml").read_text())]
    sites = [
        Operation(**{**s, "interests": tuple(_interest(i) for i in s["interests"])})
        for s in yaml.safe_load((folder / "sites.yaml").read_text())
    ]
    known = {e.id for e in entities}
    for s in sites:
        if unknown := {i.entity for i in s.interests} - known:
            raise ValueError(f"{s.id}: unknown owners {sorted(unknown)}")
        for date in {d for i in s.interests for d in (i.start, i.end)}:
            if sum(s.owners(date).values()) > 1 + ROUNDING:
                raise ValueError(f"{s.id}: more than 100% owned on {date}")
    return Registry({e.id: e for e in entities}, {s.id: s for s in sites})
