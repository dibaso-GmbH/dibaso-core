from __future__ import annotations
"""Engine-neutral approval substrate (plan 170 A3).

These dataclasses are the reusable vocabulary for *any* approval workflow —
extension promotion, invoice approval, contract approval, approval-before-RAG
ingestion. They live here (not in a domain package) so the same shapes flow
through the native engine today and a future Temporal adapter unchanged.

Discipline (same as ``contracts/engine.py``):
  * Pure-Python, JSON-serializable, no asyncpg / SecurityContext / sockets.
  * Frozen / hashable.
  * Approvable subjects MUST be immutable: referenced by digest / version /
    etag, never by a mutable blob path.
"""

from dataclasses import dataclass, field
from typing import Any, Literal, Mapping


ApprovalVerdict = Literal["approved", "rejected"]


@dataclass(frozen=True, slots=True)
class ApprovalSubject:
    """The immutable thing being approved.

    ``subject_digest`` pins the exact content (e.g. a capsule digest, an
    invoice etag, a document content hash). Mutable paths are not approvable.
    """

    subject_urn: str
    subject_kind: str            # e.g. "extension", "invoice", "rag_document"
    subject_digest: str          # content digest / version / etag — immutable ref
    tenant_id: str
    requested_by: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "subject_urn": self.subject_urn,
            "subject_kind": self.subject_kind,
            "subject_digest": self.subject_digest,
            "tenant_id": self.tenant_id,
            "requested_by": self.requested_by,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ApprovalSubject":
        return cls(
            subject_urn=str(data["subject_urn"]),
            subject_kind=str(data["subject_kind"]),
            subject_digest=str(data["subject_digest"]),
            tenant_id=str(data["tenant_id"]),
            requested_by=str(data["requested_by"]),
        )


@dataclass(frozen=True, slots=True)
class ApprovalDecision:
    """A human (or SYSTEM auto-approval) decision on a subject.

    This is the value a downstream gateway reads as
    ``human_approval.decision``.
    """

    decision: ApprovalVerdict
    decided_by: str
    decided_at: str              # ISO-8601 timestamp (string for portability)
    reason: str | None = None
    evidence_ref: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "decided_by": self.decided_by,
            "decided_at": self.decided_at,
            "reason": self.reason,
            "evidence_ref": self.evidence_ref,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ApprovalDecision":
        decision = str(data["decision"])
        if decision not in ("approved", "rejected"):
            raise ValueError(f"invalid approval decision: {decision!r}")
        return cls(
            decision=decision,  # type: ignore[arg-type]
            decided_by=str(data["decided_by"]),
            decided_at=str(data["decided_at"]),
            reason=(None if data.get("reason") is None else str(data["reason"])),
            evidence_ref=(
                None if data.get("evidence_ref") is None else str(data["evidence_ref"])
            ),
        )

    @property
    def is_approved(self) -> bool:
        return self.decision == "approved"


@dataclass(frozen=True, slots=True)
class ApprovalPolicySnapshot:
    """The policy in force at decision time, snapshotted for audit.

    Captures who was allowed to decide and the segregation-of-duties / SLA
    constraints, so a replay or audit can prove the decision was compliant.
    """

    policy_id: str
    policy_version: str
    approver_role: str
    require_distinct_approver: bool = False
    due_seconds: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "policy_version": self.policy_version,
            "approver_role": self.approver_role,
            "require_distinct_approver": self.require_distinct_approver,
            "due_seconds": self.due_seconds,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ApprovalPolicySnapshot":
        return cls(
            policy_id=str(data["policy_id"]),
            policy_version=str(data["policy_version"]),
            approver_role=str(data["approver_role"]),
            require_distinct_approver=bool(data.get("require_distinct_approver", False)),
            due_seconds=(
                None if data.get("due_seconds") is None else int(data["due_seconds"])
            ),
        )


__all__ = [
    "ApprovalVerdict",
    "ApprovalSubject",
    "ApprovalDecision",
    "ApprovalPolicySnapshot",
]
