"""Gate 3: test a declared trading rule. The rule file is the only place its settings live."""

import hashlib
from dataclasses import asdict, dataclass
from importlib.metadata import version
from pathlib import Path
from typing import Any, Final

import pandas as pd
import yaml
from romper_core import okf
from romper_core.contracts import Folder, Method, PageType

from romper_trader.prices import SOURCES

ENGINE: Final = "vectorbt"
STARTING_CASH: Final = 100_000.0
TRADE_COLUMNS: Final = ("entity", "period", "value", "known_at", "buy", "sell")


@dataclass(frozen=True)
class Rule:
    name: str
    sha256: str
    signal: str
    exchanges: tuple[str, ...]
    above: float
    max_age_days: int
    delay_sessions: int
    hold_sessions: int
    weight: float
    costs: dict[str, float]
    min_closed_trades: int
    method: Method | None = None  # set if the rule depends on a satellite method

    @property
    def slots(self) -> int:
        """Trades the cash can hold at once."""
        return int(1 / self.weight + 1e-9)


@dataclass(frozen=True)
class Performance:
    closed_trades: int
    open_trades: int
    total_return: float
    max_drawdown: float
    benchmark_return: float
    benchmark_max_drawdown: float


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def load_rule(bundle: Path, name: str) -> Rule:
    _, body = okf.parse((bundle / Folder.RULES / f"{name}.md").read_text())
    text = okf.computation(body)
    raw: dict[str, Any] = yaml.safe_load(text)
    return Rule(
        name=name,
        sha256=sha256(text.encode()),
        signal=raw["signal"],
        exchanges=tuple(raw["exchanges"]),
        above=float(raw["entry"]["above"]),
        max_age_days=int(raw["entry"]["max_age_days"]),
        delay_sessions=int(raw["entry"]["delay_sessions"]),
        hold_sessions=int(raw["exit"]["after_sessions"]),
        weight=float(raw["position"]["weight"]),
        costs={k: float(v) for k, v in raw["costs"].items()},
        min_closed_trades=int(raw["min_closed_trades"]),
        method=Method(raw["method"]) if "method" in raw else None,
    )


