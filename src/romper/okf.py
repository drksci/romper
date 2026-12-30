"""Read, write and check Open Knowledge Format v0.3 bundles.

https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
"""

import re
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

RESERVED = {"index.md", "log.md"}
LINK = re.compile(r"\]\(([^)\s]+)\)")
PATH_FIELDS = ("resource", "computation", "superseded_by")


def write(meta: dict[str, Any], body: str) -> str:
    kept = {k: v for k, v in meta.items() if v not in (None, "", [], {})}
    front = yaml.safe_dump(kept, sort_keys=False, allow_unicode=True, width=1000)
    return f"---\n{front}---\n\n{body.strip()}\n"


def parse(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    front, _, body = text[4:].partition("\n---\n")
    meta = yaml.safe_load(front)
    if not isinstance(meta, dict):
        raise ValueError("frontmatter is not a mapping")
    return meta, body


def computation(body: str) -> str:
    """The first fenced block in the Computation section."""
    section = re.search(r"^#+ Computation\s*$(.*?)(?=^# |\Z)", body, re.M | re.S)
    found = re.search(r"^```\w*\n(.*?)^```", section.group(1), re.M | re.S) if section else None
    if not found:
        raise ValueError("no computation")
    return found.group(1)


def index(bundle: Path, folder: Path) -> str:
    """Listing of one directory, taken from the concepts in it."""
    lines = []
    for f in sorted(folder.glob("*.md")):
        if f.name not in RESERVED:
            meta, _ = parse(f.read_text())
            about = f" - {meta['description']}" if meta.get("description") else ""
            lines.append(f"* [{meta.get('title', f.stem)}]({f.name}){about}")
    for d in sorted(p for p in folder.iterdir() if p.is_dir() and any(p.rglob("*.md"))):
        lines.append(f"* [{d.name}]({d.name}/index.md)")
    name = "Contents" if folder == bundle else folder.name
    return f"# {name}\n\n" + "\n".join(lines) + "\n"


def check(bundle: Path) -> list[str]:
    """Problems that would mislead a reader. Stricter than the format, which allows dead links."""
    problems = []
    for f in sorted(bundle.rglob("*.md")):
        where = f.relative_to(bundle)
        try:
            meta, body = parse(f.read_text())
        except (ValueError, yaml.YAMLError) as e:
            problems.append(f"{where}: {e}")
            continue
        if f.name not in RESERVED and not meta.get("type"):
            problems.append(f"{where}: no type")
        fields = [meta.get(k) for k in PATH_FIELDS]
        fields += [(meta.get(k) or {}).get("resource") for k in ("executor", "attester")]
        for target in [*LINK.findall(body), *(t for t in fields if t)]:
            path = unquote(str(target).split("#")[0])
            if not path or re.match(r"[a-z][a-z0-9+.-]*:", path):
                continue
            full = bundle / path[1:] if path.startswith("/") else f.parent / path
            if not full.resolve().is_relative_to(bundle.resolve()) or not full.exists():
                problems.append(f"{where}: broken link {target}")
    return problems
