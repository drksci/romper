"""Test a declared trading rule. The rule file is the only place its settings live."""

import hashlib
from pathlib import Path
from typing import Any

import pandas as pd
import yaml
from romper_core import okf


def load_rule(bundle: Path, name: str) -> tuple[dict[str, Any], str]:
    _, body = okf.parse((bundle / "rules" / f"{name}.md").read_text())
    text = okf.computation(body)
    rule: dict[str, Any] = yaml.safe_load(text)
    return rule, text


def plan_trades(rule: dict[str, Any], signals: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """Entry and exit sessions for every signal that meets the rule.

    Entry is counted from the first session after publication, never the same day. A signal
    from before the price history starts is skipped, as is one for a company already held or
    one that arrives when all the cash is in use.
    """
    entry, hold = rule["entry"], int(rule["exit"]["after_sessions"])
    known = pd.to_datetime(signals.known_at)
    ends = pd.PeriodIndex(signals.period, freq="Q").end_time.normalize()
    age = (known - pd.Series(ends, index=signals.index)).dt.days
    chosen = signals[
        (signals.value > entry["above"])
        & (age <= entry["max_age_days"])
        & signals.entity.str.split("/").str[0].isin(rule["exchanges"])
        & signals.entity.isin(close.columns)
        & (known >= close.index[0])
    ]
    slots = int(1 / float(rule["position"]["weight"]) + 1e-9)
    trades: list[dict[str, Any]] = []
    busy: dict[str, int] = {}
    for s in chosen.sort_values(["known_at", "entity"]).itertuples():
        first_after = int(close.index.searchsorted(pd.Timestamp(s.known_at), side="right"))
        buy = first_after + int(entry["delay_sessions"]) - 1
        if buy >= len(close) or buy <= busy.get(s.entity, -1):
            continue
        if sum(until >= buy for until in busy.values()) >= slots:
            continue
        sell = buy + hold
        busy[s.entity] = sell
        closed = sell < len(close)
        trades.append(
            {
                "entity": s.entity,
                "period": s.period,
                "value": float(s.value),
                "known_at": s.known_at,
                "buy": str(close.index[buy].date()),
                "sell": str(close.index[sell].date()) if closed else None,
            }
        )
    return pd.DataFrame(trades, columns=["entity", "period", "value", "known_at", "buy", "sell"])


def simulate(rule: dict[str, Any], trades: pd.DataFrame, close: pd.DataFrame) -> dict[str, Any]:
    """Run the trades through vectorbt with shared cash, next to buying and holding everything."""
    import vectorbt as vbt

    entries = pd.DataFrame(False, index=close.index, columns=close.columns)
    exits = entries.copy()
    for t in trades.itertuples():
        entries.loc[t.buy, t.entity] = True
        if isinstance(t.sell, str):  # a missing exit is NaN here, which counts as true
            exits.loc[t.sell, t.entity] = True
    cash = 100_000.0
    costs = {k: float(v) for k, v in rule["costs"].items()}
    shared = {"init_cash": cash, "group_by": True, "cash_sharing": True, "freq": "1D", **costs}
    book = vbt.Portfolio.from_signals(
        close,
        entries,
        exits,
        size=cash * float(rule["position"]["weight"]) / (1 + sum(costs.values())),
        size_type="value",
        **shared,
    )
    held = pd.DataFrame(False, index=close.index, columns=close.columns)
    held.iloc[0] = True
    size = cash / close.shape[1] / (1 + sum(costs.values()))
    market = vbt.Portfolio.from_signals(
        close, held, ~held & False, size=size, size_type="value", **shared
    )
    return {
        "closed_trades": int(book.trades.closed.count()),
        "open_trades": int(book.trades.open.count()),
        "return": round(float(book.total_return()), 4),
        "max_drawdown": round(float(book.max_drawdown()), 4),
        "benchmark_return": round(float(market.total_return()), 4),
        "benchmark_max_drawdown": round(float(market.max_drawdown()), 4),
    }


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def run(bundle: Path, name: str, close: pd.DataFrame) -> dict[str, Any]:
    rule, text = load_rule(bundle, name)
    table = bundle / "signals" / f"{rule['signal']}.csv"
    trades = plan_trades(rule, pd.read_csv(table), close)
    return {
        "rule": name,
        "signal": rule["signal"],
        "rule_sha256": sha256(text.encode()),
        "signals_sha256": sha256(table.read_bytes()),
        "min_closed_trades": rule["min_closed_trades"],
        "prices_sha256": sha256(close.round(6).to_csv().encode()),
        "engine": f"vectorbt/{_version()}",
        "companies": sorted(close.columns),
        "prices": {"source": "EODHD", "from": str(close.index[0].date())}
        | {"to": str(close.index[-1].date()), "sessions": len(close)},
        "trades": trades.astype(object).where(trades.notna(), None).to_dict("records"),
        "result": simulate(rule, trades, close),
    }


def _version() -> str:
    from importlib.metadata import version

    return version("vectorbt")


def page(receipt: dict[str, Any]) -> str:
    r, p = receipt["result"], receipt["prices"]
    needed = receipt["min_closed_trades"]
    enough = r["closed_trades"] >= needed
    verdict = (
        f"{r['closed_trades']} closed trades."
        if enough
        else f"**Too few trades to judge.** {r['closed_trades']} closed, {needed} needed."
    )
    meta = {
        "type": "Rule Run",
        "title": f"Latest run of {receipt['rule']}",
        "description": f"{r['closed_trades']} closed trades. Not financial advice.",
        "resource": f"{p['to']}.json",
        "status": "stable" if enough else "draft",
        "generated": {"by": receipt["engine"]},
    }
    body = [
        f"{verdict} Tests [the rule](/rules/{receipt['rule']}.md) on "
        f"[these signals](/signals/{receipt['signal']}.md).",
        "| | Rule | Buy and hold |\n|---|---|---|\n"
        f"| Return | {r['return']:.1%} | {r['benchmark_return']:.1%} |\n"
        f"| Largest fall | {r['max_drawdown']:.1%} | {r['benchmark_max_drawdown']:.1%} |",
        f"Prices run from {p['from']} to {p['to']}, {p['sessions']} sessions. Each trade uses only "
        "part of the cash, so the two returns are not on equal risk.",
        "# Trades",
        "| Company | Quarter | Signal | Known | Buy | Sell |\n|---|---|---|---|---|---|",
    ]
    for t in receipt["trades"]:
        body[-1] += (
            f"\n| [{t['entity']}](/entities/{t['entity']}.md) | {t['period']} | {t['value']:+.1%} "
            f"| {t['known_at']} | {t['buy']} | {t['sell'] or 'still open'} |"
        )
    body.append("Checked by [the attester](/references/attesters/rule_receipt.py).")
    return okf.write(meta, "\n\n".join(body))
