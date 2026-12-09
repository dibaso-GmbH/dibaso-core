"""Extract FastAPI routes per service by AST: route decorators, include_router chains and the
router factories declared in topology.yaml. An include_router target it cannot resolve is an error."""

import ast
from pathlib import Path

from .model import Node

METHODS = {"get", "post", "put", "patch", "delete"}


def _module_file(root: Path, file: Path, imp: ast.ImportFrom) -> Path:
    rel = imp.module.replace(".", "/") + ".py"
    if imp.level:
        return file.parents[imp.level - 1] / rel
    roots = [*root.glob("libs/*/src"), *root.glob("apps/*/src"), *root.glob("apps/*/*/src")]
    return next(src / rel for src in sorted(roots) if (src / rel).is_file())


def _routes(root: Path, ref: str, factories: dict, prefix: str = "") -> list[tuple]:
    rel, var = ref.split(":")
    file = root / rel
    tree = ast.parse(file.read_text(encoding="utf-8"))
    calls, imports = {}, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for target in node.targets:
                for name in target.elts if isinstance(target, ast.Tuple) else [target]:
                    calls[getattr(name, "id", "")] = node.value
        elif isinstance(node, ast.ImportFrom):
            imports |= {a.asname or a.name: (node, a.name) for a in node.names}

    def resolve(arg: ast.expr) -> str:
        call = arg if isinstance(arg, ast.Call) else calls.get(getattr(arg, "id", ""))
        func = ast.unparse(call.func).split(".")[-1] if call else ""
        if func in factories:
            return factories[func]
        if func == "APIRouter":
            return f"{rel}:{arg.id}"
        if getattr(arg, "id", "") in imports:
            imp, name = imports[arg.id]
            return f"{_module_file(root, file, imp).relative_to(root).as_posix()}:{name}"
        raise ValueError(f"{rel}: cannot resolve include_router({ast.unparse(arg)})")

    prefix += next(
        (k.value.value for k in calls[var].keywords if k.arg == "prefix"),
        "",
    )
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            for d in node.decorator_list:
                owner, _, method = ast.unparse(getattr(d, "func", d)).partition(".")
                if isinstance(d, ast.Call) and owner == var and method in METHODS:
                    found.append((method.upper(), prefix + d.args[0].value, rel, d.lineno))
        elif isinstance(node, ast.Call) and ast.unparse(node.func) == f"{var}.include_router":
            found += _routes(root, resolve(node.args[0]), factories, prefix)
    return found


def extract(root: Path, topology: dict) -> set[Node]:
    return {
        Node("route", f"{service} {method} {path}", file, line, service, method, path)
        for service, spec in topology["services"].items()
        if "app" in spec
        for method, path, file, line in _routes(root, spec["app"], topology["router_factories"])
    }
