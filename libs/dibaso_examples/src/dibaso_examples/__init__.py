from __future__ import annotations

import json
from importlib import resources
from typing import TYPE_CHECKING

__all__ = [
    'master_data',
    'rust_hooks',
    'customer_notes_extension',
    'customer_linkedin_extension',
    'customer_extension_bundle',
    'customer_vendor_bank_accounts_extension',
    'sqlalchemy_metadata',
    'register_error_message_catalogs',
    'register_ui_label_catalogs',
    'register_ui_entities',
]

if TYPE_CHECKING:  # pragma: no cover
    from dibaso_common.optional_deps import asyncpg
    from dibaso_ui_runtime import EntityRegistry


def register_ui_label_catalogs() -> None:
    """Register extension-owned example UI labels.

    Shared ``dibaso_common.ui_messages`` still carries customer keys during the
    compatibility window. Registering the same values from dibaso_examples is
    the first step toward moving removable customer text out of the base
    catalog without breaking existing callers.
    """
    from dibaso_common.ui_messages import register_catalog

    base = resources.files(__package__) / "i18n" / "ui"
    for locale in ("en", "de"):
        catalog = json.loads((base / f"{locale}.json").read_text(encoding="utf-8"))
        register_catalog(
            owner="dibaso_examples.customer",
            locale=locale,
            messages=catalog,
        )


def register_error_message_catalogs() -> None:
    """Register extension-owned example AppError messages."""
    from dibaso_common.error_messages import register_messages

    base = resources.files(__package__) / "i18n" / "errors"
    for locale in ("en", "de"):
        catalog = json.loads((base / f"{locale}.json").read_text(encoding="utf-8"))
        register_messages(
            owner="dibaso_examples.customer",
            locale=locale,
            messages=catalog,
        )


def register_ui_entities(registry: "EntityRegistry", *, pool: "asyncpg.Pool") -> None:
    """Register all example domain plugins against the UI runtime registry.

    Currently registers:
      * customer  (read-parity via customer_ui_plugin)

    Writers/renames remain on the legacy ``ui_customer_views`` router
    until plan 010 P5-P8 cutover.
    """
    register_ui_label_catalogs()
    register_error_message_catalogs()
    from .customer_ui_plugin import register_customer_ui_plugin
    register_customer_ui_plugin(registry, pool=pool)


try:  # pragma: no cover - depends on optional migration dependencies
    from .sqlalchemy_models import metadata as sqlalchemy_metadata
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    sqlalchemy_metadata = None  # type: ignore[assignment]
