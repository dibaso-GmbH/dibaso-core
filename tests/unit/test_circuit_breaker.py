from dibaso_ai_runtime.circuit import CircuitBreakerRegistry


def test_circuit_opens_after_threshold():
    reg = CircuitBreakerRegistry(service_name="svc")
    reg.record_failure("p", "m", "op", threshold=1, open_seconds=10)
    assert reg.allow("p", "m", "op") is False


def test_circuit_stays_closed_under_threshold():
    reg = CircuitBreakerRegistry(service_name="svc")
    reg.record_failure("p", "m", "op", threshold=3, open_seconds=10)
    assert reg.allow("p", "m", "op") is True
    reg.record_failure("p", "m", "op", threshold=3, open_seconds=10)
    assert reg.allow("p", "m", "op") is True


def test_circuit_resets_on_success():
    reg = CircuitBreakerRegistry(service_name="svc")
    reg.record_failure("p", "m", "op", threshold=1, open_seconds=0.001)
    reg.record_success("p", "m", "op")
    assert reg.allow("p", "m", "op") is True


def test_half_open_limits_trials():
    reg = CircuitBreakerRegistry(service_name="svc")
    reg.record_failure("p", "m", "op", threshold=1, open_seconds=0.0)
    # Circuit was open, now open_seconds=0 means it transitions to half_open immediately
    import time

    time.sleep(0.001)
    # First trial allowed in half_open
    assert reg.allow("p", "m", "op", half_open_max_trials=1) is True
    # Second trial rejected (half_open_max_trials=1)
    assert reg.allow("p", "m", "op", half_open_max_trials=1) is False
