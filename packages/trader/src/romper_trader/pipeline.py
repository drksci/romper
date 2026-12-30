"""The whole trader: score every method, then test every rule those scores allow."""

import json
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any

from romper_core import okf
from romper_core.contracts import (
    COVERAGE,
    EVENTS,
    SITE_ALERTS,
    SURPRISES,
    SYMBOLS,
    Folder,
    Method,
    PageType,
)

from romper_trader import gates, prices, trade

log = logging.getLogger(__name__)


def _dump(value: dict[str, Any]) -> str:
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def _score_rows(scores: dict[str, gates.Detection]) -> str:
    rows = [
        (
            name,
            d.events,
            d.found,
            f"{d.false_per_year:.2f}" if d.quiet_years else "no quiet time",
            "" if d.delay_days is None else f"{d.delay_days:.0f}",
            "" if d.lead_days is None else f"{d.lead_days:.0f}",
        )
        for name, d in scores.items()
    ]
    head = ("", "Events", "Found", "False alarms a year", "Days late", "Days before the news")
    return okf.table(head, rows)


def gate_page(method: Method, r: gates.Result) -> str:
    state = "Passed gates 1 and 2." if r.passed else "Not passed."
    if r.detected and not r.passed:
        state = "Passed gate 1 only."
    setup = {f"every {s} days" if s else "every image": d for s, d in r.setup.items()}
    body = [f"**{state}**", "# Setup mines", _score_rows(setup)]
    if r.detection:
        unseen = {method.value: r.detection} | ({Method.RAIN.value: r.rain} if r.rain else {})
        body += ["# Scoring mines", _score_rows(unseen)]
    if r.lead:
        usual = "unknown" if r.lead.usual_rate is None else f"{r.lead.usual_rate:.0%}"
        text = f"{r.lead.right} of {r.lead.alerts} alerts called the surprise. Without: {usual}."
        body += ["# Lead on the next report", text]
    meta = {
        "type": PageType.GATE,
        "title": f"Gates for {method}",
        "description": state,
        "resource": f"{method}.json",
        "status": "stable" if r.passed else "draft",
        "generated": {"by": "romper-trader"},
    }
    return okf.write(meta, "\n\n".join(body))


def score_methods(bundle: Path) -> dict[Method, gates.Result]:
    tables = (t.read(bundle) for t in (SITE_ALERTS, COVERAGE, EVENTS, SURPRISES))
    results = gates.run(*tables)
    for method, r in results.items():
        folder = bundle / Folder.GATES
        folder.mkdir(exist_ok=True)
        (folder / f"{method}.json").write_text(_dump({**asdict(r), "passed": r.passed}))
        (folder / f"{method}.md").write_text(gate_page(method, r))
        log.info("%s: gate 1 %s, gate 2 %s", method, r.detected, r.passed)
    if not results:
        log.info("no satellite method has been run yet")
    return results


def try_rules(bundle: Path, results: dict[Method, gates.Result]) -> None:
    symbols = SYMBOLS.read(bundle)
    for path in sorted((bundle / Folder.RULES).glob("*.md")):
        if path.name in okf.RESERVED:
            continue
        rule = trade.load_rule(bundle, path.stem)
        gate = results.get(rule.method) if rule.method else None
        if rule.method and not (gate and gate.passed):
            log.info("%s: waiting for %s to pass gates 1 and 2", rule.name, rule.method)
            continue
        here = symbols[symbols.entity.str.split("/").str[0].isin(rule.exchanges)]
        close = prices.table(dict(zip(here.entity, here.symbol, strict=True)))
        receipt = trade.run(bundle, rule, close, gate.step if gate else None)
        folder = bundle / Folder.RUNS / rule.name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{receipt['prices']['to']}.json").write_text(_dump(receipt))
        (folder / "latest.md").write_text(trade.page(receipt))
        log.info("%s: %s", rule.name, json.dumps(receipt["result"]))


def run(bundle: Path, *, gates_only: bool = False) -> None:
    results = score_methods(bundle)
    if not gates_only:
        try_rules(bundle, results)
    okf.reindex(bundle)
