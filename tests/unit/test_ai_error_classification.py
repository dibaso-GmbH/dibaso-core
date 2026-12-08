import pytest
from dibaso_ai_runtime.errors import AI_ERRORS, ai_error
from dibaso_common.error_messages import list_codes, resolve_message


@pytest.mark.parametrize("locale", ["en", "de"])
def test_every_ai_code_is_in_the_catalog(locale: str) -> None:
    assert not set(AI_ERRORS) - set(list_codes(locale))


def test_ai_error_reads_the_table() -> None:
    error = ai_error("AI_RATE_LIMITED", "p", "m", "op")
    assert (error.message, error.retryable) == (resolve_message("AI_RATE_LIMITED"), True)
    assert ai_error("AI_NO_FALLBACK_AVAILABLE", None, None, None).retryable is False
