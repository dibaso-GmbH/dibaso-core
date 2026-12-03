"""Tests for the workflow status metadata layer.

Covers:
* ``StatusOutcome`` classification: every status maps to exactly one outcome.
* ``StatusMeta`` invariants: terminality, color (hex), i18n key namespace.
* ``derive_task_outcome`` rule (error_code wins over status meta when terminal).
* ``sql_status_list`` produces a deterministic, single-quoted SQL literal
  and is consumed by the scheduler with no hardcoded string drift.
* i18n labels exist in both ``en.json`` and ``de.json`` for every status.
"""

from __future__ import annotations

import json
import re
from importlib import resources

import pytest
from dibaso_workflows.contracts import statuses as S

_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


class TestStatusMetaCoverage:
    def test_every_run_status_has_meta(self):
        assert set(S.WORKFLOW_RUN_STATUS_META.keys()) == set(S.WorkflowRunStatus)

    def test_every_task_status_has_meta(self):
        assert set(S.TASK_STATUS_META.keys()) == set(S.TaskStatus)

    @pytest.mark.parametrize("status", list(S.WorkflowRunStatus))
    def test_run_meta_invariants(self, status):
        meta = S.WORKFLOW_RUN_STATUS_META[status]
        assert _HEX_RE.match(meta.color), meta.color
        assert meta.i18n_key.startswith("ui.workflow.status.")
        assert meta.i18n_key.endswith(status.value)
        assert isinstance(meta.outcome, S.StatusOutcome)

    @pytest.mark.parametrize("status", list(S.TaskStatus))
    def test_task_meta_invariants(self, status):
        meta = S.TASK_STATUS_META[status]
        assert _HEX_RE.match(meta.color), meta.color
        assert meta.i18n_key.startswith("ui.workflow.status.")
        assert meta.i18n_key.endswith(status.value)
        assert isinstance(meta.outcome, S.StatusOutcome)

    def test_terminal_partition_is_disjoint(self):
        assert not (S.TERMINAL_RUN_STATUSES & S.ACTIVE_RUN_STATUSES)
        assert set(S.WorkflowRunStatus) == S.TERMINAL_RUN_STATUSES | S.ACTIVE_RUN_STATUSES
        assert not (S.TERMINAL_TASK_STATUSES & S.ACTIVE_TASK_STATUSES)
        assert set(S.TaskStatus) == S.TERMINAL_TASK_STATUSES | S.ACTIVE_TASK_STATUSES

    def test_terminal_run_statuses_match_user_spec(self):
        # User's original hardcoded list. Must match exactly.
        assert {s.value for s in S.TERMINAL_RUN_STATUSES} == {
            "COMPLETED",
            "FAILED",
            "CANCELED",
            "ABORTED",
            "TIMED_OUT",
        }

    def test_pending_subset_of_active(self):
        assert S.PENDING_TASK_STATUSES <= S.ACTIVE_TASK_STATUSES

    def test_successful_and_failed_partition_terminal(self):
        assert S.SUCCESSFUL_TASK_STATUSES | S.FAILED_TASK_STATUSES == S.TERMINAL_TASK_STATUSES
        assert not (S.SUCCESSFUL_TASK_STATUSES & S.FAILED_TASK_STATUSES)


