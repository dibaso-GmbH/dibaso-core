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

    Customer-owned UI label keys (e.g. ``entity.customer.title``) live
    exclusively in this extension catalog; the base
    ``dibaso_common.ui_messages`` catalog only carries framework keys.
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


def register_ui_entities(
    registry: "EntityRegistry",
    *,
    pool: "asyncpg.Pool",
    omnibar: "Any | None" = None,
) -> None:
    """Register all example domain plugins against the UI runtime registry.

    Currently registers:
      * customer  (read/write/rename/delete via customer_ui_plugin)
      * customer omnibar resolver (when ``omnibar`` is supplied)
    """
    register_ui_label_catalogs()
    register_error_message_catalogs()
    from .customer_ui_plugin import (
        register_customer_ui_plugin,
        register_customer_omnibar_resolver,
    )
    register_customer_ui_plugin(registry, pool=pool)
    if omnibar is not None:
        register_customer_omnibar_resolver(omnibar)


try:  # pragma: no cover - depends on optional migration dependencies
    from .sqlalchemy_models import metadata as sqlalchemy_metadata
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    sqlalchemy_metadata = None  # type: ignore[assignment]
