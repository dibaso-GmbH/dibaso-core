"""AST-based function/model extraction for Python and Rust source files."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from .models import FindingKind, Parameter, RawFinding

# ---------------------------------------------------------------------------
# Python AST extraction
# ---------------------------------------------------------------------------

# Decorator patterns that indicate extractable capabilities
_ROUTE_DECORATORS = frozenset(
    {
        "get",
        "post",
        "put",
        "delete",
        "patch",
        "head",
        "options",
        "api_route",
        "websocket",
    }
)

_MCP_DECORATORS = frozenset({"tool", "resource", "prompt"})

_PYDANTIC_BASES = frozenset(
    {
        "BaseModel",
        "BaseSettings",
    }
)

# Boilerplate route names that are operational, not agent capabilities
_BOILERPLATE_ROUTES = frozenset(
    {
        "health",
        "metrics",
        "healthcheck",
        "readiness",
        "liveness",
    }
)

# Framework-injected parameters that the server runtime provides automatically.
# These should never appear in LLM-facing tool schemas.
_FRAMEWORK_INJECTED_PARAMS = frozenset(
    {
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


def _get_decorator_name(dec: ast.expr) -> str:
    """Extract the dotted name from a decorator node."""
    if isinstance(dec, ast.Name):
        return dec.id
    if isinstance(dec, ast.Attribute):
        return dec.attr
    if isinstance(dec, ast.Call):
        return _get_decorator_name(dec.func)
    return ""


def _get_decorator_full(dec: ast.expr) -> str:
    """Full string representation of a decorator for reporting."""
    if isinstance(dec, ast.Name):
        return f"@{dec.id}"
    if isinstance(dec, ast.Attribute):
        value_str = (
            _get_decorator_full(dec.value)
            if isinstance(dec.value, (ast.Name, ast.Attribute))
            else "?"
        )
        return f"{value_str.lstrip('@')}.{dec.attr}"
    if isinstance(dec, ast.Call):
        base = _get_decorator_full(dec.func)
        # Extract first positional arg (the route path)
        args_str = ""
        if dec.args and isinstance(dec.args[0], ast.Constant):
            args_str = repr(dec.args[0].value)
        return f"@{base}({args_str})" if args_str else f"@{base}(...)"
    return "@?"


def _get_route_path(dec: ast.expr) -> str:
    """Extract the HTTP route path from a decorator like @app.get('/path')."""
    if isinstance(dec, ast.Call) and dec.args:
        if isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str):
            return dec.args[0].value
    return ""


def _extract_params(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[Parameter]:
    """Extract function parameters with type annotations.

    Skips ``self`` and framework-injected params (ctx, access_token, etc.)
    that the server runtime provides — they are not LLM-generated.
    """
    params: list[Parameter] = []
    for arg in node.args.args:
        if arg.arg == "self" or arg.arg in _FRAMEWORK_INJECTED_PARAMS:
            continue
        annotation = ""
        if arg.annotation:
            annotation = ast.unparse(arg.annotation)
        params.append(Parameter(name=arg.arg, annotation=annotation))
    return params


def _extract_return(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    if node.returns:
        return ast.unparse(node.returns)
    return ""


def _extract_docstring(node: ast.AST) -> str:
    """Extract the docstring from a function or class node."""
    if (
        node.body
        and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
        and isinstance(node.body[0].value.value, str)
    ):
        return node.body[0].value.value.strip()
    return ""


def _is_pydantic_model(node: ast.ClassDef) -> bool:
    """Check if a class inherits from BaseModel or BaseSettings."""
    for base in node.bases:
        name = ""
        if isinstance(base, ast.Name):
            name = base.id
        elif isinstance(base, ast.Attribute):
            name = base.attr
        if name in _PYDANTIC_BASES:
            return True
    return False


def _extract_model_fields(node: ast.ClassDef) -> list[Parameter]:
    """Extract annotated fields from a Pydantic model class body."""
    fields: list[Parameter] = []
    for stmt in node.body:
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            annotation = ast.unparse(stmt.annotation) if stmt.annotation else ""
            default = ast.unparse(stmt.value) if stmt.value else None
            fields.append(
                Parameter(
                    name=stmt.target.id,
                    annotation=annotation,
                    default=default,
                )
            )
    return fields


def scan_python_file(file_path: Path, repo_root: Path, role_id: str) -> list[RawFinding]:
    """Scan a single Python file and extract capabilities."""
    try:
        source = file_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(file_path))
    except SyntaxError, UnicodeDecodeError:
        return []

    rel_path = str(file_path.relative_to(repo_root))
    findings: list[RawFinding] = []

    for node in ast.walk(tree):
        # --- FastAPI routes and MCP tools ---
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                dec_name = _get_decorator_name(dec)

                # FastAPI route handler
                if dec_name in _ROUTE_DECORATORS:
                    # Skip boilerplate operational endpoints
                    if node.name in _BOILERPLATE_ROUTES:
                        break
                    findings.append(
                        RawFinding(
                            kind=FindingKind.FASTAPI_ROUTE,
                            name=node.name,
                            source_file=rel_path,
                            line_number=node.lineno,
                            parameters=_extract_params(node),
                            return_annotation=_extract_return(node),
                            decorators=[_get_decorator_full(d) for d in node.decorator_list],
                            docstring=_extract_docstring(node),
                            http_method=dec_name.upper(),
                            http_path=_get_route_path(dec),
                            role_id=role_id,
                        )
                    )
                    break

                # MCP tool
                if dec_name in _MCP_DECORATORS:
                    findings.append(
                        RawFinding(
                            kind=FindingKind.MCP_TOOL,
                            name=node.name,
                            source_file=rel_path,
                            line_number=node.lineno,
                            parameters=_extract_params(node),
                            return_annotation=_extract_return(node),
                            decorators=[_get_decorator_full(d) for d in node.decorator_list],
                            docstring=_extract_docstring(node),
                            role_id=role_id,
                        )
                    )
                    break

        # --- Pydantic models ---
        if isinstance(node, ast.ClassDef) and _is_pydantic_model(node):
            findings.append(
                RawFinding(
                    kind=FindingKind.PYDANTIC_MODEL,
                    name=node.name,
                    source_file=rel_path,
                    line_number=node.lineno,
                    docstring=_extract_docstring(node),
                    model_fields=_extract_model_fields(node),
                    role_id=role_id,
                )
            )

    # --- Exported functions in __init__.py ---
    if file_path.name == "__init__.py":
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_"):
                    # Check not already captured as route/tool
                    already = {f.name for f in findings}
                    if node.name not in already:
                        findings.append(
                            RawFinding(
                                kind=FindingKind.EXPORTED_FUNCTION,
                                name=node.name,
                                source_file=rel_path,
                                line_number=node.lineno,
                                parameters=_extract_params(node),
                                return_annotation=_extract_return(node),
                                docstring=_extract_docstring(node),
                                role_id=role_id,
                            )
                        )

    return findings


# ---------------------------------------------------------------------------
# Rust extraction (regex-based, not full parser)
# ---------------------------------------------------------------------------

_PYFUNCTION_PATTERN = re.compile(
    r"#\[pyfunction\]\s*"
    r"(?:pub\s+)?fn\s+(\w+)\s*\(([^)]*)\)\s*(?:->\s*([^\{]+))?\s*\{",
    re.DOTALL,
)

_PYMETHODS_FN_PATTERN = re.compile(
    r"(?:pub\s+)?fn\s+(\w+)\s*\(\s*(?:&self|&mut\s+self)?\s*,?\s*([^)]*)\)\s*(?:->\s*([^\{]+))?\s*\{",
)


def _parse_rust_params(params_str: str) -> list[Parameter]:
    """Parse Rust function parameters into Parameter objects."""
    params: list[Parameter] = []
    for part in params_str.split(","):
        part = part.strip()
        if not part or part in ("&self", "&mut self"):
            continue
        # Pattern: name: Type
        match = re.match(r"(\w+)\s*:\s*(.+)", part)
        if match:
            params.append(Parameter(name=match.group(1), annotation=match.group(2).strip()))
    return params


def scan_rust_file(file_path: Path, repo_root: Path, role_id: str) -> list[RawFinding]:
    """Scan a Rust file for #[pyfunction] and #[pymethods] exports."""
    try:
        source = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return []

    rel_path = str(file_path.relative_to(repo_root))
    findings: list[RawFinding] = []

    # #[pyfunction] standalone functions
    for m in _PYFUNCTION_PATTERN.finditer(source):
        line_no = source[: m.start()].count("\n") + 1
        findings.append(
            RawFinding(
                kind=FindingKind.RUST_PYFUNCTION,
                name=m.group(1),
                source_file=rel_path,
                line_number=line_no,
                parameters=_parse_rust_params(m.group(2)),
                return_annotation=(m.group(3) or "").strip(),
                decorators=["#[pyfunction]"],
                role_id=role_id,
            )
        )

    # #[pymethods] impl blocks — extract public methods
    pymethods_blocks = re.finditer(
        r"#\[pymethods\]\s*impl\s+(\w+)\s*\{",
        source,
    )
    for block_m in pymethods_blocks:
        block_start = block_m.end()
        # Find matching closing brace (simplified — works for typical code)
        depth = 1
        pos = block_start
        while pos < len(source) and depth > 0:
            if source[pos] == "{":
                depth += 1
            elif source[pos] == "}":
                depth -= 1
            pos += 1
        block_text = source[block_start:pos]

        for fn_m in _PYMETHODS_FN_PATTERN.finditer(block_text):
            line_no = source[: block_start + fn_m.start()].count("\n") + 1
            findings.append(
                RawFinding(
                    kind=FindingKind.RUST_PYMETHODS,
                    name=fn_m.group(1),
                    source_file=rel_path,
                    line_number=line_no,
                    parameters=_parse_rust_params(fn_m.group(2)),
                    return_annotation=(fn_m.group(3) or "").strip(),
                    decorators=[f"#[pymethods] impl {block_m.group(1)}"],
                    role_id=role_id,
                )
            )

    return findings


# ---------------------------------------------------------------------------
# Glob resolver
# ---------------------------------------------------------------------------


def resolve_target_files(
    target_globs: list[str],
    repo_root: Path,
    stale_exclusions: list[str] | None = None,
) -> list[Path]:
    """Resolve glob patterns to actual file paths, excluding stale paths."""
    stale = set(stale_exclusions or [])
    resolved: set[Path] = set()

    for pattern in target_globs:
        for p in repo_root.glob(pattern):
            if p.is_file():
                rel = str(p.relative_to(repo_root))
                # Check stale exclusions
                excluded = False
                for excl in stale:
                    if Path(rel).match(excl):
                        excluded = True
                        break
                if not excluded:
                    resolved.add(p)

    return sorted(resolved)


def scan_files(
    files: list[Path],
    repo_root: Path,
    role_id: str,
) -> list[RawFinding]:
    """Scan a list of files, dispatching to the appropriate scanner by extension."""
    findings: list[RawFinding] = []
    for f in files:
        if f.suffix == ".py":
            findings.extend(scan_python_file(f, repo_root, role_id))
        elif f.suffix == ".rs":
            findings.extend(scan_rust_file(f, repo_root, role_id))
    return findings
