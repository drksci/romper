from pathlib import Path

import pytest
from romper_survey import features, plan
from romper_survey.plan import Evidence, Plan, Shape

PLANS = sorted((Path(__file__).parents[3] / "data" / "plans").glob("*.geojson"))


def shape(name="s/1", known="2024-03-31", x=1.0, replaces=()):
    ring = [[x, 2.0], [x + 1, 2.0], [x, 3.0], [x, 2.0]]
    return Shape(name, known, {"type": "Polygon", "coordinates": [ring]}, 1.0, list(replaces))


def evidence(method="surface", known="2024-03-31", **support):
    return Evidence(method, known, support, {"note": "test"})


def test_as_of_hides_later_data():
    s = shape()
    s.put(evidence(tailings=1.0))
    s.put(evidence("height", "2025-03-31", pit=5.0))
    early, late = s.odds("2024-12-31"), s.odds()
    assert max(early, key=early.get) == "tailings"
    assert max(late, key=late.get) == "pit"


def test_repeats_do_not_add_confidence_but_new_methods_do():
    s = shape()
    s.put(evidence(tailings=1.0))
    once = s.odds()["tailings"]
    s.put(evidence(known="2024-06-30", tailings=1.0))
    assert s.odds()["tailings"] == pytest.approx(once)
    s.put(evidence("height", tailings=1.0))
    assert s.odds()["tailings"] > once


def test_measuring_again_updates_in_place():
    s = shape()
    s.put(evidence(pit=1.0))
    s.put(evidence(dump=1.0))
    assert [e.support for e in s.evidence] == [{"dump": 1.0}]
    with pytest.raises(ValueError, match="unknown labels"):
        s.put(evidence(volcano=1.0))


def test_removing_a_split_brings_the_original_back():
    p = Plan("s")
    whole = p.draw(shape("s/1"))
    parts = [p.draw(shape(n, "2025-03-31", replaces=[whole.id])) for n in ("s/2", "s/3")]
    assert set(p.current()) == {"s/2", "s/3"}
    assert set(p.current("2024-12-31")) == {"s/1"}
    for part in parts:
        p.shapes.remove(part)
    assert set(p.current()) == {"s/1"}


def test_redraw_on_the_same_date_drops_old_evidence():
    p = Plan("s")
    p.draw(shape()).put(evidence(pit=1.0))
    assert p.draw(shape()).evidence  # unchanged outline keeps its evidence
    assert p.draw(shape(x=5.0)).evidence == []
    assert len(p.shapes) == 1


@pytest.mark.parametrize("path", PLANS, ids=lambda p: p.stem)
def test_saved_plans_are_consistent(path):
    """Catches hand edits that leave the written label out of step with the evidence."""
    assert plan.dumps(plan.loads(path.read_text())) == path.read_text()


def test_height_separates_pits_from_dumps():
    assert features.height_support(-30)["pit"] > 0
    assert features.height_support(20)["pit"] < 0
    assert features.height_support(20)["dump"] > 0
    assert features.height_support(3.5) == {}
