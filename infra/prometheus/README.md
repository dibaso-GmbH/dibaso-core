# infra/prometheus

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-03-19

## Purpose

This directory contains Prometheus scrape configuration and alert rules for local development and observability validation.

## Contents

| Path | Purpose |
|------|---------|
| `prometheus.yml` | Main scrape configuration — defines which services Prometheus collects metrics from. |
| `alerts/backend-runtime.yml` | Alert rules for backend runtime health (e.g., high error rates, latency thresholds). |

## Scrape config

`prometheus.yml` targets the backend services in the compose stack. If you add a new service that exports Prometheus metrics, add a corresponding scrape target here.

## Alert rules

`alerts/backend-runtime.yml` defines alerting thresholds for the local stack. These are development-grade rules — production deployments should maintain their own alert configuration.

## How to validate locally

```bash
# Start Prometheus as part of the full observability profile
docker compose -f compose/docker-compose.yml --profile full up -d prometheus

# Check Prometheus targets at http://localhost:9090/targets
# Verify that all expected backends report as UP
```

## Related docs

- [infra/grafana/README.md](../grafana/README.md)
- [infra/otel/README.md](../otel/README.md)
- [compose/README.md](../../compose/README.md)
