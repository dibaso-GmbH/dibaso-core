"""Required-mode evaluation for preview scenarios (plan 165 G2)."""

from collections.abc import Iterable, Sequence

from .contract import PASSED, ScenarioResult


def evaluate_required_mode(
    selected_extensions: Iterable[str],
    scenario_results: Sequence[ScenarioResult],
) -> list[str]:
    """Return the list of required-mode failures (empty == preview passes)."""

    selected = set(selected_extensions)
    failures: list[str] = []

    seen_by_ext: dict[str, int] = {ext: 0 for ext in selected}
    for result in scenario_results:
        if result.extension_id in selected:
            seen_by_ext[result.extension_id] = seen_by_ext.get(result.extension_id, 0) + 1
            if result.status != PASSED:
                failures.append(
                    f"{result.extension_id}:{result.scenario_id} "
                    f"status={result.status} (required, must be {PASSED})"
                )

    for ext, count in seen_by_ext.items():
        if count == 0:
            failures.append(f"{ext}: no e2e scenarios executed (required)")

    return failures
