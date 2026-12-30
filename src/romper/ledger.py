"""Append-only evidence log. Site maps are calculated from it and never stored.

Entries are never edited. An entry can be withdrawn, which also drops everything
based on it, and a withdrawal can itself be withdrawn.
"""

import hashlib
import json
import math
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any, Literal

LABELS = ("tailings", "pit", "dump", "water", "works", "ground")


@dataclass(frozen=True)
class Entry:
    kind: Literal["outline", "evidence", "withdraw"]
    feature: str
    method: str
    known: str  # ISO date the underlying data became available
    basis: tuple[str, ...] = ()  # ids of earlier entries this rests on
    support: dict[str, float] = field(default_factory=dict)  # log weight per label
    value: dict[str, Any] = field(default_factory=dict)  # measurement, geometry or reason

    @cached_property
    def id(self) -> str:
        text = json.dumps(asdict(self), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode()).hexdigest()[:12]


class Ledger:
    def __init__(self, entries: Iterable[Entry] = ()) -> None:
        self.entries: list[Entry] = []
        self._ids: set[str] = set()
        for e in entries:
            self.add(e)

    def add(self, e: Entry) -> str:
        """Append an entry. Adding the same entry twice does nothing."""
        if e.id in self._ids:
            return e.id
        if missing := [b for b in e.basis if b not in self._ids]:
            raise ValueError(f"unknown basis {missing}")
        if e.kind == "withdraw" and not e.basis:
            raise ValueError("a withdrawal needs a basis")
        if unknown := set(e.support) - set(LABELS):
            raise ValueError(f"unknown labels {sorted(unknown)}")
        self.entries.append(e)
        self._ids.add(e.id)
        return e.id

    def withdraw(self, entry_id: str, reason: str, known: str) -> str:
        target = next((e for e in self.entries if e.id == entry_id), None)
        if target is None:
            raise ValueError(f"unknown entry {entry_id}")
        return self.add(
            Entry("withdraw", target.feature, "review", known, (entry_id,), {}, {"reason": reason})
        )

    def live(self, as_of: str = "9999", revision: int | None = None) -> list[Entry]:
        """Entries that stand.

        as_of hides data not yet available on that date. revision replays only the first
        entries of the log. Withdrawals ignore as_of, because they correct reasoning.
        """
        log = self.entries[:revision]
        withdrawn: set[str] = set()
        for e in reversed(log):  # later entries decide the fate of earlier ones
            if e.kind == "withdraw" and e.id not in withdrawn:
                withdrawn.update(e.basis)
        standing: dict[str, Entry] = {}
        for e in log:
            if e.kind == "withdraw" or e.id in withdrawn or e.known > as_of:
                continue
            if all(b in standing for b in e.basis):
                standing[e.id] = e
        return list(standing.values())


def outlines(live: Iterable[Entry]) -> dict[str, Entry]:
    """Current outline of every feature.

    An outline lists the ones it replaces, so a redraw, split or merge is on the record.
    If the newer outline is withdrawn, the ones it replaced come back.
    """
    drawn = [e for e in live if e.kind == "outline"]
    replaced = {old for e in drawn for old in e.value.get("replaces", ())}
    return {e.feature: e for e in drawn if e.id not in replaced}


def beliefs(live: Iterable[Entry]) -> dict[str, dict[str, float]]:
    """Probability of each label per feature.

    Repeats of one method are averaged, so confidence grows only when different
    kinds of evidence agree.
    """
    grouped: dict[str, dict[str, list[dict[str, float]]]] = defaultdict(lambda: defaultdict(list))
    for e in live:
        if e.kind == "evidence":
            grouped[e.feature][e.method].append(e.support)
    result = {}
    for feature, methods in grouped.items():
        score = {
            label: sum(sum(s.get(label, 0.0) for s in m) / len(m) for m in methods.values())
            for label in LABELS
        }
        top = max(score.values())
        weight = {label: math.exp(v - top) for label, v in score.items()}
        total = sum(weight.values())
        result[feature] = {label: w / total for label, w in weight.items()}
    return result


def load(path: Path) -> Ledger:
    if not path.exists():
        return Ledger()
    rows = (json.loads(line) for line in path.read_text().splitlines() if line)
    return Ledger(Entry(**{**r, "basis": tuple(r["basis"])}) for r in rows)


def save(ledger: Ledger, path: Path) -> None:
    """Write the log, refusing to drop or reorder what is already there."""
    old = load(path).entries
    if [e.id for e in ledger.entries[: len(old)]] != [e.id for e in old]:
        raise ValueError(f"{path} would lose history")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(asdict(e), sort_keys=True) + "\n" for e in ledger.entries))
    tmp.rename(path)
