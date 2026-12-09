"""Deterministic dependency order of the selected packages."""

import logging
from collections import defaultdict
from heapq import heappop, heappush

from dibaso_common.observability import start_named_span

from .models import Conflict, ExtensionBundle, ExtensionPackage

logger = logging.getLogger(__name__)


def resolve_order(
    packages: list[ExtensionPackage], bundle: ExtensionBundle
) -> tuple[list[str], list[Conflict]]:
    with start_named_span(
        "composition.planner.resolve_order",
        attributes={"dibaso.bundle_id": bundle.bundle_id, "dibaso.package_count": len(packages)},
    ):
        return _resolve_order_impl(packages, bundle)


def _resolve_order_impl(
    packages: list[ExtensionPackage], bundle: ExtensionBundle
) -> tuple[list[str], list[Conflict]]:
    pkg_map = {p.extension_id: p for p in packages}
    edges: dict[str, set[str]] = defaultdict(set)
    indeg: dict[str, int] = {p.extension_id: 0 for p in packages}
    conflicts: list[Conflict] = []

    def add_edge(a: str, b: str, reason: str) -> None:
        if b not in edges[a]:
            edges[a].add(b)
            indeg[b] = indeg.get(b, 0) + 1

    for pkg in packages:
        for dep in pkg.dependencies:
            if dep in pkg_map:
                add_edge(dep, pkg.extension_id, "dependency")
        for b in pkg.before:
            if b in pkg_map:
                add_edge(pkg.extension_id, b, "before")
        for a in pkg.after:
            if a in pkg_map:
                add_edge(a, pkg.extension_id, "after")

    for ov in bundle.ordering_overrides:
        after_id = (ov.get("after") or {}).get("extension_id")
        before_id = (ov.get("before") or {}).get("extension_id")
        if after_id in pkg_map and before_id in pkg_map:
            add_edge(after_id, before_id, "bundle_override")

    heap: list[tuple[int, str]] = []
    priorities = {p.extension_id: p.priority for p in packages}
    for eid, d in indeg.items():
        if d == 0:
            heappush(heap, (priorities.get(eid, 100), eid))

    out: list[str] = []
    while heap:
        _, eid = heappop(heap)
        out.append(eid)
        for nxt in edges.get(eid, set()):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heappush(heap, (priorities.get(nxt, 100), nxt))

    if len(out) != len(packages):
        cycle_nodes = sorted([eid for eid, d in indeg.items() if d > 0])
        conflicts.append(
            Conflict(
                "ERROR",
                "ORDERING_CYCLE",
                "Cycle detected in extension ordering graph.",
                {"cycle_nodes": cycle_nodes},
            )
        )

    return out, conflicts
