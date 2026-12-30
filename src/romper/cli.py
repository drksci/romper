"""Command line entry point."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from romper import activity, features, icesat2, ledger, mines, readings, sentinel2, truth
from romper.sites import SITES

FIRST_TEST_SITES = ("karlawinda", "pilgangoora")
FIRST_TEST_END = "2025Q3"


def dam_backtest(data: Path) -> None:
    out = data / "results"
    out.mkdir(exist_ok=True)
    outlines = json.loads((data / "reference" / "dam_outlines.geojson").read_text())
    reported = truth.load(data / "truth" / "quarterly.csv")
    parts = []
    for f in outlines["features"]:
        site = f["properties"]["site"]
        sig = activity.dam_signals(data / "s2" / site, f["geometry"]).assign(site=site)
        df = sig.merge(reported[["site", "quarter", "ore_milled_kt"]], on=["site", "quarter"])
        parts.append(df.dropna())
    rows = pd.concat(parts, ignore_index=True)
    rows = rows[rows.groupby("site").quarter.transform("size") >= 6]
    rows.round(4).to_csv(out / "dam_signals.csv", index=False)
    scores = []
    for signal in ("changed", "wet"):
        for site in ("all", *rows.site.unique()):
            g = rows if site == "all" else rows[rows.site == site]
            rho, p = activity.pooled(g, signal)
            scores.append({"signal": signal, "site": site, "quarters": len(g), "rho": rho, "p": p})
    result = pd.DataFrame(scores).round(4)
    result.to_csv(out / "dam_backtest.csv", index=False)
    print(result.to_string(index=False))
    errors = activity.forecast_errors(rows, "changed")
    errors.round(4).to_csv(out / "dam_forecast.csv", index=False)
    print(errors.groupby("site")[["model", "last_quarter"]].mean().round(3).to_string())
    print(errors[["model", "last_quarter"]].mean().round(3).to_string())


def log_path(data: Path, site: str) -> Path:
    return data / "ledger" / f"{site}.jsonl"


def summary(live: list[ledger.Entry]) -> str:
    belief = ledger.beliefs(live)
    lines = [f"{'feature':24}{'km2':>7}  belief"]
    for name, e in sorted(ledger.outlines(live).items(), key=lambda kv: -kv[1].value["area_km2"]):
        ranked = sorted(belief.get(name, {}).items(), key=lambda kv: -kv[1])[:2]
        text = ", ".join(f"{label} {p:.0%}" for label, p in ranked)
        lines.append(f"{name:24}{e.value['area_km2']:7.2f}  {text}")
    return "\n".join(lines)


def explain(log: ledger.Ledger, feature: str) -> str:
    standing = {e.id for e in log.live()}
    lines = []
    for e in log.entries:
        if e.feature != feature:
            continue
        shown = {k: v for k, v in e.value.items() if k != "geometry"}
        mark = "-" if e.kind == "withdraw" else ("+" if e.id in standing else "x")
        lines.append(
            f"{mark} {e.id} {e.known} {e.kind}/{e.method} {json.dumps(shown)}"
            f"{' supports ' + json.dumps(e.support) if e.support else ''}"
            f"{' from ' + ','.join(e.basis) if e.basis else ''}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="romper")
    p.add_argument("--data", type=Path, default=Path("data"))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("mines", help="refresh Geoscience Australia mine locations")
    sub.add_parser("baseline", help="error of assuming last quarter's throughput")
    sub.add_parser("backtest", help="compare satellite signals with reported tonnages")
    sub.add_parser("dam-backtest", help="run the pre-set dam outline test (decision 3)")
    build = sub.add_parser("build", help="log new evidence for a site")
    build.add_argument("site", choices=SITES)
    show = sub.add_parser("show", help="what each feature is believed to be")
    show.add_argument("site", choices=SITES)
    show.add_argument("--as-of", default="9999", help="use only data available by this date")
    show.add_argument("--revision", type=int, help="replay only the first N log entries")
    why = sub.add_parser("why", help="explain one feature, e.g. karlawinda/001")
    why.add_argument("feature")
    undo = sub.add_parser("withdraw", help="withdraw an entry and all that rests on it")
    undo.add_argument("site", choices=SITES)
    undo.add_argument("entry")
    undo.add_argument("reason")
    s2 = sub.add_parser("sentinel2", help="download clear scenes for one site")
    s2.add_argument("site", choices=SITES)
    s2.add_argument("--start", default="2022-10-01")
    s2.add_argument("--end", default="2025-09-30")
    is2 = sub.add_parser("icesat2", help="count lidar heights over a site on one date")
    is2.add_argument("site", choices=SITES)
    is2.add_argument("date", help="YYYY-MM-DD")
    a = p.parse_args(argv)

    if a.cmd == "mines":
        for status, n in mines.refresh(a.data / "reference").items():
            print(f"{status}: {n}")
    elif a.cmd == "baseline":
        for site, g in truth.load(a.data / "truth" / "quarterly.csv").groupby("site"):
            m = g.ore_milled_kt
            print(f"{site}: {len(m)} quarters, persistence error {truth.persistence_mape(m):.1%}")
    elif a.cmd == "backtest":
        out = a.data / "results"
        out.mkdir(exist_ok=True)
        sigs, scores = [], []
        reported = truth.load(a.data / "truth" / "quarterly.csv")
        # The first test is frozen to the mines and quarters it was published with.
        first = reported.site.isin(FIRST_TEST_SITES) & (reported.quarter <= FIRST_TEST_END)
        for site, g in reported[first].groupby("site"):
            sig, mask = activity.signals(a.data / "s2" / str(site), FIRST_TEST_END)
            print(f"{site}: footprint {mask.sum() * activity.PIXEL_KM2:.1f} km2")
            sigs.append(sig.assign(site=site))
            scores.append(activity.backtest(sig, g).assign(site=site))
        pd.concat(sigs).round(4).to_csv(out / "signals.csv", index=False)
        result = pd.concat(scores).round(3)
        result.to_csv(out / "backtest.csv", index=False)
        print(result.to_string(index=False))
    elif a.cmd == "dam-backtest":
        dam_backtest(a.data)
    elif a.cmd == "build":
        log = ledger.load(log_path(a.data, a.site))
        lidar = a.data / "is2" / f"{a.site}.csv"
        heights = pd.read_csv(lidar) if lidar.exists() else None
        before = len(log.entries)
        folder = a.data / "s2" / a.site
        readings.add(log, readings.load(a.data / "readings" / f"{a.site}.json"), folder)
        features.measure(log, folder, heights)
        ledger.save(log, log_path(a.data, a.site))
        print(f"{a.site}: {len(log.entries) - before} new entries, {len(log.entries)} in all")
    elif a.cmd == "show":
        print(summary(ledger.load(log_path(a.data, a.site)).live(a.as_of, a.revision)))
    elif a.cmd == "why":
        print(explain(ledger.load(log_path(a.data, a.feature.split("/")[0])), a.feature))
    elif a.cmd == "withdraw":
        log = ledger.load(log_path(a.data, a.site))
        before = len(log.live())
        print(log.withdraw(a.entry, a.reason, datetime.now(UTC).date().isoformat()))
        ledger.save(log, log_path(a.data, a.site))
        print(f"{before - len(log.live())} entries no longer stand")
    elif a.cmd == "sentinel2":
        out = a.data / "s2" / a.site
        saved, failed = sentinel2.fetch(SITES[a.site], a.start, a.end, out)
        print(f"{a.site}: {saved} saved, {failed} failed")
        return int(failed > 0)
    else:
        print(f"{a.site} {a.date}: {len(icesat2.heights(SITES[a.site], a.date))} heights")
    return 0
