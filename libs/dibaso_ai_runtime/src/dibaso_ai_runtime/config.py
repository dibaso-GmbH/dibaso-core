from __future__ import annotations

import json
import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .models import CircuitPolicy, ConcurrencyPolicy, FallbackChain, FallbackTarget, RetryPolicy

try:  # pragma: no cover
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None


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
        """Fail-fast validation at startup."""
        if not self.base_url:
            raise ValueError("AIRuntimeConfig: base_url is required")
        if not self.api_key:
            raise ValueError("AIRuntimeConfig: api_key is required")
        if self.timeout_seconds <= 0:
            raise ValueError("AIRuntimeConfig: timeout_seconds must be > 0")
        if self.max_connections < 1:
            raise ValueError("AIRuntimeConfig: max_connections must be >= 1")
        if self.retry_policy.max_attempts < 1:
            raise ValueError("AIRuntimeConfig: retry max_attempts must be >= 1")
        if self.circuit_policy.failure_threshold < 1:
            raise ValueError("AIRuntimeConfig: circuit failure_threshold must be >= 1")


def _json_env(name: str, default: dict | list):
    raw = os.getenv(name)
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def _load_registry_config(path_str: str | None) -> dict[str, Any]:
    if not path_str:
        return {}
    path = Path(path_str)
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        try:
            data = yaml.safe_load(text)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    return {}


def _load_settings_toml(path_str: str | None) -> dict[str, Any]:
    """Load [ai] section from settings.toml (stdlib tomllib)."""
    if not path_str:
        return {}
    path = Path(path_str)
    if not path.exists():
        return {}
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
        return data.get("ai", {}) if isinstance(data, dict) else {}
    except Exception:
        return {}


def load_ai_runtime_config() -> AIRuntimeConfig:
    # Layer 1: settings.toml (primary config file)
    toml = _load_settings_toml(os.getenv("DIBASO_SETTINGS", "settings.toml"))

    # Layer 2: model-registry.yaml (legacy / multi-provider registry)
    registry = _load_registry_config(
        os.getenv("DIBASO_AI_MODEL_REGISTRY", "infra/ai/model-registry.yaml")
    )

    # Resolve provider and model: env > toml > registry > hardcoded
    default_provider = os.getenv(
        "DIBASO_AI_PROVIDER_ALIAS",
        toml.get("provider_alias", registry.get("default_provider_alias", "openai_compat")),
    )
    default_model = os.getenv(
        "DIBASO_AI_MODEL_ALIAS",
        toml.get("model_alias", registry.get("default_model_alias", "mistral/ministral")),
    )

    # Provider-level overrides from YAML registry
    providers = registry.get("providers", {}) if isinstance(registry.get("providers"), dict) else {}
    selected_provider = providers.get(default_provider, {}) if isinstance(providers, dict) else {}

    # Resolve base_url: env > toml > registry provider > default
    base_url = os.getenv(
        "DIBASO_AI_BASE_URL",
        toml.get("base_url", selected_provider.get("base_url", "http://localhost:18080/v1")),
    )

    # Resolve sub-tables from TOML
    toml_retry = toml.get("retry", {}) if isinstance(toml.get("retry"), dict) else {}
    toml_circuit = toml.get("circuit", {}) if isinstance(toml.get("circuit"), dict) else {}
    toml_concurrency = (
        toml.get("concurrency", {}) if isinstance(toml.get("concurrency"), dict) else {}
    )
    toml_fallbacks = toml.get("fallbacks", {}) if isinstance(toml.get("fallbacks"), dict) else {}

    # Fallback targets: env > toml > registry
    fallback_raw = _json_env(
        "DIBASO_AI_FALLBACKS",
        toml_fallbacks.get("targets", registry.get("fallbacks", [])),
    )
    targets = [FallbackTarget(**item) for item in fallback_raw if isinstance(item, dict)]

    def _pick(env_name: str, toml_val: Any, registry_val: Any, default: Any) -> Any:
        """Env var > TOML > YAML registry > hardcoded default."""
        env = os.getenv(env_name)
        if env is not None:
            return env
        if toml_val is not None:
            return toml_val
        if registry_val is not None:
            return registry_val
        return default

    return AIRuntimeConfig(
        base_url=base_url,
        api_key=os.getenv("DIBASO_AI_API_KEY", toml.get("api_key", "test-key")),
        provider_alias=default_provider,
        model_alias=default_model,
        timeout_seconds=float(
            _pick(
                "DIBASO_AI_TIMEOUT_SECONDS",
                toml.get("timeout_seconds"),
                selected_provider.get("timeout_seconds"),
                10,
            )
        ),
        max_connections=int(
            _pick(
                "DIBASO_AI_MAX_CONNECTIONS",
                toml.get("max_connections"),
                selected_provider.get("max_connections"),
                20,
            )
        ),
        max_keepalive_connections=int(
            _pick(
                "DIBASO_AI_MAX_KEEPALIVE",
                toml.get("max_keepalive_connections"),
                selected_provider.get("max_keepalive_connections"),
                10,
            )
        ),
        retry_policy=RetryPolicy(
            max_attempts=int(
                _pick(
                    "DIBASO_AI_MAX_ATTEMPTS",
                    toml_retry.get("max_attempts"),
                    selected_provider.get("max_attempts"),
                    2,
                )
            ),
            base_delay_seconds=float(
                _pick(
                    "DIBASO_AI_RETRY_DELAY_SECONDS",
                    toml_retry.get("base_delay_seconds"),
                    selected_provider.get("retry_delay_seconds"),
                    0.1,
                )
            ),
            max_delay_seconds=float(
                _pick(
                    "DIBASO_AI_RETRY_MAX_DELAY_SECONDS",
                    toml_retry.get("max_delay_seconds"),
                    selected_provider.get("retry_max_delay_seconds"),
                    1.0,
                )
            ),
            jitter=str(_pick("DIBASO_AI_RETRY_JITTER", toml_retry.get("jitter"), None, "1")).strip()
            not in {"0", "false", "False"},
        ),
        circuit_policy=CircuitPolicy(
            failure_threshold=int(
                _pick(
                    "DIBASO_AI_CIRCUIT_THRESHOLD",
                    toml_circuit.get("failure_threshold"),
                    selected_provider.get("circuit_threshold"),
                    3,
                )
            ),
            open_seconds=float(
                _pick(
                    "DIBASO_AI_CIRCUIT_OPEN_SECONDS",
                    toml_circuit.get("open_seconds"),
                    selected_provider.get("circuit_open_seconds"),
                    30.0,
                )
            ),
            half_open_max_trials=int(
                _pick(
                    "DIBASO_AI_CIRCUIT_HALF_OPEN_TRIALS",
                    toml_circuit.get("half_open_max_trials"),
                    selected_provider.get("half_open_trials"),
                    1,
                )
            ),
        ),
        concurrency_policy=ConcurrencyPolicy(
            limit=int(
                _pick(
                    "DIBASO_AI_CONCURRENCY_LIMIT",
                    toml_concurrency.get("limit"),
                    selected_provider.get("concurrency_limit"),
                    8,
                )
            ),
            mode=str(
                _pick(
                    "DIBASO_AI_CONCURRENCY_MODE",
                    toml_concurrency.get("mode"),
                    selected_provider.get("concurrency_mode"),
                    "queue",
                )
            ),
        ),
        fallback_chain=FallbackChain(targets=targets),
    )
    cfg.validate()
    return cfg
