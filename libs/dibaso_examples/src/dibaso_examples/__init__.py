from __future__ import annotations

__all__ = [
    'master_data',
    'rust_hooks',
    'customer_notes_extension',
    'customer_linkedin_extension',
    'customer_extension_bundle',
    'customer_vendor_bank_accounts_extension',
    'sqlalchemy_metadata',
]

try:  # pragma: no cover - depends on optional migration dependencies
    from .sqlalchemy_models import metadata as sqlalchemy_metadata
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    sqlalchemy_metadata = None  # type: ignore[assignment]
