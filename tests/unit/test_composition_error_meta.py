"""Every literal AppError in dibaso_composition passes the meta keys its en and de templates name."""

import ast
import json
import string
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOGS = REPO_ROOT / "libs" / "dibaso_common" / "src" / "dibaso_common" / "error_messages"
SOURCES = sorted((REPO_ROOT / "libs" / "dibaso_composition" / "src").rglob("*.py"))


def _calls() -> list[tuple[str, str, set[str]]]:
    calls = []
    for path in SOURCES:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (
                isinstance(node, ast.Call)
                and getattr(node.func, "id", None) == "AppError"
                and node.args
                and isinstance(node.args[0], ast.Constant)
            ):
                continue
            meta = next((kw.value for kw in node.keywords if kw.arg == "meta"), ast.Dict())
            if isinstance(meta, ast.Dict) and all(isinstance(k, ast.Constant) for k in meta.keys):
                where = f"{path.relative_to(REPO_ROOT)}:{node.lineno}"
                calls.append((where, node.args[0].value, {k.value for k in meta.keys}))
    return calls


@pytest.mark.parametrize("locale", ["en", "de"])
def test_literal_meta_fills_every_template_placeholder(locale: str) -> None:
    templates = json.loads((CATALOGS / f"{locale}.json").read_text(encoding="utf-8"))
    missing = [
        (where, code, sorted(names - keys))
        for where, code, keys in _calls()
        if (names := {n for _, n, _, _ in string.Formatter().parse(templates[code]) if n}) - keys
    ]
    assert not missing
