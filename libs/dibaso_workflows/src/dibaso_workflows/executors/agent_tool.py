"""Agent tool executor (H1) — bounded tool-calling loop.

Promotes ``agent_tool`` from a compile-time-rejected stub to a real,
budget-bounded agent step that runs a tool-calling loop in the EXECUTOR layer
(the "activity" boundary). The deterministic zone is untouched.

Contract (read from ``task["input_json"]``):
    system           : str  | None   — system prompt
    user             : str            — user prompt (required)
    provider_alias   : str  | None    — model registry provider alias (env default)
    model_alias      : str  | None    — model alias (env default)
    output_schema    : dict | None    — JSON Schema enforced on the final output

Budgets:
    ``task["ai_budget"]``   — mirrors AITaskBudget (LLM side: max_tokens, etc.)
    ``task["tool_budget"]`` — mirrors ToolBudget (max_tool_calls, max_wall_ms,
                              allowed_tools, max_parallel_tool_calls).

The loop:
  1. call AIRuntimeService.chat() with the run's allowed tool specs;
  2. if the model returns tool_calls, resolve each from the tool registry,
     enforce allowed_tools, validate args + output, append a tool-role result;
  3. repeat until the model returns content OR max_tool_calls / max_wall_ms /
     deadline is hit (fail closed).

The FULL trace (tool name + input_hash + output_hash + decision) is persisted in
``output_json`` so the step is replay-readable and auditable.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from typing import Any

from dibaso_ai_runtime import (
    AIChatMessage,
    AIChatRequest,
    AIRuntimeService,
    AIToolSpec,
    build_default_runtime_service,
)
from dibaso_ai_runtime.errors import AIRuntimeError
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.ai_step import (
    _coerce_float,
    _coerce_int,
    _extract_json,
    _validate_against_schema,
)
from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor
from dibaso_workflows.executors.tool_registry import (
    get_agent_tool,
    invoke_agent_tool,
)

log = logging.getLogger("dibaso.workflows.agent_tool")


def _hash(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()


class AgentToolExecutor(TaskExecutor):
    """Executor for ``agent_tool`` tasks (bounded tool-calling loop)."""

    def __init__(self, service: AIRuntimeService | None = None) -> None:
        self._service = service

    def _service_for(self) -> AIRuntimeService:
        if self._service is not None:
            return self._service
        return build_default_runtime_service(service_name="workflow.agent_tool")

    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        node_key = task.get("node_key", "agent_tool")
        input_json = task.get("input_json") or {}

        user = input_json.get("user")
        if not user:
            raise AppError("WF_AI_MISSING_PROMPT", meta={"node": node_key, "field": "user"})

        system = input_json.get("system")
        provider_alias = input_json.get("provider_alias") or os.getenv(
            "DIBASO_AI_PROVIDER_ALIAS", "openai_compat"
        )
        model_alias = input_json.get("model_alias") or os.getenv("DIBASO_AI_MODEL_ALIAS", "default")
        output_schema = input_json.get("output_schema")

        ai_budget = task.get("ai_budget") or {}
        max_tokens = _coerce_int(ai_budget.get("max_tokens"), 512)
        deadline_ms = _coerce_int(ai_budget.get("deadline_ms"), 60000)
        temperature = _coerce_float(ai_budget.get("temperature"), 0.0)

        tool_budget = task.get("tool_budget") or {}
        max_tool_calls = _coerce_int(tool_budget.get("max_tool_calls"), 8)
        max_wall_ms = _coerce_int(tool_budget.get("max_wall_ms"), 60000)
        allowed_tools = set(tool_budget.get("allowed_tools") or [])

        tenant_id = task.get("tenant_id") or run.get("tenant_id") or ""

        # Build the advertised tool specs from the registry, restricted to the
        # allowlist (keep the exposed surface small for model accuracy).
        tool_specs: list[AIToolSpec] = []
        for name in sorted(allowed_tools):
            rt = get_agent_tool(name, node=node_key)
            tool_specs.append(
                AIToolSpec(
                    name=rt.spec.name,
                    description=rt.spec.description,
                    title=rt.spec.title,
                    input_schema=rt.spec.input_schema,
                    output_schema=rt.spec.output_schema,
                )
            )

        service = self._service_for()
        messages: list[AIChatMessage] = []
        if system:
            messages.append(AIChatMessage(role="system", content=system))
        messages.append(AIChatMessage(role="user", content=user))

        trace: list[dict[str, Any]] = []
        tool_calls_made = 0
        started = time.monotonic()

        while True:
            request = AIChatRequest(
                provider_alias=provider_alias,
                model_alias=model_alias,
                messages=list(messages),
                max_tokens=max_tokens,
                temperature=temperature,
                deadline_ms=deadline_ms,
                tools=tool_specs or None,
                tool_choice="auto" if tool_specs else None,
            )
            try:
                response = await service.chat(request)
            except AIRuntimeError as exc:
                raise AppError(
                    "WF_AI_PROVIDER_FAILED",
                    meta={
                        "node": node_key,
                        "provider": provider_alias,
                        "model": model_alias,
                        "provider_code": getattr(exc, "code", "AI_UNKNOWN"),
                    },
                ) from exc

            if not response.tool_calls:
                # Model produced final content — validate structured output.
                structured = None
                if output_schema is not None:
                    try:
                        structured = _extract_json(response.content)
                        _validate_against_schema(structured, output_schema)
                    except Exception as exc:
                        raise AppError(
                            "WF_AGENT_OUTPUT_INVALID",
                            meta={"node": node_key, "last_error": str(exc)},
                        ) from exc
                return ExecutorResult(
                    output_json={
                        "text": response.content,
                        "structured": structured,
                        "tool_calls_made": tool_calls_made,
                        "trace": trace,
                        "model_used": response.model_alias,
                        "provider_used": response.provider_alias,
                        "usage": response.usage.model_dump(),
                    },
                )

            # The model requested tools. Feed the request message back, then
            # resolve + execute each call (fail closed on budget/allowlist).
            messages.append(AIChatMessage(role="assistant", content=response.content or ""))
            for call in response.tool_calls:
                if tool_calls_made >= max_tool_calls:
                    raise AppError(
                        "WF_AGENT_TOOL_BUDGET_EXCEEDED",
                        meta={"node": node_key, "limit": "max_tool_calls", "max": max_tool_calls},
                    )
                if (time.monotonic() - started) * 1000.0 >= max_wall_ms:
                    raise AppError(
                        "WF_AGENT_TOOL_BUDGET_EXCEEDED",
                        meta={"node": node_key, "limit": "max_wall_ms", "max": max_wall_ms},
                    )
                if call.name not in allowed_tools:
                    raise AppError(
                        "WF_AGENT_TOOL_NOT_ALLOWED",
                        meta={"node": node_key, "tool": call.name},
                    )
                try:
                    arguments = json.loads(call.arguments_json or "{}")
                except json.JSONDecodeError as exc:
                    raise AppError(
                        "WF_AGENT_TOOL_NOT_ALLOWED",
                        meta={
                            "node": node_key,
                            "tool": call.name,
                            "reason": "invalid_arguments_json",
                        },
                    ) from exc

                spec = get_agent_tool(call.name, node=node_key).spec
                if spec.capability == "mutating" or spec.requires_human_approval:
                    # The LLM proposes; a human decides. Mutating tools cannot
                    # run inline — they route through an A2 human_form approval.
                    # Fail closed here rather than execute.
                    raise AppError(
                        "WF_AGENT_TOOL_NOT_ALLOWED",
                        meta={
                            "node": node_key,
                            "tool": call.name,
                            "reason": "requires_human_approval",
                        },
                    )

                tool_calls_made += 1
                result = await invoke_agent_tool(
                    call.name,
                    node=node_key,
                    arguments=arguments,
                    tenant_id=tenant_id,
                    ctx=ctx,
                    pool=pool,
                )
                trace.append(
                    {
                        "tool": call.name,
                        "input_hash": _hash(arguments),
                        "output_hash": _hash(result),
                        "decision": "executed",
                    }
                )
                messages.append(
                    AIChatMessage(
                        role="tool",
                        content=json.dumps(result),
                        tool_call_id=call.id,
                        name=call.name,
                    )
                )
