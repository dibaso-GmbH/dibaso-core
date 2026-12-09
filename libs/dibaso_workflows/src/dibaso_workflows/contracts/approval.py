"""Engine-neutral, JSON-serialisable approval payloads (plan 170 A3) for any approval workflow.

Approvable subjects are immutable: pinned by digest, version or etag, never by a mutable path.
"""

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, Literal, Self

ApprovalVerdict = Literal["approved", "rejected"]


def _opt(data: Mapping[str, Any], key: str, cast: type) -> Any:
    return None if data.get(key) is None else cast(data[key])


class _Payload:
    __slots__ = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ApprovalSubject(_Payload):
    subject_urn: str
    subject_kind: str
    subject_digest: str
    tenant_id: str
    requested_by: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        return cls(**{k: str(data[k]) for k in cls.__dataclass_fields__})


@dataclass(frozen=True, slots=True)
class ApprovalDecision(_Payload):
    """A human or SYSTEM decision; ``to_dict()`` is what a gateway reads as ``<node>.decision``."""

    decision: ApprovalVerdict
    decided_by: str
    decided_at: str
    reason: str | None = None
    evidence_ref: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        decision = str(data["decision"])
        if decision not in ("approved", "rejected"):
            raise ValueError(f"invalid approval decision: {decision!r}")
        return cls(
            decision=decision,
            decided_by=str(data["decided_by"]),
            decided_at=str(data["decided_at"]),
            reason=_opt(data, "reason", str),
            evidence_ref=_opt(data, "evidence_ref", str),
        )

    @property
    def is_approved(self) -> bool:
        return self.decision == "approved"


@dataclass(frozen=True, slots=True)
class ApprovalPolicySnapshot(_Payload):
    """The approval policy in force at decision time, snapshotted for audit."""

    policy_id: str
    policy_version: str
    approver_role: str
    require_distinct_approver: bool = False
    due_seconds: int | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        return cls(
            policy_id=str(data["policy_id"]),
            policy_version=str(data["policy_version"]),
            approver_role=str(data["approver_role"]),
            require_distinct_approver=bool(data.get("require_distinct_approver", False)),
            due_seconds=_opt(data, "due_seconds", int),
        )
