# Hardening plan for dibaso framework boilerplate v12.1

This document translates the eight review findings into concrete engineering work. Each section records the target outcome, implementation scope, validation strategy, and follow-up risk.

## 1. Repair the broken quickstart path

### Problem
The shipped compose file and GitHub Actions workflow had malformed top-level sections, which made the documented bootstrap path unreliable.

### Implementation plan
- Fix `compose/docker-compose.yml` so every runtime service is nested under `services`.
- Fix `.github/workflows/ci.yml` so all jobs are nested under `jobs`.
- Parse both files after the changes to verify that the resulting YAML structures are valid and that expected jobs/services are present.

### Changed files
- `compose/docker-compose.yml`
- `.github/workflows/ci.yml`

### Validation
- YAML parse check for both files.
- Structural check that `ui-shell` is under `services` and `frontend` is under `jobs`.

### Residual risk
The compose and workflow files are structurally valid, but end-to-end container execution was not possible in this offline environment.

## 2. Enforce composition API security and stable auth failures

### Problem
Composition endpoints were too permissive, and JWT/application errors did not have a stable framework-level error mapping.

### Implementation plan
- Require authenticated `SecurityContext` on all composition endpoints.
- Add role-based authorization for activation.
- Register a shared `AppError` handler on FastAPI apps.
- Expand security context extraction to include tenant group, tenant list, scopes, and client roles.
- Add auth startup guardrails so obviously unsafe production-style configs fail fast.

### Changed files
- `libs/dibaso_common/src/dibaso_common/errors.py`
- `libs/dibaso_common/src/dibaso_common/security/deps.py`
- `libs/dibaso_common/src/dibaso_common/security/security_context.py`
- `libs/dibaso_common/src/dibaso_common/security/keycloak.py`
- `libs/dibaso_common/src/dibaso_common/security/guardrails.py`
- `apps/core_api/src/core_api/main.py`
- `apps/agent_api/src/agent_api/main.py`
- `apps/knowledge_service/src/knowledge_service/main.py`
- `apps/mcp_server/src/mcp_server/main.py`
- `libs/dibaso_composition/src/dibaso_composition/api.py`

### Validation
- Unit tests for role/scopes extraction and `require_any_role`.
- API tests verifying `/v1/extensions/plan` requires auth in Keycloak mode.
- API tests verifying `/v1/extensions/activate` rejects non-admin callers before DB work.

### Residual risk
The Keycloak branch still depends on optional runtime libraries and live OIDC/JWKS access; those paths were hardened but not fully exercised here.

## 3. Make extension versioning real

### Problem
Bundle manifests pinned versions, but registry/discovery and planning ignored them.

### Implementation plan
- Make packages and bundles version-addressable in the registry.
- Fail on duplicate manifests for the same `id@version`.
- Require bundle extension references to pin a version.
- Resolve exact versions during planning and carry version metadata through the plan.

### Changed files
- `libs/dibaso_composition/src/dibaso_composition/registry.py`
- `libs/dibaso_composition/src/dibaso_composition/validator.py`
- `libs/dibaso_composition/src/dibaso_composition/models.py`
- `libs/dibaso_composition/src/dibaso_composition/activator.py`
- `tests/unit/test_core_composition_framework.py`

### Validation
- Unit tests for versioned discovery keys.
- Unit tests for bundle version pin enforcement.
- Unit tests for duplicate versioned manifest rejection.
- API test for plan responses carrying `selected_extension_refs`.

### Residual risk
The authoritative registry is still filesystem-based; the framework-owned DB tables remain persistence/audit structures rather than the source of publication truth.

## 4. Make activation transactional and honest about its lifecycle stage

### Problem
Activation previously wrote partial state with no transaction boundary and implied more runtime behavior than it actually performed.

### Implementation plan
- Wrap activation persistence in a DB transaction.
- Persist the plan, snapshot, activation record, and queued test runs atomically.
- Return explicit lifecycle fields that distinguish recorded activation from runtime application.
- Set status to `READY_TO_APPLY` or `PENDING_REVIEW` instead of implying completion.

### Changed files
- `libs/dibaso_composition/src/dibaso_composition/activator.py`
- `libs/dibaso_composition/src/dibaso_composition/api.py`
- `docs/architecture/core_composition_framework.md`
- `README.md`
- `libs/dibaso_composition/README.md`
- `apps/core_api/README.md`

### Validation
- Unit tests for deterministic plans and versioned refs.
- Integration test update for activation persistence and queued test-run rows.
- Documentation review to align code and docs.

### Residual risk
Runtime application of a compiled snapshot, migration execution, and actual test execution are still downstream responsibilities and are not performed by `/v1/extensions/activate`.

## 5. Replace in-memory HITL review state with durable workflow state

### Problem
Master-data duplicate review state lived in process memory, which was unsafe for restarts, scaling, and auditing.

### Implementation plan
- Persist pending review data in `workflow.hitl_request.payload`.
- Resolve approvals/rejections against the durable row.
- Record approver metadata and the final decision in the stored payload.

