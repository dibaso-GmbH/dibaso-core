# infra/grafana

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-05-28

## Purpose

This directory contains Grafana dashboard definitions for the framework's local observability stack.

## Contents

| Path | Purpose |
|------|---------|
| `dashboards/ai-runtime.json` | Dashboard for AI runtime metrics (model latency, token usage, error rates). |
| `dashboards/http-overview.json` | Dashboard for HTTP request metrics across backend services. |

## How dashboards are provisioned

They are not provisioned yet: the `full` compose profile mounts this directory at `/var/lib/grafana/dashboards`, but no dashboard provider or Prometheus datasource is configured. Add a Prometheus datasource (`http://prometheus:9090`, set as default) and import the JSON files by hand.

To start Grafana locally:

```bash
docker compose -f compose/docker-compose.yml --profile full up -d grafana
```

## Relationship to observability plan

These dashboards visualize the metrics Prometheus (`infra/prometheus/`) scrapes from each service's `/metrics` endpoint. They are part of the observability stack described in `docs/architecture/observability_ai_runtime.md`.

## Related docs

- [infra/prometheus/README.md](../prometheus/README.md)
- [infra/otel/README.md](../otel/README.md)
- [compose/README.md](../../compose/README.md)
