"""Extraction policy: reject blocked paths, private names and future-phase work; flag scaffolds and SQL mutations."""

import fnmatch
import re

from .models import (
    ClassifiedFinding,
    Confidence,
    FindingKind,
    PhaseStatus,
    PolicyVerdict,
    RawFinding,
    ScopeClassification,
)

SCAFFOLD_APPS = frozenset({"enterprise_core_gateway", "edge_gateway"})
_BLOCKLIST = [
    "*/alembic/versions/*",
    "_devel/*",
    "docs/_archive/*",
    "**/conftest.py",
    "**/testing.py",
    "tests/*",
    "libs/dibaso_testkit/*",
]
_FUTURE_KEYWORDS = frozenset({"semantic_core", "collaboration_core", "wasm_skill", "langgraph"})
_SQL_MUTATION = re.compile(r"\b(INSERT|UPDATE|DELETE)\b", re.IGNORECASE)
_CONFIDENCE = {
    FindingKind.FASTAPI_ROUTE: (Confidence.HIGH, Confidence.MEDIUM),
    FindingKind.MCP_TOOL: (Confidence.HIGH, Confidence.MEDIUM),
    FindingKind.PYDANTIC_MODEL: (Confidence.HIGH, Confidence.HIGH),
    FindingKind.RUST_PYFUNCTION: (Confidence.HIGH, Confidence.HIGH),
    FindingKind.RUST_PYMETHODS: (Confidence.HIGH, Confidence.HIGH),
    FindingKind.EXPORTED_FUNCTION: (Confidence.MEDIUM, Confidence.LOW),
}


def _verdict(f: RawFinding, future: bool, include_planned: bool) -> tuple[PolicyVerdict, str]:
    blocked = next((p for p in _BLOCKLIST if fnmatch.fnmatch(f.source_file, p)), None)
    scaffold = next((s for s in SCAFFOLD_APPS if s in f.source_file), None)
    if blocked and f.kind != FindingKind.CLI_SCRIPT:
        return PolicyVerdict.REJECT, f"Blocked by path pattern: {blocked}"
    if f.name.startswith("_"):
        return PolicyVerdict.REJECT, f"Private function (starts with _): {f.name}"
    if future and include_planned:
        return PolicyVerdict.FLAG_HUMAN_REVIEW, "Contains future-phase keyword — flagged for review"
    if future:
        return PolicyVerdict.REJECT, "Contains future-phase keyword"
    if scaffold:
        return PolicyVerdict.FLAG_HUMAN_REVIEW, f"From scaffold-only app: {scaffold}"
    if f.docstring and _SQL_MUTATION.search(f.docstring):
        return (
            PolicyVerdict.FLAG_HUMAN_REVIEW,
            "Docstring references SQL mutation (INSERT/UPDATE/DELETE)",
        )
    return PolicyVerdict.ALLOW, ""


def _scope(path: str) -> ScopeClassification:
    if any(s in path for s in SCAFFOLD_APPS):
        return ScopeClassification.PUBLIC_CONTRACT
    if "testkit" in path or "testing.py" in path:
        return ScopeClassification.PUBLIC_MOCK
    if path.startswith("examples/") or "dibaso_examples" in path:
        return ScopeClassification.PUBLIC_EXAMPLE
    return ScopeClassification.PUBLIC_FRAMEWORK


def classify(findings: list[RawFinding], include_planned: bool) -> list[ClassifiedFinding]:
    classified = []
    for f in findings:
        future = any(
            kw in f"{f.name} {f.source_file} {f.docstring}".lower() for kw in _FUTURE_KEYWORDS
        )
        with_doc, without_doc = _CONFIDENCE.get(f.kind, (Confidence.MEDIUM, Confidence.MEDIUM))
        classified.append(
            ClassifiedFinding(
                f,
                *_verdict(f, future, include_planned),
                PhaseStatus.FUTURE if future else PhaseStatus.IMPLEMENTED,
                _scope(f.source_file),
                with_doc if f.docstring else without_doc,
            )
        )
    return classified
