"""Circuit breaker per (provider, model, operation): closed, open after failures, half-open."""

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
    def __init__(self, *, service_name: str) -> None:
        self._states: dict[tuple[str, str, str], CircuitState] = {}
        self._service_name = service_name

    def _publish(self, provider_alias: str, model_alias: str, operation: str, open_: bool) -> None:
        set_ai_circuit_open(
            service=self._service_name,
            provider_alias=provider_alias,
            model_alias=model_alias,
            operation=operation,
            value=open_,
        )

    def allow(
        self,
        provider_alias: str,
        model_alias: str,
        operation: str,
        *,
        half_open_max_trials: int = 1,
    ) -> bool:
        state = self._states.get((provider_alias, model_alias, operation))
        if state is None:
            return True
        if state.state == "open":
            if state.opened_until > time.monotonic():
                return False
            state.state = "half_open"
            state.half_open_trials = 0
            self._publish(provider_alias, model_alias, operation, False)
        if state.state == "half_open":
            if state.half_open_trials >= half_open_max_trials:
                return False
            state.half_open_trials += 1
        return True

    def record_success(self, provider_alias: str, model_alias: str, operation: str) -> None:
        self._states[(provider_alias, model_alias, operation)] = CircuitState()
        self._publish(provider_alias, model_alias, operation, False)

    def record_failure(
        self,
        provider_alias: str,
        model_alias: str,
        operation: str,
        *,
        threshold: int,
        open_seconds: float,
    ) -> None:
        state = self._states.setdefault((provider_alias, model_alias, operation), CircuitState())
        state.failures += 1
        if state.failures >= threshold:
            state.state = "open"
            state.opened_until = time.monotonic() + open_seconds
            self._publish(provider_alias, model_alias, operation, True)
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
