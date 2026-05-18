# infra/ai

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-03-19

## Purpose

This directory holds AI-related infrastructure configuration files for local and on-prem development — primarily model registry definitions used by the AI runtime layer.

## Contents

| File | Purpose |
|------|---------|
| `model-registry.yaml` | Defines the set of models available to the AI runtime. Used by `dibaso_ai_runtime` to resolve model identifiers to provider endpoints. |

## Configured providers

| Provider alias | Default `base_url` | Notes |
|----------------|---------------------|-------|
| `openai_compat` | `https://api.mistral.ai/v1` | Hosted Mistral; evaluation/fallback path. |
| `local_vllm` | `http://localhost:18080/v1` | Local dev vLLM (e.g. laptop). |
| `vllm_remote` | `http://10.2.12.21:8000/v1` | On-prem vLLM endpoint. Set `DIBASO_AI_PROVIDER_ALIAS=vllm_remote` (and override `DIBASO_AI_BASE_URL` per environment) to route through it. Verified live with `cyankiwi/Mistral-Small-4-119B-2603-AWQ-4bit`. |

## Current status

This directory is **current and active**. The model registry is used in local development to configure which AI models are available for agent workflows and AI-assisted features.

## Relationship to AI runtime

The files here are consumed by `libs/dibaso_ai_runtime/` at startup. Changes to model entries affect which models are available for prompt routing and agent execution. See `libs/dibaso_ai_runtime/README.md` for the runtime's provider abstraction.

## Configuration precedence

The AI runtime resolves each setting using a 4-layer precedence chain. The first non-empty value wins:

1. **Environment variable** (`DIBASO_AI_*`) — highest priority, for CI/production overrides
2. **settings.toml `[ai]` section** — local developer defaults (see `settings.toml.example` at repo root)
3. **model-registry.yaml** (this directory) — provider/model definitions and resilience defaults
4. **Hardcoded defaults** in `libs/dibaso_ai_runtime/src/dibaso_ai_runtime/config.py`

The TOML settings path is controlled by the `DIBASO_SETTINGS` env var (default: `settings.toml`).

The common settings loader in `libs/dibaso_common` intentionally skips the `[ai]` section — AI config is handled entirely by the dedicated `dibaso_ai_runtime` loader.

## DIBASO_AI_* environment variable reference

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `DIBASO_AI_MODEL_REGISTRY` | `str` (path) | `infra/ai/model-registry.yaml` | Path to the model/provider registry YAML |
| `DIBASO_AI_PROVIDER_ALIAS` | `str` | `"openai_compat"` | Active provider key from model-registry.yaml |
| `DIBASO_AI_MODEL_ALIAS` | `str` | `"mistral/ministral"` | Active model alias for the selected provider |
| `DIBASO_AI_BASE_URL` | `str` | Provider's `base_url` | Provider endpoint base URL |
| `DIBASO_AI_API_KEY` | `str` | `"test-key"` | API authentication key |
| `DIBASO_AI_TIMEOUT_SECONDS` | `float` | `10` | HTTP request timeout in seconds |
| `DIBASO_AI_MAX_CONNECTIONS` | `int` | `20` | httpx connection pool maximum |
| `DIBASO_AI_MAX_KEEPALIVE` | `int` | `10` | httpx keep-alive pool size |
| `DIBASO_AI_MAX_ATTEMPTS` | `int` | `2` | Total request attempts (1 = no retry) |
| `DIBASO_AI_RETRY_DELAY_SECONDS` | `float` | `0.1` | Initial retry backoff delay |
| `DIBASO_AI_RETRY_MAX_DELAY_SECONDS` | `float` | `1.0` | Cap on exponential backoff delay |
| `DIBASO_AI_RETRY_JITTER` | `bool` | `true` | Add random jitter to retry delay |
| `DIBASO_AI_CIRCUIT_THRESHOLD` | `int` | `3` | Consecutive failures before circuit opens |
| `DIBASO_AI_CIRCUIT_OPEN_SECONDS` | `float` | `30.0` | Duration circuit stays open |
| `DIBASO_AI_CIRCUIT_HALF_OPEN_TRIALS` | `int` | `1` | Probes allowed in half-open state |
| `DIBASO_AI_CONCURRENCY_LIMIT` | `int` | `8` | Max concurrent AI requests |
| `DIBASO_AI_CONCURRENCY_MODE` | `str` | `"queue"` | Overflow policy: `queue` (wait) or `reject` (fail-fast) |
| `DIBASO_AI_FALLBACKS` | `JSON list` | `[]` | Fallback provider/model chain as JSON array |

Defaults listed above are the final hardcoded fallbacks. When TOML or registry values are present, those take precedence over the hardcoded defaults (but below env vars).

## Related docs

- [libs/dibaso_ai_runtime/README.md](../../libs/dibaso_ai_runtime/README.md)
- [docs/architecture/observability_ai_runtime.md](../../docs/architecture/observability_ai_runtime.md)
- [compose/README.md](../../compose/README.md)
