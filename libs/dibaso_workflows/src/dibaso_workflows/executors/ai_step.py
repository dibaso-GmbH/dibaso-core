"""AI step executor — runs an LLM call through dibaso_ai_runtime.

Contract (read from ``task["input_json"]``):
    system           : str             — system prompt (optional)
    user             : str             — user prompt (required)
    provider_alias   : str             — model registry provider alias (default: env)
    model_alias      : str             — model alias (default: env)
    output_schema    : dict | None     — JSON Schema enforced on output
    extra_body       : dict | None     — passed to provider (e.g. vLLM guided_json)

Budget is read from ``task["ai_budget"]`` (dict mirroring AITaskBudget).

All LLM calls go through ``dibaso_ai_runtime.AIRuntimeService`` —
no raw httpx, no openai SDK in this module.

Output_json shape:
    {
        "text": <raw model text>,
        "structured": <parsed JSON if output_schema given>,
        "usage": {prompt_tokens, completion_tokens, total_tokens},
        "model_used": <model alias actually called>,
        "provider_used": <provider alias actually called>,
        "attempts": <int>,
        "upstream_request_id": <str|None>,
    }
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

from dibaso_ai_runtime import (
    AIChatMessage,
    AIChatRequest,
    AIRuntimeService,
    build_default_runtime_service,
)
from dibaso_ai_runtime.errors import AIRuntimeError
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor

log = logging.getLogger("dibaso.workflows.ai_step")

_REPAIR_SYSTEM_SUFFIX = (
    "\n\nYou MUST respond with a single valid JSON document that matches the provided "
    "JSON Schema. Do not include any prose, code fences, or commentary outside the JSON."
)


def _coerce_int(value: Any, default: int) -> int:
    try:
        return int(value)
    except TypeError, ValueError:
        return default


def _coerce_float(value: Any, default: float) -> float:
    try:
        return float(value)
    except TypeError, ValueError:
        return default


def _extract_json(text: str) -> Any:
    """Best-effort JSON extraction. Tolerates ```json fences and surrounding prose."""
    s = text.strip()
    if s.startswith("```"):
        # strip first fence line and trailing fence
        first_nl = s.find("\n")
        if first_nl != -1:
            s = s[first_nl + 1 :]
        if s.rstrip().endswith("```"):
            s = s.rstrip()[:-3]
    s = s.strip()
    # try direct parse first
    try:
        return json.loads(s)
    except Exception:
        pass
    # try to find the largest {...} or [...] block
    for opener, closer in (("{", "}"), ("[", "]")):
        start = s.find(opener)
        end = s.rfind(closer)
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(s[start : end + 1])
            except Exception:
                continue
    raise ValueError("could not parse JSON from model output")


def _validate_against_schema(data: Any, schema: dict[str, Any]) -> None:
    """Validate ``data`` against a JSON Schema. Uses jsonschema if installed,
    otherwise a minimal type/required check sufficient for the smoke test."""
    try:
        import jsonschema  # type: ignore

        jsonschema.validate(instance=data, schema=schema)  # type: ignore[arg-type]
        return
    except ModuleNotFoundError:
        pass
    # Minimal fallback: type=object + required keys
    if schema.get("type") == "object":
        if not isinstance(data, dict):
            raise ValueError(f"expected object, got {type(data).__name__}")
        for key in schema.get("required", []):
            if key not in data:
                raise ValueError(f"missing required field: {key}")
    elif schema.get("type") == "array" and not isinstance(data, list):
        raise ValueError(f"expected array, got {type(data).__name__}")


class AIStepExecutor(TaskExecutor):
    """Executor for ``ai_step`` tasks."""

    def __init__(self, service: AIRuntimeService | None = None) -> None:
        self._service = service

    def _service_for(self, task: dict) -> AIRuntimeService:
        if self._service is not None:
            return self._service
        return build_default_runtime_service(service_name="workflow.ai_step")

    @log_call("execute")
    async def execute(
        self,
        task: dict,
        run: dict,
        context: dict,
        pool: Any,
        ctx: SecurityContext,
    ) -> ExecutorResult:
        node_key = task.get("node_key", "ai_step")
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

        budget = task.get("ai_budget") or {}
        max_tokens = _coerce_int(budget.get("max_tokens"), 512)
        deadline_ms = _coerce_int(budget.get("deadline_ms"), 60000)
        max_repair_attempts = _coerce_int(budget.get("max_repair_attempts"), 2)
        temperature = _coerce_float(budget.get("temperature"), 0.0)

        service = self._service_for(task)

        messages: list[AIChatMessage] = []
        effective_system = system or ""
        if output_schema is not None:
            effective_system = (effective_system + _REPAIR_SYSTEM_SUFFIX).strip()
            effective_system += "\n\nJSON Schema:\n" + json.dumps(output_schema)
        if effective_system:
            messages.append(AIChatMessage(role="system", content=effective_system))
        messages.append(AIChatMessage(role="user", content=user))

        attempts = 0
        last_text = ""
        last_validation_error: str | None = None
        max_total_attempts = 1 + (max_repair_attempts if output_schema is not None else 0)

        while attempts < max_total_attempts:
            attempts += 1
            request = AIChatRequest(
                provider_alias=provider_alias,
                model_alias=model_alias,
                messages=list(messages),
                max_tokens=max_tokens,
                temperature=temperature,
                deadline_ms=deadline_ms,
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

            last_text = response.content
            if output_schema is None:
                return ExecutorResult(
                    output_json={
                        "text": last_text,
                        "structured": None,
                        "usage": response.usage.model_dump(),
                        "model_used": response.model_alias,
                        "provider_used": response.provider_alias,
                        "attempts": attempts,
                        "upstream_request_id": response.upstream_request_id,
                    },
                )

            # Structured-output path: parse + validate, repair if needed.
            try:
                parsed = _extract_json(last_text)
                _validate_against_schema(parsed, output_schema)
            except Exception as exc:
                last_validation_error = str(exc)
                log.info(
                    "ai_step_repair",
                    extra={
                        "event": "ai_step_repair",
                        "payload": {
                            "node": node_key,
                            "attempt": attempts,
                            "error": last_validation_error,
                        },
                    },
                )
                if attempts >= max_total_attempts:
                    break
                messages.append(AIChatMessage(role="assistant", content=last_text))
                messages.append(
                    AIChatMessage(
                        role="user",
                        content=(
                            "Your previous response was not valid against the JSON Schema. "
                            f"Validation error: {last_validation_error}. "
                            "Reply with ONLY the corrected JSON document."
                        ),
                    )
                )
                continue

            return ExecutorResult(
                output_json={
                    "text": last_text,
                    "structured": parsed,
                    "usage": response.usage.model_dump(),
                    "model_used": response.model_alias,
                    "provider_used": response.provider_alias,
                    "attempts": attempts,
                    "upstream_request_id": response.upstream_request_id,
                },
            )

        raise AppError(
            "WF_AI_OUTPUT_INVALID",
            meta={
                "node": node_key,
                "attempts": attempts,
                "last_error": last_validation_error or "",
            },
        )
