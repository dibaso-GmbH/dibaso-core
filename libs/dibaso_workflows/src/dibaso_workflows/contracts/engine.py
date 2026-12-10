"""Engine-neutral contracts: the only coupling between the native runtime and any future adapter.

Pure-Python and JSON-serialisable (no asyncpg, SecurityContext or sockets), frozen where the consumer
allows, and free of secret-bearing fields (see :func:`assert_no_secrets`).
"""

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from dibaso_common.errors import AppError

_EVENT_KEY_RE = re.compile(
    r"^wf:[0-9a-f-]{36}:node:[A-Za-z0-9_\-.]{1,128}:attempt:\d+:event:[A-Z_]{1,64}$"
)


def format_event_key(
    run_id: uuid.UUID | str, node_key: str, attempt_no: int, event_type: str
) -> str:
    """Idempotency key of a ``biz_run_event``: ``wf:{run}:node:{node}:attempt:{n}:event:{TYPE}``."""
    if attempt_no < 0:
        raise ValueError("attempt_no must be >= 0")
    if not event_type or not event_type.isupper():
        raise ValueError("event_type must be uppercase non-empty string")
    return f"wf:{run_id!s}:node:{node_key}:attempt:{attempt_no}:event:{event_type}"


def is_valid_event_key(value: str) -> bool:
    return bool(_EVENT_KEY_RE.match(value))


SourceEngine = Literal["native", "temporal"]

SUPPORTED_RUNTIMES: frozenset[str] = frozenset({"native", "temporal"})


@dataclass(frozen=True, slots=True)
class TaskInput:
    run_id: str
    node_key: str
    task_kind: str
    attempt_no: int
    input_json: dict[str, Any] = field(default_factory=dict)
    context_json: dict[str, Any] = field(default_factory=dict)


TASK_INPUT_ENVELOPE_KEYS: frozenset[str] = frozenset(
    {"task_kind", "mapping", "run_input", "upstream"}
)


def task_mapping(node: Any) -> dict[str, Any]:
    """A node's ``input_mapping`` plus its ``ai_budget`` and ``output_schema`` JSON Schema when declared."""
    mapping = dict(getattr(node, "input_mapping", None) or {})
    if budget := getattr(node, "ai_budget", None):
        mapping["ai_budget"] = budget.model_dump()
    if schema := getattr(node, "output_schema", None):
        mapping["output_schema"] = schema.json_schema
    return mapping


def build_task_input_envelope(
    *,
    task_kind: str,
    mapping: dict[str, Any] | None = None,
    run_input: dict[str, Any] | None = None,
    upstream: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Persisted ``input_json`` of every task, root or downstream: ``upstream`` maps node_key to its output."""
    return {
        "task_kind": task_kind,
        "mapping": dict(mapping or {}),
        "run_input": dict(run_input or {}),
        "upstream": dict(upstream or {}),
    }


@dataclass(frozen=True, slots=True)
class TaskResult:
    output_json: dict[str, Any] | None = None
    waiting_status: str | None = None
    evidence_ref: str | None = None
    error_code: str | None = None
    error_meta: dict[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class EventProjection:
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


@dataclass(frozen=True, slots=True)
class CompiledSnapshot:
    """Frozen view of a compiled workflow that the native interpreter and any adapter consume."""

    definition_hash: str
    interpreter_version: str
    start_node_key: str
    topological_order: tuple[str, ...]
    nodes: dict[str, dict[str, Any]]
    adjacency: dict[str, tuple[str, ...]]
    reverse_adjacency: dict[str, tuple[str, ...]]
    supported_task_kinds: tuple[str, ...]

    def to_canonical_json(self) -> str:
        """Byte-stable JSON for hashing."""
        payload = {
            "definition_hash": self.definition_hash,
            "interpreter_version": self.interpreter_version,
            "start_node_key": self.start_node_key,
            "topological_order": list(self.topological_order),
            "nodes": self.nodes,
            "adjacency": {k: list(v) for k, v in self.adjacency.items()},
            "reverse_adjacency": {k: list(v) for k, v in self.reverse_adjacency.items()},
            "supported_task_kinds": list(self.supported_task_kinds),
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def compute_definition_hash(definition_yaml: str) -> str:
    return hashlib.sha256(definition_yaml.encode("utf-8")).hexdigest()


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

DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES = 256 * 1024


def assert_no_secrets(payload: Any, *, node_key: str = "<root>") -> None:
    """Raise WF_SECRET_IN_PAYLOAD if any nested key matches a forbidden field, case-insensitively."""
    if isinstance(payload, dict):
        for k, v in payload.items():
            if isinstance(k, str) and k.lower() in FORBIDDEN_SECRET_FIELDS:
                raise AppError("WF_SECRET_IN_PAYLOAD", meta={"node": node_key, "field": k})
            assert_no_secrets(v, node_key=node_key)
    elif isinstance(payload, (list, tuple)):
        for item in payload:
            assert_no_secrets(item, node_key=node_key)


def assert_payload_size(
    payload: Any,
    *,
    node_key: str = "<root>",
    limit_bytes: int = DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES,
) -> None:
    size = len(json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode())
    if size > limit_bytes:
        raise AppError(
            "WF_PAYLOAD_TOO_LARGE", meta={"node": node_key, "size": size, "limit": limit_bytes}
        )


@dataclass(frozen=True, slots=True)
class SignalEnvelope:
    signal_name: str
    payload_json: dict[str, Any] = field(default_factory=dict)
    sent_by: str | None = None


@dataclass(frozen=True, slots=True)
class SubmitEnvelope:
    node_key: str
    payload_json: dict[str, Any] = field(default_factory=dict)
    submitted_by: str | None = None
    decision: str | None = None


@dataclass(frozen=True, slots=True)
class RunStateEnvelope:
    run_id: str
    status: str
    runtime: SourceEngine
    interpreter_version: str
    started_at: datetime | None
    ended_at: datetime | None
    cancellation_requested_at: datetime | None
    node_statuses: dict[str, str]
    context_json: dict[str, Any] = field(default_factory=dict)
