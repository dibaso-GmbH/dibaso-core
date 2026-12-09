"""Pydantic models for the workflow definition DSL."""

from typing import Annotated, Any, Literal

from dibaso_common.errors import AppError
from pydantic import BaseModel, ConfigDict, Field, model_validator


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
    model_config = ConfigDict(frozen=True)

    max_tokens: int = 512
    deadline_ms: int = 60000
    max_repair_attempts: int = 2
    temperature: float = 0.0
    seed: int | None = None


class OutputSchemaRef(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    json_schema: dict[str, Any]


class ToolBudget(BaseModel):
    """Bounds of an agent_tool loop; exceeding any fails closed with WF_AGENT_TOOL_BUDGET_EXCEEDED."""

    model_config = ConfigDict(frozen=True)

    max_tool_calls: int = 8
    max_wall_ms: int = 60000
    allowed_tools: list[str] = Field(default_factory=list)
    max_parallel_tool_calls: int = 1
    deferred_tool_namespaces: list[str] = Field(default_factory=list)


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
    compensation_task_key: str | None = None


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


class Edge(BaseModel):
    model_config = ConfigDict(frozen=True)

    from_node: str
    to_node: str
    condition_cel: str | None = None


class ScheduleConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    cron: str | None = None
    interval_seconds: int | None = None
    timezone: str = "UTC"


class WorkflowDefinitionDSL(BaseModel):
    model_config = ConfigDict(frozen=True)

    metadata: dict[str, Any] = Field(default_factory=dict)
    schedule: ScheduleConfig | None = None
    inputs_schema: dict[str, Any] | None = None
    nodes: list[NodeUnion]
    edges: list[Edge]

    @model_validator(mode="after")
    def _validate_graph(self) -> WorkflowDefinitionDSL:
        seen: set[str] = set()
        for n in self.nodes:
            if n.node_key in seen:
                raise AppError("WF_DUPLICATE_NODE", meta={"key": n.node_key})
            seen.add(n.node_key)
        adjacency: dict[str, list[str]] = {k: [] for k in seen}
        for edge in self.edges:
            if edge.from_node not in seen:
                raise AppError("WF_INVALID_EDGE_SOURCE", meta={"node": edge.from_node})
            if edge.to_node not in seen:
                raise AppError("WF_INVALID_EDGE_TARGET", meta={"node": edge.to_node})
            adjacency[edge.from_node].append(edge.to_node)

        start_nodes = seen - {e.to_node for e in self.edges}
        if not start_nodes:
            raise AppError("WF_NO_START_NODE")
        if len(start_nodes) > 1:
            raise AppError("WF_MULTIPLE_START_NODES", meta={"nodes": str(start_nodes)})

        reachable: set[str] = set()
        stack = list(start_nodes)
        while stack:
            current = stack.pop()
            if current not in reachable:
                reachable.add(current)
                stack.extend(adjacency[current])
        if unreachable := seen - reachable:
            raise AppError("WF_UNREACHABLE_NODES", meta={"nodes": str(unreachable)})
        return self
