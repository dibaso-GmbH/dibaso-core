# Workflow Examples

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

Sample workflow definitions for the `dibaso_workflows` DSL. Each YAML file is
valid against `WorkflowDefinitionDSL` and can be used as a starting point for
your own workflows.

## Catalog

| File                                          | Description                              | Nodes | Key features                                              |
| --------------------------------------------- | ---------------------------------------- | ----- | --------------------------------------------------------- |
| `product_development_new_item.yaml`           | Product development lifecycle            | 8     | if-gateway, loop, timer, multi-actor                      |
| `customer_dedupe_then_extension_pivot.yaml`   | Customer dedup + extension activation    | 4     | switch-gateway, agent / human / system tasks              |
| `ai_extract_company_facts.yaml`               | AI structured extraction with HITL guard | 3     | `ai_step` with `ai_budget` + `output_schema`              |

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

The minimum scheduler loop, demonstrating the new APIs added in the native
hardening track:

```python
import uuid
from dibaso_workflows.compiler import compile_workflow
from dibaso_workflows.contracts.dsl import WorkflowDefinitionDSL
from dibaso_workflows.contracts.statuses import (
    TaskStatus, WorkflowRunStatus, sql_status_list, ACTIVE_RUN_STATUSES,
    derive_task_outcome,
)
from dibaso_workflows.contracts.engine import format_event_key
from dibaso_workflows.scheduler import (
    materialize_next_tasks, claim_ready_task, complete_task, fail_task,
    request_run_cancellation,
)
from dibaso_workflows.clock import SystemClock

clock = SystemClock()
compiled = compile_workflow(WorkflowDefinitionDSL(**yaml_dict))

# 1. Materialize the first batch of ready tasks (idempotent).
newly_ready = await materialize_next_tasks(
    pool, ctx, run_id, tenant_id, compiled, clock=clock,
)

# 2. Worker loop.
while True:
    claimed = await claim_ready_task(pool, ctx, worker_id="worker-1")
    if not claimed:
        break
    try:
        result = await dispatch_to_executor(claimed)  # your code
        await complete_task(
            pool, ctx, claimed.task_id, attempt_no=claimed.attempt_no,
            output_json=result.output_json, clock=clock,
            event_key=format_event_key(run_id, claimed.node_key,
                                       claimed.attempt_no, "TASK_COMPLETED"),
        )
    except Exception as exc:
        await fail_task(pool, ctx, claimed.task_id, attempt_no=claimed.attempt_no,
                        error_code="WF_EXECUTOR_FAILED", clock=clock)
    # Re-materialize so downstream nodes appear.
    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled, clock=clock)

# 3. Outcome derivation.
outcome = derive_task_outcome(TaskStatus.COMPLETED, error_code=None)  # SUCCESS

# 4. Cancellation (human-in-the-loop).
await request_run_cancellation(pool, ctx, run_id)  # blocks further materialization
```

### Querying active runs

Use enum-derived SQL helpers; never hardcode status strings.

```python
sql = f"""
    SELECT run_id FROM workflow.biz_workflow_run
    WHERE tenant_id = $1 AND status IN {sql_status_list(ACTIVE_RUN_STATUSES)}
"""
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
a `(FrozenClock, FixedJitter)` pair pinned to `2026-01-01T00:00:00Z`.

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
