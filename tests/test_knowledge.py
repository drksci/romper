import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest
import requests
from romper_core import okf, registry
from romper_core.registry import Entity, Interest, Operation, Registry
from romper_survey import etl, signals
from romper_trader import prices as eodhd
from romper_trader import trade

REPO = Path(__file__).parent.parent
ASX = "https://announcements.asx.com.au/asxpdf/{}/pdf/x.pdf"
RULE = "operating-surprise-drift"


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


def test_price_errors_do_not_show_the_key(monkeypatch):
    monkeypatch.setenv("EODHD_API_KEY", "SECRET")

    def fail(*args, **kwargs):
        raise requests.ConnectionError("https://x.test/?api_token=SECRET")

    monkeypatch.setattr(requests, "get", fail)
    with pytest.raises(RuntimeError) as e:
        eodhd.closes("A.AU", "2025-01-01")
    assert "SECRET" not in str(e.value)
    assert e.value.__suppress_context__


def prices(n=100, names=("xasx/a", "xasx/b")):
    days = pd.bdate_range("2025-07-01", periods=n)
    return pd.DataFrame({name: [100.0 + i for i in range(n)] for name in names}, index=days)


def signal(entity="xasx/a", known="2025-07-21", period="2025Q2", value=0.1):
    return {"entity": entity, "known_at": known, "period": period, "value": value}


def test_trades_start_after_publication_and_skip_old_news():
    rule, _ = trade.load_rule(REPO / "knowledge", RULE)
    table = pd.DataFrame(
        [signal(), signal("xasx/b", period="2024Q4"), signal("xasx/b", value=0.01)]
    )
    trades = trade.plan_trades(rule, table, prices())
    assert trades[["entity", "buy"]].to_numpy().tolist() == [["xasx/a", "2025-07-22"]]


def test_no_more_trades_than_cash_allows():
    rule, _ = trade.load_rule(REPO / "knowledge", RULE)
    names = [f"xasx/{c}" for c in "abcdef"]
    table = pd.DataFrame([signal(n) for n in names])
    assert len(trade.plan_trades(rule, table, prices(names=names))) == 4


def load_attester():
    path = REPO / "knowledge/references/attesters/rule_receipt.py"
    spec = importlib.util.spec_from_file_location("attester", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.attest


def test_run_and_attest(tmp_path):
    pytest.importorskip("vectorbt")
    etl.build(REPO, tmp_path / "k")
    table = pd.DataFrame([signal(), signal("xasx/b", "2025-11-03", "2025Q3")])
    table.to_csv(tmp_path / "k/signals/operating-surprise.csv", index=False)
    receipt = trade.run(tmp_path / "k", RULE, prices())
    r = receipt["result"]
    assert (r["closed_trades"], r["open_trades"]) == (1, 1)
    assert 0 < r["return"] < r["benchmark_return"]
    assert "Too few trades" in trade.page(receipt)
    receipt = json.loads(json.dumps(receipt))
    assert load_attester()(receipt, tmp_path / "k") == {"ok": True}
    receipt["trades"][0]["value"] = 9.0
    assert not load_attester()(receipt, tmp_path / "k")["ok"]
