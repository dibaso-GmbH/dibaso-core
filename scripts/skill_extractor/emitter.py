"""Turn classified findings into OpenAI, Anthropic or MCP tool schemas with JSON Schema parameters."""

import ast
from typing import Any

from .models import ClassifiedFinding, FindingKind, ImplementationStatus, Parameter, ToolSchema

FORMATS = ("openai_tool_schema", "anthropic_tool_schema", "mcp_tool_descriptor")
_SIMPLE_TYPES = {
    "str": "string",
    "string": "string",
    "text": "string",
    "int": "integer",
    "integer": "integer",
    "float": "number",
    "double": "number",
    "bool": "boolean",
    "boolean": "boolean",
    "bytes": "string",
}


def _subscript_schema(node: ast.Subscript) -> dict[str, Any]:
    base = getattr(node.value, "id", None) or getattr(node.value, "attr", "")
    low = base.lower()
    items = node.slice.elts if isinstance(node.slice, ast.Tuple) else None
    if base == "Optional":
        return _node_schema(node.slice)
    if low in ("list", "set", "frozenset"):
        inner = _node_schema(node.slice)
        schema: dict[str, Any] = {"type": "array"}
        if low != "list":
            schema["uniqueItems"] = True
        return schema | ({"items": inner} if inner else {})
    if low == "dict":
        value = _node_schema(items[1]) if items and len(items) == 2 else {}
        return {"type": "object"} | ({"additionalProperties": value} if value else {})
    if low == "tuple" and items is not None:
        schemas = [_node_schema(e) for e in items]
        return {
            "type": "array",
            "prefixItems": schemas,
            "minItems": len(schemas),
            "maxItems": len(schemas),
        }
    if low == "tuple":
        return {"type": "array", "items": _node_schema(node.slice)}
    if base == "Literal":
        values = [e.value for e in items or [node.slice] if isinstance(e, ast.Constant)]
        if not values:
            return {"type": "string"}
        if all(isinstance(v, str) for v in values):
            return {"type": "string", "enum": values}
        if all(isinstance(v, int) for v in values):
            return {"type": "integer", "enum": values}
        return {"enum": values}
    if base == "Union" and items is not None:
        non_null = [s for s in map(_node_schema, items) if s.get("type") != "null"]
        return non_null[0] if len(non_null) == 1 else {"oneOf": non_null}
    if base == "Union":
        return _node_schema(node.slice)
    return {"type": "object", "description": f"Type: {base}"}


def _node_schema(node: ast.expr) -> dict[str, Any]:
    if isinstance(node, ast.Name):
        low = node.id.lower()
        if low in _SIMPLE_TYPES:
            return {"type": _SIMPLE_TYPES[low]} | ({"format": "byte"} if low == "bytes" else {})
        if "uuid" in low:
            return {"type": "string", "format": "uuid"}
        return {} if node.id == "Any" else {"type": "object", "description": f"Type: {node.id}"}
    if isinstance(node, ast.Constant) and node.value is None:
        return {"type": "null"}
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left, right = _node_schema(node.left), _node_schema(node.right)
        if right.get("type") == "null":
            return left
        return right if left.get("type") == "null" else {"oneOf": [left, right]}
    if isinstance(node, ast.Subscript):
        return _subscript_schema(node)
    if isinstance(node, ast.Attribute):
        return {"type": "object", "description": f"Type: {ast.unparse(node)}"}
    return {"type": "string"}


def _annotation_schema(annotation: str) -> dict[str, Any]:
    """Python annotations via the AST; unparsable (Rust) ones by prefix."""
    ann = annotation.strip()
    if not ann:
        return {"type": "string"}
    try:
        return _node_schema(ast.parse(ann, mode="eval").body)
    except SyntaxError:
        low = ann.lower()
        if low.startswith("vec<"):
            return {"type": "array"}
        if low.startswith("hashmap"):
            return {"type": "object"}
        return {"type": "string", "format": "uuid"} if "uuid" in low else {"type": "string"}


def _property(p: Parameter) -> dict[str, Any]:
    description = p.description or (f"Type: {p.annotation}" if p.annotation else "")
    return _annotation_schema(p.annotation) | ({"description": description} if description else {})


def _description(cf: ClassifiedFinding) -> str:
    f = cf.finding
    lang = "Shell" if f.source_file.endswith(".sh") else "Python"
    tag = {
        FindingKind.FASTAPI_ROUTE: f"[{f.http_method} {f.http_path}]" if f.http_path else "",
        FindingKind.MCP_TOOL: "[MCP Tool]",
        FindingKind.PYDANTIC_MODEL: f"[Data Model — {len(f.parameters)} fields]",
        FindingKind.RUST_PYFUNCTION: "[Rust/PyO3 binding]",
        FindingKind.RUST_PYMETHODS: "[Rust/PyO3 binding]",
        FindingKind.CLI_SCRIPT: f"[CLI Script — {lang}]",
    }.get(f.kind, "")
    parts = [p for p in (f.docstring.split("\n")[0].strip(), tag) if p]
    return " ".join(parts) or f"Extracted from {f.source_file}:{f.line_number}"


def _tool_name(cf: ClassifiedFinding, pattern: str) -> str:
    """CLI scripts keep their name; others get <package path after src>__<module>__<name>."""
    f = cf.finding
    function = f.name
    if f.kind != FindingKind.CLI_SCRIPT:
        *dirs, filename = f.source_file.split("/")
        stem = filename.rsplit(".", 1)[0]
        while "src" in dirs:
            dirs = dirs[dirs.index("src") + 1 :]
        module = "__".join(dirs) or stem
        qualified = module if stem == "__init__" else f"{module}__{stem}__{f.name}"
        function = qualified if "__" in qualified else f.name
    return pattern.replace("<role_id>", f.role_id).replace("<function_name>", function)


def emit_tool_schemas(classified: list[ClassifiedFinding], naming_pattern: str) -> list[ToolSchema]:
    return [
        ToolSchema(
            name=_tool_name(cf, naming_pattern),
            description=_description(cf),
            parameters={p.name: _property(p) for p in cf.finding.parameters},
            required=[p.name for p in cf.finding.parameters if p.default is None],
            metadata={
                "implementation_status": ImplementationStatus.IMPLEMENTED.value,
                "phase_status": cf.phase_status.value,
                "scope": cf.scope.value,
                "confidence": cf.confidence.value,
                "source_file": cf.finding.source_file,
                "line_number": str(cf.finding.line_number),
                "kind": cf.finding.kind.value,
            },
        )
        for cf in classified
    ]


def format_schema(s: ToolSchema, output_format: str) -> dict[str, Any]:
    params = {"type": "object", "properties": s.parameters, "required": s.required}
    if output_format == "openai_tool_schema":
        return {
            "type": "function",
            "function": {"name": s.name, "description": s.description, "parameters": params},
            "metadata": s.metadata,
        }
    key = "input_schema" if output_format == "anthropic_tool_schema" else "inputSchema"
    return {"name": s.name, "description": s.description, key: params, "metadata": s.metadata}
