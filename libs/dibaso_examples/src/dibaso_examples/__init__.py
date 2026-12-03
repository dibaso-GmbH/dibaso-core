from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

__all__ = [
    "master_data",
    "rust_hooks",
    "customer_notes_extension",
    "customer_linkedin_extension",
    "customer_extension_bundle",
    "customer_vendor_bank_accounts_extension",
    "sqlalchemy_metadata",
    "register_customer_core_capsule",
    "register_ui_entities",
]

if TYPE_CHECKING:  # pragma: no cover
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
    """Register the customer-core base capsule i18n via the manifest loader.

    The canonical customer entity title labels (``customer.entity.title``)
    and the shared ``CUSTOMER_*`` error codes are owned by the manifest-driven
    ``customer-core`` base capsule (plan 161 M0), not by any single field
    extension and not by hand-rolled registration code.
    """
    from dibaso_composition.i18n_loader import load_extension_i18n
    from dibaso_composition.manifest import load_extension_manifest

    package = load_extension_manifest(_CUSTOMER_CORE_CAPSULE)
    load_extension_i18n(package)


def register_ui_entities(
    registry: EntityRegistry,
    *,
    pool: asyncpg.Pool,
    omnibar: Any | None = None,
) -> None:
    """Register all example domain plugins against the UI runtime registry.

    Currently registers:
      * customer  (read/write/rename/delete via customer_ui_plugin)
      * customer omnibar resolver (when ``omnibar`` is supplied)

    Customer-core i18n is NOT loaded here: it is materialised from the
    ``customer-core`` package manifest by ``ExtensionI18nRuntime`` alongside
    the other active extensions (plan 165 A4), so there is no central text hook.
    """
    from .customer_ui_plugin import (
        register_customer_omnibar_resolver,
        register_customer_ui_plugin,
    )

    register_customer_ui_plugin(registry, pool=pool)
    if omnibar is not None:
        register_customer_omnibar_resolver(omnibar)


try:  # pragma: no cover - depends on optional migration dependencies
    from .sqlalchemy_models import metadata as sqlalchemy_metadata
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    sqlalchemy_metadata = None  # type: ignore[assignment]
