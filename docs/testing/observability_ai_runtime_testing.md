# Observability + AI Runtime testing

Use the offline OpenAI-compatible ASGI mock to validate:
- happy path
- timeouts
- rate limits
- 5xx
- malformed payloads
- stream aborts

Validate `/metrics` for every backend service.
