# Observability + AI Runtime (Phase 1)

This document describes the shared observability substrate and AI runtime resilience layer used across all dibaso backend services.

## Quick Start — Local Observability Stack

```bash
# Start the full compose stack (includes Prometheus + Grafana)
docker compose -f compose/docker-compose.yml --profile full up -d

# Verify services are healthy
curl http://localhost:8010/health   # core-api
curl http://localhost:8020/health   # agent-api
curl http://localhost:8030/health   # mcp-server

# View metrics
curl http://localhost:8010/metrics

# Prometheus UI
open http://localhost:9090

# Grafana dashboards
open http://localhost:3000
```

## Request Correlation

All backend services emit and forward correlation headers:

| Header | Purpose |
|--------|---------|
| `x-request-id` | Unique request ID, generated at entry point if missing |
| `traceparent` | W3C Trace Context for distributed tracing |

The `RequestContextMiddleware` binds these to a `RequestContext` contextvar on each request, making them available to logging, metrics, audit, and trace emission.

### UI shell

The UI shell has no server render (plan 209). The browser calls the backends through the Caddy proxy of the ui-shell image, which adds no `x-request-id` and no `traceparent`. The `RequestContextMiddleware` of each backend makes an `x-request-id` for a request that has none.

## Structured Logging

All services use `DibasoJsonFormatter` which emits structured JSON logs including:
- `timestamp`, `level`, `logger`, `event`, `message`
- `service`, `version`, `environment`
- `request_id`, `trace_id`, `route`, `method`, `principal_type`
- `status_code`, `duration_ms` (on request completion)
- `payload` (with automatic redaction of sensitive fields)

Configure via environment variables:
- `DIBASO_LOG_LEVEL` — log level (default: `info`)
- `DIBASO_LOG_FORMAT` — `json` or `text` (default: `json`)
- `DIBASO_LOG_REDACTION_MODE` — `mask` or `drop` (default: `mask`)

## Metrics

All services expose `/metrics` in Prometheus exposition format.

### HTTP Metrics
| Metric | Type | Labels |
|--------|------|--------|
| `dibaso_http_requests_total` | Counter | service, method, path, status_class |
| `dibaso_http_request_duration_seconds` | Histogram | service, method, path |

### AI Runtime Metrics
| Metric | Type | Labels |
|--------|------|--------|
| `dibaso_ai_requests_total` | Counter | service, provider_alias, model_alias, operation, status |
| `dibaso_ai_request_duration_seconds` | Histogram | service, provider_alias, model_alias, operation |
| `dibaso_ai_tokens_total` | Counter | service, provider_alias, model_alias, token_type |
| `dibaso_ai_retries_total` | Counter | service, provider_alias, model_alias, operation |
| `dibaso_ai_fallback_total` | Counter | service, from_provider, from_model, to_provider, to_model, operation |
| `dibaso_ai_circuit_open` | Gauge | service, provider_alias, model_alias, operation |
| `dibaso_ai_first_token_seconds` | Histogram | service, provider_alias, model_alias, operation |
| `dibaso_ai_concurrency_rejections_total` | Counter | service, provider_alias, model_alias, operation |

### HITL Metrics
| Metric | Type | Labels |
|--------|------|--------|
| `dibaso_hitl_requests_total` | Counter | service, kind, status |
| `dibaso_hitl_decision_duration_seconds` | Histogram | service, kind, decision |

`dibaso_workflows` records both with `service=dibaso-workflows`, `kind=workflow_task`: a `human_form` approval gate counts a request (`status=WAITING_APPROVAL`), and `control.approve_task` / `control.reject_task` observe the seconds since the task was created (`decision=approved|rejected`). The "HITL Requests" panel in `infra/grafana/dashboards/http-overview.json` plots the counter.

### Other Metrics
| Metric | Type | Labels |
|--------|------|--------|
| `dibaso_push_delivery_total` | Counter | service, channel, status |
| `dibaso_push_delivery_duration_seconds` | Histogram | service, channel |
| `dibaso_worker_heartbeat_total` | Counter | service, status |

### Composition / Activation Metrics (Phase 2)
| Metric | Type | Labels |
|--------|------|--------|
| `dibaso_activation_attempts_total` | Counter | bundle_id, status |
| `dibaso_activation_duration_seconds` | Histogram | bundle_id |
| `dibaso_activation_failures_total` | Counter | bundle_id, failure_stage |
| `dibaso_suite_run_duration_seconds` | Histogram | bundle_id |

**Label cardinality rule**: Never use tenant_id, principal_id, raw request_id, or raw prompts as metric labels.

## Distributed Tracing

Tracing is initialized via `init_tracing(service_name)` using OpenTelemetry SDK with OTLP gRPC exporter. Configure via:
- `DIBASO_OTLP_ENDPOINT` — OTLP collector endpoint
- `DIBASO_OTEL_SAMPLE_RATIO` — sampling ratio (default: 1.0)

### Span naming convention

| Span | Description |
|------|-------------|
| `db.rls.bind` | RLS session variable binding |
| `db.query.<name>` | Named database queries |
| `ai.request` | AI runtime chat request |
| `ai.retry_wait` | Retry backoff sleep |
| `worker.heartbeat` | Worker heartbeat cycle |
| `tool.<name>` | MCP/agent tool execution |
| `composition.plan.create` | Activation plan creation (Phase 2) |
| `composition.planner.resolve_order` | Extension dependency resolution (Phase 2) |
| `composition.activation.execute` | Full activation execution (Phase 2) |
| `composition.activation.migrations` | Migration execution step (Phase 2) |
| `composition.activation.suite_run` | Test suite execution step (Phase 2) |
| `composition.activation.snapshot_publish` | Snapshot publication step (Phase 2) |

