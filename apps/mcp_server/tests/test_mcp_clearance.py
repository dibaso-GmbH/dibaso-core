"""Every MCP tool registers through ``tool`` and every output property names a declared column or a class, so the AI data clearance decides it (plan 199 C1)."""

from pathlib import Path

from dibaso_query_contracts.models import FieldClassification
from mcp_server import main as mcp_main


def _leaves(node, path):
    if "properties" in node:
        for key, child in node["properties"].items():
            yield from _leaves(child, f"{path}.{key}")
    elif "items" in node:
        yield from _leaves(node["items"], f"{path}[]")
    else:
        yield path, node


def test_every_output_property_is_labelled():
    assert [
        path
        for name, schema in mcp_main._OUTPUT_SCHEMAS.items()
        for path, node in _leaves(schema, name)
        if node.get("x-column") not in mcp_main._LABELS
        and node.get("x-classification") not in set(FieldClassification)
    ] == []


def test_only_the_clearing_decorator_registers_tools():
    assert Path(mcp_main.__file__).read_text(encoding="utf-8").count("mcp.tool(") == 1


async def test_every_registered_tool_has_an_output_schema():
    assert set(mcp_main._OUTPUT_SCHEMAS) >= {tool.name for tool in await mcp_main.mcp.list_tools()}
