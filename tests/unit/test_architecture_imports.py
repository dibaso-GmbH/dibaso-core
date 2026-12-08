"""Only apps/*/main.py may import dibaso_examples; framework libs and other app modules get it injected (AGENTS.md, .importlinter)."""

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_IMPORT_RE = re.compile(r"^\s*(?:from|import)\s+dibaso_examples\b", re.MULTILINE)
DOCSTRING_RE = re.compile(r'"""[\s\S]*?"""')


@pytest.mark.parametrize(
    "patterns", [("libs/*/src/*/**/*.py",), ("apps/*/src/*/**/*.py", "apps/*/alembic/*.py")]
)
def test_only_app_main_modules_import_examples(patterns: tuple[str, ...]) -> None:
    offenders = [
        str(py.relative_to(REPO_ROOT))
        for pattern in patterns
        for py in REPO_ROOT.glob(pattern)
        if "dibaso_examples" not in py.parts
        and not (py.name == "main.py" and py.parent.parent.name == "src")
        and FORBIDDEN_IMPORT_RE.search(DOCSTRING_RE.sub("", py.read_text(encoding="utf-8")))
    ]
    assert offenders == []
