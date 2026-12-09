"""Extension lifecycle state vocabulary, health contract, and rollback policy."""

import datetime as _dt
from dataclasses import dataclass, field
from typing import Any

from dibaso_common.errors import AppError

from .states import (
    RUNTIME_LIVE_STATES,
    ExtensionLifecycleState,
    is_transition_allowed,
)

ROLLBACK_UNLOAD_IMMEDIATE = "unload_immediate"
ROLLBACK_LEAVE_DORMANT = "leave_dormant"
ROLLBACK_MANUAL_REQUIRED = "manual_required"

_ARTIFACT_ROLLBACK_DISPOSITION: dict[str, str] = {
    "ui": ROLLBACK_UNLOAD_IMMEDIATE,
    "i18n": ROLLBACK_UNLOAD_IMMEDIATE,
    "mcp": ROLLBACK_UNLOAD_IMMEDIATE,
    "db_additive": ROLLBACK_LEAVE_DORMANT,
    "db_destructive": ROLLBACK_MANUAL_REQUIRED,
}


def rollback_plan(artifact_kinds: list[str]) -> dict[str, str]:
    """Map each present artifact kind to its rollback disposition."""

    plan: dict[str, str] = {}
    for kind in artifact_kinds:
        if kind not in _ARTIFACT_ROLLBACK_DISPOSITION:
            raise AppError("EXT_UNKNOWN_ARTIFACT_KIND", meta={"artifact_kind": kind})
        plan[kind] = _ARTIFACT_ROLLBACK_DISPOSITION[kind]
    return plan


@dataclass(frozen=True, slots=True)
class HealthContract:
    """Thresholds that auto-quarantine a live extension when breached."""

    max_error_rate: float = 0.05
    max_p95_latency_ms: float = 2000.0
    max_log_error_rate: float = 0.10

    def evaluate(self, metrics: dict[str, float]) -> list[str]:
        """Return the list of breached thresholds (empty == healthy)."""

        breaches: list[str] = []
        if metrics.get("error_rate", 0.0) > self.max_error_rate:
            breaches.append(f"error_rate {metrics['error_rate']} > {self.max_error_rate}")
        if metrics.get("p95_latency_ms", 0.0) > self.max_p95_latency_ms:
            breaches.append(
                f"p95_latency_ms {metrics['p95_latency_ms']} > {self.max_p95_latency_ms}"
            )
        if metrics.get("log_error_rate", 0.0) > self.max_log_error_rate:
            breaches.append(
                f"log_error_rate {metrics['log_error_rate']} > {self.max_log_error_rate}"
            )
        return breaches


def _now() -> str:
    return _dt.datetime.now(_dt.UTC).isoformat()


@dataclass(slots=True)
class ExtensionLifecycle:
    """Tracks a single extension capsule through its promotion lifecycle."""

    extension_id: str
    digest: str
    state: ExtensionLifecycleState = ExtensionLifecycleState.DRAFT
    canary_tenants: set[str] = field(default_factory=set)
    health_contract: HealthContract = field(default_factory=HealthContract)
    audit_trail: list[dict[str, Any]] = field(default_factory=list)

    def transition(
        self,
        dst: ExtensionLifecycleState,
        *,
        reason: str,
        requester: str,
        approver: str | None = None,
        affected_tenants: list[str] | None = None,
    ) -> None:
        """Validate and apply a lifecycle transition, recording an audit row."""

        if not is_transition_allowed(self.state, dst):
            raise AppError(
                "EXT_INVALID_LIFECYCLE_TRANSITION",
                meta={"src": self.state.value, "dst": dst.value},
            )
        prev = self.state
        self.state = dst
        self.audit_trail.append(
            {
                "at": _now(),
                "from": prev.value,
                "to": dst.value,
                "reason": reason,
                "requester": requester,
                "approver": approver,
                "affected_tenants": list(affected_tenants or []),
                "digest": self.digest,
            }
        )

    def stage_canary(self, tenants: list[str], *, requester: str) -> None:
        """Move APPROVED → STAGED limited to the given canary tenants."""

        self.transition(
            ExtensionLifecycleState.STAGED,
            reason="canary staging",
            requester=requester,
            affected_tenants=tenants,
        )
        self.canary_tenants = set(tenants)

    def promote_broad(self, *, requester: str, approver: str | None = None) -> None:
        """Move STAGED → ACTIVE for all tenants (canary scope cleared)."""

        self.transition(
            ExtensionLifecycleState.ACTIVE,
            reason="broad rollout",
            requester=requester,
            approver=approver,
        )
        self.canary_tenants = set()

    def is_visible_to(self, tenant_id: str) -> bool:
        """Whether this extension's contributions are live for *tenant_id*."""

        if self.state == ExtensionLifecycleState.ACTIVE:
            return True
        if self.state == ExtensionLifecycleState.STAGED:
            return tenant_id in self.canary_tenants
        return False

    def evaluate_health(
        self, metrics: dict[str, float], *, requester: str = "health-monitor"
    ) -> bool:
        """Auto-quarantine if the health contract is breached while live."""

        if self.state not in RUNTIME_LIVE_STATES:
            return False
        breaches = self.health_contract.evaluate(metrics)
        if not breaches:
            return False
        self.transition(
            ExtensionLifecycleState.QUARANTINED,
            reason="health contract breach: " + "; ".join(breaches),
            requester=requester,
        )
        return True

    def operator_disable(
        self,
        *,
        reason: str,
        requester: str,
        approver: str,
        affected_tenants: list[str],
    ) -> dict[str, Any]:
        """Operator disable-by-digest, producing an audit record."""

        self.transition(
            ExtensionLifecycleState.DISABLED,
            reason=reason,
            requester=requester,
            approver=approver,
            affected_tenants=affected_tenants,
        )
        return self.audit_trail[-1]
