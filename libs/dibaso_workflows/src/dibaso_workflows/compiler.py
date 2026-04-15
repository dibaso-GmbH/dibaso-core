"""Workflow DAG compiler: YAML → CompiledWorkflow.

Parses a YAML definition string into a validated WorkflowDefinitionDSL,
builds the internal node graph, validates structure, and returns a
CompiledWorkflow ready for the runtime.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from dibaso_common.errors import AppError
from dibaso_workflows.contracts.dsl import (
    GatewayNode,
    NodeUnion,
    WorkflowDefinitionDSL,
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
        non_loop_cycle = [k for k in remaining if not (isinstance(nodes[k], GatewayNode) and nodes[k].gateway_type == "loop")]
        if non_loop_cycle:
            raise AppError("WF_CYCLE_DETECTED", meta={"detail": str(non_loop_cycle)})
        # Add remaining loop-gateway nodes to order
        topo_order.extend(remaining)

    return CompiledWorkflow(
        definition=dsl,
        nodes=nodes,
        adjacency=adjacency,
        reverse_adjacency=reverse_adjacency,
        start_node_key=start_node_key,
        topological_order=topo_order,
    )
