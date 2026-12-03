"""Plan 165 G0 — authoring code must not call raw LLM provider SDKs.

All LLM calls in the agent authoring flow MUST go through
``dibaso_ai_runtime.AIRuntimeService``. Raw ``httpx`` / ``openai`` / provider
SDK usage anywhere under an authoring surface is forbidden, so a buggy or
malicious authoring agent cannot bypass the runtime's budget, schema, and
egress controls.

The scan covers the composition authoring package and any module/dir named
``authoring`` under apps/ and libs/.
"""

from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# Modules whose import (or import-from) is forbidden in authoring code.
FORBIDDEN_TOP_LEVEL = {"httpx", "openai", "anthropic", "requests", "aiohttp"}

# Directories that constitute the "authoring surface".
AUTHORING_GLOBS = (
    "libs/dibaso_composition/src/dibaso_composition/authoring/**/*.py",
    "apps/*/src/**/authoring/**/*.py",
    "libs/*/src/**/authoring/**/*.py",
)


def _authoring_files() -> list[Path]:
    seen: set[Path] = set()
    for pattern in AUTHORING_GLOBS:
        for p in REPO_ROOT.glob(pattern):
            if p.is_file() and "__pycache__" not in p.parts:
                seen.add(p)
    return sorted(seen)


def _forbidden_imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text("utf-8"))
    bad: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in FORBIDDEN_TOP_LEVEL:
                    bad.append(f"import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            top = (node.module or "").split(".")[0]
            if top in FORBIDDEN_TOP_LEVEL:
                bad.append(f"from {node.module} import ...")
    return bad


def test_authoring_surface_exists() -> None:
    # Guards against the scan silently covering nothing if the package moves.
    assert _authoring_files(), "no authoring modules found to scan"


def test_no_raw_provider_sdk_in_authoring_code() -> None:
    offenders: dict[str, list[str]] = {}
    for path in _authoring_files():
        bad = _forbidden_imports(path)
        if bad:
            offenders[str(path.relative_to(REPO_ROOT))] = bad
    assert not offenders, (
        "raw LLM provider SDK / network imports are forbidden in authoring "
        f"code; route LLM calls through dibaso_ai_runtime.AIRuntimeService: {offenders}"
    )


def test_detects_a_planted_violation(tmp_path: Path) -> None:
    # Sanity: the AST scanner actually catches a forbidden import.
    bad = tmp_path / "evil.py"
    bad.write_text("import httpx\nfrom openai import OpenAI\n")
    found = _forbidden_imports(bad)
    assert "import httpx" in found
    assert any("openai" in f for f in found)
