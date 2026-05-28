"""dibaso_enterprise_core_client — Canonical typed client for Enterprise Core."""

from __future__ import annotations


from .client import EnterpriseCoreClient
from .config import EnterpriseCoreConfig

__all__ = [
    "EnterpriseCoreClient",
    "EnterpriseCoreConfig",
]
