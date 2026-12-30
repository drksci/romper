"""Compare labels read from imagery with lidar heights. Rules are in decision 4."""

import json
from pathlib import Path

from romper import ledger

LOW = {"pit": -999.0, "dump": 5.0, "tailings": 2.0, "works": -5.0, "water": -5.0}
HIGH = {"pit": -5.0, "dump": 999.0, "tailings": 999.0, "works": 5.0, "water": 5.0}

agree = tested = 0
print("| Feature | Read as | Height (m) | Points | Agrees |\n|---|---|---|---|---|")
for path in sorted(Path("data/readings").glob("*.json")):
    reading = json.loads(path.read_text())
    live = ledger.load(Path("data/ledger") / f"{reading['site']}.jsonl").live()
    heights = {e.feature: e.value for e in live if e.method == "height"}
    for f in reading["features"]:
        name = f"{reading['site']}/{f['name']}"
        if name not in heights:
            continue
        h, label = heights[name]["height_m"], f["label"]
        verdict = "not tested"
        if f["state"] not in ("idle", "empty"):
            ok = LOW[label] <= h <= HIGH[label]
            tested, agree = tested + 1, agree + ok
            verdict = "yes" if ok else "**no**"
        print(f"| {name} | {label} | {h:+.1f} | {heights[name]['points']} | {verdict} |")
print(f"\n{agree} of {tested} agree")
