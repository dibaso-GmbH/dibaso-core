"""Read extension-owned columns and relationships from a CCF snapshot's metadata_patches."""

from uuid import UUID

from dibaso_query_contracts.models import ColumnCatalogEntry, OwnerKind, RelationshipCatalogEntry


def scan_extension_snapshot(
    entity_snapshot_json: dict, effective_snapshot_id: UUID | str, extension_id: str
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    patches = entity_snapshot_json.get("metadata_patches", [])
    columns = [
        ColumnCatalogEntry.model_validate(
            {"column_type": "TEXT"}
            | p
            | {
                "effective_snapshot_id": effective_snapshot_id,
                "field_owner_kind": OwnerKind.EXTENSION,
                "field_owner_id": extension_id,
            }
        )
        for p in patches
        if p.get("type") == "add_column"
    ]
    relationships = [
        RelationshipCatalogEntry.model_validate(
            p | {"effective_snapshot_id": effective_snapshot_id}
        )
        for p in patches
        if p.get("type") == "add_relationship"
    ]
    return columns, relationships
