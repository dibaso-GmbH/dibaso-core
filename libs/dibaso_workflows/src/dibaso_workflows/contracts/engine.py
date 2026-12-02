"""Engine-neutral contracts shared by the native runtime and any future adapter.

These types are the ONLY legal coupling between the native and any adapter
track (see ``_devel/130_native_vs_temporal.yaml`` -> ``work_split``).

They are intentionally:
  * Pure-Python, JSON-serializable, no asyncpg / SecurityContext / sockets.
  * Frozen / hashable where it does not break the consumer.
  * Free of secret-bearing fields. See :func:`assert_no_secrets`.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

# ---------------------------------------------------------------------------
# Idempotency
# ---------------------------------------------------------------------------

_EVENT_KEY_RE = re.compile(
    r"^wf:[0-9a-f-]{36}:node:[A-Za-z0-9_\-.]{1,128}:attempt:\d+:event:[A-Z_]{1,64}$"
)


def format_event_key(
    run_id: uuid.UUID | str,
    node_key: str,
    attempt_no: int,
    event_type: str,
) -> str:
    """Canonical idempotency key for ``biz_run_event``.

    Format: ``wf:{run_id}:node:{node_key}:attempt:{attempt_no}:event:{event_type}``
    """
    if attempt_no < 0:
        raise ValueError("attempt_no must be >= 0")
    if not event_type or not event_type.isupper():
        raise ValueError("event_type must be uppercase non-empty string")
    return f"wf:{run_id!s}:node:{node_key}:attempt:{attempt_no}:event:{event_type}"


def is_valid_event_key(value: str) -> bool:
    """Validate an event_key matches the canonical format."""
    return bool(_EVENT_KEY_RE.match(value))


# ---------------------------------------------------------------------------
# Source engine attribution
# ---------------------------------------------------------------------------

SourceEngine = Literal["native", "temporal"]
"""Which engine produced an event. ``runtime`` column on ``biz_workflow_run``."""

SUPPORTED_RUNTIMES: frozenset[str] = frozenset({"native", "temporal"})


# ---------------------------------------------------------------------------
# Task input / result contracts (engine-neutral)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TaskInput:
    """Frozen, JSON-serializable input handed to an executor / activity."""

    run_id: str
    node_key: str
    task_kind: str
    attempt_no: int
    input_json: dict[str, Any] = field(default_factory=dict)
    context_json: dict[str, Any] = field(default_factory=dict)


# Canonical persisted task ``input_json`` envelope keys. Both the root task
# (start_run) and downstream tasks (materialize_next_tasks) MUST persist this
# exact shape so domain handlers read a uniform structure regardless of whether
# a task is a root or a downstream node (FIT-GAP-03).
TASK_INPUT_ENVELOPE_KEYS: frozenset[str] = frozenset(
    {"task_kind", "mapping", "run_input", "upstream"}
)


def build_task_input_envelope(
    *,
    task_kind: str,
    mapping: dict[str, Any] | None = None,
    run_input: dict[str, Any] | None = None,
    upstream: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the canonical persisted ``input_json`` envelope for a task.

    - ``task_kind``: the node's task kind (drives executor dispatch).
    - ``mapping``: the node's ``input_mapping`` (e.g. ``{"purpose": ...}``).
    - ``run_input``: the workflow run's ``input_json`` (seeded at start).
    - ``upstream``: ``{node_key: output_json}`` for completed/approved
      predecessors, so handlers can read prior outputs without a DB round-trip.

    Engine-neutral and JSON-only; safe inside the deterministic zone.
    """
    return {
        "task_kind": task_kind,
        "mapping": dict(mapping or {}),
        "run_input": dict(run_input or {}),
        "upstream": dict(upstream or {}),
    }


@dataclass(frozen=True, slots=True)
class TaskResult:
    """Frozen, JSON-serializable executor / activity result."""

    output_json: dict[str, Any] | None = None
    waiting_status: str | None = None
    evidence_ref: str | None = None
    error_code: str | None = None
    error_meta: dict[str, Any] | None = None


# ---------------------------------------------------------------------------
# Event projection contract
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class EventProjection:
    """The append-only event row, engine-agnostic."""

    tenant_id: str
    run_id: str
    node_key: str | None
    event_type: str
    attempt_no: int
    source_engine: SourceEngine
    payload_json: dict[str, Any] = field(default_factory=dict)
    event_key: str | None = None
    occurred_at: datetime | None = None

    def assigned_event_key(self) -> str:
        if self.event_key:
            return self.event_key
        if self.node_key is None:
            raise ValueError("event_key requires node_key")
        return format_event_key(self.run_id, self.node_key, self.attempt_no, self.event_type)


