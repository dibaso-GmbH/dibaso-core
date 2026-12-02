"""Plan 100 P7: architectural import boundary.

The framework packages (``dibaso_common``, ``dibaso_ui_runtime``) must
NEVER import any extension package (``dibaso_examples``, anything under
``examples/``). The composition root (``apps/core_api``) is allowed to
import extensions only as part of explicit wiring; that boundary is
audited in plan 100 P1 and is tracked separately.

If this test fails, an extension dependency has leaked into framework
code and must be removed (typically by injecting via the registry/
composition root instead of importing directly).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

# Packages that MUST stay extension-free.
FRAMEWORK_PACKAGES = (
    REPO_ROOT / "libs" / "dibaso_common" / "src" / "dibaso_common",
    REPO_ROOT / "libs" / "dibaso_ui_runtime" / "src" / "dibaso_ui_runtime",
)

FORBIDDEN_IMPORT_RE = re.compile(
    r"^\s*(?:from|import)\s+(dibaso_examples|examples\.)",
    re.MULTILINE,
)

# String-literal exemptions (docstring usage examples, etc.).
DOCSTRING_RE = re.compile(r'"""[\s\S]*?"""', re.MULTILINE)


def _scan_for_imports(path: Path) -> list[str]:
    src = path.read_text(encoding="utf-8")
    # Strip docstrings so usage-example imports do not count.
    src_no_doc = DOCSTRING_RE.sub("", src)
    return [m.group(0).strip() for m in FORBIDDEN_IMPORT_RE.finditer(src_no_doc)]


@pytest.mark.parametrize("pkg", FRAMEWORK_PACKAGES, ids=lambda p: p.name)
def test_framework_package_has_no_extension_imports(pkg: Path) -> None:
    assert pkg.is_dir(), f"missing package dir: {pkg}"
    offenders: list[str] = []
    for py in pkg.rglob("*.py"):
        for hit in _scan_for_imports(py):
            offenders.append(f"{py.relative_to(REPO_ROOT)}: {hit}")
    assert not offenders, (
        "Framework package leaks an extension dependency. Move the call to "
        "the composition root (apps/core_api) or invert via the registry:\n  "
        + "\n  ".join(offenders)
    )
