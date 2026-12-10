# infra/kosit

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-12-09

## Purpose

The KoSIT validator, the official checker for XRechnung (EN 16931), as an internal daemon for
plan 198 (`_devel/198_e_rechnung.yaml`). It is the deterministic gate of every e-invoice: the
dibaso_einvoice decoder's findings are a reading aid, this verdict decides.

## Key files

| File | Purpose |
|---|---|
| `Dockerfile` | Validator 1.6.3 standalone and the XRechnung 3.0.2 configuration (release 2026-08-31), both Apache-2.0, downloaded at build time and pinned by SHA-256; Temurin 21 JRE pinned by digest; runs as uid 10001 |

## Contract

`POST /` with the invoice XML returns the report (XML) with HTTP 200 (accept), 406 (reject) or
422 (unreadable input). `GET /server/health` serves the health check. The client is
`dibaso_einvoice.validation.validate`. Compose service `kosit-validator` exposes port 8080 on the
internal network only.

A new XRechnung release: change the configuration URL and checksum, then update the recorded
validator results in `tests/fixtures/einvoice/` together
(`tests/integration/test_einvoice_validator.py` checks them against this image).
