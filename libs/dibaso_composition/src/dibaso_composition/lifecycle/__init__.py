"""Extension promotion lifecycle (plan 165 G4)."""

from __future__ import annotations

from .machine import (
    HealthContract,
    ExtensionLifecycle,
    ROLLBACK_LEAVE_DORMANT,
    ROLLBACK_MANUAL_REQUIRED,
    ROLLBACK_UNLOAD_IMMEDIATE,
    rollback_plan,
)
from .states import (
    ALLOWED_TRANSITIONS,
    RUNTIME_LIVE_STATES,
    ExtensionLifecycleState,
    is_transition_allowed,
)

__all__ = [
    "ExtensionLifecycleState",
    "ALLOWED_TRANSITIONS",
    "RUNTIME_LIVE_STATES",
    "is_transition_allowed",
    "ExtensionLifecycle",
    "HealthContract",
    "rollback_plan",
    "ROLLBACK_UNLOAD_IMMEDIATE",
    "ROLLBACK_LEAVE_DORMANT",
    "ROLLBACK_MANUAL_REQUIRED",
]
