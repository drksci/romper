"""Build the knowledge bundle from the registry, reports and site plans.

The generated folders are replaced whole on every build, so nothing stale can survive and
no saved state is needed.
"""

import shutil
import subprocess
from pathlib import Path
from typing import Any

from romper_core import okf, registry
from romper_core.registry import Entity, Operation

from romper_survey import plan, signals, truth

REPO = "https://github.com/drksci/romper/blob"
GENERATED = ("sites", "entities", "signals")
MAKER = {"by": "romper/etl-1"}
ASSUMPTIONS = (
    "Weights given to each kind of evidence are judgements, not calibrated.",
    "Lidar heights are measured from a 2011-2015 surface, so older features can read as flat.",
)


def last_commit(repo: Path, file: str) -> str:
    """Commit that last changed a file, so links keep pointing at what was described."""
    command = ["git", "-C", str(repo), "log", "-1", "--format=%H", "--", file]
    done = subprocess.run(command, capture_output=True, text=True, check=True)  # noqa: S603
    return done.stdout.strip() or "main"


def feature_page(site: Operation, shape: plan.Shape, commit: str) -> str:
    """What one feature is believed to be, with the evidence and reasoning behind it."""
    odds = shape.odds()
    label = max(odds, key=lambda k: odds[k])
    reading = next((e for e in reversed(shape.evidence) if e.method == "reading"), None)
    seen = reading.value if reading else {}
    reader = str(seen.get("reader", ""))
    meta: dict[str, Any] = {
        "type": "Site Feature",
        "title": f"{site.name}: {shape.name.split('/')[1]}",
        "description": f"Believed to be {label} ({odds[label]:.0%}), {shape.area_km2} km2.",
        "resource": f"{REPO}/{commit}/data/plans/{site.key}.geojson",
        "tags": [label, site.commodity],
        "status": "draft",
        "generated": MAKER,
        "x-romper-feature": shape.id,
        "x-romper-odds": {k: round(v, 3) for k, v in odds.items()},
    }
    if reader:
        by, _, how = reader.partition(", ")
        meta["x-romper-inference"] = {"model": by, "how": how, "images": seen["quarters"]}
    body = [
        f"Part of [{site.name}](../../{site.key}.md). Outline `{shape.id}` in the survey plan.",
        "# Conclusion",
        f"**{label.capitalize()}, {odds[label]:.0%}.** The percentage is not calibrated.",
        "# Reasoning",
        str(seen.get("why", "No reading recorded.")),
        "# Evidence",
        "| Known from | Method | Found | Supports (log weight) |\n|---|---|---|---|",
    ]
    hidden = {"why", "reader", "quarters"}
    for e in shape.evidence:
        found = ", ".join(f"{k} {v}" for k, v in e.value.items() if k not in hidden)
        support = ", ".join(f"{k} {v:+.1f}" for k, v in e.support.items()) or "nothing"
        body[-1] += f"\n| {e.known} | {e.method} | {found} | {support} |"
    body += ["# Assumptions", "\n".join(f"- {a}" for a in ASSUMPTIONS)]
    if reader:
        body += ["# Inference", f"Read by {reader}. Tokens and cost were not recorded."]
    return okf.write(meta, "\n\n".join(body))


def site_page(site: Operation, rows: list[dict[str, Any]], features: list[str]) -> str:
    meta = {
        "type": "Operating Site",
        "title": site.name,
        "description": f"{site.commodity.capitalize()} operation ({site.id}).",
        "tags": [site.commodity, site.id.split("/")[0]],
        "generated": MAKER,
        "sources": [{"id": "ownership", "resource": site.source}] if site.source else None,
        "x-romper-id": site.id,
    }
    body = ["# Ownership", "| Entity | Share | From | To |\n|---|---|---|---|"]
    for i in site.interests:
        start = "" if i.start == "0000" else i.start
        end = "" if i.end == "9999" else i.end
        body[-1] += f"\n| [{i.entity}](/entities/{i.entity}.md) | {i.share:.0%} | {start} | {end} |"
    if site.note:
        body.append(site.note + ("[^ownership]" if site.source else ""))
    if rows:
        body += [
            "# Reported production",
            "| Quarter | Ore milled (kt) | Published | Source |\n|---|---|---|---|",
        ]
        for r in rows:
            day = signals.published(r["source"]) or "not confirmed"
            body[-1] += f"\n| {r['quarter']} | {r['kt']:,.0f} | {day} | [report]({r['source']}) |"
        body.append("Published is the date of the report the figure was copied from.")
    if features:
        links = [f"- [{f}]({site.key}/features/{f}.md)" for f in features]
        body += ["# Mapped features", "\n".join(links)]
    if site.source:
        body.append("[^ownership]: Ownership change")
    return okf.write(meta, "\n\n".join(body))


