import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest
import requests
from romper_core.contracts import OPERATING_SURPRISE
from romper_survey import etl
from romper_trader import pipeline, trade
from romper_trader import prices as feed

REPO = Path(__file__).parents[1]
RULE = "operating-surprise-drift"


def test_price_errors_do_not_show_the_key(monkeypatch):
    monkeypatch.setenv("EODHD_API_KEY", "SECRET")

    def fail(*args, **kwargs):
        raise requests.ConnectionError("https://x.test/?api_token=SECRET")

    monkeypatch.setattr(requests, "get", fail)
    with pytest.raises(RuntimeError) as e:
        feed.from_eodhd("A.AU", "2025-01-01")
    assert "SECRET" not in str(e.value)
    assert e.value.__suppress_context__


def test_yahoo_comes_first_and_eodhd_is_the_backup(monkeypatch):
    days = pd.bdate_range("2025-07-01", periods=3)
    monkeypatch.setattr(
        feed, "from_yahoo", lambda s, _: pd.Series([1.0] * 3, days) if s == "A.AU" else pd.Series()
    )
    monkeypatch.setattr(feed, "from_eodhd", lambda *_: pd.Series([2.0] * 3, days))
    assert feed.table({"a": "A.AU"}).attrs[feed.SOURCES] == feed.YAHOO
    both = feed.table({"a": "A.AU", "b": "B.AU"})
    assert both.iloc[0].tolist() == [1.0, 2.0]
    assert both.attrs[feed.SOURCES] == f"{feed.EODHD} and {feed.YAHOO}"


def prices(n=100, names=("xasx/a", "xasx/b")):
    days = pd.bdate_range("2025-07-01", periods=n)
    return pd.DataFrame({name: [100.0 + i for i in range(n)] for name in names}, index=days)


def signal(entity="xasx/a", known="2025-07-21", period="2025Q2", value=0.1):
    return {"entity": entity, "known_at": known, "period": period, "value": value}


def test_trades_start_after_publication_and_skip_old_news():
    rule = trade.load_rule(REPO / "knowledge", RULE)
    table = pd.DataFrame(
        [signal(), signal("xasx/b", period="2024Q4"), signal("xasx/b", value=0.01)]
    )
    trades = trade.plan_trades(rule, table, prices())
    assert trades[["entity", "buy"]].to_numpy().tolist() == [["xasx/a", "2025-07-22"]]


def test_no_more_trades_than_cash_allows():
    rule = trade.load_rule(REPO / "knowledge", RULE)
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
    table.to_csv(tmp_path / "k" / OPERATING_SURPRISE.path, index=False)
    receipt = trade.run(tmp_path / "k", trade.load_rule(tmp_path / "k", RULE), prices())
    r = receipt["result"]
    assert (r["closed_trades"], r["open_trades"]) == (1, 1)
    assert 0 < r["total_return"] < r["benchmark_return"]
    assert "Too few trades" in trade.page(receipt)
    receipt = json.loads(json.dumps(receipt))
    assert load_attester()(receipt, tmp_path / "k") == {"ok": True}
    receipt["trades"][0]["value"] = 9.0
    assert not load_attester()(receipt, tmp_path / "k")["ok"]


def test_whole_trader_runs_on_what_the_survey_publishes(tmp_path, monkeypatch, caplog):
    bundle = tmp_path / "k"
    etl.build(REPO, bundle)
    pipeline.run(bundle, gates_only=True)
    pytest.importorskip("vectorbt")
    monkeypatch.setattr(feed, "closes", lambda symbol: prices(names=[symbol])[symbol])
    with caplog.at_level("INFO"):
        pipeline.run(bundle)
    assert "waiting for dam-wetness" in caplog.text
    assert (bundle / "runs" / RULE / "latest.md").exists()
    assert not (bundle / "runs" / "dam-wetness-lead").exists()
