"""Extraction policy engine — allowlist/blocklist enforcement and labeling."""

from __future__ import annotations

import fnmatch
import re

from .config import SwarmConfig
from .models import (
    ClassifiedFinding,
    Confidence,
    FindingKind,
    ImplementationStatus,
    PhaseStatus,
    PolicyResult,
    PolicyVerdict,
    RawFinding,
    RepoMap,
    ScopeClassification,
)

# ---------------------------------------------------------------------------
# Path-based blocklist patterns (compiled from extraction_policy.never_extract)
# ---------------------------------------------------------------------------

_BLOCKLIST_PATH_PATTERNS: list[str] = [
    "*/alembic/versions/*",
    "_devel/*",
    "docs/_archive/*",
    "**/conftest.py",
    "**/testing.py",
    "tests/*",
    "scripts/*",  # scripts/ admin utilities blocked by default
    "libs/dibaso_testkit/*",
]

_BLOCKLIST_NAME_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"^_"),  # private functions
]

# Scaffold-only apps — do not extract as fully implemented
_SCAFFOLD_APPS = frozenset(
    {
        "enterprise_core_gateway",
        "edge_gateway",
    }
)

# Future-phase keywords — finding names/files containing these are phase_future
_FUTURE_KEYWORDS = frozenset(
    {
        "semantic_core",
        "collaboration_core",
        "wasm_skill",
        "langgraph",
    }
)

# Patterns that require human review
_HUMAN_REVIEW_SQL = re.compile(r"\b(INSERT|UPDATE|DELETE)\b", re.IGNORECASE)


def _matches_blocklist_path(rel_path: str) -> str | None:
    """Return the matching blocklist pattern, or None."""
    for pattern in _BLOCKLIST_PATH_PATTERNS:
        if fnmatch.fnmatch(rel_path, pattern):
            return pattern
    return None


def _matches_future_keyword(finding: RawFinding) -> bool:
    name_lower = finding.name.lower()
    path_lower = finding.source_file.lower()
    doc_lower = finding.docstring.lower()
    combined = f"{name_lower} {path_lower} {doc_lower}"
    return any(kw in combined for kw in _FUTURE_KEYWORDS)


def apply_policy(
    findings: list[RawFinding],
    config: SwarmConfig,
    include_planned: bool = False,
) -> list[PolicyResult]:
    """Apply the extraction safety policy to raw findings.

    Returns a PolicyResult for each finding with allow/reject/flag verdict.
    """
    results: list[PolicyResult] = []

    for finding in findings:
        # 1. Path-based blocklist
        blocked_pattern = _matches_blocklist_path(finding.source_file)
        if blocked_pattern:
            # CLI manifest entries bypass the scripts/* blocklist entirely
            if finding.kind == FindingKind.CLI_SCRIPT:
                pass  # fall through to remaining checks
            # Exception: if the role explicitly targets a scripts/ file, allow it
            # (the scanner already filtered via target_files, so we trust it)
            # But still block alembic versions, archives, tests, testkit
            elif any(
                kw in blocked_pattern
                for kw in (
                    "alembic",
                    "_archive",
                    "_devel",
                    "testkit",
                    "conftest",
                    "testing.py",
                    "tests",
                )
            ):
                results.append(
                    PolicyResult(
                        finding=finding,
                        verdict=PolicyVerdict.REJECT,
                        reject_reason=f"Blocked by path pattern: {blocked_pattern}",
                    )
                )
                continue
            # scripts/* — allow if scanner already selected it
            # (role target_files explicitly included it)

        # 2. Name-based blocklist (private functions)
        if any(p.match(finding.name) for p in _BLOCKLIST_NAME_PATTERNS):
            results.append(
                PolicyResult(
                    finding=finding,
                    verdict=PolicyVerdict.REJECT,
                    reject_reason=f"Private function (starts with _): {finding.name}",
                )
            )
            continue

        # 3. Future-phase keywords
        if _matches_future_keyword(finding):
            if not include_planned:
                results.append(
                    PolicyResult(
                        finding=finding,
                        verdict=PolicyVerdict.REJECT,
                        reject_reason="Contains future-phase keyword",
                    )
                )
                continue
            results.append(
                PolicyResult(
                    finding=finding,
                    verdict=PolicyVerdict.FLAG_HUMAN_REVIEW,
                    reject_reason="Contains future-phase keyword — flagged for review",
                )
            )
            continue

        # 4. Scaffold-only apps
        for scaffold in _SCAFFOLD_APPS:
            if scaffold in finding.source_file:
                results.append(
                    PolicyResult(
                        finding=finding,
                        verdict=PolicyVerdict.FLAG_HUMAN_REVIEW,
                        reject_reason=f"From scaffold-only app: {scaffold}",
                    )
                )
                break
        else:
            # 5. SQL mutation detection — flag for human review
            if finding.docstring and _HUMAN_REVIEW_SQL.search(finding.docstring):
                results.append(
                    PolicyResult(
                        finding=finding,
                        verdict=PolicyVerdict.FLAG_HUMAN_REVIEW,
                        reject_reason="Docstring references SQL mutation (INSERT/UPDATE/DELETE)",
                    )
                )
                continue

            # 6. Default: allow
            results.append(
                PolicyResult(
                    finding=finding,
                    verdict=PolicyVerdict.ALLOW,
                )
            )

    return results


