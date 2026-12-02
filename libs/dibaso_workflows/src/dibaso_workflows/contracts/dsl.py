"""Pydantic models for the workflow definition DSL."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from dibaso_common.errors import AppError
from pydantic import BaseModel, ConfigDict, Field, model_validator

# ── Policies ─────────────────────────────────────────────────────────────────


class RetryPolicy(BaseModel):
    model_config = ConfigDict(frozen=True)

    initial_interval_seconds: int = 5
    max_interval_seconds: int = 300
    backoff_coefficient: float = 2.0
    max_attempts: int = 3
    non_retryable_error_codes: list[str] = Field(default_factory=list)


class TimeoutPolicy(BaseModel):
    model_config = ConfigDict(frozen=True)

    timeout_seconds: int = 600


class AITaskBudget(BaseModel):
    """Per-task budget for AI calls (deterministic, audit-friendly)."""

    model_config = ConfigDict(frozen=True)

    max_tokens: int = 512
    deadline_ms: int = 60000
    max_repair_attempts: int = 2
    temperature: float = 0.0
    seed: int | None = None


class OutputSchemaRef(BaseModel):
    """JSON-schema contract enforced on AI structured outputs."""

    model_config = ConfigDict(frozen=True)

    name: str
    json_schema: dict[str, Any]


class ToolBudget(BaseModel):
    """Per-task budget for an agent_tool tool-calling loop.

    The loop fails closed (WF_AGENT_TOOL_BUDGET_EXCEEDED) once any bound is
    hit, so an agent can never run unbounded.
    """

    model_config = ConfigDict(frozen=True)

    max_tool_calls: int = 8
    max_wall_ms: int = 60000
    allowed_tools: list[str] = Field(default_factory=list)
    max_parallel_tool_calls: int = 1
    deferred_tool_namespaces: list[str] = Field(default_factory=list)


# ── Node types ───────────────────────────────────────────────────────────────


class TaskNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_type: Literal["task"] = "task"
    node_key: str
    task_kind: Literal[
        "human_form", "agent_tool", "system_step", "robot_call", "external_call", "ai_step"
    ]
    actor_kind: str
    assignee_kind: str | None = None
    assignee_ref: str | None = None
    retry_policy: RetryPolicy | None = None
    timeout_policy: TimeoutPolicy | None = None
    input_mapping: dict[str, Any] = Field(default_factory=dict)
    output_mapping: dict[str, Any] = Field(default_factory=dict)
    ai_budget: AITaskBudget | None = None
    output_schema: OutputSchemaRef | None = None
    tool_budget: ToolBudget | None = None
    compensation_task_key: str | None = Field(
        default=None,
        description=(
            "Optional node_key of a task to invoke as compensation if this "
            "task ultimately fails. The referenced node must also exist in "
            "the same workflow. Scope: linear sagas only (see N5 in "
            "_devel/130_native_vs_temporal.yaml)."
        ),
    )


class GatewayNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_type: Literal["gateway"] = "gateway"
    node_key: str
    gateway_type: Literal["if", "switch", "loop"]
    condition_cel: str | None = None
    cases: dict[str, str] | None = None
    loop_condition_cel: str | None = None


class TimerNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_type: Literal["timer"] = "timer"
    node_key: str
    delay_seconds: int


class SubworkflowNode(BaseModel):
    model_config = ConfigDict(frozen=True)

    node_type: Literal["subworkflow"] = "subworkflow"
    node_key: str
    workflow_slug: str
    version: str | None = None
    input_mapping: dict[str, Any] = Field(default_factory=dict)


NodeUnion = Annotated[
    TaskNode | GatewayNode | TimerNode | SubworkflowNode,
    Field(discriminator="node_type"),
]


# ── Edges ────────────────────────────────────────────────────────────────────


class Edge(BaseModel):
    model_config = ConfigDict(frozen=True)

    from_node: str
    to_node: str
    condition_cel: str | None = None


# ── Schedule ─────────────────────────────────────────────────────────────────


class ScheduleConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    cron: str | None = None
    interval_seconds: int | None = None
    timezone: str = "UTC"


# ── Top-level definition ────────────────────────────────────────────────────


class WorkflowDefinitionDSL(BaseModel):
    """Root model for a workflow definition YAML document."""

    model_config = ConfigDict(frozen=True)

    metadata: dict[str, Any] = Field(default_factory=dict)
    schedule: ScheduleConfig | None = None
    inputs_schema: dict[str, Any] | None = None
    nodes: list[NodeUnion]
    edges: list[Edge]

    @model_validator(mode="after")
    def _validate_graph(self) -> WorkflowDefinitionDSL:
        node_keys = {n.node_key for n in self.nodes}

        # Check unique node keys
        if len(node_keys) != len(self.nodes):
            seen: set[str] = set()
            for n in self.nodes:
                if n.node_key in seen:
                    raise AppError("WF_DUPLICATE_NODE", meta={"key": n.node_key})
                seen.add(n.node_key)

        # Check edges reference existing nodes
        for edge in self.edges:
            if edge.from_node not in node_keys:
                raise AppError("WF_INVALID_EDGE_SOURCE", meta={"node": edge.from_node})
            if edge.to_node not in node_keys:
                raise AppError("WF_INVALID_EDGE_TARGET", meta={"node": edge.to_node})

        # Determine start nodes (no incoming edges)
        targets = {e.to_node for e in self.edges}
        start_nodes = node_keys - targets
        if len(start_nodes) == 0:
            raise AppError("WF_NO_START_NODE")
        if len(start_nodes) > 1:
            raise AppError("WF_MULTIPLE_START_NODES", meta={"nodes": str(start_nodes)})

        # Check reachability (every non-start node must be reachable from start)
        adjacency: dict[str, list[str]] = {k: [] for k in node_keys}
        for edge in self.edges:
            adjacency[edge.from_node].append(edge.to_node)

        reachable: set[str] = set()
        stack = list(start_nodes)
        while stack:
            current = stack.pop()
            if current in reachable:
                continue
            reachable.add(current)
            stack.extend(adjacency[current])

        unreachable = node_keys - reachable
        if unreachable:
            raise AppError("WF_UNREACHABLE_NODES", meta={"nodes": str(unreachable)})

        return self
