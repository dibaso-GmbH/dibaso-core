"""Extension promotion lifecycle states + transition rules (plan 165 G4)."""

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

ALLOWED_TRANSITIONS: dict[ExtensionLifecycleState, frozenset[ExtensionLifecycleState]] = {
    S.DRAFT: frozenset({S.VALIDATED_STATIC, S.DISABLED}),
    S.VALIDATED_STATIC: frozenset({S.PREVIEW_TESTED, S.DRAFT, S.DISABLED}),
    S.PREVIEW_TESTED: frozenset({S.APPROVED, S.DRAFT, S.DISABLED}),
    S.APPROVED: frozenset({S.STAGED, S.DISABLED}),
    S.STAGED: frozenset({S.ACTIVE, S.QUARANTINED, S.DISABLED, S.ROLLED_BACK}),
    S.ACTIVE: frozenset({S.QUARANTINED, S.DISABLED, S.ROLLED_BACK}),
    S.QUARANTINED: frozenset({S.DISABLED, S.ROLLED_BACK, S.ACTIVE}),
    S.DISABLED: frozenset({S.ROLLED_BACK}),
    S.ROLLED_BACK: frozenset(),
}

RUNTIME_LIVE_STATES = frozenset({S.STAGED, S.ACTIVE})


def is_transition_allowed(src: ExtensionLifecycleState, dst: ExtensionLifecycleState) -> bool:
    return dst in ALLOWED_TRANSITIONS.get(src, frozenset())
