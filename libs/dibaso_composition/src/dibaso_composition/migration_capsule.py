"""Migration capsule loader (plan 160 E2b).

Reads ``artifacts.migrations`` from an extension manifest, resolves each
migration's SQL file relative to the package root, classifies it with the
parser-based :class:`SqlClassifier`, computes a stable checksum, and verifies
the manifest-declared checksum (if any) matches — raising
``EXT_MIGRATION_DRIFT`` on mismatch.

It also rejects any migration that would mutate a framework-owned object
(``EXT_MIGRATION_FORBIDDEN_REF``).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from dibaso_common.errors import AppError

from .migration_graph import MigrationNode, order_within_package
from .models import ExtensionPackage
from .signing import text_checksum
from .sql_classifier import SqlClassifier


def _load_migration_specs(package: ExtensionPackage) -> list[dict[str, Any]]:
    artifacts = package.artifacts or {}
    migrations = artifacts.get("migrations")
    if migrations is None:
        # Backward-compat: a single legacy ``sql_migration`` entry.
        legacy = artifacts.get("sql_migration")
        if legacy:
            return [{"id": package.version, "path": legacy, "phase": "expand"}]
        return []
    return list(migrations)


def load_migration_capsules(
    package: ExtensionPackage,
    *,
    framework_objects: set[str] | None = None,
    classifier: SqlClassifier | None = None,
) -> list[MigrationNode]:
    """Build ordered, classified, checksum-verified migration nodes."""
    classifier = classifier or SqlClassifier()
    framework_objects = framework_objects or set()
    root = Path(package.root_dir or ".")

    nodes: list[MigrationNode] = []
    for spec in _load_migration_specs(package):
        rel = spec["path"]
        sql_path = (root / rel).resolve()
        if not sql_path.exists():
            raise AppError(
                "EXT_MIGRATION_FORBIDDEN_REF",
                meta={
                    "owner": package.extension_id,
                    "migration": spec.get("id", rel),
                    "detail": f"missing SQL file {rel}",
                },
            )
        sql_text = sql_path.read_text()
        checksum = text_checksum(sql_text)

        declared = spec.get("checksum")
        if declared and declared != checksum:
            raise AppError(
                "EXT_MIGRATION_DRIFT",
                meta={
                    "owner": package.extension_id,
                    "migration": spec.get("id", rel),
                    "declared": declared,
                    "computed": checksum,
                },
            )

        classification = classifier.classify(sql_text)
        owned = classifier.owned_objects(sql_text)

        forbidden = classifier.is_forbidden_against(sql_text, framework_objects)
        if forbidden:
            raise AppError(
                "EXT_MIGRATION_FORBIDDEN_REF",
                meta={
                    "owner": package.extension_id,
                    "artifact_key": spec.get("id", rel),
                    "object": ", ".join(forbidden),
                },
            )

        nodes.append(
            MigrationNode(
                extension_id=package.extension_id,
                extension_version=package.version,
                id=spec.get("id", rel),
                path=str(sql_path),
                kind=spec.get("kind", "sql"),
                phase=spec.get("phase", "expand"),
                classification=classification,
                transactional=bool(spec.get("transactional", True)),
                requires=tuple(spec.get("requires", [])),
                owns=owned,
                checksum=checksum,
            )
        )

    return order_within_package(nodes)