Span attributes are automatically redacted via `add_safe_span_attributes` to prevent sensitive data leaking into traces.

## Redaction

The `redaction.py` module provides `redact_value` and `redact_mapping` with configurable `mask`/`drop` modes. Sensitive keys include:
`authorization`, `api_key`, `x-api-key`, `push_auth_secret`, `auth_secret`, `p256dh`, `prompt`, `response_body`, `iban`, `secret`, `password`, `token`.

Redaction is applied:
- In structured log payloads (automatic via `DibasoJsonFormatter`)
- In error envelopes (via `AppError` serialization)
- In span attributes (via `add_safe_span_attributes`)

## AI Runtime Resilience

### Architecture

```
AIChatRequest → AIRuntimeService
  → circuit breaker check
    → concurrency gate (semaphore)
      → retry loop (jittered exponential backoff)
        → deadline budget check
          → OpenAI-compatible HTTP call
  → on failure: fallback chain iteration
```

### Deadlines
Every request carries `deadline_ms`. `AIRuntimeService.chat` starts one `Deadline` that covers every retry and every fallback model; each attempt gets only the time left and needs at least 50 ms of it, otherwise it fails with `AI_DEADLINE_EXCEEDED` without calling the provider. The HTTP timeout of an attempt is `min(DIBASO_AI_TIMEOUT_SECONDS, time left)`.

### Retries
`retry_async` implements jittered exponential backoff:
- Respects `retryable` flag on errors
- Emits `dibaso_ai_retries_total` metric and structured retry log

### Circuit Breaker
Per-provider/model/operation circuit with three states:
- **closed**: normal operation
- **open**: all requests rejected after threshold failures
- **half_open**: limited trial requests after open timeout

### Concurrency
Semaphore-based limits with **queue** (await slot) or **reject** (immediate error) modes.

### Fallback Chains
Configured via `model-registry.yaml` or `DIBASO_AI_FALLBACKS` env var. On primary failure, the service iterates fallback targets (skipping same-provider duplicates).

### Streaming
`AIRuntimeService.stream_chat` records first-token latency and sends the same `max_tokens`, `temperature` and tools as `chat`. `dibaso_ai_tokens_total` counts the `usage` of a chat response, and of a stream only when the provider sends `usage` in a chunk. No retry after output starts. `asyncio.CancelledError` is trapped to record circuit failure on client disconnect.

## Model Registry

Default path: `infra/ai/model-registry.yaml`

Startup validation ensures required config fields are present and values are within bounds.

## Prometheus & Grafana

### Prometheus
- Config: `infra/prometheus/prometheus.yml`
- Scrapes all 6 backend services on their `/metrics` endpoints
- Alert rules: `infra/prometheus/alerts/backend-runtime.yml`

### Alerts
| Alert | Condition |
|-------|-----------|
| DibasoBackendDown | Service target unreachable for 2m |
| DibasoHighErrorRate | 5xx rate > 5% for 3m |
| DibasoAICircuitOpen | Circuit breaker open for 1m |
| DibasoAIHighLatency | AI p95 > 10s for 5m |
| DibasoWorkerHeartbeatFailing | Worker heartbeat errors > 3 in 5m |

### Grafana Dashboards
- `infra/grafana/dashboards/http-overview.json` — HTTP request rates, error rates, latency percentiles, HITL requests, worker heartbeats, push delivery
- `infra/grafana/dashboards/ai-runtime.json` — AI request rates, latencies, token usage, retries, fallbacks, circuit breaker state, first-token latency, concurrency rejections

## Audit

The `audit.py` module provides `write_audit_event` which persists to `audit.event_log` with `request_id` and `trace_id` from the current request context. The `make_audit_payload` helper injects correlation fields into audit payloads.

The application roles may insert and read `audit.event_log`, never update or delete it (migration 0025). `AI_DATA_CLEARANCE` rows record what each model call carried: one per MCP tool result (`object_type` `mcp_tool`) and per `ai_step` (`workflow_node`), with zone, mode, each column or prompt path with its classification, level and count, and what was withheld; no value and no prompt text ([plan 199](../../_devel/archive/199_ai_data_clearance.yaml)).

A tenant admin reads the sum with `GET /v1/ai/clearance/disclosures?since=YYYY-MM-DD` (core_api): one row per purpose (tool or workflow node), recipient (MCP client or provider/model), zone and field, with the field's classification and level, the number of calls, the calls and values that were sent, and the first and last time. It is the source for the tenant's record of processing; it states what the platform sent, not what a provider did with it.

`GET /v1/ai/clearance/fields` lists every labelled column with its classification, its level toward a local and toward an external model, and the last day of a release in force; the UI shows it under "AI access". It holds labels, no data. `POST /v1/ai/clearance/releases` (`column`, `until`, `reason`) asks to open one column toward external models for at most 90 days and starts the `ai-field-release` workflow: a `tenant_admin` other than the requester approves, and only then the system step `ai.release_field` writes the release to the tenant setting `ai-clearance.releases`. A column that is unlabelled, already readable, masked `HIDE` or `HR_SENSITIVE` is refused with `AI_RELEASE_NOT_POSSIBLE`. A release past its last day is ignored.

## Related Docs
- [Compose README](../../compose/README.md)
- [MCP Tool Schemas](./mcp_tool_schemas.md)
- [Observability Library README](../../libs/dibaso_common/src/dibaso_common/observability/README.md)
