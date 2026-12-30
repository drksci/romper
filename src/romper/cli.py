"""Command line entry point."""

import argparse
from pathlib import Path

import pandas as pd

from romper import activity, icesat2, mines, sentinel2, truth
from romper.sites import SITES


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="romper")
    p.add_argument("--data", type=Path, default=Path("data"))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("mines", help="refresh Geoscience Australia mine locations")
    sub.add_parser("baseline", help="error of assuming last quarter's throughput")
    sub.add_parser("backtest", help="compare satellite signals with reported tonnages")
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
        for site, g in truth.load(a.data / "truth" / "quarterly.csv").groupby("site"):
            sig, mask = activity.signals(a.data / "s2" / str(site))
            print(f"{site}: footprint {mask.sum() * activity.PIXEL_KM2:.1f} km2")
            sigs.append(sig.assign(site=site))
            scores.append(activity.backtest(sig, g).assign(site=site))
        pd.concat(sigs).round(4).to_csv(out / "signals.csv", index=False)
        result = pd.concat(scores).round(3)
        result.to_csv(out / "backtest.csv", index=False)
        print(result.to_string(index=False))
    elif a.cmd == "sentinel2":
        out = a.data / "s2" / a.site
        saved, failed = sentinel2.fetch(SITES[a.site], a.start, a.end, out)
        print(f"{a.site}: {saved} saved, {failed} failed")
        return int(failed > 0)
    else:
        print(f"{a.site} {a.date}: {len(icesat2.heights(SITES[a.site], a.date))} heights")
    return 0