def entity_page(entity: Entity, held: list[tuple[str, str, str]]) -> str:
    mic, ticker = entity.id.split("/")
    meta = {
        "type": "Listed Entity",
        "title": entity.name,
        "description": f"{mic.upper()}:{ticker.upper()}.",
        "tags": [mic, ticker],
        "generated": MAKER,
        "x-romper-id": entity.id,
    }
    body = [entity.note] if entity.note else []
    body += ["# Operations", "| Site | Share | Period |\n|---|---|---|"]
    for site, share, period in held:
        body[-1] += f"\n| [{site}](/sites/{site}.md) | {share} | {period} |"
    return okf.write(meta, "\n\n".join(body))


def signal_page(n: int) -> str:
    meta = {
        "type": "Signal",
        "title": "Operating surprise",
        "description": "Change in attributable ore milled from the quarter before.",
        "resource": "operating-surprise.csv",
        "generated": MAKER,
    }
    body = f"""{n} rows in [operating-surprise.csv](operating-surprise.csv).

# Schema

| Column | Meaning |
|---|---|
| `known_at` | Day the figure could first have been used. It can be late but never early |
| `entity` | Listed company, as in [entities](/entities/index.md) |
| `period` | Quarter the figure describes |
| `value` | Change from the quarter before, 0.05 is 5% |
| `method` | How the value was made |
| `source` | Report the figure came from |

Every signal uses these columns, whether it comes from reports, imagery or lidar. Quarters
whose publication date is not confirmed are left out."""
    return okf.write(meta, body)


def pages(repo: Path) -> dict[str, str]:
    reg = registry.load(repo / "registry")
    reported = truth.load(repo / "data" / "truth" / "quarterly.csv")
    out: dict[str, str] = {}
    for s in reg.sites.values():
        shapes = list(plan.load(repo / "data", s.key).current().values())
        commit = last_commit(repo, f"data/plans/{s.key}.geojson") if shapes else ""
        mine = reported[reported.site == s.key].sort_values("quarter")
        rows = [
            {"quarter": r["quarter"], "kt": float(r["ore_milled_kt"]), "source": r["source"]}
            for r in mine.to_dict("records")
        ]
        out[f"sites/{s.id}.md"] = site_page(s, rows, [x.name.split("/")[1] for x in shapes])
        for x in shapes:
            name = x.name.split("/")[1]
            out[f"sites/{s.id}/features/{name}.md"] = feature_page(s, x, commit)
    for e in reg.entities.values():
        held = [
            (
                s.id,
                f"{i.share:.0%}",
                f"{i.start.replace('0000', 'start')} to {i.end.replace('9999', 'now')}",
            )
            for s in reg.sites.values()
            for i in s.interests
            if i.entity == e.id
        ]
        out[f"entities/{e.id}.md"] = entity_page(e, held)
    table = signals.operating_surprise(reported, reg)
    out["signals/operating-surprise.csv"] = table.to_csv(index=False)
    out["signals/operating-surprise.md"] = signal_page(len(table))
    return out


def build(repo: Path, out: Path) -> None:
    files = pages(repo)  # everything is made before anything is removed
    source = repo / "knowledge"
    if out.resolve() != source.resolve():
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(source, out)
    for name in GENERATED:
        shutil.rmtree(out / name, ignore_errors=True)
    for path, text in files.items():
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_text(text)
    reindex(out)


def reindex(out: Path) -> None:
    folders = [d for d in [out, *out.rglob("*")] if d.is_dir() and any(d.rglob("*.md"))]
    for d in sorted(folders, key=lambda p: -len(p.parts)):
        text = okf.index(out, d)
        if d == out:
            meta = {
                "okf_version": "0.3",
                "title": "romper",
                "description": "Listed companies, the sites they operate, what satellites show "
                "there, and trading rules tested on it. Not financial advice.",
            }
            old = okf.parse((d / "index.md").read_text())[0] if (d / "index.md").exists() else {}
            text = okf.write({**meta, **old}, text)
        (d / "index.md").write_text(text)
