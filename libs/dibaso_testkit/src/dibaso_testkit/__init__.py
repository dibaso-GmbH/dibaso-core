"""dibaso-testkit

Test infrastructure for dibaso-framework.

This library is intentionally separate from dibaso_common to avoid dragging Docker/
Testcontainers dependencies into production services.
"""

from .vllm_openai_mock import create_vllm_openai_mock_app

try:  # pragma: no cover - optional in lightweight environments
    from .postgres_env import PostgresTestEnv, PostgresTestEnvFactory
except Exception:  # pragma: no cover
    PostgresTestEnv = None  # type: ignore[assignment]
    PostgresTestEnvFactory = None  # type: ignore[assignment]

# Suite runner — manifest-driven test execution
from .suite_runner import (
    ManifestValidationError,
    SuiteManifest,
    SuiteResult,
    TestResult,
    parse_manifest,
    run_suite,
    run_suite_async,
)

__all__ = [
    "ManifestValidationError",
    "PostgresTestEnv",
    "PostgresTestEnvFactory",
    "SuiteManifest",
    "SuiteResult",
    "TestResult",
    "create_vllm_openai_mock_app",
    "parse_manifest",
    "run_suite",
    "run_suite_async",
]
