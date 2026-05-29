"""Required-mode evaluation for preview scenarios (plan 165 G2).

In a preview, the extension-owned e2e index runs in *required-mode* for the
**selected** extension set: if a selected extension's scenario does not PASS
(it is SKIPPED, FAILED, errored, or absent), promotion fails. Presence skips
remain allowed only for extensions that are *not* selected for the preview.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .contract import PASSED, ScenarioResult


def evaluate_required_mode(
    selected_extensions: Iterable[str],
    scenario_results: Sequence[ScenarioResult],
) -> list[str]:
    """Return the list of required-mode failures (empty == preview passes).

    Rules:
      * Every selected extension MUST contribute at least one scenario, and
        every one of its scenarios MUST be ``PASSED``.
      * Scenarios belonging to non-selected extensions may be ``SKIPPED``.
    """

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
