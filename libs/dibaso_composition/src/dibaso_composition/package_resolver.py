"""Dependency / version resolution for extension packages (plan 160 E0)."""

from dataclasses import dataclass

from dibaso_common.errors import AppError

from .models import DependencyEdge, ExtensionPackage
from .version_range import satisfies


@dataclass(frozen=True)
class ResolutionResult:
    selected: tuple[str, ...]
    missing: tuple[str, ...]
    advisory_skipped: tuple[str, ...]


def _ref(pkg: ExtensionPackage) -> str:
    return f"{pkg.extension_id}@{pkg.version}"


def _candidate_satisfies(edge: DependencyEdge, pkg: ExtensionPackage) -> bool:
    if pkg.extension_id == edge.target:
        return satisfies(pkg.version, edge.version)
    for cap in pkg.provides:
        if cap.id == edge.target and satisfies(cap.version, edge.version):
            return True
    return False


def resolve_dependencies(
    selected: list[ExtensionPackage],
    available: list[ExtensionPackage] | None = None,
) -> ResolutionResult:
    """Resolve hard dependencies and detect conflicts among *selected*."""
    pool = {(_ref(p)): p for p in (available or selected)}
    by_id: dict[str, list[ExtensionPackage]] = {}
    for p in available or selected:
        by_id.setdefault(p.extension_id, []).append(p)

    selected_refs = {_ref(p) for p in selected}
    missing: list[str] = []
    advisory: list[str] = []

    def _find(edge: DependencyEdge) -> ExtensionPackage | None:
        for ref in selected_refs:
            if _candidate_satisfies(edge, pool[ref]):
                return pool[ref]
        cands = [p for p in (available or selected) if _candidate_satisfies(edge, p)]
        cands.sort(key=lambda p: p.version, reverse=True)
        return cands[0] if cands else None

    for pkg in selected:
        for edge in (*pkg.depends, *pkg.pre_depends):
            if _find(edge) is None:
                missing.append(edge.target)
        for edge in (*pkg.recommends, *pkg.suggests, *pkg.enhances):
            if _find(edge) is None:
                advisory.append(edge.target)

        for edge in pkg.conflicts:
            for other in selected:
                if other is pkg:
                    continue
                if other.extension_id == edge.target and satisfies(other.version, edge.version):
                    raise AppError(
                        "EXT_CONFLICT",
                        meta={"owner": _ref(pkg), "conflicts_with": _ref(other)},
                    )
        for edge in pkg.breaks:
            for other in selected:
                if other.extension_id == edge.target and satisfies(other.version, edge.version):
                    raise AppError(
                        "EXT_BREAKS",
                        meta={"owner": _ref(pkg), "conflicts_with": _ref(other)},
                    )

    return ResolutionResult(
        selected=tuple(sorted(selected_refs)),
        missing=tuple(sorted(set(missing))),
        advisory_skipped=tuple(sorted(set(advisory))),
    )
