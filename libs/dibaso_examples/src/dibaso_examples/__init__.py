"""Example customer domain plugged into the framework; only apps/*/main.py wires it in."""

from pathlib import Path
from typing import Any

from dibaso_common.optional_deps import asyncpg
from dibaso_ui_runtime import EntityRegistry

_CUSTOMER_CORE_CAPSULE = (
    Path(__file__).resolve().parents[4]
    / "examples"
    / "customer_master_data_pack"
    / "customer_core"
    / "extension.manifest.json"
)


def register_customer_core_capsule() -> None:
    """Load the customer-core capsule i18n (customer titles, CUSTOMER_* errors) from its manifest."""
    from dibaso_composition.i18n_loader import load_extension_i18n
    from dibaso_composition.manifest import load_extension_manifest

    load_extension_i18n(load_extension_manifest(_CUSTOMER_CORE_CAPSULE))


def register_ui_entities(
    registry: EntityRegistry, *, pool: asyncpg.Pool, omnibar: Any | None = None
) -> None:
    """Register the customer UI plugin, and its omnibar resolver when an omnibar is given."""
    from .customer_ui_plugin import register_customer_omnibar_resolver, register_customer_ui_plugin

    register_customer_ui_plugin(registry, pool=pool)
    if omnibar is not None:
        register_customer_omnibar_resolver(omnibar)
