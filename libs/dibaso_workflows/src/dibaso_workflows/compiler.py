"""Workflow DAG compiler: YAML → CompiledWorkflow.

Parses a YAML definition string into a validated WorkflowDefinitionDSL,
builds the internal node graph, validates structure, and returns a
CompiledWorkflow ready for the runtime.

DETERMINISTIC ZONE
------------------
This module is part of the native interpreter deterministic zone. It MUST
NOT import ``random``, ``datetime.now``, ``time.time``, ``uuid.uuid4``,
``httpx``, ``requests``, ``socket``, or ``open``. See
``libs/dibaso_workflows/src/dibaso_workflows/_sandbox_check.py``.
"""

from __future__ import annotations

from dataclasses import dataclass

import yaml
from dibaso_common.errors import AppError

from dibaso_workflows.contracts.dsl import (
    GatewayNode,
    NodeUnion,
    TaskNode,
    WorkflowDefinitionDSL,
)

# Task kinds the native runtime is willing to execute. agent_tool and
# external_call remain intentionally absent — they are placeholder-only and the
# plan (N4_task_kind_reality_check) requires compile-time rejection rather than
# silent stub success. robot_call is supported: it dispatches an asynchronous
# hardware goal and parks the task in WAITING_CALLBACK until a signed callback
# resumes it (plan 170, I1).
NATIVE_SUPPORTED_TASK_KINDS: frozenset[str] = frozenset(
    {
        "human_form",
        "ai_step",
        "system_step",
        "robot_call",
        "agent_tool",
    }
)


@dataclass(frozen=True, slots=True)
class CompiledWorkflow:
    """Validated, ready-to-execute workflow graph."""

    definition: WorkflowDefinitionDSL
    nodes: dict[str, NodeUnion]
    adjacency: dict[str, list[str]]
    reverse_adjacency: dict[str, list[str]]
    start_node_key: str
    topological_order: list[str]
    definition_hash: str = ""


