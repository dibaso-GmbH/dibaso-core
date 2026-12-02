from __future__ import annotations

from fastapi import Response

try:
    from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
except Exception:  # pragma: no cover
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4"
    Counter = Gauge = Histogram = None

    def generate_latest():
        return b""


HTTP_REQUESTS_TOTAL = (
    Counter(
        "dibaso_http_requests_total",
        "Total inbound HTTP requests",
        ["service", "method", "path", "status_class"],
    )
    if Counter
    else None
)
HTTP_REQUEST_DURATION_SECONDS = (
    Histogram(
        "dibaso_http_request_duration_seconds",
        "HTTP request duration",
        ["service", "method", "path"],
    )
    if Histogram
    else None
)
AI_REQUESTS_TOTAL = (
    Counter(
        "dibaso_ai_requests_total",
        "AI runtime requests",
        ["service", "provider_alias", "model_alias", "operation", "status"],
    )
    if Counter
    else None
)
AI_REQUEST_DURATION_SECONDS = (
    Histogram(
        "dibaso_ai_request_duration_seconds",
        "AI runtime duration",
        ["service", "provider_alias", "model_alias", "operation"],
    )
    if Histogram
    else None
)
AI_TOKENS_TOTAL = (
    Counter(
        "dibaso_ai_tokens_total",
        "AI token usage",
        ["service", "provider_alias", "model_alias", "token_type"],
    )
    if Counter
    else None
)
AI_RETRIES_TOTAL = (
    Counter(
        "dibaso_ai_retries_total",
        "AI runtime retries",
        ["service", "provider_alias", "model_alias", "operation"],
    )
    if Counter
    else None
)
AI_FALLBACK_TOTAL = (
    Counter(
        "dibaso_ai_fallback_total",
        "AI runtime fallbacks",
        ["service", "from_provider", "from_model", "to_provider", "to_model", "operation"],
    )
    if Counter
    else None
)
AI_CIRCUIT_OPEN = (
    Gauge(
        "dibaso_ai_circuit_open",
        "Open AI circuits",
        ["service", "provider_alias", "model_alias", "operation"],
    )
    if Gauge
    else None
)
AI_FIRST_TOKEN_SECONDS = (
    Histogram(
        "dibaso_ai_first_token_seconds",
        "Time to first token for AI stream",
        ["service", "provider_alias", "model_alias", "operation"],
    )
    if Histogram
    else None
)
NOTIFICATION_DELIVERY_TOTAL = (
    Counter(
        "dibaso_push_delivery_total",
        "Notification delivery attempts",
        ["service", "channel", "status"],
    )
    if Counter
    else None
)
NOTIFICATION_DELIVERY_DURATION_SECONDS = (
    Histogram(
        "dibaso_push_delivery_duration_seconds",
        "Notification delivery duration",
        ["service", "channel"],
    )
    if Histogram
    else None
)
WORKER_HEARTBEAT_TOTAL = (
    Counter("dibaso_worker_heartbeat_total", "Worker heartbeat executions", ["service", "status"])
    if Counter
    else None
)
AI_CONCURRENCY_REJECTIONS_TOTAL = (
    Counter(
        "dibaso_ai_concurrency_rejections_total",
        "AI runtime concurrency rejections",
        ["service", "provider_alias", "model_alias", "operation"],
    )
    if Counter
    else None
)
HITL_REQUESTS_TOTAL = (
    Counter("dibaso_hitl_requests_total", "HITL review requests", ["service", "kind", "status"])
    if Counter
    else None
)
HITL_DECISION_DURATION_SECONDS = (
    Histogram(
        "dibaso_hitl_decision_duration_seconds",
        "Time from HITL creation to decision",
        ["service", "kind", "decision"],
    )
    if Histogram
    else None
)
EC_PROBE_TOTAL = (
    Counter(
        "dibaso_enterprise_core_probe_total",
        "Enterprise Core capability probes",
        ["service", "status"],
    )
    if Counter
    else None
)
EC_PROBE_LATENCY_SECONDS = (
    Histogram(
        "dibaso_enterprise_core_probe_latency_seconds", "Enterprise Core probe latency", ["service"]
    )
    if Histogram
    else None
)
EC_DEGRADATION_TOTAL = (
    Counter(
        "dibaso_enterprise_core_degradation_total",
        "Enterprise Core degradation events",
        ["service", "reason"],
    )
    if Counter
    else None
)
I18N_MISSING_KEY_TOTAL = (
    Counter(
        "dibaso_i18n_missing_key_total",
        "Frontend i18n missing-key telemetry events",
        ["owner", "locale"],
    )
    if Counter
    else None
)


