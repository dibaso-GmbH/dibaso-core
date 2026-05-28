"""EntityRegistry + EntityRegistration.

Plugins register themselves at composition time. The registry is the
single source of truth for which entities the generic /v1/ui routes
will accept.
"""

from __future__ import annotations


from dataclasses import dataclass
from typing import Any

from dibaso_common.errors import AppError

from .delete_service import DeleteEntityRegistration
from .policy import EntityPolicy
from .reader import EntityReader
from .schema_provider import SchemaProvider
from .writer import EntityWriter, RenameCapability

__all__ = ["EntityRegistration", "EntityRegistry"]


@dataclass(slots=True)
class EntityRegistration:
    entity: str
    schema_provider: SchemaProvider
    reader: EntityReader
    policy: EntityPolicy
    writer: EntityWriter | None = None
    rename: RenameCapability | None = None
    delete: DeleteEntityRegistration | None = None
    pk_rename_enabled: bool = False

    def __post_init__(self) -> None:
        if self.policy is None:  # type: ignore[unreachable]
            raise ValueError("EntityRegistration requires a policy")


class EntityRegistry:
    def __init__(self) -> None:
        self._items: dict[str, EntityRegistration] = {}

    def register(self, registration: EntityRegistration) -> None:
        if registration.entity in self._items:
            raise ValueError(
                f"Entity '{registration.entity}' is already registered"
            )
        self._items[registration.entity] = registration

    def get(self, entity: str) -> EntityRegistration:
        try:
            return self._items[entity]
        except KeyError:
            raise AppError("ENTITY_UNKNOWN", meta={"entity": entity}) from None

    def __contains__(self, entity: str) -> bool:  # pragma: no cover
        return entity in self._items

    def all_entities(self) -> list[str]:
        return sorted(self._items)

    def require_capability(
        self,
        entity: str,
        *,
        capability: str,
        attribute: str,
    ) -> Any:
        reg = self.get(entity)
        target = getattr(reg, attribute, None)
        if target is None:
            raise AppError(
                "ENTITY_CAPABILITY_UNSUPPORTED",
                meta={"entity": entity, "capability": capability},
            )
        return target
