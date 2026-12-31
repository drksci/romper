"""Command line entry point. Each command is one function."""

import argparse
import json
from argparse import Namespace
from collections.abc import Callable
from pathlib import Path

import pandas as pd
from romper_core import okf
from romper_core.registry import ALWAYS

from romper_survey import (
    alerts,
    backtests,
    etl,
    features,
    icesat2,
    mines,
    plan,
    plant,
    readings,
    sentinel2,
    truth,
)
from romper_survey.layout import Layout
from romper_survey.sites import SITES

Command = Callable[[Namespace, Layout], int]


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


def _mines(_: Namespace, layout: Layout) -> int:
    for status, n in mines.refresh(layout.reference).items():
        print(f"{status}: {n}")
    return 0


def _baseline(_: Namespace, layout: Layout) -> int:
    for site, g in truth.load(layout.quarterly).groupby("site"):
        m = g.ore_milled_kt
        print(f"{site}: {len(m)} quarters, persistence error {truth.persistence_mape(m):.1%}")
    return 0


def _backtest(_: Namespace, layout: Layout) -> int:
    backtests.footprint(layout)
    return 0


def _dam_backtest(_: Namespace, layout: Layout) -> int:
    backtests.dams(layout)
    return 0


def _read(a: Namespace, layout: Layout) -> int:
    site_plan = plan.load(layout.data, a.site)
    readings.add(site_plan, readings.load(a.file), layout.images(a.site))
    plan.save(layout.data, site_plan)
    return 0


def _measure(a: Namespace, layout: Layout) -> int:
    site_plan = plan.load(layout.data, a.site)
    lidar = layout.heights(a.site)
    heights = pd.read_csv(lidar) if lidar.exists() else None
    features.measure(site_plan, layout.images(a.site), heights)
    plan.save(layout.data, site_plan)
    return 0


def _show(a: Namespace, layout: Layout) -> int:
    print(summary(plan.load(layout.data, a.site), a.as_of))
    return 0


def _why(a: Namespace, layout: Layout) -> int:
    print(explain(plan.load(layout.data, a.feature.split("/")[0]), a.feature))
    return 0


def _sentinel2(a: Namespace, layout: Layout) -> int:
    saved, failed = sentinel2.fetch(SITES[a.site], a.start, a.end, layout.images(a.site))
    print(f"{a.site}: {saved} saved, {failed} failed")
    return int(failed > 0)


def _icesat2(a: Namespace, layout: Layout) -> int:
    points, failed = icesat2.fetch(SITES[a.site], a.site, layout.lidar)
    print(f"{a.site}: {points} heights saved, {failed} dates failed")
    return int(failed > 0)


def _alerts(_: Namespace, layout: Layout) -> int:
    alerts.write(layout)
    return 0


def _plant(a: Namespace, layout: Layout) -> int:
    model = plant.load(layout.plants, a.site)
    if not model.inputs:
        print(f"{a.site} has no input ranges yet")
        return 1
    print(f"{'input':16}{'low':>7}{'likely':>8}{'high':>7}  {'unit':15}{'basis':10}note")
    for name, e in model.inputs.items():
        numbers = f"{e.low:7.2f}{e.mode:8.2f}{e.high:7.2f}"
        print(f"{name:16}{numbers}  {e.unit:15}{e.basis:10}{e.note}")
    days = len(plant.quarter_days(a.quarter))
    second = days if a.line2_days is None else a.line2_days
    moved = plant.swings(model, days, second)
    for result, (low, middle, high) in plant.simulate(model, days, second).items():
        print(f"\n{a.quarter} {result}: {middle:.1f}, range {low:.1f} to {high:.1f}")
        for name, by in sorted(moved.items(), key=lambda kv: -abs(kv[1][result])):
            if by[result]:
                print(f"  {name:16}{by[result]:+9.1f} from its low to its high")
    return 0


def _etl(a: Namespace, _: Layout) -> int:
    etl.build(Path(), a.out)
    return okf.report(a.out)


def _check(a: Namespace, _: Layout) -> int:
    return okf.report(a.bundle)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="romper", description="Survey mine sites and publish it.")
    p.add_argument("--data", type=Path, default=Path("data"))
    sub = p.add_subparsers(required=True, metavar="command")

    def add(name: str, run: Command, text: str, *, site: bool = False) -> argparse.ArgumentParser:
        command = sub.add_parser(name, help=text)
        command.set_defaults(run=run)
        if site:
            command.add_argument("site", choices=SITES)
        return command

    add("mines", _mines, "refresh Geoscience Australia mine locations")
    add("baseline", _baseline, "error of assuming last quarter's throughput")
    add("backtest", _backtest, "compare satellite signals with reported tonnages")
    add("dam-backtest", _dam_backtest, "run the pre-set dam outline test (decision 3)")
    read = add("read", _read, "add a reading of the imagery to a site plan", site=True)
    read.add_argument("file", type=Path)
    add("measure", _measure, "add satellite and lidar measurements to a site plan", site=True)
    show = add("show", _show, "what each feature is believed to be", site=True)
    show.add_argument("--as-of", default=ALWAYS, help="use only data available by this date")
    why = add("why", _why, "explain one feature, e.g. karlawinda/tsf")
    why.add_argument("feature")
    images = add("sentinel2", _sentinel2, "download clear scenes for one site", site=True)
    images.add_argument("--start", default="2022-10-01")
    images.add_argument("--end", default="2025-09-30")
    add("icesat2", _icesat2, "download every lidar pass over a site", site=True)
    model = add("plant", _plant, "simulate a plant and show every input's range", site=True)
    model.add_argument("quarter", help="for example 2026Q4")
    model.add_argument("--line2-days", type=int, help="days the second line ran; default all")
    add("alerts", _alerts, "raise alerts from every method's measurements")
    build = add("etl", _etl, "build the knowledge bundle from the registry, reports and plans")
    build.add_argument("--out", type=Path, default=Path("out/knowledge"))
    check = add("check", _check, "check a knowledge bundle")
    check.add_argument("bundle", type=Path)
    return p


def main(argv: list[str] | None = None) -> int:
    a = parser().parse_args(argv)
    run: Command = a.run
    return run(a, Layout(a.data))
