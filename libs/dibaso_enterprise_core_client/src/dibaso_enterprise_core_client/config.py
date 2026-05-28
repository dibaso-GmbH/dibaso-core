"""Configuration for Enterprise Core client."""

from __future__ import annotations


from pydantic import BaseModel, Field

from dibaso_common.settings import get_bool, get_float, get_int, get_setting


class EnterpriseCoreConfig(BaseModel):
    """Configuration loaded from DIBASO_ENTERPRISE_CORE_* environment variables."""

    base_url: str = Field(default="http://localhost:8055")
    enabled: bool = True
    auth_mode: str = "none"
    timeout_seconds: float = 10.0
    use_mock: bool = False
    retry_max_attempts: int = 2
    retry_base_delay: float = 0.2
    retry_max_delay: float = 2.0
    circuit_failure_threshold: int = 3
    circuit_open_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> EnterpriseCoreConfig:
        """Load configuration from environment/settings."""
        return cls(
            base_url=get_setting("DIBASO_ENTERPRISE_CORE_BASE_URL", "http://localhost:8055"),
            enabled=get_bool("DIBASO_ENTERPRISE_CORE_ENABLED", True),
            auth_mode=get_setting("DIBASO_ENTERPRISE_CORE_AUTH_MODE", "none"),
            timeout_seconds=get_float("DIBASO_ENTERPRISE_CORE_TIMEOUT_SECONDS", 10.0),
            use_mock=get_bool("DIBASO_ENTERPRISE_CORE_USE_MOCK", False),
            retry_max_attempts=get_int("DIBASO_ENTERPRISE_CORE_RETRY_MAX_ATTEMPTS", 2),
            retry_base_delay=get_float("DIBASO_ENTERPRISE_CORE_RETRY_BASE_DELAY", 0.2),
            retry_max_delay=get_float("DIBASO_ENTERPRISE_CORE_RETRY_MAX_DELAY", 2.0),
            circuit_failure_threshold=get_int("DIBASO_ENTERPRISE_CORE_CIRCUIT_THRESHOLD", 3),
            circuit_open_seconds=get_float("DIBASO_ENTERPRISE_CORE_CIRCUIT_OPEN_SECONDS", 30.0),
        )
