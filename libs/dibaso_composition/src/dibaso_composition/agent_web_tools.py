"""Read-only agent web tools (H2) — egress-allowlist gated."""

import os
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from dibaso_common.errors import AppError
from dibaso_workflows.executors.tool_registry import ToolSpec, register_agent_tool

EgressResolver = Callable[[str], set[str]]


def platform_egress_allowlist() -> set[str]:
    """Hosts in ``DIBASO_AGENT_EGRESS_ALLOWLIST``; gates agent web tools and extension MCP egress."""
    raw = os.getenv("DIBASO_AGENT_EGRESS_ALLOWLIST", "")
    return {h.strip() for h in raw.split(",") if h.strip()}


def _default_egress_resolver(tenant_id: str) -> set[str]:
    return platform_egress_allowlist()


_resolver: EgressResolver = _default_egress_resolver


def set_egress_resolver(resolver: EgressResolver) -> None:
    global _resolver
    _resolver = resolver


def reset_egress_resolver() -> None:
    global _resolver
    _resolver = _default_egress_resolver


def _enforce_egress(url: str, tenant_id: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    allowset = {h.lower() for h in _resolver(tenant_id)}
    if host not in allowset:
        raise AppError("WF_AGENT_EGRESS_FORBIDDEN", meta={"host": host or url})
    return host


WebFetcher = Callable[..., "Any"]
_fetcher: WebFetcher | None = None


def set_web_fetcher(fetcher: WebFetcher | None) -> None:
    global _fetcher
    _fetcher = fetcher


async def _do_fetch(url: str) -> dict[str, Any]:
    if _fetcher is not None:
        return await _fetcher(url=url)
    raise AppError("WF_AGENT_EGRESS_FORBIDDEN", meta={"host": "no_fetcher_configured"})


async def _web_fetch_handler(*, arguments: dict, tenant_id: str, ctx: Any, pool: Any) -> dict:
    url = arguments.get("url", "")
    _enforce_egress(url, tenant_id)
    return await _do_fetch(url)


async def _web_search_handler(*, arguments: dict, tenant_id: str, ctx: Any, pool: Any) -> dict:
    url = arguments.get("provider_url") or os.getenv("DIBASO_AGENT_SEARCH_URL", "")
    _enforce_egress(url, tenant_id)
    return await _do_fetch(url)


WEB_FETCH_SPEC = ToolSpec(
    name="web.fetch",
    title="Fetch a web page",
    description="Fetch the contents of an allowlisted URL (read-only).",
    input_schema={"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
    output_schema={"type": "object"},
    capability="read_only",
    requires_human_approval=False,
)

WEB_SEARCH_SPEC = ToolSpec(
    name="web.search",
    title="Search the web",
    description="Search the web through an allowlisted search provider (read-only).",
    input_schema={
        "type": "object",
        "properties": {"query": {"type": "string"}, "provider_url": {"type": "string"}},
        "required": ["query"],
    },
    output_schema={"type": "object"},
    capability="read_only",
    requires_human_approval=False,
)


def register_web_tools() -> None:
    register_agent_tool(WEB_FETCH_SPEC, _web_fetch_handler)
    register_agent_tool(WEB_SEARCH_SPEC, _web_search_handler)
