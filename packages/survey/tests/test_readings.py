import pytest
from romper_survey import readings
from romper_survey.plan import Plan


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
    p = Plan("s")
    readings.add(p, reading(), tmp_path)
    assert p.current()["s/a"].odds()["pit"] == pytest.approx(0.8, abs=0.001)
    assert p.current()["s/a"].area_km2 == 1.0
    assert p.current("2024-06-29") == {}
    readings.add(p, reading(), tmp_path)
    assert len(p.shapes) == len(p.shapes[0].evidence) == 1


def test_later_redraw_replaces_the_old_outline(tmp_path):
    p = Plan("s")
    readings.add(p, reading(), tmp_path)
    later = reading(ring=[[100, 100], [200, 100], [200, 150]]) | {"quarters": ["2025Q2"]}
    readings.add(p, later, tmp_path)
    assert p.current()["s/a"].replaces == ["s/a@2024-06-30"]
    assert p.current("2024-12-31")["s/a"].area_km2 == 1.0


def test_bad_readings_are_refused(tmp_path):
    with pytest.raises(ValueError, match="unknown label"):
        readings.add(Plan("s"), reading(label="volcano"), tmp_path)
    with pytest.raises(ValueError, match="confidence"):
        readings.add(Plan("s"), reading(confidence=1.0), tmp_path)