def plan_trades(rule: Rule, signals: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """Entry and exit sessions for every signal that meets the rule.

    Entry is counted from the first session after publication, never the same day. A signal
    from before the price history starts is skipped, as is one for a company already held or
    one that arrives when all the cash is in use.
    """
    known = pd.to_datetime(signals.known_at)
    ends = pd.PeriodIndex(signals.period, freq="Q").end_time.normalize()
    age = (known - pd.Series(ends, index=signals.index)).dt.days
    chosen = signals[
        (signals.value > rule.above)
        & (age <= rule.max_age_days)
        & signals.entity.str.split("/").str[0].isin(rule.exchanges)
        & signals.entity.isin(close.columns)
        & (known >= close.index[0])
    ]
    trades: list[tuple[Any, ...]] = []
    busy: dict[str, int] = {}
    for s in chosen.sort_values(["known_at", "entity"]).itertuples():
        first_after = int(close.index.searchsorted(pd.Timestamp(s.known_at), side="right"))
        buy = first_after + rule.delay_sessions - 1
        if buy >= len(close) or buy <= busy.get(s.entity, -1):
            continue
        if sum(until >= buy for until in busy.values()) >= rule.slots:
            continue
        sell = buy + rule.hold_sessions
        busy[s.entity] = sell
        sold = str(close.index[sell].date()) if sell < len(close) else None
        bought = str(close.index[buy].date())
        trades.append((s.entity, s.period, float(s.value), s.known_at, bought, sold))
    return pd.DataFrame(trades, columns=list(TRADE_COLUMNS))


def simulate(rule: Rule, trades: pd.DataFrame, close: pd.DataFrame) -> Performance:
    """Run the trades through vectorbt with shared cash, next to buying and holding everything."""
    import vectorbt as vbt  # not installable on every machine that runs the rest

    entries = pd.DataFrame(False, index=close.index, columns=close.columns)
    exits = entries.copy()
    for t in trades.itertuples():
        entries.loc[t.buy, t.entity] = True
        if isinstance(t.sell, str):  # a missing exit is NaN here, which counts as true
            exits.loc[t.sell, t.entity] = True
    friction = 1 + sum(rule.costs.values())
    shared = {
        "init_cash": STARTING_CASH,
        "group_by": True,
        "cash_sharing": True,
        "freq": "1D",
        "size_type": "value",
        **rule.costs,
    }
    size = STARTING_CASH * rule.weight / friction
    book = vbt.Portfolio.from_signals(close, entries, exits, size=size, **shared)
    held = pd.DataFrame(False, index=close.index, columns=close.columns)
    never = held.copy()
    held.iloc[0] = True
    size = STARTING_CASH / close.shape[1] / friction
    market = vbt.Portfolio.from_signals(close, held, never, size=size, **shared)
    return Performance(
        closed_trades=int(book.trades.closed.count()),
        open_trades=int(book.trades.open.count()),
        total_return=round(float(book.total_return()), 4),
        max_drawdown=round(float(book.max_drawdown()), 4),
        benchmark_return=round(float(market.total_return()), 4),
        benchmark_max_drawdown=round(float(market.max_drawdown()), 4),
    )


def run(bundle: Path, rule: Rule, close: pd.DataFrame, step: int | None = None) -> dict[str, Any]:
    """Test a rule and return its receipt. `step` is the one a satellite method was scored at."""
    source = bundle / Folder.SIGNALS / f"{rule.signal}.csv"
    signals = pd.read_csv(source)
    if rule.method:
        signals = signals[(signals.method == rule.method) & (signals.step == step)]
    trades = plan_trades(rule, signals, close)
    return {
        "rule": rule.name,
        "signal": rule.signal,
        "step": step,
        "rule_sha256": rule.sha256,
        "signals_sha256": sha256(source.read_bytes()),
        "min_closed_trades": rule.min_closed_trades,
        "prices_sha256": sha256(close.round(6).to_csv().encode()),
        "engine": f"{ENGINE}/{version(ENGINE)}",
        "companies": sorted(close.columns),
        "prices": {
            "source": close.attrs.get(SOURCES, "unknown"),
            "from": str(close.index[0].date()),
            "to": str(close.index[-1].date()),
            "sessions": len(close),
        },
        "trades": trades.astype(object).where(trades.notna(), None).to_dict("records"),
        "result": asdict(simulate(rule, trades, close)),
    }


def page(receipt: dict[str, Any]) -> str:
    r, p = Performance(**receipt["result"]), receipt["prices"]
    needed = receipt["min_closed_trades"]
    enough = r.closed_trades >= needed
    verdict = (
        f"{r.closed_trades} closed trades."
        if enough
        else f"**Too few trades to judge.** {r.closed_trades} closed, {needed} needed."
    )
    meta = {
        "type": PageType.RUN,
        "title": f"Latest run of {receipt['rule']}",
        "description": f"{r.closed_trades} closed trades. Not financial advice.",
        "resource": f"{p['to']}.json",
        "status": "stable" if enough else "draft",
        "generated": {"by": receipt["engine"]},
    }
    trades = [
        (
            f"[{t['entity']}](/{Folder.ENTITIES}/{t['entity']}.md)",
            t["period"],
            f"{t['value']:+.1%}",
            t["known_at"],
            t["buy"],
            t["sell"] or "still open",
        )
        for t in receipt["trades"]
    ]
    body = [
        f"{verdict} Tests [the rule](/{Folder.RULES}/{receipt['rule']}.md) on "
        f"[these signals](/{Folder.SIGNALS}/{receipt['signal']}.md).",
        okf.table(
            ("", "Rule", "Buy and hold"),
            [
                ("Return", f"{r.total_return:.1%}", f"{r.benchmark_return:.1%}"),
                ("Largest fall", f"{r.max_drawdown:.1%}", f"{r.benchmark_max_drawdown:.1%}"),
            ],
        ),
        f"Prices run from {p['from']} to {p['to']}, {p['sessions']} sessions. Each trade uses only "
        "part of the cash, so the two returns are not on equal risk.",
        "# Trades",
        okf.table(("Company", "Quarter", "Signal", "Known", "Buy", "Sell"), trades),
        "Checked by [the attester](/references/attesters/rule_receipt.py).",
    ]
    return okf.write(meta, "\n\n".join(body))
