"""Compare labels read from imagery with lidar heights. Rules are in decision 4."""

from pathlib import Path

from romper_survey import plan

LOW = {"pit": -999.0, "dump": 5.0, "tailings": 2.0, "works": -5.0, "water": -5.0}
HIGH = {"pit": -5.0, "dump": 999.0, "tailings": 999.0, "works": 5.0, "water": 5.0}

agree = tested = 0
print("| Feature | Read as | Height (m) | Points | Agrees |\n|---|---|---|---|---|")
for path in sorted(Path("data/plans").glob("*.geojson")):
    for name, shape in plan.loads(path.read_text()).current().items():
        seen = {e.method: e for e in shape.evidence}
        if "height" not in seen:
            continue
        read, height = seen["reading"], seen["height"].value
        label, h = max(read.support, key=lambda k: read.support[k]), height["height_m"]
        verdict = "not tested"
        if read.value["state"] not in ("idle", "empty"):
            ok = LOW[label] <= h <= HIGH[label]
            tested, agree = tested + 1, agree + ok
            verdict = "yes" if ok else "**no**"
        print(f"| {name} | {label} | {h:+.1f} | {height['points']} | {verdict} |")
print(f"\n{agree} of {tested} agree")
