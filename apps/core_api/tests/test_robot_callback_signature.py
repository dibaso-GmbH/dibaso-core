"""Robot callbacks without a configured secret are accepted in dev auth mode only."""

import pytest
from core_api.workflow_api import _verify_callback_signature
from dibaso_common.errors import AppError
from dibaso_workflows.contracts.api import TaskCallbackRequest


def _request() -> TaskCallbackRequest:
    return TaskCallbackRequest(sequence_token="t1", kind="result")


def test_dev_mode_without_secret_passes(monkeypatch) -> None:
    monkeypatch.delenv("DIBASO_ROBOT_CALLBACK_SECRET", raising=False)
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    _verify_callback_signature(_request())


def test_keycloak_mode_without_secret_fails_closed(monkeypatch) -> None:
    monkeypatch.delenv("DIBASO_ROBOT_CALLBACK_SECRET", raising=False)
    monkeypatch.setenv("DIBASO_AUTH_MODE", "keycloak")
    with pytest.raises(AppError) as exc:
        _verify_callback_signature(_request())
    assert exc.value.code == "WF_ROBOT_CALLBACK_SIGNATURE_INVALID"
    assert exc.value.meta == {"reason": "secret_unset"}
