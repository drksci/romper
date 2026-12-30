"""Check that a receipt came from the rule and signals now in this bundle.

Usage: python rule_receipt.py RECEIPT.json BUNDLE. Uses only the standard library.
It does not check prices, which are licensed and not stored.
"""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path


def attest(receipt: dict, bundle: Path) -> dict:
    text = (bundle / "rules" / f"{receipt['rule']}.md").read_text()
    rule = re.search(r"^#+ Computation\s*$.*?^```\w*\n(.*?)^```", text, re.M | re.S)
    if not rule:
        return {"ok": False, "reason": "the rule has no computation"}
    signals = (bundle / "signals" / f"{receipt['signal']}.csv").read_bytes()
    checks = {"rule_sha256": rule.group(1).encode(), "signals_sha256": signals}
    for name, content in checks.items():
        if hashlib.sha256(content).hexdigest() != receipt[name]:
            return {"ok": False, "reason": f"{name} differs from the bundle"}
    rows = {(r["entity"], r["period"]): r for r in csv.DictReader(signals.decode().splitlines())}
    for t in receipt["trades"]:
        row = rows.get((t["entity"], t["period"]))
        if not row or float(row["value"]) != t["value"] or row["known_at"] != t["known_at"]:
            return {"ok": False, "reason": f"no such signal: {t['entity']} {t['period']}"}
        if t["buy"] <= t["known_at"]:
            return {"ok": False, "reason": f"bought before the news: {t['entity']} {t['period']}"}
    return {"ok": True}


if __name__ == "__main__":
    verdict = attest(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
    print(json.dumps(verdict))
    sys.exit(not verdict["ok"])
