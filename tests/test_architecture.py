import ast
from pathlib import Path

PACKAGES = Path(__file__).parents[1] / "packages"
MAY_IMPORT = {"core": set(), "survey": {"romper_core"}, "trader": {"romper_core"}}


def imported(file):
    for node in ast.walk(ast.parse(file.read_text())):
        if isinstance(node, ast.Import):
            yield from (a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module.split(".")[0]


def test_packages_keep_to_their_boundaries():
    """The trader must not reach the code that makes signals, or it could see the future."""
    for name, allowed in MAY_IMPORT.items():
        files = list((PACKAGES / name / "src").rglob("*.py"))
        used = {m for f in files for m in imported(f) if m.startswith("romper")}
        assert files
        assert used <= allowed | {f"romper_{name}"}
