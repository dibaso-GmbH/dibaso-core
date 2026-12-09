# job_worker

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-09

## Purpose
`job_worker` is a **scaffold** for the framework-side background execution surface. It is the right place for scheduled jobs, long-running tasks, and maintenance work that should not run on synchronous API request paths.

> **Implementation status:** Runs a heartbeat loop, a collaboration event poll loop, the workflow loops and the reference address load loop.
> **Roadmap:** Will gain ontology compile/projection jobs in Phase 3 (Semantic Foundation) and more mature job patterns in Phase 6 (Advanced Agent Platform). See `ROADMAP.md`.

## Responsibilities
- expose health/metrics for worker processes
- host background or admin-style endpoints when needed
- provide a place for future queue/heartbeat/report workers
- define the job contract (`contracts.py`) so other services can dispatch jobs

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
python -m job_worker.main
```

Build image:
```bash
docker build -f apps/job_worker/Dockerfile -t dibaso/job-worker:local .
```

## Key endpoints
- `/health`
- `/metrics`

## Job contract

The job contract is defined in `src/job_worker/contracts.py` and can be
imported by other services to dispatch jobs without depending on the worker
implementation.

### Types

| Type | Purpose |
|------|---------|
| `JobType` | Enum of known job types (`heartbeat`, `collab.fan_out`, `collab.inbox_deliver`, `collab.push_deliver`, `collab.cleanup`, `report.generate`, `extension.activate`) |
| `JobStatus` | Lifecycle enum: `pending` → `running` → `completed` / `failed` / `retrying` / `cancelled` |
| `JobRequest` | Dispatch envelope: `job_id`, `job_type`, `tenant_id`, `payload`, `priority`, `max_attempts` |
| `JobResult` | Completion envelope: `job_id`, `status`, `result`, `error_message`, `attempt` |

### Dispatch mechanism (future)

The exact dispatch mechanism is not yet implemented. Candidates:
- **Postgres LISTEN/NOTIFY** — simplest, no new infrastructure
- **Polling a `platform.job_queue` table** — durable, auditable
- **In-process asyncio queue** — for co-located dev/test scenarios

### Integration with collaboration (006)

The collaboration foundation is implemented in `collaboration_jobs.py`:
- **Fan-out**: takes up to 100 events with `fanned_out_at IS NULL`, gives every current member (`active_from`/`active_to`) of the groups linked to the event's resource one `notification_inbox` row, except the actor and, for internal-only content (the scope of the event's thread, else of the resource link), vendor and customer principals; it stamps `fanned_out_at`, in one statement; events without recipients are stamped too, and the unique (tenant, principal, event) key keeps retries free of duplicates
- **Push delivery**: marks up to 100 pending inbox rows `DELIVERED` and records a `push` attempt for each; no Web Push message is sent yet
- **Cleanup**: once an hour, deletes delivery attempts older than `DIBASO_COLLAB_ATTEMPT_RETENTION_DAYS` (default: 30)

The poll loop runs alongside the heartbeat loop via `collab_poll_loop()` in `collaboration_jobs.py`. Poll interval is controlled by `DIBASO_COLLAB_POLL_SECONDS` (default: 5s).

### Reference addresses (plan 192)

`reference_address_loop()` (`reference_address_jobs.py`) loads each country in `DIBASO_REFERENCE_ADDRESS_SOURCES` through `dibaso_address` every `DIBASO_REFERENCE_ADDRESS_INTERVAL_S` seconds (default: 1 day); a failing country is logged and the others still load. After the loads of a cycle it runs the address-ref backfill that `main.py` passes in (`dibaso_examples.master_data.backfill_address_refs`); its reviews are `address-ref-review` workflow runs, applied by the platform-only system step `apply_address_ref_review` registered in `main.py`. With `DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE` > 0 the backfill also starts `street-alias-review` runs (plan 192 P6); their `ai_step` runs in this worker through `AIRuntimeService`, and the platform-only system steps `check_street_alias_proposal` and `apply_street_alias` are registered in `main.py` too.

## Depends on
- `libs/dibaso_common`
- `libs/dibaso_collaboration`
- `libs/dibaso_address`
- workflow tables in the framework schema

## Related docs
- `README.md`
- `ROADMAP.md`
- `apps/job_worker/AGENT_CHECKLIST.md`

## Contributor notes
- Read the local `AGENT_CHECKLIST.md` before making non-trivial changes.
- Keep examples, tests, and docs aligned with behavior.
- Prefer extending shared libraries over duplicating cross-cutting logic here.

## Runtime contract

Every dibaso backend service implements this minimum contract:

| Capability | Requirement |
|-----------|-------------|
| **Health** | `GET /health` returns `{"status": "ok", "service": "<name>"}` |
| **Metrics** | `GET /metrics` returns Prometheus exposition format |
| **Startup** | Uses `lifespan` async context manager for init/shutdown |
| **Request correlation** | `RequestContextMiddleware` binds `x-request-id` and `traceparent` |
| **Structured logging** | JSON logs via `configure_logging(SERVICE_NAME)` with request context |
| **Tracing** | `init_tracing(SERVICE_NAME)` with OTLP exporter |
| **Error handling** | `register_exception_handlers(app)` with `AppError` envelope |
| **HTTP security** | `configure_http_security(app)` for HTTPS redirect / trusted hosts |
| **Auth guard** | `enforce_safe_auth_configuration()` at startup |

See `docs/architecture/observability_ai_runtime.md` for details.

## Milestone status
Phase 1 is **signed off**. `job_worker` participates through background job consistency, metrics exposure, and resilience/load validation. See `ROADMAP.md` for current phase status.