# ---------------------------------------------------------------------------
# Compiled snapshot — engine-neutral view of CompiledWorkflow
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CompiledSnapshot:
    """Frozen JSON snapshot of a compiled workflow definition.

    This is the contract both the native interpreter and any future
    Temporal adapter MUST consume. Built by :func:`compile_to_snapshot`.
    """

    definition_hash: str
    interpreter_version: str
    start_node_key: str
    topological_order: tuple[str, ...]
    nodes: dict[str, dict[str, Any]]  # node_key -> serialized node dict
    adjacency: dict[str, tuple[str, ...]]
    reverse_adjacency: dict[str, tuple[str, ...]]
    supported_task_kinds: tuple[str, ...]

    def to_canonical_json(self) -> str:
        """Stable canonical JSON for byte-identical hashing across runs."""
        payload = {
            "definition_hash": self.definition_hash,
            "interpreter_version": self.interpreter_version,
            "start_node_key": self.start_node_key,
            "topological_order": list(self.topological_order),
            "nodes": {k: self.nodes[k] for k in sorted(self.nodes)},
            "adjacency": {k: list(self.adjacency[k]) for k in sorted(self.adjacency)},
            "reverse_adjacency": {
                k: list(self.reverse_adjacency[k]) for k in sorted(self.reverse_adjacency)
            },
            "supported_task_kinds": list(self.supported_task_kinds),
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def compute_definition_hash(definition_yaml: str) -> str:
    """SHA-256 hex digest of the YAML source — used as definition_hash."""
    return hashlib.sha256(definition_yaml.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Payload policy
# ---------------------------------------------------------------------------

# Field names that may never appear inside a workflow snapshot, task input,
# or event payload. Matching is exact key match, case-insensitive.
FORBIDDEN_SECRET_FIELDS: frozenset[str] = frozenset(
    {
        "password",
        "passwd",
        "secret",
        "api_key",
        "apikey",
        "access_token",
        "refresh_token",
        "private_key",
        "client_secret",
        "bearer_token",
        "authorization",
        "auth_token",
        "session_token",
    }
)

DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES = 256 * 1024  # 256 KiB


def assert_no_secrets(payload: Any, *, node_key: str = "<root>") -> None:
    """Raise :class:`AppError` if any forbidden secret-bearing key appears."""
    from dibaso_common.errors import AppError  # local import to keep contracts free of cycles

    def _walk(value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                if isinstance(k, str) and k.lower() in FORBIDDEN_SECRET_FIELDS:
                    raise AppError(
                        "WF_SECRET_IN_PAYLOAD",
                        meta={"node": node_key, "field": k},
                    )
                _walk(v)
        elif isinstance(value, (list, tuple)):
            for item in value:
                _walk(item)

    _walk(payload)


def assert_payload_size(
    payload: Any,
    *,
    node_key: str = "<root>",
    limit_bytes: int = DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES,
) -> None:
    """Reject payloads larger than ``limit_bytes`` when serialized."""
    from dibaso_common.errors import AppError

    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    size = len(blob.encode("utf-8"))
    if size > limit_bytes:
        raise AppError(
            "WF_PAYLOAD_TOO_LARGE",
            meta={"node": node_key, "size": size, "limit": limit_bytes},
        )


# ---------------------------------------------------------------------------
# Signal / submit / state envelope shapes
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SignalEnvelope:
    """``POST /v1/workflows/runs/{id}/signals/{name}`` body."""

    signal_name: str
    payload_json: dict[str, Any] = field(default_factory=dict)
    sent_by: str | None = None


@dataclass(frozen=True, slots=True)
class SubmitEnvelope:
    """``POST /v1/workflows/runs/{id}/tasks/{node_key}/submit`` body."""

    node_key: str
    payload_json: dict[str, Any] = field(default_factory=dict)
    submitted_by: str | None = None
    decision: str | None = None  # e.g. "APPROVED", "REJECTED" for HITL


@dataclass(frozen=True, slots=True)
class RunStateEnvelope:
    """``GET /v1/workflows/runs/{id}/state`` response — read-only."""

    run_id: str
    status: str
    runtime: SourceEngine
    interpreter_version: str
    started_at: datetime | None
    ended_at: datetime | None
    cancellation_requested_at: datetime | None
    node_statuses: dict[str, str]
    context_json: dict[str, Any] = field(default_factory=dict)


__all__ = [
    "CompiledSnapshot",
    "DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES",
    "EventProjection",
    "FORBIDDEN_SECRET_FIELDS",
    "RunStateEnvelope",
    "SUPPORTED_RUNTIMES",
    "SignalEnvelope",
    "SourceEngine",
    "SubmitEnvelope",
    "TaskInput",
    "TaskResult",
    "TASK_INPUT_ENVELOPE_KEYS",
    "assert_no_secrets",
    "assert_payload_size",
    "build_task_input_envelope",
    "compute_definition_hash",
    "format_event_key",
    "is_valid_event_key",
]
