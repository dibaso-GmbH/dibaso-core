"""Extract UI HTTP calls, navigation links (goto, href), SvelteKit pages and SvelteKit endpoints by
regex (no Node dependency). Template `${...}` and Svelte `{...}` parts become `{}` and the query is
dropped; a non-literal path keeps its source text so CG-ROUTE-003 can flag it. External links are skipped."""

import re
from pathlib import Path

from .model import Node

CLOSE = {"(": ")", "[": "]", "{": "}"}
QUOTES = ("'", '"', "`")
ANNOTATION = re.compile(r"contract:\s*base=(\S+)")
HREF = re.compile(r"""\bhref=(?:"([^"]*)"|'([^']*)'|\{)""")
ENDPOINT = re.compile(r"export\s+(?:const|(?:async\s+)?function)\s+(GET|POST|PUT|PATCH|DELETE)\b")
METHOD = re.compile(r"""['"](GET|POST|PUT|PATCH|DELETE)['"]""")
SVELTE_EXPR = re.compile(r"\{[^}]*\}")


def _skip(src: str, i: int) -> int:
    quote, i = src[i], i + 1
    while src[i] != quote:
        i = _balanced(src, i + 1) if src.startswith("${", i) else i + 1 + (src[i] == "\\")
    return i + 1


def _balanced(src: str, i: int) -> int:
    stack, i = [CLOSE[src[i]]], i + 1
    while stack:
        if src[i] in QUOTES:
            i = _skip(src, i)
            continue
        if src[i] in CLOSE:
            stack.append(CLOSE[src[i]])
        elif src[i] == stack[-1]:
            stack.pop()
        i += 1
    return i


def _args(src: str, i: int) -> list[str]:
    end, start, args = _balanced(src, i), i + 1, []
    i += 1
    while i < end - 1:
        if src[i] in QUOTES:
            i = _skip(src, i)
        elif src[i] in CLOSE:
            i = _balanced(src, i)
        else:
            if src[i] == ",":
                args.append(src[start:i].strip())
                start = i + 1
            i += 1
    return [*args, src[start : end - 1].strip()]


def _literal(arg: str) -> str | None:
    if arg[:1] not in QUOTES or _skip(arg, 0) != len(arg):
        return None
    out, i = [], 1
    while i < len(arg) - 1:
        if arg.startswith("${", i):
            out.append("{}")
            i = _balanced(arg, i + 1)
        else:
            out.append(arg[i])
            i += 1
    return "".join(out)


def _route_path(parts: tuple[str, ...]) -> str:
    kept = [re.sub(r"\[(?:\.\.\.)?(\w+)\]", r"{\1}", p) for p in parts if not p.startswith("(")]
    return "/" + "/".join(kept)


def _node(rel: str, line: int, raw: str, path: str | None, context: str, spec: dict) -> Node | None:
    if path is not None and path.startswith("{}") and (base := ANNOTATION.search(context)):
        path = base[1] + path[2:]
    if path is not None and not path.startswith(("/", "{}")):
        return None
    path = path.split("?")[0] if path and path.startswith("/") else " ".join(raw.split())
    if "method" not in spec:
        return Node("ui_link", f"{rel}:{line} {path}", rel, line, path=path)
    path = spec.get("base", "") + path if path.startswith("/") else path
    method = spec["method"]
    return Node(
        "ui_call", f"{rel}:{line} {method} {path}", rel, line, spec.get("service", ""), method, path
    )


def _scan(rel: str, src: str, clients: dict) -> set[Node]:
    lines = ["", *src.splitlines()]
    found = set()
    for m in re.finditer(r"\b(" + "|".join(clients) + r")\s*\(", src):
        line, args = src.count("\n", 0, m.start()) + 1, _args(src, m.end() - 1)
        spec = dict(clients[m[1]])
        raw = args[spec["arg"]]
        if "method" in spec and (verb := METHOD.search(" ".join(args[spec["arg"] + 1 :]))):
            spec["method"] = verb[1]
        found.add(_node(rel, line, raw, _literal(raw), "\n".join(lines[line - 1 : line + 1]), spec))
    for m in HREF.finditer(src if rel.endswith(".svelte") else ""):
        line = src.count("\n", 0, m.start()) + 1
        if m[0].endswith("{"):
            raw = src[m.end() - 1 : _balanced(src, m.end() - 1)][1:-1].strip()
            path = _literal(raw)
        else:
            raw = m[1] if m[1] is not None else m[2]
            path = SVELTE_EXPR.sub("{}", raw)
        found.add(_node(rel, line, raw, path, "\n".join(lines[line - 1 : line + 1]), {}))
    return found - {None}


def extract(root: Path, topology: dict) -> set[Node]:
    ui = topology["ui"]
    routes = root / ui["routes"]
    service, nodes = ui["service"], set()
    for f in routes.rglob("+page.svelte"):
        path = _route_path(f.parent.relative_to(routes).parts)
        nodes.add(Node("ui_page", path, f.relative_to(root).as_posix(), path=path))
    for f in routes.rglob("+server.ts"):
        path, rel = _route_path(f.parent.relative_to(routes).parts), f.relative_to(root).as_posix()
        src = f.read_text(encoding="utf-8")
        for m in ENDPOINT.finditer(src):
            line = src.count("\n", 0, m.start()) + 1
            nodes.add(Node("route", f"{service} {m[1]} {path}", rel, line, service, m[1], path))
    for pattern in ui["sources"]:
        for f in root.glob(f"{pattern}/**/*"):
            rel = f.relative_to(root).as_posix()
            if (
                f.suffix in {".ts", ".js", ".svelte"}
                and rel not in ui["exempt"]
                and not re.search(r"\.(test|spec)\.", f.name)
            ):
                nodes |= _scan(rel, f.read_text(encoding="utf-8"), ui["clients"])
    return nodes
