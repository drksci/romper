"""Command line entry point."""

import argparse
import logging
from pathlib import Path

from romper_core import okf

from romper_trader import pipeline


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="romper-trader", description=__doc__)
    p.add_argument("--bundle", type=Path, default=Path("out/knowledge"))
    p.add_argument("--gates-only", action="store_true", help="skip rules, which need prices")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    pipeline.run(a.bundle, gates_only=a.gates_only)
    return okf.report(a.bundle)
