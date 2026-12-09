# End-to-End Scenario Runner — Quickstart

> **Audience:** Contributors authoring or running end-to-end coverage
> against the live dev-fast stack.
> **Source plans:** `_devel/070_repo_claims_inventory.yaml`,
> `_devel/080_e2e_scenario_test_plan.yaml`,
> `_devel/110_repo_quality_governance_plan.yaml` P5.

The scenario runner ([tests/e2e/run_scenarios.py](../../tests/e2e/run_scenarios.py))
walks every claim from the repository inventory and probes the **running
dev-fast stack** (no in-process mocks for backend tests). It writes a
machine-readable summary to `tests/e2e/last_run.json`.

## Prerequisites

* `./scripts/dev_fast_up.sh` has brought up at least these services:
  * core_api  `:8010`
  * agent_api `:8020`
  * mcp_server `:8030`
  * ui_shell  `:4173`
  * keycloak  `:8081` (remapped from `8080` in dev-fast)
* `.venv/bin/python3` is present (uv-managed workspace).
* For AI scenarios you need **one** of:
  * `DIBASO_AI_DEMO_MOCK=1` — fully offline mock provider (default in CI).
  * On-prem vLLM credentials (see below).

## Run with the offline mock

```bash
DIBASO_AI_DEMO_MOCK=1 .venv/bin/python tests/e2e/run_scenarios.py
```

The mock provider returns canned content and is deterministic; all
non-AI scenarios still hit the live stack.

## Run against on-prem vLLM (live)

```bash
DIBASO_AI_LIVE=1 \
DIBASO_AI_PROVIDER_ALIAS=vllm_remote \
DIBASO_AI_BASE_URL=http://<vllm-host>:8000/v1 \
DIBASO_AI_MODEL_ALIAS=<model alias from infra/ai/model-registry.yaml> \
DIBASO_AI_API_KEY=EMPTY \
DIBASO_AI_TIMEOUT_SECONDS=90 \
.venv/bin/python tests/e2e/run_scenarios.py
```

Live AI scenarios are gated by `DIBASO_AI_LIVE=1` and SKIP otherwise.

## Reading `tests/e2e/last_run.json`

```jsonc
{
  "timestamp": 1765000000.0,
  "counts": {"PASS": 23, "FAIL": 0, "SKIP": 1, "XFAIL": 0},
  "results": [
    {"id": "SCEN-BOOT-01", "name": "...", "status": "PASS",
     "detail": "", "duration_ms": 1234, "claim_id": ""}
  ]
}
```

Statuses:

| status  | meaning                                                         |
|---------|-----------------------------------------------------------------|
| PASS    | claim verified                                                  |
| FAIL    | claim contradicted by the live stack — investigate before merge |
| SKIP    | preconditions not met (service off, env var missing) — documented |
| XFAIL   | expected to fail under known limitation                         |

## Adding a new scenario

1. Locate (or add) the claim id in `_devel/070_repo_claims_inventory.yaml`.
2. Add a scenario entry under the matching group in
   `_devel/080_e2e_scenario_test_plan.yaml` referencing the claim id.
3. Implement `scen_<group>_<n>()` in `tests/e2e/run_scenarios.py`,
   returning `(status, detail)`, and decorate it with
   `@scenario("SCEN-<GROUP>-<N>", "<name>", "<claim id>")`, which
   registers it in `SCENARIOS`, times it and turns an exception into FAIL.
4. Verify locally with the offline mock first, then with live AI if
   relevant.
5. Update the coverage badge in the parent plan if you crossed a
   coverage threshold (currently aiming for ≥ 60% of inventoried claims
   per plan 110 P3).

## CI integration

The same runner executes in
[.github/workflows/e2e-scenarios.yml](../../.github/workflows/e2e-scenarios.yml).
The workflow:

* boots dev-fast on a runner with `DIBASO_AI_DEMO_MOCK=1`;
* waits for backend health with a 180-second budget (replaces the
  thin ad-hoc warm-up — see plan 110 P2 GAP-RUNNER-01);
* runs the scenarios and uploads `last_run.json` as an artifact;
* during the bring-up window the job is `continue-on-error`. The flag
  is removed once the suite is reliably green so the job becomes a
  required check on PRs touching `apps/**`, `libs/**`, `compose/**`,
  or `tests/e2e/**`.

## Verification discipline

UI claims (rendering, layout, grid presence) are **not** verified by
this runner — DOM-level evidence is required per
[docs/agents/skills/ui_rendering_verification.md](../agents/skills/ui_rendering_verification.md).
Plan 110 P6 introduces a separate Playwright suite for that purpose.

## What `DIBASO_AI_DEMO_MOCK` does and does NOT mock

Plan 120 P11 clarification. The flag is a *narrow* convenience for
end-to-end suites that do not need a real LLM:

**Does:**

* Replaces `AIRuntimeService.chat()` with a deterministic in-process
  fixture that returns canned responses keyed by the input prompt
  hash. Use it when a scenario only needs *some* assistant turn.

**Does NOT:**

* Mock the provider health endpoint. `/v1/health` still consults the
  real provider registry — if `DIBASO_AI_PROVIDER_ALIAS` points at a
  dead URL, health goes red and the gate fails.
* Inject fake embeddings. Any code path that calls `embed()` is
  unaffected and will exercise the configured provider.
* Skip tokenizer / context budget enforcement. The mock returns plain
  text; budgets are still checked.

If your test needs **both** chat() and embeddings mocked, also set
`DIBASO_AI_PROVIDER_ALIAS=vllm_remote` against the `vllm_mock` runner
(see `infra/ai/model-registry.yaml`). Otherwise the embedding call
will hit the real provider.

