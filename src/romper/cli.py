"""Command line entry point."""

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd

from romper import (
    activity,
    eodhd,
    etl,
    features,
    icesat2,
    mines,
    okf,
    plan,
    readings,
    registry,
    sentinel2,
    trade,
    truth,
)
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


def summary(site: plan.Plan, as_of: str) -> str:
    lines = [f"{'feature':28}{'km2':>7}  belief"]
    for name, shape in sorted(site.current(as_of).items(), key=lambda kv: -kv[1].area_km2):
        ranked = sorted(shape.odds(as_of).items(), key=lambda kv: -kv[1])[:2]
        text = ", ".join(f"{label} {p:.0%}" for label, p in ranked)
        lines.append(f"{name:28}{shape.area_km2:7.2f}  {text}")
    return "\n".join(lines)


def explain(site: plan.Plan, name: str) -> str:
    lines = []
    for shape in (s for s in site.shapes if s.name == name):
        lines.append(f"{shape.id} {shape.area_km2} km2, replaces {shape.replaces or 'nothing'}")
        for e in shape.evidence:
            lines.append(
                f"  {e.known} {e.method:9}{json.dumps(e.value)} -> {json.dumps(e.support)}"
            )
    return "\n".join(lines) or f"no feature called {name}"


def prepare(out: Path) -> None:
    """Copy the hand-written parts in when building somewhere other than the real bundle."""
    source = Path("knowledge")
    if out.resolve() != source.resolve():
        for part in ("rules", "references"):
            shutil.copytree(source / part, out / part, dirs_exist_ok=True)


def report(bundle: Path) -> int:
    problems = okf.check(bundle)
    print("\n".join(problems) or f"{bundle}: {len(list(bundle.rglob('*.md')))} pages, no problems")
    return int(bool(problems))


def run_trade(bundle: Path, name: str) -> None:
    entities = registry.load(Path("registry")).entities.values()
    exchanges = trade.load_rule(bundle, name)[0]["exchanges"]
    listed = [e for e in entities if e.eodhd and e.id.split("/")[0] in exchanges]
    series = {e.id: eodhd.closes(str(e.eodhd), "2015-01-01") for e in listed}
    receipt = trade.run(bundle, name, pd.DataFrame(series).ffill().dropna())
    folder = bundle / "runs" / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "receipt.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
    (folder / "latest.md").write_text(trade.page(receipt))
    etl.reindex(bundle)
    print(json.dumps(receipt["result"]))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="romper")
    p.add_argument("--data", type=Path, default=Path("data"))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("mines", help="refresh Geoscience Australia mine locations")
    sub.add_parser("baseline", help="error of assuming last quarter's throughput")
    sub.add_parser("backtest", help="compare satellite signals with reported tonnages")
    sub.add_parser("dam-backtest", help="run the pre-set dam outline test (decision 3)")
    read = sub.add_parser("read", help="add a reading of the imagery to a site plan")
    read.add_argument("site", choices=SITES)
    read.add_argument("file", type=Path)
    measure = sub.add_parser("measure", help="add satellite and lidar measurements to a site plan")
    measure.add_argument("site", choices=SITES)
    show = sub.add_parser("show", help="what each feature is believed to be")
    show.add_argument("site", choices=SITES)
    show.add_argument("--as-of", default="9999", help="use only data available by this date")
    why = sub.add_parser("why", help="explain one feature, e.g. karlawinda/tsf")
    why.add_argument("feature")
    for name, text in (
        ("etl", "rebuild the knowledge bundle from the registry, reports and site plans"),
        ("trade", "test a trading rule and write its receipt"),
    ):
        job = sub.add_parser(name, help=text)
        job.add_argument("--out", type=Path, default=Path("out/knowledge"))
        if name == "trade":
            job.add_argument("rule")
    check = sub.add_parser("check", help="check a knowledge bundle")
    check.add_argument("bundle", type=Path)
    s2 = sub.add_parser("sentinel2", help="download clear scenes for one site")
    s2.add_argument("site", choices=SITES)
    s2.add_argument("--start", default="2022-10-01")
    s2.add_argument("--end", default="2025-09-30")
    is2 = sub.add_parser("icesat2", help="download every lidar pass over a site")
    is2.add_argument("site", choices=SITES)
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
    elif a.cmd == "read":
        site_plan = plan.load(a.data, a.site)
        readings.add(site_plan, readings.load(a.file), a.data / "s2" / a.site)
        plan.save(a.data, site_plan)
    elif a.cmd == "measure":
        site_plan = plan.load(a.data, a.site)
        lidar = a.data / "is2" / f"{a.site}.csv"
        heights = pd.read_csv(lidar) if lidar.exists() else None
        features.measure(site_plan, a.data / "s2" / a.site, heights)
        plan.save(a.data, site_plan)
    elif a.cmd == "show":
        print(summary(plan.load(a.data, a.site), a.as_of))
    elif a.cmd == "why":
        print(explain(plan.load(a.data, a.feature.split("/")[0]), a.feature))
    elif a.cmd == "etl":
        prepare(a.out)
        etl.build(Path("."), a.out, Path("out/state") / a.out.name)
        return report(a.out)
    elif a.cmd == "trade":
        run_trade(a.out, a.rule)
        return report(a.out)
    elif a.cmd == "check":
        return report(a.bundle)
    elif a.cmd == "sentinel2":
        out = a.data / "s2" / a.site
        saved, failed = sentinel2.fetch(SITES[a.site], a.start, a.end, out)
        print(f"{a.site}: {saved} saved, {failed} failed")
        return int(failed > 0)
    else:
        points, failed = icesat2.fetch(SITES[a.site], a.site, a.data / "is2")
        print(f"{a.site}: {points} heights saved, {failed} dates failed")
        return int(failed > 0)
    return 0
