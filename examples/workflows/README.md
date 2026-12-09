# Workflow Examples

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is
valid against `WorkflowDefinitionDSL` and can be used as a starting point for
your own workflows.

## Catalog

| File                                          | Description                              | Nodes | Key features                                              |
| --------------------------------------------- | ---------------------------------------- | ----- | --------------------------------------------------------- |
| `product_development_new_item.yaml`           | Product development lifecycle            | 8     | if-gateway, loop, timer, multi-actor                      |
| `customer_dedupe_then_extension_pivot.yaml`   | Customer dedup + extension activation    | 4     | switch-gateway, agent / human / system tasks              |
| `ai_extract_company_facts.yaml`               | AI structured extraction with HITL guard | 3     | `ai_step` with `ai_budget` + `output_schema`              |
| `address_ref_review.yaml`                     | Steward review of an address-ref change  | 3     | PLATFORM, approval `human_form`, platform-only system step |
| `street_alias_review.yaml`                    | AI street-alias proposal, steward review | 6     | PLATFORM, `ai_step` with `output_schema` and run-input templates, check step, approval `human_form` |

## Validate a definition

```bash
.venv/bin/python - <<'PY'
import yaml
from dibaso_workflows.contracts.dsl import WorkflowDefinitionDSL
from dibaso_workflows.compiler import compile_workflow

with open("examples/workflows/product_development_new_item.yaml") as f:
    data = yaml.safe_load(f)
dsl = WorkflowDefinitionDSL(**data)        # pydantic validation
compiled = compile_workflow(dsl)            # DAG validation + topological sort
print("OK:", compiled.start_node_key, "->", len(compiled.nodes), "nodes")
PY
```

`compile_workflow` will raise `AppError("WF_TASK_KIND_UNSUPPORTED")` if your
YAML uses a `task_kind` outside `NATIVE_SUPPORTED_TASK_KINDS`
(`human_form`, `ai_step`, `system_step`).

## Run a definition end-to-end (in-process)

A faithful, runnable scheduler loop. This mirrors the production worker in
[`apps/job_worker/src/job_worker/workflow_jobs.py`](../../apps/job_worker/src/job_worker/workflow_jobs.py)
(`workflow_ready_task_loop`). The signatures below are the real ones exported
by `dibaso_workflows.scheduler` and `dibaso_workflows.executors`.

> **Note on the `task` shape.** `claim_ready_tasks` returns plain `dict` rows
> (not objects). The `task_kind` lives inside `input_json` — exactly how the
> worker's `_get_task_kind` helper resolves it — defaulting to `system_step`.

