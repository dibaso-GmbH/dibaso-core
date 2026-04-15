# infra/grafana

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-03-19

## Purpose

This directory contains Grafana dashboard definitions for the framework's local observability stack.

## Contents

| Path | Purpose |
|------|---------|
| `dashboards/ai-runtime.json` | Dashboard for AI runtime metrics (model latency, token usage, error rates). |
| `dashboards/http-overview.json` | Dashboard for HTTP request metrics across backend services. |

## How dashboards are provisioned

Dashboards are provisioned automatically when the Grafana container starts as part of the `full` compose profile. The compose stack mounts this directory into Grafana's provisioning path.

To start Grafana locally:

```bash
docker compose -f compose/docker-compose.yml --profile full up -d grafana
```

## Relationship to observability plan

These dashboards visualize the metrics exported by the OpenTelemetry Collector (`infra/otel/`) and scraped by Prometheus (`infra/prometheus/`). They are part of the observability stack described in `docs/architecture/observability_ai_runtime.md`.

## Related docs

- [infra/prometheus/README.md](../prometheus/README.md)
- [infra/otel/README.md](../otel/README.md)
- [compose/README.md](../../compose/README.md)
