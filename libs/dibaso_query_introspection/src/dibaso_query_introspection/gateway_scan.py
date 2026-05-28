"""Stub for gateway/contract metadata scanning.

No production gateways exist yet. This module wires the interface
for future use when external service contracts are added.
"""

from __future__ import annotations


from uuid import UUID

from dibaso_query_contracts.models import ColumnCatalogEntry, RelationshipCatalogEntry


def scan_gateway_contracts(
    contracts: list[dict],
    effective_snapshot_id: UUID,
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    """Scan gateway contract definitions for catalog entries.

    Currently returns empty lists — no production gateways exist.
    """
    # Future: iterate contracts and produce ColumnCatalogEntry with
    # field_owner_kind=OwnerKind.GATEWAY
    return [], []
