from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from dibaso_common.observability import set_ai_circuit_open

log = logging.getLogger("dibaso.ai.circuit")


@dataclass(slots=True)
class CircuitState:
    state: str = "closed"
    failures: int = 0
    opened_until: float = 0.0
    half_open_trials: int = 0


class CircuitBreakerRegistry:
    def __init__(self, *, service_name: str = "unknown") -> None:
        self._states: dict[tuple[str, str, str], CircuitState] = {}
        self._service_name = service_name

    def key(self, provider_alias: str, model_alias: str, operation: str) -> tuple[str, str, str]:
        return (provider_alias, model_alias, operation)

    def allow(
        self,
        provider_alias: str,
        model_alias: str,
        operation: str,
        *,
        half_open_max_trials: int = 1,
    ) -> bool:
        key = self.key(provider_alias, model_alias, operation)
        state = self._states.get(key)
        if state is None:
            return True
        now = time.monotonic()
        if state.state == "open":
            if state.opened_until <= now:
                state.state = "half_open"
                state.half_open_trials = 0
                set_ai_circuit_open(
                    service=self._service_name,
                    provider_alias=provider_alias,
                    model_alias=model_alias,
                    operation=operation,
                    value=False,
                )
            else:
                return False
        if state.state == "half_open":
            if state.half_open_trials >= half_open_max_trials:
                return False
            state.half_open_trials += 1
        return True

    def record_success(self, provider_alias: str, model_alias: str, operation: str) -> None:
        self._states[self.key(provider_alias, model_alias, operation)] = CircuitState()
        set_ai_circuit_open(
            service=self._service_name,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
            value=False,
        )

    def record_failure(
        self,
        provider_alias: str,
        model_alias: str,
        operation: str,
        *,
        threshold: int = 3,
        open_seconds: float = 30.0,
    ) -> None:
        key = self.key(provider_alias, model_alias, operation)
        state = self._states.setdefault(key, CircuitState())
        state.failures += 1
        if state.failures >= threshold:
            state.state = "open"
            state.opened_until = time.monotonic() + open_seconds
            set_ai_circuit_open(
                service=self._service_name,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
                value=True,
            )
            log.warning(
                "ai_circuit_open",
                extra={
                    "event": "ai_circuit_open",
                    "payload": {
                        "provider_alias": provider_alias,
                        "model_alias": model_alias,
                        "operation": operation,
                    },
                },
            )