class TestDeriveTaskOutcome:
    def test_non_terminal_ignores_error_code(self):
        # RETRY_WAIT must report PENDING even if a prior attempt set an error_code.
        assert S.derive_task_outcome(S.TaskStatus.RETRY_WAIT, "BOOM") == S.StatusOutcome.PENDING
        assert S.derive_task_outcome(S.TaskStatus.RUNNING, None) == S.StatusOutcome.RUNNING

    def test_completed_without_error_is_success(self):
        assert S.derive_task_outcome(S.TaskStatus.COMPLETED, None) == S.StatusOutcome.SUCCESS
        assert S.derive_task_outcome(S.TaskStatus.APPROVED, None) == S.StatusOutcome.SUCCESS

    def test_terminal_with_error_code_is_failure(self):
        # Even a COMPLETED status flips to FAILURE if an error_code is present.
        assert (
            S.derive_task_outcome(S.TaskStatus.COMPLETED, "WF_AI_OUTPUT_INVALID")
            == S.StatusOutcome.FAILURE
        )

    def test_failed_status_is_failure(self):
        assert S.derive_task_outcome(S.TaskStatus.FAILED, None) == S.StatusOutcome.FAILURE
        assert (
            S.derive_task_outcome(S.TaskStatus.TIMED_OUT, "WF_HEARTBEAT_TIMEOUT")
            == S.StatusOutcome.FAILURE
        )

    def test_accepts_string_status(self):
        assert S.derive_task_outcome("COMPLETED", None) == S.StatusOutcome.SUCCESS


class TestSqlStatusList:
    def test_format_is_quoted_and_sorted(self):
        out = S.sql_status_list({S.TaskStatus.COMPLETED, S.TaskStatus.FAILED, S.TaskStatus.QUEUED})
        assert out == "('COMPLETED','FAILED','QUEUED')"

    def test_terminal_run_statuses_sql(self):
        out = S.sql_status_list(S.TERMINAL_RUN_STATUSES)
        assert out == "('ABORTED','CANCELED','COMPLETED','FAILED','TIMED_OUT')"

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            S.sql_status_list([])

    def test_no_call_site_uses_hardcoded_status_in_lists(self):
        """Guard: legacy hardcoded ``status IN ('A','B',...)`` SQL fragments
        must not reappear anywhere under ``apps/`` or ``libs/``. All such
        lists must be derived from :mod:`dibaso_workflows.contracts.statuses`
        via :func:`sql_status_list`.
        """
        import re
        from pathlib import Path

        repo_root = Path(S.__file__).parents[5]
        roots = [repo_root / "apps", repo_root / "libs"]
        pattern = re.compile(
            r"status\s+(?:NOT\s+)?IN\s*\(\s*'(?:COMPLETED|FAILED|QUEUED|RUNNING"
            r"|CANCELED|ABORTED|TIMED_OUT|WAITING_APPROVAL|WAITING_INPUT|RETRY_WAIT|APPROVED)'",
            re.IGNORECASE,
        )
        offenders = []
        for root in roots:
            for path in root.rglob("*.py"):
                # statuses.py is the only place these literals legitimately appear.
                if path.name == "statuses.py":
                    continue
                try:
                    text = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                if pattern.search(text):
                    offenders.append(str(path.relative_to(repo_root)))
        assert not offenders, (
            "Hardcoded status IN-lists found. Use sql_status_list(...) from "
            "dibaso_workflows.contracts.statuses instead:\n  " + "\n  ".join(offenders)
        )


class TestI18nLabelCoverage:
    @staticmethod
    def _load(lang: str) -> dict[str, str]:
        with resources.files("dibaso_common.ui_messages").joinpath(f"{lang}.json").open() as f:
            return json.load(f)

    @pytest.mark.parametrize("lang", ["en", "de"])
    def test_every_run_status_has_translation(self, lang):
        msgs = self._load(lang)
        for s in S.WorkflowRunStatus:
            key = f"ui.workflow.status.{s.value}"
            assert key in msgs, f"missing {key} in {lang}.json"
            assert msgs[key].strip(), f"empty translation for {key} in {lang}.json"

    @pytest.mark.parametrize("lang", ["en", "de"])
    def test_every_task_status_has_translation(self, lang):
        msgs = self._load(lang)
        for s in S.TaskStatus:
            key = f"ui.workflow.status.{s.value}"
            assert key in msgs, f"missing {key} in {lang}.json"

    @pytest.mark.parametrize("lang", ["en", "de"])
    def test_every_outcome_has_translation(self, lang):
        msgs = self._load(lang)
        for o in S.StatusOutcome:
            key = f"ui.workflow.outcome.{o.value}"
            assert key in msgs, f"missing {key} in {lang}.json"
