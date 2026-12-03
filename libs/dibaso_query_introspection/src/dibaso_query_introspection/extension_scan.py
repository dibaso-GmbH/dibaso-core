"""Scan CCF extension snapshots for extension-owned columns and relationships."""

from __future__ import annotations

from uuid import UUID

from dibaso_query_contracts.models import (
    ColumnCatalogEntry,
    FieldClassification,
    MaskingPolicy,
    OwnerKind,
    RelationshipCatalogEntry,
    VisibilityScope,
)


def scan_extension_snapshot(
    entity_snapshot_json: dict,
    effective_snapshot_id: UUID,
    extension_id: str,
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    """Scan extension entity_snapshot_json for extension-added columns/relationships.

    The entity_snapshot_json is expected to contain a 'metadata_patches' key
    with a list of column additions and relationship declarations.
    """
    columns: list[ColumnCatalogEntry] = []
    relationships: list[RelationshipCatalogEntry] = []

    patches = entity_snapshot_json.get("metadata_patches", [])
    for patch in patches:
        patch_type = patch.get("type")

        if patch_type == "add_column":
            columns.append(
                ColumnCatalogEntry(
                    effective_snapshot_id=effective_snapshot_id,
                    table_fqn=patch["table_fqn"],
                    column_name=patch["column_name"],
                    column_type=patch.get("column_type", "TEXT"),
                    nullable=patch.get("nullable", True),
                    description=patch.get("description", ""),
                    classification=FieldClassification(patch.get("classification", "INTERNAL")),
                    visibility_scope=VisibilityScope(
                        patch.get("visibility_scope", "TENANT_PUBLIC")
                    ),
                    default_masking_policy=MaskingPolicy(
                        patch.get("default_masking_policy", "NONE")
                    ),
                    field_owner_kind=OwnerKind.EXTENSION,
                    field_owner_id=extension_id,
                    queryable=patch.get("queryable", True),
                    writable=patch.get("writable", False),
                )
            )

        elif patch_type == "add_relationship":
            relationships.append(
                RelationshipCatalogEntry(
                    effective_snapshot_id=effective_snapshot_id,
                    relationship_id=patch["relationship_id"],
                    source_table_fqn=patch["source_table_fqn"],
                    source_column=patch["source_column"],
                    target_table_fqn=patch["target_table_fqn"],
                    target_column=patch["target_column"],
                    cardinality=patch.get("cardinality", "many_to_one"),
                    depth_cost=patch.get("depth_cost", 1),
                    description=patch.get("description", ""),
                )
            )

    return columns, relationships
