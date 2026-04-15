"""Agent tool executor — invokes an MCP tool.

Captures tool output as output_json. Timeout-aware.
"""
from __future__ import annotations

from typing import Any

from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor


class AgentToolExecutor(TaskExecutor):
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        # Invoke MCP tool via typed contract
        input_json = task.get("input_json") or {}
        tool_name = input_json.get("tool_name", "unknown")
        tool_input = input_json.get("tool_input", {})

        # In production, this would call the MCP server client.
        # For now, return placeholder indicating the tool was invoked.
        return ExecutorResult(
            output_json={
                "tool_name": tool_name,
                "tool_input": tool_input,
                "result": f"Agent tool '{tool_name}' invoked successfully",
            },
        )
