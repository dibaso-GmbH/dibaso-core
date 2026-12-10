"""AI step executor — runs one LLM call through dibaso_ai_runtime.AIRuntimeService (no raw httpx or SDKs).

Reads the canonical task envelope ``{task_kind, mapping, run_input, upstream}``. ``mapping`` holds
``user`` (required), ``system``, ``provider_alias`` and ``model_alias`` (default: env), and the
node's ``ai_budget`` and ``output_schema`` JSON Schema stored there by the launcher and scheduler.
``system`` and ``user`` may hold ``{{ run.input_json.<path> }}`` and ``{{ upstream.<node_key>.<path> }}``:
a dotted lookup only (strings inserted as is, other values as JSON text); a missing path raises
``WF_AI_TEMPLATE_PATH_MISSING``.

AI data clearance (plan 199): inserted run data has the class of its column (``CONFIDENTIAL``) unless
``mapping.classification`` states another; the tenant may release that column. The model is external unless ``DIBASO_AI_ZONE=LOCAL``; data
an external model may not read fails the step with ``WF_AI_DATA_NOT_CLEARED`` before any call under
``DIBASO_AI_CLEARANCE_MODE=enforce``. Every step leaves an ``AI_DATA_CLEARANCE`` audit row: the paths
with classification and level, the prompt hash, and under ``withheld`` every path when the call was refused.

Output_json: ``text``, ``structured`` (parsed JSON when ``output_schema`` is set), ``usage``,
``model_used``, ``provider_used``, ``attempts``, ``upstream_request_id``.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import logging
import os
import re
from typing import Any

import jsonschema
from dibaso_ai_runtime import (
    AIChatMessage,
    AIChatRequest,
    AIRuntimeService,
    build_default_runtime_service,
)
from dibaso_ai_runtime.errors import AIRuntimeError
from dibaso_common.db import metadata
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.clearance import (
    active_releases,
    ai_level,
    column_labels,
    record_clearance,
)
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_setting

from dibaso_workflows.contracts.dsl import AITaskBudget
from dibaso_workflows.executors.base import ExecutorResult, TaskExecutor, task_envelope

log = logging.getLogger("dibaso.workflows.ai_step")

_REPAIR_SYSTEM_SUFFIX = (
    "\n\nYou MUST respond with a single valid JSON document that matches the provided "
    "JSON Schema. Do not include any prose, code fences, or commentary outside the JSON."
)
_TEMPLATE = re.compile(r"\{\{(.*?)\}\}")
_LABELS = column_labels(metadata)
_SOURCE = {
    "run": "workflow.biz_workflow_run.input_json",
    "upstream": "workflow.biz_task_instance.output_json",
}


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


def _render(text: str, envelope: dict, node_key: str) -> str:
    roots = {
        "run": {"input_json": envelope.get("run_input") or {}},
        "upstream": envelope.get("upstream") or {},
    }

    def value(match: re.Match) -> str:
        path = match.group(1).strip()
        found: Any = roots
        for part in path.split("."):
            if not isinstance(found, dict) or part not in found:
                raise AppError("WF_AI_TEMPLATE_PATH_MISSING", meta={"node": node_key, "path": path})
            found = found[part]
        return found if isinstance(found, str) else json.dumps(found, ensure_ascii=False)

    return _TEMPLATE.sub(value, text)


def _extract_json(text: str) -> Any:
    """Best-effort JSON extraction. Tolerates ```json fences and surrounding prose."""
    s = text.strip()
    if s.startswith("```"):
        first_nl = s.find("\n")
        if first_nl != -1:
            s = s[first_nl + 1 :]
        if s.rstrip().endswith("```"):
            s = s.rstrip()[:-3]
    s = s.strip()
    with contextlib.suppress(json.JSONDecodeError):
        return json.loads(s)
    for opener, closer in (("{", "}"), ("[", "]")):
        start = s.find(opener)
        end = s.rfind(closer)
        if start != -1 and end != -1 and end > start:
            with contextlib.suppress(json.JSONDecodeError):
                return json.loads(s[start : end + 1])
    raise ValueError("could not parse JSON from model output")


class AIStepExecutor(TaskExecutor):
    """Executor for ``ai_step`` tasks."""

    def __init__(self, service: AIRuntimeService | None = None) -> None:
        self._service = service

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
        envelope = task_envelope(task)
        mapping = envelope.get("mapping") or {}
        if not mapping.get("user"):
            raise AppError("WF_AI_MISSING_PROMPT", meta={"node": node_key, "field": "user"})
        user = _render(mapping["user"], envelope, node_key)
        system = _render(mapping.get("system") or "", envelope, node_key)
        provider_alias = mapping.get("provider_alias") or os.getenv(
            "DIBASO_AI_PROVIDER_ALIAS", "openai_compat"
        )
        model_alias = mapping.get("model_alias") or os.getenv("DIBASO_AI_MODEL_ALIAS", "default")
        zone = "LOCAL" if get_setting("DIBASO_AI_ZONE").upper() == "LOCAL" else "EXTERNAL"
        mode = get_setting("DIBASO_AI_CLEARANCE_MODE", "observe")
        released = await active_releases(pool, ctx)
        columns = {}
        for path in _TEMPLATE.findall(mapping["user"] + (mapping.get("system") or "")):
            column = _SOURCE[path.strip().split(".")[0]]
            classification, masking = (
                (mapping["classification"], None)
                if mapping.get("classification")
                else _LABELS[column]
            )
            columns[path.strip()] = {
                "classification": classification,
                "level": ai_level(classification, masking, zone, column in released),
                "count": 1,
            }
        refused = sorted(
            path for path, d in columns.items() if d["level"] != "CLEAR" and mode == "enforce"
        )
        await record_clearance(
            pool,
            ctx,
            purpose="workflow_node",
            name=node_key,
            run_id=str(task.get("run_id")),
            zone=zone,
            mode=mode,
            provider=provider_alias,
            model=model_alias,
            columns=columns,
            withheld=sorted(columns) if refused else [],
            prompt_sha256=hashlib.sha256(f"{system}\n{user}".encode()).hexdigest(),
        )
        if refused:
            raise AppError(
                "WF_AI_DATA_NOT_CLEARED", meta={"node": node_key, "paths": ", ".join(refused)}
            )
        output_schema = mapping.get("output_schema")
        budget = AITaskBudget(**(mapping.get("ai_budget") or {}))
        service = self._service or build_default_runtime_service(service_name="workflow.ai_step")

        if output_schema is not None:
            system = (system + _REPAIR_SYSTEM_SUFFIX).strip()
            system += "\n\nJSON Schema:\n" + json.dumps(output_schema)
        messages = [AIChatMessage(role="system", content=system)] if system else []
        messages.append(AIChatMessage(role="user", content=user))

        attempts = 0
        last_validation_error: str | None = None
        max_total_attempts = 1 + (budget.max_repair_attempts if output_schema is not None else 0)

        while attempts < max_total_attempts:
            attempts += 1
            request = AIChatRequest(
                provider_alias=provider_alias,
                model_alias=model_alias,
                messages=list(messages),
                max_tokens=budget.max_tokens,
                temperature=budget.temperature,
                deadline_ms=budget.deadline_ms,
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
            parsed = None
            if output_schema is not None:
                try:
                    parsed = _extract_json(last_text)
                    jsonschema.validate(instance=parsed, schema=output_schema)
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
