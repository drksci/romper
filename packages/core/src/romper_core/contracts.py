"""What the survey publishes and the trader reads.

Names that cross a package boundary are defined here once. A table that lacks a column fails
when it is read, not halfway through a backtest.
"""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final

import pandas as pd


class Folder(StrEnum):
    """Top folders of the knowledge bundle."""

    SITES = "sites"
    ENTITIES = "entities"
    SIGNALS = "signals"
    OUTCOMES = "outcomes"
    RULES = "rules"
    GATES = "gates"
    RUNS = "runs"


SURVEY_FOLDERS: Final = (Folder.SITES, Folder.ENTITIES, Folder.SIGNALS, Folder.OUTCOMES)


class PageType(StrEnum):
    SITE = "Operating Site"
    FEATURE = "Site Feature"
    ENTITY = "Listed Entity"
    SIGNAL = "Signal"
    OUTCOMES = "Test Outcomes"
    GATE = "Gate Result"
    RUN = "Rule Run"


class Event(StrEnum):
    START = "start"
    STOP = "stop"


class Split(StrEnum):
    """Which half of the test a mine is in."""

    SETUP = "setup"
    SCORE = "score"


class Method(StrEnum):
    """Ways of raising an alert. RAIN is the control that a real method has to beat."""

    DAM_WETNESS = "dam-wetness"
    NIGHT_LIGHTS = "night-lights"
    RADAR = "radar"
    RAIN = "rain"


SIGNAL_COLUMNS: Final = ("known_at", "entity", "signal", "period", "value", "method", "source")


@dataclass(frozen=True)
class Table:
    folder: Folder
    name: str
    columns: tuple[str, ...]

    @property
    def path(self) -> str:
        return f"{self.folder}/{self.name}.csv"

    def read(self, bundle: Path) -> pd.DataFrame:
        table = pd.read_csv(bundle / self.path)
        if missing := set(self.columns) - set(table.columns):
            raise ValueError(f"{self.path} has no {sorted(missing)}")
        return table

    def text(self, table: pd.DataFrame) -> str:
        return table[list(self.columns)].to_csv(index=False, date_format="%Y-%m-%d")


SYMBOLS: Final = Table(Folder.ENTITIES, "symbols", ("entity", "symbol"))
OPERATING_SURPRISE: Final = Table(Folder.SIGNALS, "operating-surprise", SIGNAL_COLUMNS)
# One row for each owner of the site an alert was raised on. `step` is days between looks, with
# 0 for every image. `side` is 1 for more output and -1 for less.
SITE_ALERTS: Final = Table(Folder.SIGNALS, "site-alerts", (*SIGNAL_COLUMNS, "site", "step", "side"))
COVERAGE: Final = Table(Folder.OUTCOMES, "coverage", ("method", "step", "site", "start", "end"))
EVENTS: Final = Table(
    Folder.OUTCOMES,
    "events",
    ("site", "country", "split", "event", "earliest", "latest", "published", "source"),
)
SURPRISES: Final = Table(
    Folder.OUTCOMES, "surprises", ("site", "quarter", "split", "freeze", "change", "surprise")
)
