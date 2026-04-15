# Mocking local vLLM in tests

dibaso-framework uses on-prem model serving via **vLLM** in production, but CI and local
integration tests should not require a GPU model server.

Because vLLM exposes an **OpenAI-compatible HTTP server**, the framework can test its
LLM-facing logic against a lightweight local mock that implements the same endpoints:
- `GET /v1/models`
- `POST /v1/chat/completions`
- `POST /v1/embeddings`

The official OpenAI Python SDK supports a **custom `base_url`** and a custom HTTP client,
so tests can point the SDK at an in-process ASGI app instead of a real remote model.

See:
- `libs/dibaso_testkit/src/dibaso_testkit/vllm_openai_mock.py`
- `tests/integration/test_vllm_openai_mock.py`

This keeps tests:
- deterministic
- fast
- offline / air-gapped
- compatible with the same client contract used against vLLM in production
