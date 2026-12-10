"""Unit tests for AIStepExecutor on the canonical task envelope, against the in-process vLLM mock or a fake service."""

import json
from pathlib import Path

import pytest
from dibaso_ai_runtime import AIChatResponse
from dibaso_common.errors import AppError
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.engine import build_task_input_envelope, task_mapping
from dibaso_workflows.executors import ai_step
from dibaso_workflows.executors.ai_step import AIStepExecutor

_MOCK = {"provider_alias": "mock", "model_alias": "mock-model"}


@pytest.fixture(autouse=True)
def clearance_records(monkeypatch) -> list[dict]:
    records: list[dict] = []

    async def _record(pool, ctx, **record):
        records.append(record)

    async def _released(pool, ctx):
        return set()

    monkeypatch.setattr(ai_step, "record_clearance", _record)
    monkeypatch.setattr(ai_step, "active_releases", _released)
    return records


class _FakeService:
    def __init__(self, content: str) -> None:
        self.content = content
        self.requests: list = []

    async def chat(self, request):
        self.requests.append(request)
        return AIChatResponse(provider_alias="fake", model_alias="fake", content=self.content)


async def _execute(service, mapping: dict, run_input: dict | None = None, upstream=None):
    envelope = build_task_input_envelope(
        task_kind="ai_step", mapping=mapping, run_input=run_input, upstream=upstream
    )
    return await AIStepExecutor(service=service).execute(
        task={"node_key": "n1", "input_json": json.dumps(envelope)},
        run={},
        context={},
        pool=None,
        ctx=None,
    )


async def test_ai_step_unstructured_returns_text(mock_ai_service) -> None:
    result = await _execute(
        mock_ai_service(), {"user": "ping", **_MOCK, "ai_budget": {"max_tokens": 16}}
    )
    assert result.output_json["structured"] is None
    assert result.output_json["attempts"] == 1
    assert result.output_json["model_used"] == "mock-model"
    assert "text" in result.output_json


async def test_ai_step_missing_user_raises(mock_ai_service) -> None:
    with pytest.raises(AppError, match="WF_AI_MISSING_PROMPT"):
        await _execute(mock_ai_service(), {})


async def test_ai_step_provider_failure_maps_to_apperror(mock_ai_service) -> None:
    with pytest.raises(AppError, match="WF_AI_PROVIDER_FAILED"):
        await _execute(mock_ai_service("upstream_5xx"), {"user": "ping", **_MOCK})


async def test_ai_step_structured_repair_exhaustion_raises(mock_ai_service) -> None:
    mapping = {
        "user": "ping",
        **_MOCK,
        "output_schema": {"type": "object", "required": ["company_name"]},
        "ai_budget": {"max_tokens": 32, "max_repair_attempts": 1},
    }
    with pytest.raises(AppError, match="WF_AI_OUTPUT_INVALID"):
        await _execute(mock_ai_service(), mapping)


async def test_ai_step_renders_run_input_and_upstream_and_uses_stored_budget() -> None:
    service = _FakeService('{"ok": true}')
    mapping = {
        "system": "Pick from {{ upstream.prior.candidates }}",
        "user": "{{ run.input_json.address.street }} in {{run.input_json.zip}}",
        "ai_budget": {"max_tokens": 64, "deadline_ms": 1000, "temperature": 0.3},
        "output_schema": {"type": "object", "required": ["ok"]},
    }
    result = await _execute(
        service,
        mapping,
        run_input={"address": {"street": "Rue du Rhône 14"}, "zip": 1204},
        upstream={"prior": {"candidates": [{"name": "Rhône"}]}},
    )
    [request] = service.requests
    assert request.messages[-1].content == "Rue du Rhône 14 in 1204"
    assert request.messages[0].content.startswith('Pick from [{"name": "Rhône"}]')
    assert (request.max_tokens, request.deadline_ms, request.temperature) == (64, 1000, 0.3)
    assert result.output_json["structured"] == {"ok": True}


@pytest.mark.parametrize("path", ["run.input_json.missing", "upstream.prior.x", "steps.a"])
async def test_ai_step_missing_template_path_raises(path: str) -> None:
    with pytest.raises(AppError, match="WF_AI_TEMPLATE_PATH_MISSING"):
        await _execute(_FakeService("x"), {"user": "{{ " + path + " }}"}, run_input={"a": 1})


@pytest.mark.parametrize(
    ("zone", "classification", "sent"),
    [
        ("", None, False),
        ("", "PERSONAL", False),
        ("", "PUBLIK", False),
        ("", "INTERNAL", True),
        ("LOCAL", None, True),
        ("LOCAL", "PERSONAL", True),
    ],
)
async def test_ai_step_enforces_the_ai_clearance(
    monkeypatch, clearance_records, zone, classification, sent
) -> None:
    monkeypatch.setenv("DIBASO_AI_CLEARANCE_MODE", "enforce")
    monkeypatch.setenv("DIBASO_AI_ZONE", zone)
    service = _FakeService("ok")
    mapping = {"user": "{{ run.input_json.name }} {{ upstream.prior.city }}"}
    if classification:
        mapping["classification"] = classification
    run = _execute(
        service, mapping, run_input={"name": "Meyer"}, upstream={"prior": {"city": "Ulm"}}
    )
    if sent:
        await run
    else:
        with pytest.raises(AppError, match="WF_AI_DATA_NOT_CLEARED") as refused:
            await run
        assert refused.value.meta["paths"] == "run.input_json.name, upstream.prior.city"
    assert len(service.requests) == sent
    [record] = clearance_records
    assert (record["purpose"], record["name"], record["mode"]) == ("workflow_node", "n1", "enforce")
    assert record["zone"] == (zone or "EXTERNAL")
    assert {d["classification"] for d in record["columns"].values()} == {
        classification or "CONFIDENTIAL"
    }
    assert record["withheld"] == ([] if sent else ["run.input_json.name", "upstream.prior.city"])
    assert "Meyer" not in json.dumps(record)


async def test_ai_step_without_inserted_data_runs_on_an_external_model(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AI_CLEARANCE_MODE", "enforce")
    service = _FakeService("ok")
    await _execute(service, {"user": "ping"})
    assert len(service.requests) == 1


def test_task_mapping_carries_ai_budget_and_output_schema() -> None:
    path = Path(__file__).resolve().parents[2] / "examples/workflows/ai_extract_company_facts.yaml"
    compiled = compile_workflow(path.read_text(encoding="utf-8"))
    mapping = task_mapping(compiled.nodes["extract_facts"])
    assert mapping["user"] == "{{ run.input_json.text }}"
    assert mapping["ai_budget"]["max_tokens"] == 256
    assert mapping["output_schema"]["required"] == [
        "company_name",
        "industry",
        "headquarters_country",
    ]
