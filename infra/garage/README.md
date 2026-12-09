# infra/garage

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-12-09

## Purpose

Garage (S3-compatible object storage) configuration for local and on-prem development. Garage is the planned object-storage layer for artifacts, evidence, and reports; no service uses it yet.

## Key files

| File | Purpose |
|------|--------|
| `garage.toml` | Main Garage configuration — defines bucket layout, API port, and storage paths. |
| `bootstrap.sh` | One-shot Garage CLI bootstrap (layout init, key import, bucket creation, permission grants). |
| `Dockerfile.bootstrap` | Minimal bootstrap image that bundles `/garage` CLI and shell runtime for init execution. |

## Role in framework

Planned uses of Garage's S3-compatible blob storage:
- **Artifact storage** — release packages, extension bundles
- **Evidence/report storage** — audit trails, activation evidence, HITL decision records
- **General object storage** — any service that needs to persist binary or large document data

## Current maturity

Garage is **planned**: no code in `apps/` or `libs/` stores or reads objects yet. It starts only with `docker compose -f compose/docker-compose.yml --profile storage up -d` and no other service waits for it. Production hardening (replication, backup, access policies) is out of scope for the current milestone.

## Runtime defaults (local compose)

- Docker image: `dxflrs/garage:v2.2.0` (fixed tag, override via `GARAGE_IMAGE`)
- Network mode: bridge (compose default)
- Single node: `replication_factor = 1`, layout assigned by `garage-bootstrap`

These defaults are optimized for local development. For multi-node clusters,
follow Garage upstream deployment guidance (including host networking and
cluster-specific RPC/public address planning).

## Automatic bootstrap in compose

The `storage` compose profile includes a one-shot `garage-bootstrap` service that:
- waits for Garage health,
- initializes single-node layout when no node role exists (`layout assign` + `layout apply --version 1`),
- imports a deterministic S3 access key via `garage key import` (if missing),
- creates the configured bucket via `garage bucket create` (if missing),
- grants permissions via `garage bucket allow` and `garage key allow --create-bucket`.

Defaults used by compose:
- access key: `GK0123456789abcdef01234567` (Garage key-ID format: `GK` + 24 hex chars)
- secret key: `0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef`
- bucket: `dibaso-artifacts`

Configuration requirement:
- `rpc_secret` must be a 32-byte hex string (`openssl rand -hex 32`).

These can be overridden through environment variables:
- `GARAGE_ACCESS_KEY`
- `GARAGE_SECRET_KEY`
- `GARAGE_BUCKET`
- `GARAGE_LAYOUT_ZONE`
- `GARAGE_LAYOUT_CAPACITY`

## Safety rules

- Treat this directory as deployment infrastructure, not application business logic.
- Never commit generated secrets, private keys, or environment-specific confidential material.
- If you change ports, routes, or service names, update compose docs and validation steps.

## Related docs

- [README.md](../../README.md)
- [compose/README.md](../../compose/README.md)
