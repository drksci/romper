import pytest

from romper import ledger, readings
from romper.ledger import Ledger


def reading(label="pit", confidence=0.8, ring=None):
    ring = ring or [[100, 100], [150, 100], [150, 150], [100, 150]]
    feature = {"name": "a", "label": label, "confidence": confidence, "state": "active"}
    feature |= {"why": "test", "ring": ring}
    return {
        "site": "s",
        "reader": "tester",
        "quarters": ["2024Q2", "2023Q1"],
        "features": [feature],
    }


@pytest.fixture(autouse=True)
def grid(monkeypatch):
    bounds = (700000.0, 7600000.0, 710000.0, 7610000.0)
    monkeypatch.setattr(readings, "chip_grid", lambda folder: (bounds, "EPSG:32750"))


def test_reading_gives_stated_confidence_and_is_dated_by_latest_image(tmp_path):
    log = Ledger()
    readings.add(log, reading(), tmp_path)
    assert ledger.beliefs(log.live())["s/a"]["pit"] == pytest.approx(0.8, abs=0.001)
    assert ledger.outlines(log.live())["s/a"].value["area_km2"] == 1.0
    assert log.live("2024-06-29") == []
    readings.add(log, reading(), tmp_path)
    assert len(log.entries) == 2


def test_redrawn_outline_replaces_the_old_one(tmp_path):
    log = Ledger()
    readings.add(log, reading(), tmp_path)
    readings.add(log, reading(ring=[[100, 100], [200, 100], [200, 150]]), tmp_path)
    drawn = [e for e in log.entries if e.kind == "outline"]
    assert drawn[1].value["replaces"] == [drawn[0].id]
    assert ledger.outlines(log.live())["s/a"].id == drawn[1].id


def test_bad_readings_are_refused(tmp_path):
    with pytest.raises(ValueError, match="unknown label"):
        readings.add(Ledger(), reading(label="volcano"), tmp_path)
    with pytest.raises(ValueError, match="confidence"):
        readings.add(Ledger(), reading(confidence=1.0), tmp_path)
