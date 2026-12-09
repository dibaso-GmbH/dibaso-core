"""A stored definition with ai_step nodes runs through the job worker with a fake AIRuntimeService (plan 192 P6 D0)."""

from __future__ import annotations

import json
import uuid

import pytest
from dibaso_ai_runtime import AIChatResponse
from dibaso_common.security.security_context import SecurityContext
from dibaso_composition.registry import default_examples_dir
from dibaso_composition.workflow_definitions import ensure_core_workflow_definition
from dibaso_workflows.executors import ai_step
from dibaso_workflows.launcher import start_workflow_run
from dibaso_workflows.scheduler import claim_ready_tasks
from job_worker.workflow_jobs import _WORKER_CTX, _run_task

pytestmark = pytest.mark.integration

FACTS = {"company_name": "ACME", "industry": "Robotics", "headquarters_country": "CH"}
CHAIN = """
metadata: {slug: ai-chain, version: 0.1.0, owner: test, source_kind: CORE, enabled: true}
nodes:
  - {node_type: task, node_key: facts, task_kind: ai_step, actor_kind: AGENT,
     ai_budget: {max_tokens: 64}, input_mapping: {user: "{{ run.input_json.text }}"},
     output_schema: {name: F, json_schema: {type: object, required: [company_name]}}}
  - {node_type: task, node_key: pitch, task_kind: ai_step, actor_kind: AGENT,
     ai_budget: {max_tokens: 32, temperature: 0.5},
     input_mapping: {user: "Pitch {{ upstream.facts.structured.company_name }}"}}
edges:
  - {from_node: facts, to_node: pitch}
"""


class _FakeService:
    def __init__(self) -> None:
        self.requests: list = []

    async def chat(self, request):
        self.requests.append(request)
        return AIChatResponse(provider_alias="fake", model_alias="fake", content=json.dumps(FACTS))


@pytest.fixture
async def ctx(migrated_pool):
    ctx = SecurityContext(
        subject="tester",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="USER",
        roles=frozenset(),
        claims={},
    )
    await migrated_pool.execute(
        "INSERT INTO platform.tenant (tenant_id, tenant_group_id, name) VALUES ($1, $2, 'T')",
        ctx.tenant_id,
        uuid.uuid4(),
    )
    return ctx


@pytest.fixture
def service(monkeypatch):
    fake = _FakeService()
    monkeypatch.setattr(ai_step, "build_default_runtime_service", lambda **_: fake)
    return fake


async def _run(pool, ctx, slug: str, definition_yaml: str, text: str) -> dict[str, dict]:
    await ensure_core_workflow_definition(pool, ctx, slug=slug, definition_yaml=definition_yaml)
    run = await start_workflow_run(pool, ctx, slug=slug, input_json={"text": text}, platform=True)
    while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
        await _run_task(pool, claimed[0], 30)
    assert (
        await pool.fetchval(
            "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1", run.run_id
        )
        == "COMPLETED"
    )
    rows = await pool.fetch(
        "SELECT node_key, output_json FROM workflow.biz_task_instance WHERE run_id = $1",
        run.run_id,
    )
    return {r["node_key"]: json.loads(r["output_json"]) for r in rows}


async def test_example_ai_extract_company_facts_runs_from_stored_definition(
    migrated_pool, ctx, service
):
    yaml_text = (default_examples_dir() / "workflows" / "ai_extract_company_facts.yaml").read_text(
        encoding="utf-8"
    )
    outputs = await _run(migrated_pool, ctx, "ai-extract-company-facts", yaml_text, "ACME text")

    assert outputs["extract_facts"]["structured"] == FACTS
    [request] = service.requests
    assert request.messages[-1].content == "ACME text"
    assert request.messages[0].content.startswith("Extract structured company facts")
    assert (request.max_tokens, request.deadline_ms) == (256, 90000)
    assert request.model_alias == "cyankiwi/Mistral-Small-4-119B-2603-AWQ-4bit"


async def test_downstream_ai_step_renders_upstream_output(migrated_pool, ctx, service):
    outputs = await _run(migrated_pool, ctx, "ai-chain", CHAIN, "ACME text")

    assert set(outputs) == {"facts", "pitch"}
    first, second = service.requests
    assert first.messages[-1].content == "ACME text"
    assert second.messages[-1].content == "Pitch ACME"
    assert (second.max_tokens, second.temperature) == (32, 0.5)
