"""Route rules: CG-ROUTE-001 (a UI call reaches a route of the service its proxy prefix targets),
CG-ROUTE-002 (a link reaches a SvelteKit page), CG-ROUTE-003 (a non-literal URL needs a
`contract: base=` annotation or a baseline entry). Also returns the TARGETS edges it resolved."""

import re

from .model import Edge, Node, Violation

PARAM = re.compile(r"\{[^}]*\}")


def matches(template: str, path: str) -> bool:
    want, got = template.strip("/").split("/"), path.strip("/").split("/")
    return len(want) == len(got) and all(
        PARAM.fullmatch(w) or re.fullmatch(".*".join(map(re.escape, PARAM.split(g))), w)
        for w, g in zip(want, got, strict=True)
    )


def check(nodes: set[Node], topology: dict) -> tuple[set[Edge], list[Violation]]:
    ui = topology["ui"]
    routes = [n for n in nodes if n.kind == "route"]
    pages = [n for n in nodes if n.kind == "ui_page"]
    edges, violations = set(), []
    for n in sorted(n for n in nodes if n.kind in {"ui_call", "ui_link"}):
        if not n.path.startswith("/"):
            violations.append(Violation("CG-ROUTE-003", n.file, n.path, n.line))
            continue
        if n.kind == "ui_link":
            targets = [p for p in pages if matches(p.path, n.path)]
            rule, detail = "CG-ROUTE-002", n.path
        else:
            prefix = max(
                (p for p in ui["proxies"] if n.path == p or n.path.startswith(p + "/")),
                key=len,
                default="",
            )
            service = n.service or ui["proxies"].get(prefix, ui["service"])
            path = n.path if n.service else n.path[len(prefix) :]
            targets = [
                r
                for r in routes
                if r.service == service and r.method == n.method and matches(r.path, path)
            ]
            rule, detail = "CG-ROUTE-001", f"{n.method} {n.path} -> {service}"
        edges |= {Edge(n.id, "TARGETS", t.id) for t in targets}
        if not targets:
            violations.append(Violation(rule, n.file, detail, n.line))
    return edges, violations