def record_http_request(
    *, service: str, method: str, path: str, status_code: int, duration_seconds: float
) -> None:
    status_class = f"{status_code // 100}xx"
    if HTTP_REQUESTS_TOTAL:
        HTTP_REQUESTS_TOTAL.labels(
            service=service, method=method, path=path, status_class=status_class
        ).inc()
    if HTTP_REQUEST_DURATION_SECONDS:
        HTTP_REQUEST_DURATION_SECONDS.labels(service=service, method=method, path=path).observe(
            duration_seconds
        )


def record_ai_request(
    *,
    service: str,
    provider_alias: str,
    model_alias: str,
    operation: str,
    status: str,
    duration_seconds: float,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
) -> None:
    if AI_REQUESTS_TOTAL:
        AI_REQUESTS_TOTAL.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
            status=status,
        ).inc()
    if AI_REQUEST_DURATION_SECONDS:
        AI_REQUEST_DURATION_SECONDS.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
        ).observe(duration_seconds)
    if AI_TOKENS_TOTAL and prompt_tokens is not None:
        AI_TOKENS_TOTAL.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            token_type="prompt",
        ).inc(prompt_tokens)
    if AI_TOKENS_TOTAL and completion_tokens is not None:
        AI_TOKENS_TOTAL.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            token_type="completion",
        ).inc(completion_tokens)


def record_ai_retry(*, service: str, provider_alias: str, model_alias: str, operation: str) -> None:
    if AI_RETRIES_TOTAL:
        AI_RETRIES_TOTAL.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
        ).inc()


def record_ai_fallback(
    *,
    service: str,
    from_provider: str,
    from_model: str,
    to_provider: str,
    to_model: str,
    operation: str,
) -> None:
    if AI_FALLBACK_TOTAL:
        AI_FALLBACK_TOTAL.labels(
            service=service,
            from_provider=from_provider,
            from_model=from_model,
            to_provider=to_provider,
            to_model=to_model,
            operation=operation,
        ).inc()


def set_ai_circuit_open(
    *, service: str, provider_alias: str, model_alias: str, operation: str, value: bool
) -> None:
    if AI_CIRCUIT_OPEN:
        AI_CIRCUIT_OPEN.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
        ).set(1 if value else 0)


def record_ai_first_token(
    *, service: str, provider_alias: str, model_alias: str, operation: str, duration_seconds: float
) -> None:
    if AI_FIRST_TOKEN_SECONDS:
        AI_FIRST_TOKEN_SECONDS.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
        ).observe(duration_seconds)


def record_notification_delivery(
    *, service: str, channel: str, status: str, duration_seconds: float | None = None
) -> None:
    if NOTIFICATION_DELIVERY_TOTAL:
        NOTIFICATION_DELIVERY_TOTAL.labels(service=service, channel=channel, status=status).inc()
    if NOTIFICATION_DELIVERY_DURATION_SECONDS and duration_seconds is not None:
        NOTIFICATION_DELIVERY_DURATION_SECONDS.labels(service=service, channel=channel).observe(
            duration_seconds
        )


def record_worker_heartbeat(*, service: str, status: str) -> None:
    if WORKER_HEARTBEAT_TOTAL:
        WORKER_HEARTBEAT_TOTAL.labels(service=service, status=status).inc()


def record_ai_concurrency_rejection(
    *, service: str, provider_alias: str, model_alias: str, operation: str
) -> None:
    if AI_CONCURRENCY_REJECTIONS_TOTAL:
        AI_CONCURRENCY_REJECTIONS_TOTAL.labels(
            service=service,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
        ).inc()


def record_hitl_request(*, service: str, kind: str, status: str) -> None:
    if HITL_REQUESTS_TOTAL:
        HITL_REQUESTS_TOTAL.labels(service=service, kind=kind, status=status).inc()


def record_hitl_decision(
    *, service: str, kind: str, decision: str, duration_seconds: float
) -> None:
    if HITL_DECISION_DURATION_SECONDS:
        HITL_DECISION_DURATION_SECONDS.labels(
            service=service, kind=kind, decision=decision
        ).observe(duration_seconds)


def record_ec_probe(*, service: str, status: str, latency_seconds: float) -> None:
    if EC_PROBE_TOTAL:
        EC_PROBE_TOTAL.labels(service=service, status=status).inc()
    if EC_PROBE_LATENCY_SECONDS:
        EC_PROBE_LATENCY_SECONDS.labels(service=service).observe(latency_seconds)


def record_ec_degradation(*, service: str, reason: str) -> None:
    if EC_DEGRADATION_TOTAL:
        EC_DEGRADATION_TOTAL.labels(service=service, reason=reason).inc()


def record_i18n_missing_key(*, owner: str, locale: str, count: int = 1) -> None:
    if I18N_MISSING_KEY_TOTAL:
        I18N_MISSING_KEY_TOTAL.labels(owner=owner, locale=locale).inc(count)


def metrics_response() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
