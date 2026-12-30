from pathlib import Path

import pandas as pd
import pytest
from romper_core import okf, registry
from romper_core.registry import Entity, Interest, Operation, Registry
from romper_survey import etl, outcomes, signals

REPO = Path(__file__).parent.parent
ASX = "https://announcements.asx.com.au/asxpdf/{}/pdf/x.pdf"


def reg(*interests, covered=True):
    entities = {i.entity: Entity(i.entity, "n", covered=covered) for i in interests}
    return Registry(entities, {"au/s": Operation("au/s", "S", "gold", interests)})


def reports(*rows):
    undated = "https://x.test/a.pdf"
    table = [("s", q, kt, ASX.format(day) if day else undated) for q, kt, day in rows]
    return pd.DataFrame(table, columns=["site", "quarter", "ore_milled_kt", "source"])


def test_buying_a_stake_is_not_a_surprise():
    r = reg(Interest("xasx/a", 0.5, end="2025-08-01"), Interest("xasx/a", 1.0, "2025-08-02"))
    out = signals.operating_surprise(
        reports(("2025Q2", 100, "20250720"), ("2025Q3", 100, "20251020")), r
    )
    assert out.value.tolist() == [0.0]


def test_signal_waits_for_both_figures_and_needs_both_dates():
    r = reg(Interest("xasx/a", 1.0))
    late = reports(("2025Q1", 100, "20260101"), ("2025Q2", 110, "20250720"))
    assert signals.operating_surprise(late, r).known_at.tolist() == ["2026-01-01"]
    undated = reports(("2025Q1", 100, None), ("2025Q2", 110, "20250720"))
    assert signals.operating_surprise(undated, r).empty
    gap = reports(("2025Q1", 100, "20250420"), ("2025Q3", 110, "20251020"))
    assert signals.operating_surprise(gap, r).empty


def test_partly_covered_company_gets_no_signal():
    r = reg(Interest("xasx/a", 1.0), covered=False)
    q = reports(("2025Q1", 100, "20250420"), ("2025Q2", 110, "20250720"))
    assert signals.operating_surprise(q, r).empty


def test_registry_rejects_more_than_all_of_a_site(tmp_path):
    (tmp_path / "entities.yaml").write_text("[{id: a/b, name: B}]")
    owners = "[{entity: a/b, share: 0.6}, {entity: a/b, share: 0.6}]"
    site = f"[{{id: au/s, name: S, commodity: gold, interests: {owners}}}]"
    (tmp_path / "sites.yaml").write_text(site)
    with pytest.raises(ValueError, match="100%"):
        registry.load(tmp_path)


def test_build_is_repeatable_and_leaves_nothing_stale(tmp_path):
    etl.build(REPO, tmp_path / "k")
    first = {p: p.read_bytes() for p in (tmp_path / "k").rglob("*") if p.is_file()}
    (tmp_path / "k" / "sites" / "au" / "gone.md").write_text("---\ntype: X\n---\n")
    etl.build(REPO, tmp_path / "k")
    assert {p: p.read_bytes() for p in (tmp_path / "k").rglob("*") if p.is_file()} == first
    assert okf.check(tmp_path / "k") == []


def test_check_finds_broken_links(tmp_path):
    (tmp_path / "a.md").write_text(okf.write({"type": "X"}, "[b](/b.md) [c](../../c.md)"))
    assert len(okf.check(tmp_path)) == 2


def test_surprises_need_the_first_report_date():
    events = pd.DataFrame({"site": ["s"], "split": ["score"]})
    q = reports(
        ("2025Q1", 100, "20250420"),
        ("2025Q2", 89, "20250721"),  # a Monday, so frozen on the Friday before
        ("2025Q3", 89, "20260120"),  # a later document
        ("2025Q4", 100, "20260120"),
    )
    out = outcomes.surprises(q, events)
    assert out[["quarter", "freeze", "surprise"]].to_numpy().tolist() == [
        ["2025Q2", "2025-07-18", -1],
        ["2025Q4", "2026-01-19", 1],
    ]
    assert set(out.split) == {"score"}


def test_alerts_have_a_row_for_each_owner_and_keep_unowned_sites():
    r = reg(Interest("xasx/a", 0.6), Interest("xasx/b", 0.4))
    raw = {"method": "radar", "step": 7, "known_at": "2025-05-01", "side": -1, "source": "x"}
    out = outcomes.owned_alerts(pd.DataFrame([{**raw, "site": "s"}, {**raw, "site": "t"}]), r)
    assert out.value.tolist() == [-0.6, -0.4, 0.0]
    assert out.entity.isna().tolist() == [False, False, True]
    assert set(out.period) == {"2025Q2"}
