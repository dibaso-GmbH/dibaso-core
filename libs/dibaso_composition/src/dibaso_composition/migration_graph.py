"""Per-extension migration graph + ordering (plan 160 E2b).

Each extension owns a local migration graph. Within a package, migrations
are ordered by phase (expand -> migrate -> contract) then lexically by id.
Cross-package ordering is honoured only through ``pre_depends`` so a
dependency's migrations run fully before the dependent package's.
"""

from __future__ import annotations

from dataclasses import dataclass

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


def order_within_package(nodes: list[MigrationNode]) -> list[MigrationNode]:
    return sorted(nodes, key=lambda n: n.sort_key)
