# infra/otel

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-05-28

## Purpose

OpenTelemetry Collector configuration and observability-stack integration for local/on-prem development. The OTEL Collector is the central telemetry pipeline for the framework.

## Key files

| File | Purpose |
|------|--------|
| `otel-collector.yml` | Collector pipeline configuration — defines receivers, processors, and exporters for traces, metrics, and logs. |

## OTEL Collector role

The collector acts as the single ingestion point for all telemetry from backend services:
- **Traces** — distributed traces from `core-api`, `agent-api`, `mcp-server`, and other services are exported here via OTLP.
- **Metrics** — runtime metrics (request latency, AI model call duration, error rates) are collected and forwarded to Prometheus.
- **Logs** — structured log events can be routed through the collector for centralized processing.

## Trace / metric / log expectations

- All Python backend services use the `dibaso_common` observability helpers to export OTLP telemetry.
- The collector forwards metrics to Prometheus and traces to the configured backend (currently stdout/debug in local dev).
- Grafana dashboards (`infra/grafana/`) visualize the metrics scraped by Prometheus.

## Validation

```bash
# Start the OTEL collector (included in the basic compose profile)
docker compose -f compose/docker-compose.yml up -d otel-collector

# Verify the collector is receiving spans
docker compose -f compose/docker-compose.yml logs otel-collector
```

## Safety rules

- Treat this directory as deployment infrastructure, not application business logic.
- Never commit generated secrets, private keys, or environment-specific confidential material.
- If you change ports, routes, or service names, update compose docs and validation steps.

## Related docs

- [docs/architecture/observability_ai_runtime.md](../../docs/architecture/observability_ai_runtime.md)
- [infra/prometheus/README.md](../prometheus/README.md)
- [infra/grafana/README.md](../grafana/README.md)
- [compose/README.md](../../compose/README.md)
- [libs/dibaso_common/src/dibaso_common/observability/README.md](../../libs/dibaso_common/src/dibaso_common/observability/README.md)
