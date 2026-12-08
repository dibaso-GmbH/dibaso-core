"""Resilience policy bundle an AIRuntimeService applies to every call."""

from dataclasses import dataclass, field

from .models import CircuitPolicy, ConcurrencyPolicy, FallbackChain, RetryPolicy


@dataclass(frozen=True, slots=True)
class AIResiliencePolicy:
    retry_policy: RetryPolicy = field(default_factory=RetryPolicy)
    concurrency_policy: ConcurrencyPolicy = field(default_factory=ConcurrencyPolicy)
    circuit_policy: CircuitPolicy = field(default_factory=CircuitPolicy)
    fallback_chain: FallbackChain = field(default_factory=FallbackChain)
