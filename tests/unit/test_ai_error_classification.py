from dibaso_ai_runtime.errors import ai_no_fallback, ai_rate_limited, ai_timeout


def test_error_factory_codes():
    assert ai_timeout().code == "AI_TIMEOUT"
    assert ai_rate_limited().retryable is True
    assert ai_no_fallback().retryable is False
