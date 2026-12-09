"""Plan 180 F1-F3: the UI shell's workflow loaders, service diagnostics and HITL calls reach the
service that serves them, per the contract graph of this repository."""

import pytest

from scripts.contract_graph.__main__ import ROOT, build

UI = "apps/ui_shell/src"


@pytest.fixture(scope="module")
def targets():
    _, edges, _ = build(ROOT)
    return {(e.src.split(":")[0], e.dst) for e in edges if e.kind == "TARGETS"}


@pytest.mark.parametrize(
    ("file", "route"),
    [
        (f"{UI}/routes/(app)/workflows/+page.server.ts", "core-api GET /v1/workflows"),
        (
            f"{UI}/routes/(app)/workflow-runs/[id]/+page.server.ts",
            "core-api GET /v1/workflow-runs/{run_id}",
        ),
        (f"{UI}/lib/stores/serviceAvailability.ts", "core-api GET /diagnostics/services"),
        (
            f"{UI}/lib/components/ApprovalDrawer.svelte",
            "agent-api GET /v1/examples/master-data/hitl/pending",
        ),
        (
            f"{UI}/lib/components/ApprovalDrawer.svelte",
            "agent-api POST /v1/examples/master-data/hitl/approve",
        ),
        (
            f"{UI}/lib/components/ApprovalDrawer.svelte",
            "agent-api POST /v1/examples/master-data/hitl/reject",
        ),
        (f"{UI}/routes/(app)/tasks/[taskId]/+page.svelte", "core-api POST /v1/hitl/approve"),
        (f"{UI}/routes/(app)/tasks/[taskId]/+page.svelte", "core-api POST /v1/hitl/reject"),
    ],
)
def test_ui_call_reaches_serving_route(targets, file, route):
    assert (file, route) in targets