```python
import json
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import (
    TaskStatus, ACTIVE_RUN_STATUSES, derive_task_outcome,
)
from dibaso_workflows.executors import get_executor
from dibaso_workflows.scheduler import (
    materialize_next_tasks,
    claim_ready_tasks,        # NOTE: plural — returns list[dict]
    start_task_attempt,
    complete_task,
    fail_task,
    emit_run_event,
    request_run_cancellation,
)
from dibaso_common.security.security_context import SecurityContext

# `compile` accepts the raw YAML text (or a WorkflowDefinitionDSL); it runs
# pydantic + DAG validation and returns a CompiledWorkflow.
compiled = compile_workflow(definition_yaml)


def resolve_task_kind(task: dict) -> str:
    """Same rule the worker uses: task_kind is nested in input_json."""
    input_json = task.get("input_json") or {}
    if isinstance(input_json, str):
        input_json = json.loads(input_json)
    return input_json.get("task_kind", "system_step")


# 1. Materialize the first batch of ready tasks (idempotent).
await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)

# 2. Worker loop — claim a batch, execute each, then re-materialize.
while True:
    tasks = await claim_ready_tasks(pool, ctx, limit=10)
    if not tasks:
        break

    for task in tasks:
        # Each task runs under an agent SecurityContext scoped to its tenant.
        task_ctx = SecurityContext(
            subject="worker",
            tenant_id=task["tenant_id"],
            principal_id=None,
            principal_type="AGENT",
            roles=frozenset({"agent_identity"}),
            claims={},
        )

        # Mark RUNNING + open an attempt row (increments attempt counter).
        await start_task_attempt(
            pool, task_ctx,
            task_id=task["task_id"],
            tenant_id=task["tenant_id"],
            executor_id="worker-1",
        )

        try:
            # Dispatch by task_kind to the concrete executor: human_form,
            # ai_step, system_step, agent_tool, robot_call, external_call.
            executor = get_executor(resolve_task_kind(task))
            result = await executor.execute(
                task=task, run={}, context={}, pool=pool, ctx=task_ctx,
            )

            if result.waiting_status:
                # Task paused for human input/approval or an async callback
                # (e.g. robot_call -> WAITING_CALLBACK). Persist the waiting
                # state; the resume path (form submit / callback) completes it.
                await emit_run_event(
                    pool, task_ctx,
                    tenant_id=task["tenant_id"],
                    run_id=task["run_id"],
                    task_id=task["task_id"],
                    event_type=f"TASK_{result.waiting_status}",
                    from_status="RUNNING",
                    to_status=result.waiting_status,
                    node_key=task["node_key"],
                    attempt_no=task["attempt"],
                )
                continue  # do NOT complete or re-materialize past a pause

            # Terminal success.
            await complete_task(
                pool, task_ctx, task["task_id"],
                output_json=result.output_json,
            )
        except Exception as exc:
            # fail_task decides RETRY_WAIT vs FAILED based on the task's
            # retry policy, and returns the resulting TaskStatus.
            await fail_task(
                pool, task_ctx, task["task_id"],
                error="WF_EXECUTOR_FAILED",
                error_json={"detail": str(exc)},
            )

    # Re-materialize so downstream nodes (and gateway branches) appear.
    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)

# 3. Outcome derivation (error_code wins over a terminal status).
outcome = derive_task_outcome(TaskStatus.COMPLETED, error_code=None)  # SUCCESS

# 4. Cancellation (human-in-the-loop). Idempotent: returns False if the run
#    was already cancellation-requested or already terminal.
await request_run_cancellation(pool, ctx, run_id)  # blocks further materialization
```

### Querying active runs

Bind the enum set as a parameter; never hardcode status strings.

```python
rows = await conn.fetch(
    "SELECT run_id FROM workflow.biz_workflow_run WHERE tenant_id = $1 AND status = ANY($2::text[])",
    tenant_id,
    list(ACTIVE_RUN_STATUSES),
)
```

## Test timer / retry behavior in microseconds

```python
from dibaso_workflows.runtime import compute_retry_at

async def test_retry_schedule(native_time_skipping):
    clock, jitter = native_time_skipping
    policy = {"max_attempts": 3, "backoff_seconds": 30}
    ts = compute_retry_at(policy, attempt_no=2, now=clock.now(), jitter=jitter)
    clock.advance(60.0)
    assert clock.now() >= ts
```

`native_time_skipping` is exported from `dibaso_workflows.testing` and yields
a `(FrozenClock, FixedJitter)` pair pinned to `2026-05-28T00:00:00Z`.

## Replaying an existing run

```python
from dibaso_workflows.replayer import NativeReplayer, CapturedEvent

events = [
    CapturedEvent(node_key="step1", event_type="TASK_QUEUED"),
    CapturedEvent(node_key="step1", event_type="TASK_COMPLETED"),
    CapturedEvent(node_key="step2", event_type="TASK_QUEUED"),
    ...
]
report = NativeReplayer(compiled).replay(events)
report.raise_if_diverged()   # AppError("WF_REPLAY_DIVERGED") + diff in meta
```

## Related docs

- [libs/dibaso_workflows/README.md](../../libs/dibaso_workflows/README.md) — portable spec
- [docs/agents/skills/workflow_engine_pattern.md](../../docs/agents/skills/workflow_engine_pattern.md) — agent contribution rules
- [docs/architecture/business_workflows.md](../../docs/architecture/business_workflows.md) — high-level architecture
- `_devel/130_native_vs_temporal.yaml` — long-term engine strategy
