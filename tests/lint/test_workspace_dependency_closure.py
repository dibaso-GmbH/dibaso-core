"""Every import a service can execute must be in that service's install closure.

Service images install ONE package's closure (``uv sync --frozen --package
<service>``), while the host ``.venv`` installs the whole workspace. An import
that is not declared somewhere in the closure therefore passes every host test
and crashes (or silently degrades) only in the container.

This happened repeatedly: ``dibaso_rust`` (LESSONS_LEARNED 2026-05-29),
then ``sqlglot`` (core-api crash), ``dibaso_composition`` (job-worker crash),
and ``jsonschema`` (agent tool schema validation silently fell back to a
top-level type check). See LESSONS_LEARNED 2026-11-23.

The check reads ``uv.lock`` (no Docker, no network). For each service under
``apps/`` it walks the locked dependency closure, collects every import in the
closure's workspace packages, and fails if an import resolves to a
distribution / workspace package outside that closure.

If an import is deliberately optional (lazy + guarded, test-only, or would
create a dependency cycle), add it to ``_ALLOWED`` with the reason.
"""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from importlib.metadata import packages_distributions
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

# (importing file relative to repo, imported top-level module) -> reason
_ALLOWED: dict[tuple[str, str], str] = {
    (
        "libs/dibaso_workflows/src/dibaso_workflows/testing.py",
        "pytest",
    ): "pytest fixture module; only imported by test suites",
    (
        "libs/dibaso_examples/src/dibaso_examples/__init__.py",
        "dibaso_composition",
    ): "function-level import; dibaso_composition depends on dibaso_examples (cycle)",
    (
        "apps/agent_api/src/agent_api/ai_runtime_demo.py",
        "dibaso_testkit",
    ): "opt-in DIBASO_AI_DEMO_MOCK path; guarded, raises AI_DEMO_TESTKIT_MISSING",
    (
        "libs/dibaso_composition/src/dibaso_composition/activator.py",
        "dibaso_query_introspection",
    ): "DIBASO_AUTO_COMPILE_CATALOG-gated and wrapped in try/except",
}


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _load():
    lock = tomllib.loads((REPO / "uv.lock").read_text())
    packages = {_norm(p["name"]): p for p in lock["package"]}
    members = tomllib.loads((REPO / "pyproject.toml").read_text())["tool"]["uv"]["workspace"][
        "members"
    ]
    member_dirs: dict[str, Path] = {}
    for m in members:
        pp = tomllib.loads((REPO / m / "pyproject.toml").read_text())
        member_dirs[_norm(pp["project"]["name"])] = REPO / m
    return packages, member_dirs


def _closure(name: str, packages: dict, seen: set[str] | None = None) -> set[str]:
    seen = set() if seen is None else seen
    n = _norm(name)
    if n in seen or n not in packages:
        return seen
    seen.add(n)
    for dep in packages[n].get("dependencies", []):
        _closure(dep["name"], packages, seen)
    return seen


def _top_level_owner(member_dirs: dict[str, Path]) -> dict[str, str]:
    owner = {"dibaso_rust": "dibaso-rust-bindings"}
    for pkg, d in member_dirs.items():
        src = d / "src"
        if not src.exists():
            continue
        for child in src.iterdir():
            if (
                child.is_dir()
                and child.name != "__pycache__"
                and not child.name.endswith(".egg-info")
            ):
                owner[child.name] = pkg
    return owner


def _imports(pkg_dir: Path):
    src = pkg_dir / "src" if (pkg_dir / "src").exists() else pkg_dir
    for f in src.rglob("*.py"):
        if "tests" in f.relative_to(src).parts:
            continue
        try:
            tree = ast.parse(f.read_text())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module]
            else:
                continue
            for mod in mods:
                yield f, mod.split(".")[0]


def test_service_import_closures_are_declared():
    packages, member_dirs = _load()
    owner = _top_level_owner(member_dirs)
    dist_of = packages_distributions()
    services = sorted(
        pkg for pkg, d in member_dirs.items() if d.relative_to(REPO).parts[0] == "apps"
    )
    assert services, "no services found under apps/"

    problems: set[str] = set()
    for service in services:
        closure = _closure(service, packages)
        for pkg in closure & member_dirs.keys():
            for f, top in _imports(member_dirs[pkg]):
                if top in sys.stdlib_module_names or top == "__future__":
                    continue
                rel = str(f.relative_to(REPO))
                if (rel, top) in _ALLOWED:
                    continue
                if top in owner:
                    needed = {owner[top]}
                else:
                    needed = {_norm(d) for d in dist_of.get(top, [top])}
                if not needed & closure:
                    problems.add(
                        f"{service}: `import {top}` in {rel} is not in the service's "
                        f"uv.lock closure (declare one of {sorted(needed)} in the "
                        f"importing package's pyproject.toml, then `uv lock`)"
                    )
    assert not problems, "\n" + "\n".join(sorted(problems))


def test_allowlist_entries_still_exist():
    """Keep _ALLOWED honest: drop entries whose import no longer exists."""
    stale = []
    for rel, top in _ALLOWED:
        path = REPO / rel
        if not path.exists() or top not in {t for _, t in _imports_of_file(path)}:
            stale.append((rel, top))
    assert not stale, f"stale _ALLOWED entries: {stale}"


def _imports_of_file(path: Path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield path, a.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield path, node.module.split(".")[0]


@pytest.mark.parametrize(
    "package",
    ["dibaso-query-contracts", "dibaso-query-catalog", "dibaso-query-introspection"],
)
def test_package_declares_its_own_imports(package: str):
    packages, member_dirs = _load()
    owner = _top_level_owner(member_dirs)
    dist_of = packages_distributions()
    declared = {package} | {_norm(d["name"]) for d in packages[package].get("dependencies", [])}
    undeclared = {
        top
        for _, top in _imports(member_dirs[package])
        if top not in sys.stdlib_module_names
        and not ({owner[top]} if top in owner else {_norm(d) for d in dist_of.get(top, [top])})
        & declared
    }
    assert not undeclared, f"{package} imports undeclared {sorted(undeclared)}"