# ---------------------------------------------------------------------------
# Classification / Labeling
# ---------------------------------------------------------------------------


def _determine_scope(finding: RawFinding) -> ScopeClassification:
    """Determine scope classification from source path."""
    path = finding.source_file

    # Scaffold apps
    for scaffold in _SCAFFOLD_APPS:
        if scaffold in path:
            return ScopeClassification.PUBLIC_CONTRACT

    # Test infrastructure
    if "testkit" in path or "testing.py" in path:
        return ScopeClassification.PUBLIC_MOCK

    # Examples
    if path.startswith("examples/") or "dibaso_examples" in path:
        return ScopeClassification.PUBLIC_EXAMPLE

    # Framework libs and apps
    if path.startswith(("apps/", "libs/", "crates/", "packages/")):
        return ScopeClassification.PUBLIC_FRAMEWORK

    return ScopeClassification.PUBLIC_FRAMEWORK


def _determine_phase(
    finding: RawFinding,
    repo_map: RepoMap,
) -> PhaseStatus:
    """Determine phase status based on repo map and finding location."""
    if _matches_future_keyword(finding):
        return PhaseStatus.FUTURE

    # If code exists, it's at least active
    # Check if the source file actually exists in repo map components
    for comp in repo_map.components:
        if finding.source_file in comp.source_files:
            if comp.has_source:
                return PhaseStatus.IMPLEMENTED
            break

    # Default: if we found it via AST, it's implemented
    return PhaseStatus.IMPLEMENTED


def _determine_confidence(finding: RawFinding) -> Confidence:
    """Assess confidence based on finding quality."""
    # High: has docstring, has parameters, is a route/tool/model
    if finding.kind in (FindingKind.FASTAPI_ROUTE, FindingKind.MCP_TOOL):
        return Confidence.HIGH if finding.docstring else Confidence.MEDIUM

    if finding.kind == FindingKind.PYDANTIC_MODEL:
        return Confidence.HIGH

    if finding.kind in (FindingKind.RUST_PYFUNCTION, FindingKind.RUST_PYMETHODS):
        return Confidence.HIGH

    if finding.kind == FindingKind.EXPORTED_FUNCTION:
        return Confidence.MEDIUM if finding.docstring else Confidence.LOW

    return Confidence.MEDIUM


def classify_findings(
    policy_results: list[PolicyResult],
    repo_map: RepoMap,
) -> tuple[list[ClassifiedFinding], list[PolicyResult]]:
    """Classify allowed/flagged findings and separate rejected ones.

    Returns:
        (classified, rejected) — classified findings and rejected policy results.
    """
    classified: list[ClassifiedFinding] = []
    rejected: list[PolicyResult] = []

    for pr in policy_results:
        if pr.verdict == PolicyVerdict.REJECT:
            rejected.append(pr)
            continue

        finding = pr.finding
        classified.append(
            ClassifiedFinding(
                finding=finding,
                implementation_status=ImplementationStatus.IMPLEMENTED,
                phase_status=_determine_phase(finding, repo_map),
                scope=_determine_scope(finding),
                confidence=_determine_confidence(finding),
                policy_verdict=pr.verdict,
                reject_reason=pr.reject_reason,
            )
        )

    return classified, rejected
