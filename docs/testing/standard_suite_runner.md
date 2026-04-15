# Standard Suite Runner

**Audience:** developers, contributors, AI agents  
**Last reviewed:** 2026-03-20

## Purpose

Document the manifest-driven test suite runner that lives in `libs/dibaso_testkit/src/dibaso_testkit/suite_runner/`. This runner executes framework, extension, and bundle test suites defined by JSON manifests and produces structured results suitable for DB persistence and reporting.

## Why a manifest-driven runner

Extension and bundle tests were previously executed ad-hoc via manual pytest invocations. The suite runner provides:

- **One canonical mechanism** to run all test suites from manifests
- **Structured results** (pass/fail per test, duration, output) suitable for DB persistence
- **Suite types** — framework, extension, and bundle suites are distinguishable
- **Activation gating** — the activation runner (B2) uses suite results to gate activation

## Suite manifest format

Suite manifests follow the `dibaso-suite-manifest/v1` JSON schema:

```json
{
  "schema": "dibaso-suite-manifest/v1",
  "suite_id": "customer-master-data-pack-bundle-suite",
  "suite_type": "bundle",
  "bundle_id": "customer-master-data-pack",
  "description": "Integration tests for the bundle.",
  "tests": [
    {
      "test_id": "composition-plan",
      "name": "Bundle composition plan is deterministic",
      "command": "pytest tests/unit/test_core_composition_framework.py -v -q",
      "timeout_seconds": 60,
      "required": true,
      "markers": ["unit"]
    }
  ],
  "metadata": {"phase": "2"}
}
```

### Required fields

| Field | Description |
|-------|-------------|
| `schema` | Must be `"dibaso-suite-manifest/v1"` |
| `suite_id` | Unique identifier for the suite |
| `suite_type` | One of `"framework"`, `"extension"`, `"bundle"` |
| `tests` | Non-empty array of test case objects |

### Suite types

| Type | Use | Required extra fields |
|------|-----|----------------------|
| `framework` | Framework-level validation suites | None |
| `extension` | Per-extension test suites | `extension_id` |
| `bundle` | Bundle-level integration suites | `bundle_id` |

### Test case fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `test_id` | string | required | Unique within the suite |
| `name` | string | required | Human-readable name |
| `command` | string | required | Shell command (typically pytest) |
| `timeout_seconds` | int | 300 | Per-test timeout |
| `required` | bool | true | If true, failure fails the suite |
| `markers` | string[] | [] | pytest markers for filtering |

## Usage

### Parse a manifest

```python
from dibaso_testkit.suite_runner import parse_manifest

manifest = parse_manifest("examples/customer_master_data_pack/tests/suite_manifest.json")
```

### Run a suite

```python
from dibaso_testkit.suite_runner import run_suite, parse_manifest

manifest = parse_manifest(path_to_manifest)
result = run_suite(manifest)
print(f"Suite passed: {result.passed}")
print(f"Stats: {result.passed_count}/{result.total} passed")
```

### Persist results

```python
from dibaso_testkit.suite_runner import persist_suite_result

test_run_id = await persist_suite_result(conn, plan_id=plan_id, suite_result=result)
```

### Human-readable output

```python
from dibaso_testkit.suite_runner import format_suite_result_text

print(format_suite_result_text(result))
```

## Result structure

The `SuiteResult` object provides:

| Field | Type | Description |
|-------|------|-------------|
| `suite_id` | str | Suite identifier |
| `suite_type` | str | framework / extension / bundle |
| `passed` | bool | True if all required tests passed |
| `total` | int | Total test count |
| `passed_count` | int | Passed tests |
| `failed_count` | int | Failed/error/timeout tests |
| `skipped_count` | int | Skipped tests |
| `duration_seconds` | float | Total suite duration |
| `results` | list[TestResult] | Per-test results |

## DB persistence

Results are stored in `platform.extension_test_run` with columns:
- `test_run_id` (UUID)
- `plan_id` (UUID, references extension_plan)
- `suite_name` (string)
- `status` (PASSED/FAILED)
- `results_json` (JSONB, full SuiteResult)

## Extension test manifests

Extension authors should create a `tests/suite_manifest.json` in their extension directory. The bundle-level manifest can reference or compose these.

See `examples/customer_master_data_pack/tests/suite_manifest.json` for a reference bundle manifest.

## Related docs

- [libs/dibaso_testkit/README.md](../../libs/dibaso_testkit/README.md)
- [docs/testing/README.md](../testing/README.md)
- [docs/architecture/extension_activation_runtime.md](../architecture/extension_activation_runtime.md)
