"""AI runtime error codes: one table gives retryability and HTTP status; the error catalog gives the text."""

from dataclasses import dataclass

from dibaso_common.error_messages import resolve_message

AI_ERRORS: dict[str, tuple[bool, int]] = {
    "AI_TIMEOUT": (True, 504),
    "AI_RATE_LIMITED": (True, 429),
    "AI_UPSTREAM_5XX": (True, 502),
    "AI_UPSTREAM_TRANSPORT": (True, 502),
    "AI_AUTH_FAILED": (False, 502),
    "AI_BAD_REQUEST": (False, 502),
    "AI_RESPONSE_VALIDATION_FAILED": (False, 502),
    "AI_STREAM_ABORTED": (False, 502),
    "AI_CIRCUIT_OPEN": (False, 503),
    "AI_NO_FALLBACK_AVAILABLE": (False, 503),
    "AI_CONCURRENCY_REJECTED": (False, 429),
    "AI_DEADLINE_EXCEEDED": (False, 504),
}


@dataclass(slots=True)
class AIRuntimeError(Exception):
    code: str
    message: str
    retryable: bool = False
    provider_alias: str | None = None
    model_alias: str | None = None
    operation: str | None = None

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


def ai_error(
    code: str,
    provider_alias: str | None,
    model_alias: str | None,
    operation: str | None,
    message: str = "",
) -> AIRuntimeError:
    return AIRuntimeError(
        code,
        message or resolve_message(code),
        AI_ERRORS[code][0],
        provider_alias,
        model_alias,
        operation,
    )
