"""Client-specific error types."""

from __future__ import annotations


from dibaso_enterprise_core_contracts import (
    EnterpriseCoreBoundaryError,
    ServiceUnavailableError,
    CapabilityDeniedError,
    EnterpriseCoreTimeoutError,
)

__all__ = [
    "EnterpriseCoreBoundaryError",
    "ServiceUnavailableError",
    "CapabilityDeniedError",
    "EnterpriseCoreTimeoutError",
    "EnterpriseCoreConnectionError",
]


class EnterpriseCoreConnectionError(EnterpriseCoreBoundaryError):
    """Failed to connect to Enterprise Core service."""

    def __init__(self, message: str = "Failed to connect to Enterprise Core") -> None:
        super().__init__("EC_CONNECTION_ERROR", message, retryable=True)
