"""Prometheus metrics shared by every service and the recorders that update them."""

from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

_AI_LABELS = ["service", "provider_alias", "model_alias", "operation"]

HTTP_REQUESTS_TOTAL = Counter(
    "dibaso_http_requests_total",
    "Total inbound HTTP requests",
    ["service", "method", "path", "status_class"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "dibaso_http_request_duration_seconds", "HTTP request duration", ["service", "method", "path"]
)
AI_REQUESTS_TOTAL = Counter(
    "dibaso_ai_requests_total", "AI runtime requests", [*_AI_LABELS, "status"]
)
AI_REQUEST_DURATION_SECONDS = Histogram(
    "dibaso_ai_request_duration_seconds", "AI runtime duration", _AI_LABELS
)
AI_TOKENS_TOTAL = Counter(
    "dibaso_ai_tokens_total",
    "AI token usage",
    ["service", "provider_alias", "model_alias", "token_type"],
)
AI_RETRIES_TOTAL = Counter("dibaso_ai_retries_total", "AI runtime retries", _AI_LABELS)
AI_FALLBACK_TOTAL = Counter(
    "dibaso_ai_fallback_total",
    "AI runtime fallbacks",
    ["service", "from_provider", "from_model", "to_provider", "to_model", "operation"],
)
AI_CIRCUIT_OPEN = Gauge("dibaso_ai_circuit_open", "Open AI circuits", _AI_LABELS)
AI_FIRST_TOKEN_SECONDS = Histogram(
    "dibaso_ai_first_token_seconds", "Time to first token for AI stream", _AI_LABELS
)
NOTIFICATION_DELIVERY_TOTAL = Counter(
    "dibaso_push_delivery_total", "Notification delivery attempts", ["service", "channel", "status"]
)
NOTIFICATION_DELIVERY_DURATION_SECONDS = Histogram(
    "dibaso_push_delivery_duration_seconds",
    "Notification delivery duration",
    ["service", "channel"],
)
WORKER_HEARTBEAT_TOTAL = Counter(
    "dibaso_worker_heartbeat_total", "Worker heartbeat executions", ["service", "status"]
)
AI_CONCURRENCY_REJECTIONS_TOTAL = Counter(
    "dibaso_ai_concurrency_rejections_total", "AI runtime concurrency rejections", _AI_LABELS
)
HITL_REQUESTS_TOTAL = Counter(
    "dibaso_hitl_requests_total", "HITL review requests", ["service", "kind", "status"]
)
HITL_DECISION_DURATION_SECONDS = Histogram(
    "dibaso_hitl_decision_duration_seconds",
    "Time from HITL creation to decision",
    ["service", "kind", "decision"],
)
EC_PROBE_TOTAL = Counter(
    "dibaso_enterprise_core_probe_total", "Enterprise Core capability probes", ["service", "status"]
)
EC_PROBE_LATENCY_SECONDS = Histogram(
    "dibaso_enterprise_core_probe_latency_seconds", "Enterprise Core probe latency", ["service"]
)
EC_DEGRADATION_TOTAL = Counter(
    "dibaso_enterprise_core_degradation_total",
    "Enterprise Core degradation events",
    ["service", "reason"],
)
I18N_MISSING_KEY_TOTAL = Counter(
    "dibaso_i18n_missing_key_total",
    "Frontend i18n missing-key telemetry events",
    ["owner", "locale"],
)


def record_http_request(
    *, service: str, method: str, path: str, status_code: int, duration_seconds: float
) -> None:
    HTTP_REQUESTS_TOTAL.labels(
        service=service, method=method, path=path, status_class=f"{status_code // 100}xx"
    ).inc()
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
    model = {"service": service, "provider_alias": provider_alias, "model_alias": model_alias}
    AI_REQUESTS_TOTAL.labels(**model, operation=operation, status=status).inc()
    AI_REQUEST_DURATION_SECONDS.labels(**model, operation=operation).observe(duration_seconds)
    for token_type, tokens in (("prompt", prompt_tokens), ("completion", completion_tokens)):
        if tokens is not None:
            AI_TOKENS_TOTAL.labels(**model, token_type=token_type).inc(tokens)


def record_ai_retry(*, service: str, provider_alias: str, model_alias: str, operation: str) -> None:
    AI_RETRIES_TOTAL.labels(
        service=service, provider_alias=provider_alias, model_alias=model_alias, operation=operation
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
    AI_CIRCUIT_OPEN.labels(
        service=service, provider_alias=provider_alias, model_alias=model_alias, operation=operation
    ).set(1 if value else 0)


def record_ai_first_token(
    *, service: str, provider_alias: str, model_alias: str, operation: str, duration_seconds: float
) -> None:
    AI_FIRST_TOKEN_SECONDS.labels(
        service=service, provider_alias=provider_alias, model_alias=model_alias, operation=operation
    ).observe(duration_seconds)


def record_notification_delivery(
    *, service: str, channel: str, status: str, duration_seconds: float | None = None
) -> None:
    NOTIFICATION_DELIVERY_TOTAL.labels(service=service, channel=channel, status=status).inc()
    if duration_seconds is not None:
        NOTIFICATION_DELIVERY_DURATION_SECONDS.labels(service=service, channel=channel).observe(
            duration_seconds
        )


def record_worker_heartbeat(*, service: str, status: str) -> None:
    WORKER_HEARTBEAT_TOTAL.labels(service=service, status=status).inc()


def record_ai_concurrency_rejection(
    *, service: str, provider_alias: str, model_alias: str, operation: str
) -> None:
    AI_CONCURRENCY_REJECTIONS_TOTAL.labels(
        service=service, provider_alias=provider_alias, model_alias=model_alias, operation=operation
    ).inc()


def record_hitl_request(*, service: str, kind: str, status: str) -> None:
    HITL_REQUESTS_TOTAL.labels(service=service, kind=kind, status=status).inc()


def record_hitl_decision(
    *, service: str, kind: str, decision: str, duration_seconds: float
) -> None:
    HITL_DECISION_DURATION_SECONDS.labels(service=service, kind=kind, decision=decision).observe(
        duration_seconds
    )


def record_ec_probe(*, service: str, status: str, latency_seconds: float) -> None:
    EC_PROBE_TOTAL.labels(service=service, status=status).inc()
    EC_PROBE_LATENCY_SECONDS.labels(service=service).observe(latency_seconds)


def record_ec_degradation(*, service: str, reason: str) -> None:
    EC_DEGRADATION_TOTAL.labels(service=service, reason=reason).inc()


def record_i18n_missing_key(*, owner: str, locale: str, count: int = 1) -> None:
    I18N_MISSING_KEY_TOTAL.labels(owner=owner, locale=locale).inc(count)


def metrics_response() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
