"""Extract routes, MCP tools, Pydantic models and exports from Python (AST) and PyO3 bindings from Rust (regex)."""

import ast
import re
from pathlib import Path

from .models import FindingKind, Parameter, RawFinding

STALE_GLOBS = ["docs/_archive/**", "_devel/archive/**"]
_ROUTE_DECORATORS = frozenset(
    {"get", "post", "put", "delete", "patch", "head", "options", "api_route", "websocket"}
)
_MCP_DECORATORS = frozenset({"tool", "resource", "prompt"})
_PYDANTIC_BASES = frozenset({"BaseModel", "BaseSettings"})
_BOILERPLATE_ROUTES = frozenset({"health", "metrics", "healthcheck", "readiness", "liveness"})
_FRAMEWORK_INJECTED_PARAMS = frozenset(
    {
        "self",
        "ctx",
        "context",
        "request",
        "req",
        "session",
        "access_token",
        "background_tasks",
        "response",
    }
)
_PYFUNCTION = re.compile(
    r"#\[pyfunction\]\s*(?:pub\s+)?fn\s+(\w+)\s*\(([^)]*)\)\s*(?:->\s*([^\{]+))?\s*\{", re.DOTALL
)
_PYMETHODS_BLOCK = re.compile(r"#\[pymethods\]\s*impl\s+(\w+)\s*\{")
_PYMETHODS_FN = re.compile(
    r"(?:pub\s+)?fn\s+(\w+)\s*\(\s*(?:&self|&mut\s+self)?\s*,?\s*([^)]*)\)\s*(?:->\s*([^\{]+))?\s*\{"
)


def _name(node: ast.expr) -> str:
    if isinstance(node, ast.Call):
        return _name(node.func)
    return getattr(node, "id", None) or getattr(node, "attr", "")


def _params(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[Parameter]:
    return [
        Parameter(a.arg, ast.unparse(a.annotation) if a.annotation else "")
        for a in node.args.args
        if a.arg not in _FRAMEWORK_INJECTED_PARAMS
    ]


def _python(source: str, rel: str, role_id: str) -> list[RawFinding]:
    try:
        tree = ast.parse(source, filename=rel)
    except SyntaxError:
        return []

    def finding(kind: FindingKind, node: ast.AST, **kw) -> RawFinding:
        doc = (ast.get_docstring(node, clean=False) or "").strip()
        return RawFinding(kind, node.name, rel, node.lineno, docstring=doc, role_id=role_id, **kw)

    findings: list[RawFinding] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and any(
            not isinstance(b, ast.Call) and _name(b) in _PYDANTIC_BASES for b in node.bases
        ):
            fields = [
                Parameter(
                    s.target.id,
                    ast.unparse(s.annotation),
                    ast.unparse(s.value) if s.value else None,
                )
                for s in node.body
                if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name)
            ]
            findings.append(finding(FindingKind.PYDANTIC_MODEL, node, parameters=fields))
        if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        for dec in node.decorator_list:
            dec_name = _name(dec)
            if dec_name in _ROUTE_DECORATORS:
                if node.name not in _BOILERPLATE_ROUTES:
                    arg = dec.args[0] if isinstance(dec, ast.Call) and dec.args else None
                    findings.append(
                        finding(
                            FindingKind.FASTAPI_ROUTE,
                            node,
                            parameters=_params(node),
                            http_method=dec_name.upper(),
                            http_path=arg.value
                            if isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                            else "",
                        )
                    )
                break
            if dec_name in _MCP_DECORATORS:
                findings.append(finding(FindingKind.MCP_TOOL, node, parameters=_params(node)))
                break
    if Path(rel).name == "__init__.py":
        for node in tree.body:
            if (
                isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
                and not node.name.startswith("_")
                and node.name not in {f.name for f in findings}
            ):
                findings.append(
                    finding(FindingKind.EXPORTED_FUNCTION, node, parameters=_params(node))
                )
    return findings


def _rust_params(params: str) -> list[Parameter]:
    matches = (re.match(r"(\w+)\s*:\s*(.+)", p.strip()) for p in params.split(","))
    return [Parameter(m.group(1), m.group(2).strip()) for m in matches if m]


def _rust(source: str, rel: str, role_id: str) -> list[RawFinding]:
    def line(pos: int) -> int:
        return source[:pos].count("\n") + 1

    findings = [
        RawFinding(
            FindingKind.RUST_PYFUNCTION,
            m.group(1),
            rel,
            line(m.start()),
            _rust_params(m.group(2)),
            role_id=role_id,
        )
        for m in _PYFUNCTION.finditer(source)
    ]
    for block in _PYMETHODS_BLOCK.finditer(source):
        start = pos = block.end()
        depth = 1
        while pos < len(source) and depth:
            depth += {"{": 1, "}": -1}.get(source[pos], 0)
            pos += 1
        findings += [
            RawFinding(
                FindingKind.RUST_PYMETHODS,
                m.group(1),
                rel,
                line(start + m.start()),
                _rust_params(m.group(2)),
                role_id=role_id,
            )
            for m in _PYMETHODS_FN.finditer(source[start:pos])
        ]
    return findings


def resolve_target_files(target_globs: list[str], repo_root: Path) -> list[Path]:
    return sorted(
        {
            p
            for pattern in target_globs
            for p in repo_root.glob(pattern)
            if p.is_file() and not any(p.relative_to(repo_root).match(s) for s in STALE_GLOBS)
        }
    )


def scan_files(files: list[Path], repo_root: Path, role_id: str) -> list[RawFinding]:
    scanners = {".py": _python, ".rs": _rust}
    findings: list[RawFinding] = []
    for f in files:
        if f.suffix not in scanners:
            continue
        try:
            source = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        findings += scanners[f.suffix](source, str(f.relative_to(repo_root)), role_id)
    return findings
