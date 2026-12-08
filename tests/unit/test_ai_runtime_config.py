"""AI runtime config: env over settings.toml [ai] over the model registry over defaults."""

import os

import pytest
from dibaso_ai_runtime.config import load_ai_runtime_config
from dibaso_ai_runtime.models import FallbackTarget


@pytest.fixture
def sources(tmp_path, monkeypatch):
    for name in [n for n in os.environ if n.startswith("DIBASO_AI_")]:
        monkeypatch.delenv(name)
    registry = tmp_path / "registry.yaml"
    registry.write_text(
        "default_provider_alias: p\n"
        "providers:\n  p: {base_url: 'http://registry', timeout_seconds: 5, circuit_threshold: 6}\n"
        "fallbacks: [{provider_alias: p, model_alias: r}]\n"
    )
    settings = tmp_path / "settings.toml"
    settings.write_text(
        '[ai]\nmodel_alias = "toml-model"\ntimeout_seconds = 7.0\n'
        '[ai.retry]\njitter = false\n[ai.concurrency]\nmode = "reject"\n'
    )
    monkeypatch.setenv("DIBASO_SETTINGS", str(settings))
    monkeypatch.setenv("DIBASO_AI_MODEL_REGISTRY", str(registry))


def test_precedence(sources, monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AI_MAX_ATTEMPTS", "3")
    monkeypatch.setenv("DIBASO_AI_FALLBACKS", "not json")
    cfg = load_ai_runtime_config()
    assert (cfg.provider_alias, cfg.model_alias, cfg.base_url, cfg.api_key) == (
        "p",
        "toml-model",
        "http://registry",
        "test-key",
    )
    assert (cfg.timeout_seconds, cfg.max_connections, cfg.max_keepalive_connections) == (
        7.0,
        20,
        10,
    )
    assert cfg.retry_policy.model_dump() == {
        "max_attempts": 3,
        "base_delay_seconds": 0.1,
        "max_delay_seconds": 1.0,
        "jitter": False,
    }
    assert cfg.circuit_policy.model_dump() == {
        "failure_threshold": 6,
        "open_seconds": 30.0,
        "half_open_max_trials": 1,
    }
    assert cfg.concurrency_policy.model_dump() == {"limit": 8, "mode": "reject"}
    assert cfg.fallback_chain.targets == [FallbackTarget(provider_alias="p", model_alias="r")]


def test_env_fallbacks_and_validation(sources, monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AI_FALLBACKS", '[{"provider_alias": "e", "model_alias": "f"}]')
    assert load_ai_runtime_config().fallback_chain.targets == [
        FallbackTarget(provider_alias="e", model_alias="f")
    ]
    monkeypatch.setenv("DIBASO_AI_TIMEOUT_SECONDS", "0")
    with pytest.raises(ValueError, match="timeout_seconds"):
        load_ai_runtime_config()


def test_defaults_without_files(tmp_path, monkeypatch) -> None:
    for name in [n for n in os.environ if n.startswith("DIBASO_AI_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("DIBASO_SETTINGS", str(tmp_path / "none.toml"))
    monkeypatch.setenv("DIBASO_AI_MODEL_REGISTRY", str(tmp_path / "none.yaml"))
    cfg = load_ai_runtime_config()
    assert (cfg.provider_alias, cfg.model_alias, cfg.base_url, cfg.timeout_seconds) == (
        "openai_compat",
        "mistral/ministral",
        "http://localhost:18080/v1",
        10.0,
    )
    assert cfg.retry_policy.jitter is True
