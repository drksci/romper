import pytest

from romper import features, ledger
from romper.ledger import Entry, Ledger


def outline(feature="s/1", known="2024-03-31", **value):
    return Entry("outline", feature, "segment", known, (), {}, value)


def evidence(basis, method="surface", known="2024-03-31", support=None, feature="s/1", **value):
    return Entry("evidence", feature, method, known, (basis,), support or {}, value)


def test_ids_are_stable_and_adding_twice_does_nothing(tmp_path):
    log = Ledger()
    a = log.add(outline(geometry={"coordinates": [[1.0, 2.0]]}))
    assert log.add(outline(geometry={"coordinates": [[1.0, 2.0]]})) == a
    assert len(log.entries) == 1
    ledger.save(log, tmp_path / "s.jsonl")
    assert [e.id for e in ledger.load(tmp_path / "s.jsonl").entries] == [a]


def test_withdrawing_drops_dependents_and_can_be_undone():
    log = Ledger()
    first = log.add(outline(v=1))
    second = log.add(outline(known="2024-06-30", v=2, replaces=[first]))
    log.add(evidence(second, support={"pit": 2.0}, known="2024-06-30"))
    assert ledger.outlines(log.live())["s/1"].id == second
    undo = log.withdraw(second, "included a creek", "2024-07-01")
    assert ledger.outlines(log.live())["s/1"].id == first
    assert ledger.beliefs(log.live()) == {}
    assert ledger.outlines(log.live(revision=3))["s/1"].id == second  # history is kept
    log.withdraw(undo, "it was not a creek", "2024-07-02")
    assert ledger.outlines(log.live())["s/1"].id == second
    assert ledger.beliefs(log.live())["s/1"]["pit"] > 0.5


def test_as_of_hides_later_data():
    log = Ledger()
    a = log.add(outline())
    log.add(evidence(a, support={"tailings": 1.0}))
    log.add(evidence(a, "height", "2025-03-31", {"pit": 5.0}))
    early = ledger.beliefs(log.live("2024-12-31"))["s/1"]
    late = ledger.beliefs(log.live())["s/1"]
    assert max(early, key=early.get) == "tailings"
    assert max(late, key=late.get) == "pit"


def test_repeats_do_not_add_confidence_but_new_methods_do():
    log = Ledger()
    a = log.add(outline())
    log.add(evidence(a, support={"tailings": 1.0}, quarter="1"))
    once = ledger.beliefs(log.live())["s/1"]["tailings"]
    log.add(evidence(a, support={"tailings": 1.0}, quarter="2"))
    assert ledger.beliefs(log.live())["s/1"]["tailings"] == pytest.approx(once)
    log.add(evidence(a, "height", support={"tailings": 1.0}))
    assert ledger.beliefs(log.live())["s/1"]["tailings"] > once


def test_bad_entries_and_lost_history_are_refused(tmp_path):
    log = Ledger()
    with pytest.raises(ValueError, match="unknown basis"):
        log.add(evidence("nope"))
    a = log.add(outline())
    with pytest.raises(ValueError, match="unknown labels"):
        log.add(evidence(a, support={"volcano": 1.0}))
    ledger.save(log, tmp_path / "s.jsonl")
    with pytest.raises(ValueError, match="lose history"):
        ledger.save(Ledger([outline(v="other")]), tmp_path / "s.jsonl")


def test_height_separates_pits_from_dumps():
    assert features.height_support(-30)["pit"] > 0
    assert features.height_support(20)["pit"] < 0
    assert features.height_support(20)["dump"] > 0
    assert features.height_support(3.5) == {}


def test_split_is_reversible():
    log = Ledger()
    whole = log.add(outline("s/1"))
    left = log.add(outline("s/2", known="2025-03-31", replaces=[whole]))
    right = log.add(outline("s/3", known="2025-03-31", replaces=[whole]))
    assert set(ledger.outlines(log.live())) == {"s/2", "s/3"}
    assert set(ledger.outlines(log.live("2024-12-31"))) == {"s/1"}
    log.withdraw(left, "bad split", "2025-04-01")
    log.withdraw(right, "bad split", "2025-04-01")
    assert set(ledger.outlines(log.live())) == {"s/1"}
