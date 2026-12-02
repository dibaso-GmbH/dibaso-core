import pytest
from dibaso_ai_runtime.deadlines import Deadline
from dibaso_ai_runtime.errors import AIRuntimeError


def test_deadline_expires_when_no_time_left():
    d = Deadline(total_ms=1)
    import time

    time.sleep(0.01)
    with pytest.raises(AIRuntimeError):
        d.ensure_remaining(operation="chat.completions")


def test_deadline_remaining_decreases():
    d = Deadline(total_ms=5000)
    r1 = d.remaining_seconds()
    import time

    time.sleep(0.01)
    r2 = d.remaining_seconds()
    assert r2 < r1
    assert r2 > 0


def test_deadline_with_large_budget():
    d = Deadline(total_ms=60000)
    d.ensure_remaining(operation="chat.completions", minimum_seconds=0.05)
    assert d.remaining_seconds() > 50
