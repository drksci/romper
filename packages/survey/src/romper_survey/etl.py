"""Build the knowledge bundle from the registry, reports and site plans.

The generated folders are replaced whole on every build, so nothing stale can survive and
no saved state is needed.
"""

import shutil
import subprocess
from pathlib import Path
from typing import Any

import pandas as pd
from romper_core import okf, registry
from romper_core.contracts import (
    COVERAGE,
    EVENTS,
    OPERATING_SURPRISE,
    SITE_ALERTS,
    SURPRISES,
    SURVEY_FOLDERS,
    SYMBOLS,
    Folder,
    PageType,
)
from romper_core.registry import ALWAYS, BEFORE_RECORDS, Entity, Operation

from romper_survey import outcomes, plan, signals, truth
from romper_survey.layout import Layout
from romper_survey.readings import READING

REPO = "https://github.com/drksci/romper/blob"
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
    reading = next((e for e in reversed(shape.evidence) if e.method == READING), None)
    seen = reading.value if reading else {}
    reader = str(seen.get("reader", ""))
    meta: dict[str, Any] = {
        "type": PageType.FEATURE,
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
        "type": PageType.SITE,
        "title": site.name,
        "description": f"{site.commodity.capitalize()} operation ({site.id}).",
        "tags": [site.commodity, site.id.split("/")[0]],
        "generated": MAKER,
        "sources": [{"id": "ownership", "resource": site.source}] if site.source else None,
        "x-romper-id": site.id,
    }
    body = ["# Ownership", "| Entity | Share | From | To |\n|---|---|---|---|"]
    for i in site.interests:
        start = "" if i.start == BEFORE_RECORDS else i.start
        end = "" if i.end == ALWAYS else i.end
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
        "type": PageType.ENTITY,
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
        "type": PageType.SIGNAL,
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


def alert_page(n: int) -> str:
    meta = {
        "type": PageType.SIGNAL,
        "title": "Site alerts",
        "description": "Changes at a site seen from satellites, before they were reported.",
        "resource": f"{SITE_ALERTS.name}.csv",
        "generated": MAKER,
    }
    state = f"{n} rows" if n else "**No method has been run yet.** The rows will be"
    body = f"""{state} in [{SITE_ALERTS.name}.csv]({SITE_ALERTS.name}.csv).

It has the same columns as [operating surprise]({OPERATING_SURPRISE.name}.md), and three more.
There is one row for each owner of the site.

# Schema

| Column | Meaning |
|---|---|
| `value` | `side` times the owner's share |
| `method` | Method that raised the alert |
| `site` | Site it was raised on |
| `step` | Days between looks. 0 means every usable image |
| `side` | 1 for more output, -1 for less |"""
    return okf.write(meta, body)


def outcomes_page(events: int, surprises: pd.DataFrame) -> str:
    meta = {
        "type": PageType.OUTCOMES,
        "title": "Test data",
        "description": "What really happened, used to score methods.",
        "generated": MAKER,
    }
    found = int((surprises.surprise != 0).sum())
    quarters = f"{len(surprises)} quarters, {found} surprises"
    body = f"""The trader scores [site alerts](/signals/{SITE_ALERTS.name}.md) against these.

| Table | Holds |
|---|---|
| [{EVENTS.name}.csv]({EVENTS.name}.csv) | {events} dated starts and stops, for gate 1 |
| [{SURPRISES.name}.csv]({SURPRISES.name}.csv) | {quarters}, for gate 2 |
| [{COVERAGE.name}.csv]({COVERAGE.name}.csv) | When each method was watching each site |

A quarter is listed only if its first report date is known. `freeze` is the last trading day
before that report, and later alerts are not counted. A surprise is a change of 10% or more
from the quarter before."""
    return okf.write(meta, body)


def pages(repo: Path) -> dict[str, str]:
    layout = Layout(repo / "data")
    reg = registry.load(repo / "registry")
    reported = truth.load(layout.quarterly)
    out: dict[str, str] = {}
    for s in reg.sites.values():
        shapes = list(plan.load(layout.data, s.key).current().values())
        commit = last_commit(repo, f"data/plans/{s.key}.geojson") if shapes else ""
        mine = reported[reported.site == s.key].sort_values("quarter")
        rows = [
            {"quarter": r["quarter"], "kt": float(r["ore_milled_kt"]), "source": r["source"]}
            for r in mine.to_dict("records")
        ]
        out[f"{Folder.SITES}/{s.id}.md"] = site_page(
            s, rows, [x.name.split("/")[1] for x in shapes]
        )
        for x in shapes:
            name = x.name.split("/")[1]
            out[f"{Folder.SITES}/{s.id}/features/{name}.md"] = feature_page(s, x, commit)
    for e in reg.entities.values():
        held = [
            (
                s.id,
                f"{i.share:.0%}",
                f"{i.start.replace(BEFORE_RECORDS, 'start')} to {i.end.replace(ALWAYS, 'now')}",
            )
            for s in reg.sites.values()
            for i in s.interests
            if i.entity == e.id
        ]
        out[f"{Folder.ENTITIES}/{e.id}.md"] = entity_page(e, held)
    drift = signals.operating_surprise(reported, reg)
    events = truth.events(layout.events)
    surprises = outcomes.surprises(reported, events)
    alerts = outcomes.owned_alerts(pd.read_csv(layout.alerts), reg)
    symbols = [(e.id, e.eodhd) for e in reg.entities.values() if e.eodhd]
    out |= {
        OPERATING_SURPRISE.path: OPERATING_SURPRISE.text(drift),
        SITE_ALERTS.path: SITE_ALERTS.text(alerts),
        COVERAGE.path: COVERAGE.text(pd.read_csv(layout.coverage)),
        EVENTS.path: EVENTS.text(events),
        SURPRISES.path: SURPRISES.text(surprises),
        SYMBOLS.path: SYMBOLS.text(pd.DataFrame(symbols, columns=list(SYMBOLS.columns))),
        f"{Folder.SIGNALS}/{OPERATING_SURPRISE.name}.md": signal_page(len(drift)),
        f"{Folder.SIGNALS}/{SITE_ALERTS.name}.md": alert_page(len(alerts)),
        f"{Folder.OUTCOMES}/test-data.md": outcomes_page(len(events), surprises),
    }
    return out


def build(repo: Path, out: Path) -> None:
    files = pages(repo)  # everything is made before anything is removed
    source = repo / "knowledge"
    if out.resolve() != source.resolve():
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(source, out)
    for name in SURVEY_FOLDERS:
        shutil.rmtree(out / name, ignore_errors=True)
    for path, text in files.items():
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_text(text)
    okf.reindex(out)