### Changed files
- `apps/agent_api/src/agent_api/master_data_chat.py`
- `tests/integration/test_master_data_chat_hitl.py`

### Validation
- Integration test updated to verify `workflow.hitl_request` persistence on create and approval.
- Compile checks on updated agent code.

### Residual risk
The durable workflow row is now the source of truth, but long-lived retention, TTL cleanup, and operational reporting are still open product decisions.

## 6. Remove hardcoded UI auth and make list requests real

### Problem
The UI shell impersonated a static dev user, and backend list APIs ignored much of the request contract for sort/filter/pagination.

### Implementation plan
- Add a server-side backend proxy that forwards real auth headers when present.
- Keep env-driven dev fallback headers only as a server-side local-development fallback.
- Proxy `/api/session` from the backend instead of returning a fake session.
- Remove client-side hardcoded principal IDs.
- Implement server-side pagination, sorting, quick filter, and basic filter operators in the list API.

### Changed files
- `apps/ui_shell/src/hooks.server.ts`
- `apps/ui_shell/src/app.d.ts`
- `apps/ui_shell/src/lib/server/backend.ts`
- `apps/ui_shell/src/routes/api/backend/[...path]/+server.ts`
- `apps/ui_shell/src/routes/api/session/+server.ts`
- `apps/ui_shell/src/lib/api/client.ts`
- `apps/ui_shell/src/lib/api/auth.ts`
- `apps/ui_shell/src/routes/(app)/+layout.server.ts`
- `apps/ui_shell/src/routes/(app)/e/[entity]/list/+page.server.ts`
- `apps/ui_shell/src/routes/(app)/e/[entity]/list/+page.svelte`
- `apps/ui_shell/src/routes/(app)/e/[entity]/[id]/+page.server.ts`
- `apps/ui_shell/src/routes/(app)/reports/[reportKey]/+page.server.ts`
- `libs/dibaso_examples/src/dibaso_examples/ui_customer_views.py`
- `libs/dibaso_examples/src/dibaso_examples/session_api.py`

### Validation
- Unit tests for customer list query building.
- Manual source inspection to confirm hardcoded dev headers were removed from client-side fetch code.
- Search verification showing no remaining `DEV_HEADERS` usage.

### Residual risk
A meaningful UI typecheck/build could not be executed here because Node package installation and `pnpm` were unavailable in the container.

## 7. Replace placeholder coverage with meaningful tests

### Problem
MCP and UI test surfaces used placeholders, and several Python tests were stale relative to the new architecture.

### Implementation plan
- Replace the MCP placeholder with auth/helper coverage.
- Replace the UI placeholder with a real server-helper test.
- Update health tests to use `httpx.ASGITransport` instead of the incompatible `TestClient` stack present in this environment.
- Add unit tests for security deps, versioned composition, and list query generation.
- Update integration tests to the new activation and durable HITL behavior.
- Make test collection resilient to missing optional integration dependencies by skipping instead of erroring.

### Changed files
- `apps/mcp_server/tests/test_mcp_server_auth_helpers.py`
- `apps/ui_shell/tests/component/backend.server.test.ts`
- `apps/core_api/tests/test_core_api_health.py`
- `apps/agent_api/tests/test_agent_api_health.py`
- `apps/core_api/tests/test_composition_api_security.py`
- `tests/unit/test_core_composition_framework.py`
- `tests/unit/test_security_deps.py`
- `tests/unit/test_ui_customer_views_query_builder.py`
- `tests/unit/test_sqlalchemy_metadata.py`
- `tests/integration/test_session_api.py`
- `tests/integration/test_core_composition_framework_api.py`
- `tests/integration/test_master_data_chat_hitl.py`
- `tests/integration/test_ui_omnibar_execute_api.py`
- `tests/integration/test_alembic_customer_notes_revision.py`
- `tests/integration/test_vllm_openai_mock.py`
- `tests/conftest.py`
- `pyproject.toml`

### Validation
- Executed Python test sweep: `39 passed, 18 skipped`.
- Skips correspond to unavailable optional dependencies or Docker-backed integration infrastructure.

### Residual risk
The frontend test was added but not executed here because the environment lacks `pnpm`, workspace installs, and internet access.

## 8. Improve reproducibility and pin external moving parts

### Problem
`latest` image tags and unpinned local auth defaults made the environment less reproducible. Lockfiles were also missing.

### Implementation plan
- Replace floating infra image tags with explicit versions.
- Add env examples for backend/UI wiring and dev auth fallback configuration.
- Add startup guardrails for insecure auth settings.
- Attempt lockfile generation where tooling is available.

### Changed files
- `.env.example`
- `compose/docker-compose.yml`
- `libs/dibaso_common/src/dibaso_common/security/guardrails.py`

### Validation
- Compose file structural validation.
- Manual review confirming pinned images for Keycloak, Garage, and OTEL Collector.

### Residual risk
Actual `Cargo.lock`, `pnpm-lock.yaml`, and Python lockfiles could not be generated in this offline container because the required package managers either were unavailable or could not reach upstream registries.
