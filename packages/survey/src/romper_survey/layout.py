"""Where the survey keeps its files."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Layout:
    data: Path

    @property
    def reference(self) -> Path:
        return self.data / "reference"

    @property
    def dam_outlines(self) -> Path:
        return self.reference / "dam_outlines.geojson"

    @property
    def quarterly(self) -> Path:
        return self.data / "truth" / "quarterly.csv"

    @property
    def events(self) -> Path:
        return self.data / "truth" / "events.csv"

    @property
    def alerts(self) -> Path:
        return self.data / "alerts" / "alerts.csv"

    @property
    def coverage(self) -> Path:
        return self.data / "alerts" / "coverage.csv"

    @property
    def panel(self) -> Path:
        return self.data / "truth" / "panel.csv"

    @property
    def measurements(self) -> Path:
        return self.data / "measurements"

    @property
    def results(self) -> Path:
        return self.data / "results"

    @property
    def plants(self) -> Path:
        return self.data / "plants"

    def images(self, site: str) -> Path:
        return self.data / "s2" / site

    @property
    def lidar(self) -> Path:
        return self.data / "is2"

    def heights(self, site: str) -> Path:
        return self.lidar / f"{site}.csv"
