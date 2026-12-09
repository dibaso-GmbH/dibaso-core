"""Observability settings read once per service from settings.toml and the environment."""

from dataclasses import dataclass

from ..settings import get_bool, get_float, get_int, get_setting


@dataclass(frozen=True, slots=True)
class ObservabilityConfig:
    service_name: str
    service_version: str
    service_env: str
    log_level: str
    emit_json_logs: bool
    otlp_endpoint: str | None
    otel_sample_ratio: float
    metrics_enabled: bool
    metrics_path: str
    request_id_header: str
    trace_response_header: bool
    log_redaction_mode: str
    log_safe_preview_chars: int


def load_observability_config(service_name: str) -> ObservabilityConfig:
    endpoint = get_setting("OTEL_EXPORTER_OTLP_ENDPOINT").strip() or None
    return ObservabilityConfig(
        service_name=service_name,
        service_version=get_setting(
            "DIBASO_SERVICE_VERSION", get_setting("SERVICE_VERSION", "0.1.0")
        ),
        service_env=get_setting("DIBASO_SERVICE_ENV", get_setting("DIBASO_ENV", "dev")),
        log_level=get_setting("DIBASO_LOG_LEVEL", "INFO").upper(),
        emit_json_logs=get_bool("DIBASO_JSON_LOGS", True),
        otlp_endpoint=endpoint,
        otel_sample_ratio=max(0.0, min(get_float("DIBASO_OTEL_SAMPLE_RATIO", 1.0), 1.0)),
        metrics_enabled=get_bool("DIBASO_METRICS_ENABLED", True),
        metrics_path=get_setting("DIBASO_METRICS_PATH", "/metrics"),
        request_id_header=get_setting("DIBASO_REQUEST_ID_HEADER", "x-request-id"),
        trace_response_header=get_bool("DIBASO_TRACE_RESPONSE_HEADER", True),
        log_redaction_mode=get_setting("DIBASO_LOG_REDACTION_MODE", "mask"),
        log_safe_preview_chars=max(0, get_int("DIBASO_LOG_SAFE_PREVIEW_CHARS", 32)),
    )
