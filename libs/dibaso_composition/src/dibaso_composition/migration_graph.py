"""Per-extension migration graph + ordering (plan 160 E2b).

Each extension owns a local migration graph. Within a package, migrations
are ordered by phase (expand -> migrate -> contract) then lexically by id.
Cross-package ordering is honoured only through ``pre_depends`` so a
dependency's migrations run fully before the dependent package's.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

_PHASE_ORDER = {"expand": 0, "migrate": 1, "contract": 2}


@dataclass(frozen=True)
class MigrationNode:
    extension_id: str
    extension_version: str
    id: str
    path: str
    kind: str = "sql"
    phase: str = "expand"
    classification: str = "UNKNOWN"
    transactional: bool = True
    requires: tuple[str, ...] = ()
    owns: tuple[str, ...] = ()
    checksum: str = ""

    @property
    def sort_key(self) -> tuple[int, str]:
        return (_PHASE_ORDER.get(self.phase, 99), self.id)


def migration_nodes_from_manifest(
    extension_id: str, version: str, migrations: list[dict[str, Any]]
) -> list[MigrationNode]:
    nodes: list[MigrationNode] = []
    for m in migrations:
        nodes.append(
            MigrationNode(
                extension_id=extension_id,
                extension_version=version,
                id=m["id"],
                path=m["path"],
                kind=m.get("kind", "sql"),
                phase=m.get("phase", "expand"),
                classification=m.get("classification", "UNKNOWN"),
                transactional=bool(m.get("transactional", True)),
                requires=tuple(m.get("requires", [])),
                owns=tuple(m.get("owns", [])),
                checksum=m.get("checksum", ""),
            )
        )
    return nodes


def order_within_package(nodes: list[MigrationNode]) -> list[MigrationNode]:
    return sorted(nodes, key=lambda n: n.sort_key)
