"""Read, write and check Open Knowledge Format v0.3 bundles.

https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md
"""

import re
from collections.abc import Iterable, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any, Final
from urllib.parse import unquote

import yaml

VERSION: Final = "0.3"
INDEX: Final = "index.md"
RESERVED: Final = frozenset({INDEX, "log.md"})
LINK: Final = re.compile(r"\]\(([^)\s]+)\)")
PATH_FIELDS: Final = ("resource", "computation", "superseded_by")
ROOT_META: Final = {
    "okf_version": VERSION,
    "title": "romper",
    "description": "Listed companies, the sites they operate, what satellites show there, and "
    "trading rules tested on it. Not financial advice.",
}


class _Dumper(yaml.SafeDumper):
    """Writes enum members as the plain text they stand for."""


_Dumper.add_multi_representer(StrEnum, lambda dumper, value: dumper.represent_str(value.value))


def write(meta: dict[str, Any], body: str) -> str:
    kept = {k: v for k, v in meta.items() if v not in (None, "", [], {})}
    front = yaml.dump(kept, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=1000)
    return f"---\n{front}---\n\n{body.strip()}\n"


def table(head: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [f"| {' | '.join(head)} |".replace("|  |", "| |"), "|" + "---|" * len(head)]
    return "\n".join([*lines, *(f"| {' | '.join(str(c) for c in row)} |" for row in rows)])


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
        lines.append(f"* [{d.name}]({d.name}/{INDEX})")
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


def reindex(bundle: Path) -> None:
    """Rewrite the listing in every folder that holds pages."""
    folders = [d for d in [bundle, *bundle.rglob("*")] if d.is_dir() and any(d.rglob("*.md"))]
    for d in sorted(folders, key=lambda p: -len(p.parts)):
        file, text = d / INDEX, index(bundle, d)
        if d == bundle:
            old = parse(file.read_text())[0] if file.exists() else {}
            text = write({**ROOT_META, **old}, text)
        file.write_text(text)


def report(bundle: Path) -> int:
    """Print any problems and return a process exit code."""
    problems = check(bundle)
    print("\n".join(problems) or f"{bundle}: {len(list(bundle.rglob('*.md')))} pages, no problems")
    return int(bool(problems))
