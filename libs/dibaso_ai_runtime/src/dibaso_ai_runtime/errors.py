from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class AIRuntimeError(Exception):
    code: str
    message: str
    retryable: bool = False
    provider_alias: str | None = None
    model_alias: str | None = None
    operation: str | None = None

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code}: {self.message}"


def ai_timeout(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_TIMEOUT", "AI provider deadline exceeded.", True, provider_alias, model_alias, operation
    )


def ai_rate_limited(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_RATE_LIMITED", "AI provider rate limited.", True, provider_alias, model_alias, operation
    )


def ai_upstream_5xx(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_UPSTREAM_5XX",
        "AI provider upstream server error.",
        True,
        provider_alias,
        model_alias,
        operation,
    )


def ai_auth_failed(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_AUTH_FAILED",
        "AI provider authentication failed.",
        False,
        provider_alias,
        model_alias,
        operation,
    )


def ai_bad_request(
    provider_alias: str | None = None,
    model_alias: str | None = None,
    operation: str | None = None,
    message: str = "AI provider rejected request.",
) -> AIRuntimeError:
    return AIRuntimeError("AI_BAD_REQUEST", message, False, provider_alias, model_alias, operation)


def ai_response_validation_failed(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_RESPONSE_VALIDATION_FAILED",
        "AI provider response could not be validated.",
        False,
        provider_alias,
        model_alias,
        operation,
    )


def ai_stream_aborted(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_STREAM_ABORTED", "AI stream aborted.", False, provider_alias, model_alias, operation
    )


def ai_circuit_open(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_CIRCUIT_OPEN",
        "AI provider circuit is open.",
        False,
        provider_alias,
        model_alias,
        operation,
    )


def ai_deadline_exceeded(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_DEADLINE_EXCEEDED",
        "AI deadline budget exhausted.",
        False,
        provider_alias,
        model_alias,
        operation,
    )


def ai_cancelled(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_CANCELLED", "AI request cancelled.", False, provider_alias, model_alias, operation
    )


def ai_no_fallback(
    provider_alias: str | None = None, model_alias: str | None = None, operation: str | None = None
) -> AIRuntimeError:
    return AIRuntimeError(
        "AI_NO_FALLBACK_AVAILABLE",
        "No AI fallback target available.",
        False,
        provider_alias,
        model_alias,
        operation,
    )
