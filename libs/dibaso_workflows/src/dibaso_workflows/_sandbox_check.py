"""Static deterministic-zone sandbox check.

Enforces the Temporal-philosophy ``sandbox_determinism_rules`` import as a
*static* check rather than a runtime sandbox: the named files (see
:data:`DETERMINISTIC_ZONE_FILES`) MUST NOT import or call any source of
non-determinism. The check is plain AST scanning and ships as both a
public helper (:func:`scan_deterministic_zone`) and a test
(``tests/unit/test_runtime_deterministic_zone_lint.py``) so violations
fail CI.

See ``_devel/130_native_vs_temporal.yaml`` ->
``N10_native_sandbox_visibility_and_time_skipping``.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

# Modules whose import is forbidden inside the deterministic zone.
FORBIDDEN_IMPORTS: frozenset[str] = frozenset(
    {
        "random",
        "httpx",
        "requests",
        "socket",
        "urllib",
        "urllib.request",
        "urllib.parse",
        "asyncpg",
        "psycopg",
        "psycopg2",
    }
)

# Attribute / call chains that are forbidden inside the deterministic zone.
# Each entry is a dotted suffix that must not appear as an Attribute chain.
FORBIDDEN_CALL_SUFFIXES: tuple[tuple[str, ...], ...] = (
    ("datetime", "now"),
    ("datetime", "utcnow"),
    ("time", "time"),
    ("time", "monotonic"),
    ("time", "perf_counter"),
    ("uuid", "uuid4"),
    ("uuid", "uuid1"),
    ("os", "urandom"),
)

# Builtin functions whose use is forbidden in the deterministic zone.
FORBIDDEN_BUILTINS: frozenset[str] = frozenset({"open", "input"})


def _zone_files() -> tuple[Path, ...]:
    """Return absolute paths of files in the deterministic zone.

    The zone is the *pure interpreter*: runtime, compiler, replayer, and the
    engine-neutral contract module. The scheduler boundary (``scheduler.py``
    and ``apps/job_worker/.../workflow_jobs.py``) is intentionally *outside*
    the zone — it is the single place allowed to read wall clock and random,
    and it persists the chosen timestamps before they reach interpreter code.
    See ``temporal_ideas_imported_to_native.workflow_vs_activity_separation``
    in ``_devel/130_native_vs_temporal.yaml``.
    """
    here = Path(__file__).resolve().parent
    return (
        here / "runtime.py",
        here / "compiler.py",
        here / "replayer.py",
        here / "contracts" / "engine.py",
    )


DETERMINISTIC_ZONE_FILES: tuple[Path, ...] = _zone_files()


@dataclass(frozen=True, slots=True)
class SandboxViolation:
    path: Path
    line: int
    col: int
    rule: str
    detail: str

    def format(self) -> str:
        rel = self.path.name
        return f"{rel}:{self.line}:{self.col}: {self.rule} -- {self.detail}"


def scan_file(path: Path) -> list[SandboxViolation]:
    """Scan a single file for deterministic-zone violations.

    Fast path: delegates to the Rust regex-based scanner when available.
    The Rust path covers all rules exposed at module level — the Python
    AST path remains the source of truth and is used both as a fallback
    and as the parity oracle in tests.
    """
    if not path.exists():
        return []
    source = path.read_text(encoding="utf-8")
    try:
        import dibaso_rust  # type: ignore[import-not-found]

        raw = dibaso_rust.sandbox_scan_source(
            source,
            sorted(FORBIDDEN_IMPORTS),
            [list(s) for s in FORBIDDEN_CALL_SUFFIXES],
            sorted(FORBIDDEN_BUILTINS),
        )
        return [
            SandboxViolation(
                path=path,
                line=v["line"],
                col=v["col"],
                rule=v["rule"],
                detail=v["detail"],
            )
            for v in raw
        ]
    except ImportError:
        return _scan_file_python(path, source)


def _scan_file_python(path: Path, source: str) -> list[SandboxViolation]:
    """Pure-Python AST fallback / parity oracle for :func:`scan_file`."""
    tree = ast.parse(source, filename=str(path))

    violations: list[SandboxViolation] = []
    for node in ast.walk(tree):
        # import x / import x.y
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in FORBIDDEN_IMPORTS or _root(alias.name) in FORBIDDEN_IMPORTS:
                    violations.append(
                        SandboxViolation(
                            path=path,
                            line=node.lineno,
                            col=node.col_offset,
                            rule="forbidden-import",
                            detail=f"import {alias.name}",
                        )
                    )
        # from x import y
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod in FORBIDDEN_IMPORTS or _root(mod) in FORBIDDEN_IMPORTS:
                violations.append(
                    SandboxViolation(
                        path=path,
                        line=node.lineno,
                        col=node.col_offset,
                        rule="forbidden-import",
                        detail=f"from {mod} import ...",
                    )
                )
        # Attribute call chains (datetime.now, time.time, uuid.uuid4, ...)
        elif isinstance(node, ast.Attribute):
            chain = _attr_chain(node)
            for suffix in FORBIDDEN_CALL_SUFFIXES:
                if len(chain) >= len(suffix) and tuple(chain[-len(suffix) :]) == suffix:
                    violations.append(
                        SandboxViolation(
                            path=path,
                            line=node.lineno,
                            col=node.col_offset,
                            rule="forbidden-call",
                            detail=".".join(chain),
                        )
                    )
                    break
        # bare builtin calls: open(...), input(...)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_BUILTINS:
                violations.append(
                    SandboxViolation(
                        path=path,
                        line=node.lineno,
                        col=node.col_offset,
                        rule="forbidden-builtin",
                        detail=f"{node.func.id}(...)",
                    )
                )
    return violations


def scan_deterministic_zone(
    paths: tuple[Path, ...] = DETERMINISTIC_ZONE_FILES,
) -> list[SandboxViolation]:
    """Scan every file in the deterministic zone and return all violations."""
    violations: list[SandboxViolation] = []
    for p in paths:
        violations.extend(scan_file(p))
    return violations


def _root(name: str) -> str:
    return name.split(".", 1)[0]


def _attr_chain(node: ast.Attribute) -> list[str]:
    parts: list[str] = []
    current: ast.AST = node
    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value
    if isinstance(current, ast.Name):
        parts.append(current.id)
    parts.reverse()
    return parts


__all__ = [
    "DETERMINISTIC_ZONE_FILES",
    "FORBIDDEN_BUILTINS",
    "FORBIDDEN_CALL_SUFFIXES",
    "FORBIDDEN_IMPORTS",
    "SandboxViolation",
    "scan_deterministic_zone",
    "scan_file",
]
