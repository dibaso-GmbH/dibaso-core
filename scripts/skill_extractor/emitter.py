"""Schema emitter — format classified findings into tool schemas."""

from __future__ import annotations

import ast
import json
from typing import Any

from .models import (
    ClassifiedFinding,
    ExtractionReport,
    FindingKind,
    Parameter,
    ToolSchema,
)

# ---------------------------------------------------------------------------
# Recursive type-annotation → JSON Schema mapping
# ---------------------------------------------------------------------------

_SIMPLE_TYPE_MAP: dict[str, str] = {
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

_RUST_TYPE_MAP: dict[str, str] = {
    "&str": "string",
    "String": "string",
    "i32": "integer",
    "i64": "integer",
    "u32": "integer",
    "u64": "integer",
    "usize": "integer",
    "f32": "number",
    "f64": "number",
    "bool": "boolean",
}


def _ast_node_to_schema(node: ast.expr) -> dict[str, Any]:
    """Recursively convert an AST expression node to a JSON Schema fragment."""

    # --- Name: str, int, SomeModel, Any, ... ---
    if isinstance(node, ast.Name):
        low = node.id.lower()
        if low in _SIMPLE_TYPE_MAP:
            schema: dict[str, Any] = {"type": _SIMPLE_TYPE_MAP[low]}
            if low == "bytes":
                schema["format"] = "byte"
            return schema
        if "uuid" in low:
            return {"type": "string", "format": "uuid"}
        if node.id == "Any":
            return {}
        # Custom model / class name
        return {"type": "object", "description": f"Type: {node.id}"}

    # --- Constant None ---
    if isinstance(node, ast.Constant) and node.value is None:
        return {"type": "null"}

    # --- BinOp: X | Y  (PEP 604 unions) ---
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left = _ast_node_to_schema(node.left)
        right = _ast_node_to_schema(node.right)
        if right.get("type") == "null":
            return left
        if left.get("type") == "null":
            return right
        return {"oneOf": [left, right]}

    # --- Subscript: list[X], dict[K,V], Optional[X], Literal[...], ... ---
    if isinstance(node, ast.Subscript):
        base_name = ""
        if isinstance(node.value, ast.Name):
            base_name = node.value.id
        elif isinstance(node.value, ast.Attribute):
            base_name = node.value.attr
        base_lower = base_name.lower()

        # Optional[X]
        if base_name == "Optional":
            return _ast_node_to_schema(node.slice)

        # list[X]
        if base_lower == "list":
            inner = _ast_node_to_schema(node.slice)
            s: dict[str, Any] = {"type": "array"}
            if inner:
                s["items"] = inner
            return s

        # dict[K, V]
        if base_lower == "dict":
            s = {"type": "object"}
            if isinstance(node.slice, ast.Tuple) and len(node.slice.elts) == 2:
                val_schema = _ast_node_to_schema(node.slice.elts[1])
                if val_schema:
                    s["additionalProperties"] = val_schema
            return s

        # tuple[X, Y, ...]
        if base_lower == "tuple":
            if isinstance(node.slice, ast.Tuple):
                items = [_ast_node_to_schema(e) for e in node.slice.elts]
                return {
                    "type": "array",
                    "prefixItems": items,
                    "minItems": len(items),
                    "maxItems": len(items),
                }
            inner = _ast_node_to_schema(node.slice)
            return {"type": "array", "items": inner}

        # set[X] / frozenset[X]
        if base_lower in ("set", "frozenset"):
            inner = _ast_node_to_schema(node.slice)
            s = {"type": "array", "uniqueItems": True}
            if inner:
                s["items"] = inner
            return s

        # Literal['a', 'b', ...]
        if base_name == "Literal":
            values: list[Any] = []
            if isinstance(node.slice, ast.Tuple):
                for elt in node.slice.elts:
                    if isinstance(elt, ast.Constant):
                        values.append(elt.value)
            elif isinstance(node.slice, ast.Constant):
                values.append(node.slice.value)
            if values:
                if all(isinstance(v, str) for v in values):
                    return {"type": "string", "enum": values}
                if all(isinstance(v, int) for v in values):
                    return {"type": "integer", "enum": values}
                return {"enum": values}
            return {"type": "string"}

        # Union[X, Y]
        if base_name == "Union":
            if isinstance(node.slice, ast.Tuple):
                schemas = [_ast_node_to_schema(e) for e in node.slice.elts]
                non_null = [sc for sc in schemas if sc.get("type") != "null"]
                if len(non_null) == 1:
                    return non_null[0]
                return {"oneOf": non_null}
            return _ast_node_to_schema(node.slice)

        # Generic model: SomeModel[X]
        return {"type": "object", "description": f"Type: {base_name}"}

    # --- Attribute: module.Type (e.g. asyncpg.Pool) ---
    if isinstance(node, ast.Attribute):
        return {"type": "object", "description": f"Type: {ast.unparse(node)}"}

    # Fallback
    return {"type": "string"}


def _annotation_to_schema(annotation: str) -> dict[str, Any]:
    """Convert a Python/Rust type annotation string into a JSON Schema fragment.

    Recursively parses generic types (e.g. ``list[dict[str, Any]]``) into
    nested JSON Schema with ``items`` / ``additionalProperties``.
    """
    ann = annotation.strip()
    if not ann:
        return {"type": "string"}

    # Try Python AST parse first
    try:
        tree = ast.parse(ann, mode="eval")
        return _ast_node_to_schema(tree.body)
    except SyntaxError:
        pass

    # Fallback for Rust types and unparseable annotations
    if ann in _RUST_TYPE_MAP:
        return {"type": _RUST_TYPE_MAP[ann]}
    ann_lower = ann.lower()
    if ann_lower in _SIMPLE_TYPE_MAP:
        return {"type": _SIMPLE_TYPE_MAP[ann_lower]}
    if ann_lower.startswith("vec<"):
        return {"type": "array"}
    if ann_lower.startswith("hashmap"):
        return {"type": "object"}
    if "uuid" in ann_lower:
        return {"type": "string", "format": "uuid"}
    return {"type": "string"}


def _build_parameters_schema(params: list[Parameter]) -> dict[str, Any]:
    """Build a JSON Schema properties dict from parameters."""
    properties: dict[str, Any] = {}
    required: list[str] = []

    for p in params:
        prop = _annotation_to_schema(p.annotation)
        if p.description:
            prop["description"] = p.description
        elif p.annotation:
            prop["description"] = f"Type: {p.annotation}"
        properties[p.name] = prop
        if p.default is None:
            required.append(p.name)

    return {
        "type": "object",
        "properties": properties,
        "required": required,
    }


def _build_model_schema(fields: list[Parameter]) -> dict[str, Any]:
    """Build a JSON Schema from Pydantic model fields."""
    properties: dict[str, Any] = {}
    required: list[str] = []

    for f in fields:
        prop = _annotation_to_schema(f.annotation)
        if f.annotation:
            prop["description"] = f"Type: {f.annotation}"
        properties[f.name] = prop
        if f.default is None:
            required.append(f.name)

    return {
        "type": "object",
        "properties": properties,
        "required": required,
    }


def _build_description(cf: ClassifiedFinding) -> str:
    """Build a human-readable description for a tool schema."""
    f = cf.finding
    parts: list[str] = []

    if f.docstring:
        # Use first line of docstring
        first_line = f.docstring.split("\n")[0].strip()
        parts.append(first_line)

    if f.kind == FindingKind.FASTAPI_ROUTE and f.http_method and f.http_path:
        parts.append(f"[{f.http_method} {f.http_path}]")

    if f.kind == FindingKind.MCP_TOOL:
        parts.append("[MCP Tool]")

    if f.kind == FindingKind.PYDANTIC_MODEL:
        parts.append(f"[Data Model — {len(f.model_fields)} fields]")

    if f.kind in (FindingKind.RUST_PYFUNCTION, FindingKind.RUST_PYMETHODS):
        parts.append("[Rust/PyO3 binding]")

    if f.kind == FindingKind.CLI_SCRIPT:
        lang = "Shell" if f.source_file.endswith(".sh") else "Python"
        parts.append(f"[CLI Script — {lang}]")

    if not parts:
        parts.append(f"Extracted from {f.source_file}:{f.line_number}")

    return " ".join(parts)


def _tool_name(cf: ClassifiedFinding, pattern: str) -> str:
    """Generate a tool name from the naming pattern.

    Includes the source module to disambiguate tools with the same function
    name found in different files (e.g., health in core_api vs agent_api).
    """
    # CLI scripts use their declared name directly — role_id already namespaces them
    if cf.finding.kind == FindingKind.CLI_SCRIPT:
        name = pattern.replace("<role_id>", cf.finding.role_id)
        name = name.replace("<function_name>", cf.finding.name)
        return name

    # Extract module name from source path:
    # "apps/core_api/src/core_api/main.py" -> "core_api__main"
    # "libs/dibaso_examples/src/dibaso_examples/master_data.py" -> "dibaso_examples__master_data"
    import posixpath

    src_file = cf.finding.source_file
    stem = posixpath.splitext(posixpath.basename(src_file))[0]
    # Walk up to find the package directory name
    parts = src_file.replace("\\", "/").split("/")
    # Find the last directory before the filename that isn't "src"
    module_parts: list[str] = []
    for p in reversed(parts[:-1]):
        if p == "src":
            break
        module_parts.insert(0, p)
    module_prefix = "__".join(module_parts) if module_parts else stem
    # For __init__.py, use just the package name
    if stem == "__init__":
        func_part = module_prefix
    else:
        func_part = f"{module_prefix}__{stem}__{cf.finding.name}"

    name = pattern.replace("<role_id>", cf.finding.role_id)
    name = name.replace("<function_name>", func_part if "__" in func_part else cf.finding.name)
    return name


def _metadata(cf: ClassifiedFinding) -> dict[str, str]:
    return {
        "implementation_status": cf.implementation_status.value,
        "phase_status": cf.phase_status.value,
        "scope": cf.scope.value,
        "confidence": cf.confidence.value,
        "source_file": cf.finding.source_file,
        "line_number": str(cf.finding.line_number),
        "kind": cf.finding.kind.value,
    }


def emit_tool_schemas(
    classified: list[ClassifiedFinding],
    naming_pattern: str = "<role_id>__<function_name>",
) -> list[ToolSchema]:
    """Convert classified findings into ToolSchema objects."""
    schemas: list[ToolSchema] = []

    for cf in classified:
        f = cf.finding
        name = _tool_name(cf, naming_pattern)
        description = _build_description(cf)

        if f.kind == FindingKind.PYDANTIC_MODEL:
            params = _build_model_schema(f.model_fields)
        else:
            params = _build_parameters_schema(f.parameters)

        schemas.append(
            ToolSchema(
                name=name,
                description=description,
                parameters=params.get("properties", {}),
                required=params.get("required", []),
                metadata=_metadata(cf),
            )
        )

    return schemas


# ---------------------------------------------------------------------------
# Output formatters
# ---------------------------------------------------------------------------


def format_openai(schema: ToolSchema) -> dict[str, Any]:
    """Format a ToolSchema as an OpenAI function tool definition."""
    return {
        "type": "function",
        "function": {
            "name": schema.name,
            "description": schema.description,
            "parameters": {
                "type": "object",
                "properties": schema.parameters,
                "required": schema.required,
            },
        },
        "metadata": schema.metadata,
    }


def format_anthropic(schema: ToolSchema) -> dict[str, Any]:
    """Format a ToolSchema as an Anthropic tool definition."""
    return {
        "name": schema.name,
        "description": schema.description,
        "input_schema": {
            "type": "object",
            "properties": schema.parameters,
            "required": schema.required,
        },
        "metadata": schema.metadata,
    }


def format_mcp(schema: ToolSchema) -> dict[str, Any]:
    """Format a ToolSchema as an MCP tool descriptor."""
    return {
        "name": schema.name,
        "description": schema.description,
        "inputSchema": {
            "type": "object",
            "properties": schema.parameters,
            "required": schema.required,
        },
        "metadata": schema.metadata,
    }


_FORMATTERS = {
    "openai_tool_schema": format_openai,
    "anthropic_tool_schema": format_anthropic,
    "mcp_tool_descriptor": format_mcp,
}


def emit_formatted(
    schemas: list[ToolSchema],
    output_format: str,
) -> list[dict[str, Any]]:
    """Format all schemas in the requested output format."""
    formatter = _FORMATTERS.get(output_format)
    if not formatter:
        raise ValueError(
            f"Unknown output format: {output_format!r}. Available: {', '.join(_FORMATTERS)}"
        )
    return [formatter(s) for s in schemas]


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


def build_report_dict(report: ExtractionReport) -> dict[str, Any]:
    """Serialize an ExtractionReport to a JSON-compatible dict."""
    return {
        "summary": {
            "roles_used": report.roles_used,
            "files_scanned_count": len(report.files_scanned),
            "tools_extracted_count": len(report.tools_extracted),
            "tools_rejected_count": len(report.tools_rejected),
            "tools_flagged_count": len(report.tools_flagged),
            "schemas_emitted_count": len(report.schemas_emitted),
        },
        "phase_summary": report.phase_summary,
        "scope_summary": report.scope_summary,
        "confidence_summary": report.confidence_summary,
        "stale_excluded": report.stale_excluded,
        "files_scanned": report.files_scanned,
        "tools_rejected": [
            {
                "name": pr.finding.name,
                "source": pr.finding.source_file,
                "reason": pr.reject_reason,
            }
            for pr in report.tools_rejected
        ],
        "tools_flagged": [
            {
                "name": cf.finding.name,
                "source": cf.finding.source_file,
                "reason": cf.reject_reason,
                "verdict": cf.policy_verdict.value,
            }
            for cf in report.tools_flagged
        ],
    }


def write_output(
    schemas: list[dict[str, Any]],
    report: dict[str, Any],
    output_dir: str,
    output_format: str,
) -> tuple[str, str]:
    """Write schemas and report to JSON files. Returns (schemas_path, report_path)."""
    from pathlib import Path

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    schemas_path = out / f"tools_{output_format}.json"
    report_path = out / "extraction_report.json"

    with open(schemas_path, "w") as fh:
        json.dump(schemas, fh, indent=2)

    with open(report_path, "w") as fh:
        json.dump(report, fh, indent=2)

    return str(schemas_path), str(report_path)
