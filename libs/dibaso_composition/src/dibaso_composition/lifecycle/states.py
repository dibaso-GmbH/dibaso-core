"""Extension promotion lifecycle states + transition rules (plan 165 G4).

This is the *promotion* lifecycle that gates an extension capsule from a draft
authored by an agent all the way to a tenant-scoped active rollout, with
explicit quarantine, disable, and rollback semantics. It is distinct from the
low-level operational ``ActivationStatus`` used by the migration-execution
runner.

State graph::

    DRAFT
      └─(static validation + admission ALLOW)→ VALIDATED_STATIC
            └─(hermetic preview passes)→ PREVIEW_TESTED
                  └─(approval)→ APPROVED
                        └─(canary)→ STAGED
                              ├─(broad rollout)→ ACTIVE
                              ├─(health breach)→ QUARANTINED
                              └─(operator)→ DISABLED
    ACTIVE ──(health breach)→ QUARANTINED
    ACTIVE ──(operator disable)→ DISABLED
    ACTIVE ──(rollback)→ ROLLED_BACK
    QUARANTINED ──(operator)→ DISABLED | ROLLED_BACK
    DISABLED ──(rollback)→ ROLLED_BACK

``ROLLED_BACK`` is terminal.
"""

from __future__ import annotations

from enum import Enum


class ExtensionLifecycleState(str, Enum):
    DRAFT = "DRAFT"
    VALIDATED_STATIC = "VALIDATED_STATIC"
    PREVIEW_TESTED = "PREVIEW_TESTED"
    APPROVED = "APPROVED"
    STAGED = "STAGED"
    ACTIVE = "ACTIVE"
    QUARANTINED = "QUARANTINED"
    DISABLED = "DISABLED"
    ROLLED_BACK = "ROLLED_BACK"


S = ExtensionLifecycleState

# Allowed forward + recovery transitions. Anything not listed is rejected.
ALLOWED_TRANSITIONS: dict[ExtensionLifecycleState, frozenset[ExtensionLifecycleState]] = {
    S.DRAFT: frozenset({S.VALIDATED_STATIC, S.DISABLED}),
    S.VALIDATED_STATIC: frozenset({S.PREVIEW_TESTED, S.DRAFT, S.DISABLED}),
    S.PREVIEW_TESTED: frozenset({S.APPROVED, S.DRAFT, S.DISABLED}),
    S.APPROVED: frozenset({S.STAGED, S.DISABLED}),
    S.STAGED: frozenset({S.ACTIVE, S.QUARANTINED, S.DISABLED, S.ROLLED_BACK}),
    S.ACTIVE: frozenset({S.QUARANTINED, S.DISABLED, S.ROLLED_BACK}),
    S.QUARANTINED: frozenset({S.DISABLED, S.ROLLED_BACK, S.ACTIVE}),
    S.DISABLED: frozenset({S.ROLLED_BACK}),
    S.ROLLED_BACK: frozenset(),  # terminal
}

# States in which the extension's UI/i18n/MCP contributions are live to some
# tenant set.
RUNTIME_LIVE_STATES = frozenset({S.STAGED, S.ACTIVE})


def is_transition_allowed(
    src: ExtensionLifecycleState, dst: ExtensionLifecycleState
) -> bool:
    return dst in ALLOWED_TRANSITIONS.get(src, frozenset())