def compile(definition_yaml: str) -> CompiledWorkflow:
    """Compile a YAML workflow definition into a runnable graph.

    Raises ``ValueError`` on invalid YAML or graph structure.
    Raises ``yaml.YAMLError`` on malformed YAML.
    """
    raw = yaml.safe_load(definition_yaml)
    if not isinstance(raw, dict):
        raise AppError("WF_INVALID_YAML")

    dsl = WorkflowDefinitionDSL(**raw)

    nodes: dict[str, NodeUnion] = {n.node_key: n for n in dsl.nodes}

    # N4 — reject unsupported task kinds at compile time.
    supported = NATIVE_SUPPORTED_TASK_KINDS
    for n in dsl.nodes:
        if isinstance(n, TaskNode) and n.task_kind not in supported:
            raise AppError(
                "WF_TASK_KIND_UNSUPPORTED",
                meta={
                    "kind": n.task_kind,
                    "node": n.node_key,
                    "supported": ",".join(sorted(supported)),
                },
            )
        # N5 — validate compensation_task_key references an existing node.
        if (
            isinstance(n, TaskNode)
            and n.compensation_task_key is not None
            and n.compensation_task_key not in {x.node_key for x in dsl.nodes}
        ):
            raise AppError(
                "WF_INVALID_EDGE_TARGET",
                meta={"node": n.compensation_task_key},
            )
    adjacency: dict[str, list[str]] = {k: [] for k in nodes}
    reverse_adjacency: dict[str, list[str]] = {k: [] for k in nodes}

    for edge in dsl.edges:
        adjacency[edge.from_node].append(edge.to_node)
        reverse_adjacency[edge.to_node].append(edge.from_node)

    # Determine start node
    targets = {e.to_node for e in dsl.edges}
    start_nodes = set(nodes.keys()) - targets
    assert len(start_nodes) == 1, "DSL validator should enforce exactly one start node"
    start_node_key = next(iter(start_nodes))

    # Topological sort (Kahn's algorithm), allowing cycles through loop gateways
    in_degree: dict[str, int] = {k: 0 for k in nodes}
    for edge in dsl.edges:
        # Skip back-edges to loop gateways to allow topological ordering
        target_node = nodes.get(edge.to_node)
        if isinstance(target_node, GatewayNode) and target_node.gateway_type == "loop":
            continue
        in_degree[edge.to_node] += 1

    queue = [k for k, d in in_degree.items() if d == 0]
    topo_order: list[str] = []
    while queue:
        current = queue.pop(0)
        topo_order.append(current)
        for neighbor in adjacency[current]:
            neighbor_node = nodes.get(neighbor)
            if isinstance(neighbor_node, GatewayNode) and neighbor_node.gateway_type == "loop":
                continue
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # Remaining non-zero in_degree nodes indicate a real cycle
    remaining = [k for k, d in in_degree.items() if d > 0 and k not in topo_order]
    if remaining:
        # Check if cycle only goes through loop gateways — those are allowed
        non_loop_cycle = [
            k
            for k in remaining
            if not (isinstance(nodes[k], GatewayNode) and nodes[k].gateway_type == "loop")
        ]
        if non_loop_cycle:
            raise AppError("WF_CYCLE_DETECTED", meta={"detail": str(non_loop_cycle)})
        # Add remaining loop-gateway nodes to order
        topo_order.extend(remaining)

    # I2: the native loop scheduler re-materializes a loop body one iteration
    # at a time and only supports a SINGLE-node body (the common robotics
    # "repeat one action and accumulate" shape). Reject multi-node loop bodies
    # at compile time rather than corrupt intra-body ordering at runtime.
    def _reach(start: str, target: str) -> bool:
        seen: set[str] = set()
        stack = [start]
        while stack:
            n = stack.pop()
            if n == target:
                return True
            if n in seen:
                continue
            seen.add(n)
            stack.extend(adjacency.get(n, []))
        return False

    for nk, node in nodes.items():
        if not (isinstance(node, GatewayNode) and node.gateway_type == "loop"):
            continue
        continue_target = next((t for t in adjacency.get(nk, []) if _reach(t, nk)), None)
        if continue_target is None:
            continue
        body = [
            b
            for b, bn in nodes.items()
            if isinstance(bn, TaskNode) and _reach(continue_target, b) and _reach(b, nk)
        ]
        if len(body) > 1:
            raise AppError(
                "WF_LOOP_BODY_UNSUPPORTED",
                meta={"gateway": nk, "body": ",".join(sorted(body))},
            )

    return CompiledWorkflow(
        definition=dsl,
        nodes=nodes,
        adjacency=adjacency,
        reverse_adjacency=reverse_adjacency,
        start_node_key=start_node_key,
        topological_order=topo_order,
        definition_hash=_compute_definition_hash(definition_yaml),
    )


def _compute_definition_hash(definition_yaml: str) -> str:
    import hashlib

    return hashlib.sha256(definition_yaml.encode("utf-8")).hexdigest()


def compile_to_snapshot(definition_yaml: str, *, interpreter_version: str | None = None):
    """Compile a YAML definition into an engine-neutral :class:`CompiledSnapshot`.

    The snapshot is what both the native interpreter and any future Temporal
    adapter consume — see ``shared_engine_neutral_contracts`` in
    ``_devel/130_native_vs_temporal.yaml``.
    """
    # Local import to keep the compiler import-cycle free.
    from dibaso_workflows.contracts.engine import CompiledSnapshot
    from dibaso_workflows.replayer import CURRENT_INTERPRETER_VERSION

    cw = compile(definition_yaml)
    serialized_nodes = {k: v.model_dump(mode="json") for k, v in cw.nodes.items()}
    return CompiledSnapshot(
        definition_hash=cw.definition_hash,
        interpreter_version=interpreter_version or CURRENT_INTERPRETER_VERSION,
        start_node_key=cw.start_node_key,
        topological_order=tuple(cw.topological_order),
        nodes=serialized_nodes,
        adjacency={k: tuple(v) for k, v in cw.adjacency.items()},
        reverse_adjacency={k: tuple(v) for k, v in cw.reverse_adjacency.items()},
        supported_task_kinds=tuple(sorted(NATIVE_SUPPORTED_TASK_KINDS)),
    )
