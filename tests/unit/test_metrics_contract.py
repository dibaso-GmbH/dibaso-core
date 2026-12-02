from dibaso_common.observability import metrics as m


def test_metric_symbols_exist():
    required = [
        "HTTP_REQUESTS_TOTAL",
        "HTTP_REQUEST_DURATION_SECONDS",
        "AI_REQUESTS_TOTAL",
        "AI_REQUEST_DURATION_SECONDS",
        "AI_TOKENS_TOTAL",
        "AI_RETRIES_TOTAL",
        "AI_FALLBACK_TOTAL",
        "AI_CIRCUIT_OPEN",
        "AI_FIRST_TOKEN_SECONDS",
        "NOTIFICATION_DELIVERY_TOTAL",
        "WORKER_HEARTBEAT_TOTAL",
    ]
    for name in required:
        assert hasattr(m, name)
