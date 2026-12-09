"""EntityRegistry: the entities the generic ``/v1/ui`` routes accept, with each plugin's capabilities."""

from dataclasses import dataclass
from typing import Any

from dibaso_common.errors import AppError

from .delete_service import DeleteEntityRegistration
from .policy import EntityPolicy
from .reader import EntityReader
from .schema_provider import SchemaProvider
from .writer import EntityWriter, RenameCapability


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


class EntityRegistry:
    def __init__(self) -> None:
        self._items: dict[str, EntityRegistration] = {}

    def register(self, registration: EntityRegistration) -> None:
        if registration.entity in self._items:
            raise ValueError(f"Entity '{registration.entity}' is already registered")
        self._items[registration.entity] = registration

    def get(self, entity: str) -> EntityRegistration:
        try:
            return self._items[entity]
        except KeyError:
            raise AppError("ENTITY_UNKNOWN", meta={"entity": entity}) from None

    def __contains__(self, entity: str) -> bool:
        return entity in self._items

    def require_capability(self, entity: str, *, capability: str, attribute: str) -> Any:
        target = getattr(self.get(entity), attribute)
        if target is None:
            raise AppError(
                "ENTITY_CAPABILITY_UNSUPPORTED",
                meta={"entity": entity, "capability": capability},
            )
        return target
