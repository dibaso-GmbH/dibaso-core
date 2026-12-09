"""H2 — agent web egress allowlist (security).

``web.fetch`` to a host NOT on the tenant allowlist fails with
WF_AGENT_EGRESS_FORBIDDEN; an allowlisted host succeeds. The egress decision
reuses the same set-membership semantics as the extension MCP evaluator.
"""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.agent_web_tools import (
    register_web_tools,
    reset_egress_resolver,
    set_egress_resolver,
    set_web_fetcher,
)
from dibaso_workflows.executors.tool_registry import (
    clear_agent_tools,
    invoke_agent_tool,
)


@pytest.fixture(autouse=True)
def _wire():
    clear_agent_tools()
    register_web_tools()
    set_egress_resolver(lambda tenant_id: {"docs.allowed.internal"})

    async def _fake_fetch(*, url):
        return {"url": url, "status": 200, "body": "ok"}

    set_web_fetcher(_fake_fetch)
    yield
    reset_egress_resolver()
    set_web_fetcher(None)
    clear_agent_tools()


@pytest.mark.asyncio
async def test_unallowlisted_host_is_forbidden():
    with pytest.raises(AppError, match="WF_AGENT_EGRESS_FORBIDDEN"):
        await invoke_agent_tool(
            "web.fetch",
            node="n",
            arguments={"url": "https://evil.example.com/secret"},
            tenant_id="t1",
            ctx=None,
            pool=None,
        )


@pytest.mark.asyncio
async def test_allowlisted_host_succeeds():
    result = await invoke_agent_tool(
        "web.fetch",
        node="n",
        arguments={"url": "https://docs.allowed.internal/page"},
        tenant_id="t1",
        ctx=None,
        pool=None,
    )
    assert result["status"] == 200
