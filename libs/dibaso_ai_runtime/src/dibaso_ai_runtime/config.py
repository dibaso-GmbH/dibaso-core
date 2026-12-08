"""AI runtime config: DIBASO_AI_* env > settings.toml [ai] > model registry > defaults."""

import json
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .models import CircuitPolicy, ConcurrencyPolicy, FallbackChain, FallbackTarget, RetryPolicy


@dataclass(frozen=True, slots=True)
class AIRuntimeConfig:
    base_url: str
    api_key: str
    provider_alias: str = "openai_compat"
    model_alias: str = "default"
    timeout_seconds: float = 10.0
    max_connections: int = 20
    max_keepalive_connections: int = 10
    retry_policy: RetryPolicy = field(default_factory=RetryPolicy)
    circuit_policy: CircuitPolicy = field(default_factory=CircuitPolicy)
    concurrency_policy: ConcurrencyPolicy = field(default_factory=ConcurrencyPolicy)
    fallback_chain: FallbackChain = field(default_factory=FallbackChain)

    def validate(self) -> None:
        if not self.base_url:
            raise ValueError("AIRuntimeConfig: base_url is required")
        if not self.api_key:
            raise ValueError("AIRuntimeConfig: api_key is required")
        if self.timeout_seconds <= 0:
            raise ValueError("AIRuntimeConfig: timeout_seconds must be > 0")
        if self.max_connections < 1:
            raise ValueError("AIRuntimeConfig: max_connections must be >= 1")


def _read(path: Path, load: Any) -> Any:
    if not path.exists():
        return {}
    try:
        return load(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _table(data: dict, key: str) -> dict:
    value = data.get(key)
    return value if isinstance(value, dict) else {}


def load_ai_runtime_config() -> AIRuntimeConfig:
    toml = _read(Path(os.getenv("DIBASO_SETTINGS", "settings.toml")), tomllib.loads).get("ai", {})
    registry = _read(
        Path(os.getenv("DIBASO_AI_MODEL_REGISTRY", "infra/ai/model-registry.yaml")), yaml.safe_load
    )
    registry = registry if isinstance(registry, dict) else {}
    provider_alias = os.getenv(
        "DIBASO_AI_PROVIDER_ALIAS",
        toml.get("provider_alias", registry.get("default_provider_alias", "openai_compat")),
    )
    provider = _table(registry, "providers").get(provider_alias, {})
    retry, circuit, concurrency = (_table(toml, key) for key in ("retry", "circuit", "concurrency"))

    def pick(env: str, toml_value: Any, registry_key: str | None, default: Any) -> Any:
        for value in (os.getenv(env), toml_value, provider.get(registry_key)):
            if value is not None:
                return value
        return default

    try:
        fallbacks = json.loads(os.environ["DIBASO_AI_FALLBACKS"])
    except Exception:
        fallbacks = _table(toml, "fallbacks").get("targets", registry.get("fallbacks", []))
    cfg = AIRuntimeConfig(
        base_url=os.getenv(
            "DIBASO_AI_BASE_URL",
            toml.get("base_url", provider.get("base_url", "http://localhost:18080/v1")),
        ),
        api_key=os.getenv("DIBASO_AI_API_KEY", toml.get("api_key", "test-key")),
        provider_alias=provider_alias,
        model_alias=os.getenv(
            "DIBASO_AI_MODEL_ALIAS",
            toml.get("model_alias", registry.get("default_model_alias", "mistral/ministral")),
        ),
        timeout_seconds=float(
            pick("DIBASO_AI_TIMEOUT_SECONDS", toml.get("timeout_seconds"), "timeout_seconds", 10)
        ),
        max_connections=int(
            pick("DIBASO_AI_MAX_CONNECTIONS", toml.get("max_connections"), "max_connections", 20)
        ),
        max_keepalive_connections=int(
            pick(
                "DIBASO_AI_MAX_KEEPALIVE",
                toml.get("max_keepalive_connections"),
                "max_keepalive_connections",
                10,
            )
        ),
        retry_policy=RetryPolicy(
            max_attempts=int(
                pick("DIBASO_AI_MAX_ATTEMPTS", retry.get("max_attempts"), "max_attempts", 2)
            ),
            base_delay_seconds=float(
                pick(
                    "DIBASO_AI_RETRY_DELAY_SECONDS",
                    retry.get("base_delay_seconds"),
                    "retry_delay_seconds",
                    0.1,
                )
            ),
            max_delay_seconds=float(
                pick(
                    "DIBASO_AI_RETRY_MAX_DELAY_SECONDS",
                    retry.get("max_delay_seconds"),
                    "retry_max_delay_seconds",
                    1.0,
                )
            ),
            jitter=str(pick("DIBASO_AI_RETRY_JITTER", retry.get("jitter"), None, "1")).strip()
            not in {"0", "false", "False"},
        ),
        circuit_policy=CircuitPolicy(
            failure_threshold=int(
                pick(
                    "DIBASO_AI_CIRCUIT_THRESHOLD",
                    circuit.get("failure_threshold"),
                    "circuit_threshold",
                    3,
                )
            ),
            open_seconds=float(
                pick(
                    "DIBASO_AI_CIRCUIT_OPEN_SECONDS",
                    circuit.get("open_seconds"),
                    "circuit_open_seconds",
                    30.0,
                )
            ),
            half_open_max_trials=int(
                pick(
                    "DIBASO_AI_CIRCUIT_HALF_OPEN_TRIALS",
                    circuit.get("half_open_max_trials"),
                    "half_open_trials",
                    1,
                )
            ),
        ),
        concurrency_policy=ConcurrencyPolicy(
            limit=int(
                pick(
                    "DIBASO_AI_CONCURRENCY_LIMIT",
                    concurrency.get("limit"),
                    "concurrency_limit",
                    8,
                )
            ),
            mode=str(
                pick(
                    "DIBASO_AI_CONCURRENCY_MODE",
                    concurrency.get("mode"),
                    "concurrency_mode",
                    "queue",
                )
            ),
        ),
        fallback_chain=FallbackChain(
            targets=[FallbackTarget(**item) for item in fallbacks if isinstance(item, dict)]
        ),
    )
    cfg.validate()
    return cfg
