"""Contract graph CLI (plan 181).

python -m scripts.contract_graph extract                     print the graph as JSON
python -m scripts.contract_graph check [--update-baseline]   fail on violations missing from
    contracts/baseline.json and on baseline entries that no longer occur
python -m scripts.contract_graph query TEXT                  nodes whose id contains TEXT, with their edges
"""

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import extract_py_routes, extract_ui_calls, rules_routes
from .model import Edge, Node, Violation, to_json

ROOT = Path(__file__).resolve().parents[2]


def build(root: Path) -> tuple[set[Node], set[Edge], list[Violation]]:
    topology = yaml.safe_load((root / "contracts/topology.yaml").read_text(encoding="utf-8"))
    nodes = extract_py_routes.extract(root, topology) | extract_ui_calls.extract(root, topology)
    nodes |= {Node("service", name) for name in topology["services"]}
    edges, violations = rules_routes.check(nodes, topology)
    edges |= {Edge(n.service, "SERVES", n.id) for n in nodes if n.kind == "route"}
    return nodes, edges, violations


def main() -> int:
    parser = argparse.ArgumentParser(prog="contract_graph", description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("extract")
    commands.add_parser("check").add_argument("--update-baseline", action="store_true")
    commands.add_parser("query").add_argument("text")
    args = parser.parse_args()
    nodes, edges, violations = build(ROOT)
    if args.command == "extract":
        print(to_json(nodes, edges))
        return 0
    if args.command == "query":
        ids = {n.id for n in nodes if args.text in n.id}
        print(
            to_json({n for n in nodes if n.id in ids}, {e for e in edges if {e.src, e.dst} & ids})
        )
        return 0
    baseline_file = ROOT / "contracts/baseline.json"
    current = {v[:3] for v in violations}
    if args.update_baseline:
        entries = [{"rule": r, "file": f, "detail": d} for r, f, d in sorted(current)]
        baseline_file.write_text(json.dumps(entries, indent=1) + "\n", encoding="utf-8")
        return 0
    entries = json.loads(baseline_file.read_text(encoding="utf-8"))
    baseline = {(e["rule"], e["file"], e["detail"]) for e in entries}
    new = sorted(v for v in violations if v[:3] not in baseline)
    fixed = sorted(baseline - current)
    for v in new:
        print(f"{v.file}:{v.line}: {v.rule} {v.detail}")
    for rule, file, detail in fixed:
        print(f"{file}: {rule} {detail} no longer occurs; remove it from {baseline_file.name}")
    print(f"[contract-graph] {len(new)} new, {len(fixed)} fixed, {len(baseline)} in baseline")
    return 1 if new or fixed else 0


if __name__ == "__main__":
    sys.exit(main())
