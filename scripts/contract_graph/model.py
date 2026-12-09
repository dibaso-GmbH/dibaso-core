"""Contract graph model: nodes, edges and violations with deterministic JSON serialisation."""

import json
from dataclasses import asdict, dataclass
from typing import NamedTuple


@dataclass(frozen=True, order=True)
class Node:
    kind: str
    id: str
    file: str = ""
    line: int = 0
    service: str = ""
    method: str = ""
    path: str = ""


@dataclass(frozen=True, order=True)
class Edge:
    src: str
    kind: str
    dst: str


class Violation(NamedTuple):
    rule: str
    file: str
    detail: str
    line: int


def to_json(nodes: set[Node], edges: set[Edge]) -> str:
    return json.dumps(
        {"nodes": [asdict(n) for n in sorted(nodes)], "edges": [asdict(e) for e in sorted(edges)]},
        indent=1,
    )
