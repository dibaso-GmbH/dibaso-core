"""In-process math-CAPTCHA service (DEV-ONLY for multi-replica).

Issues a simple ``a + b`` challenge with a TTL. Verification consumes
the challenge (one-shot). For production multi-replica deployments,
this must be replaced with a Redis-backed store; on startup, the
runtime logs a WARN if it detects >1 worker.

See _devel/010_execution_plan.yaml R07.
"""

from __future__ import annotations

import logging
import secrets
import time
from dataclasses import dataclass
from typing import Final

from dibaso_common.errors import AppError

__all__ = ["CaptchaService", "CaptchaChallenge"]

log = logging.getLogger("dibaso.captcha")

_TTL_SECONDS: Final[int] = 120
_MAX_OPERAND: Final[int] = 12


@dataclass(slots=True)
class CaptchaChallenge:
    challenge_id: str
    question: str
    answer: int
    expires_at: float
    consumed: bool = False


class CaptchaService:
    def __init__(self, ttl_seconds: int = _TTL_SECONDS) -> None:
        self._items: dict[str, CaptchaChallenge] = {}
        self._ttl = ttl_seconds

    def issue(self) -> CaptchaChallenge:
        self.gc()
        a = secrets.randbelow(_MAX_OPERAND) + 1
        b = secrets.randbelow(_MAX_OPERAND) + 1
        ch = CaptchaChallenge(
            challenge_id=secrets.token_urlsafe(16),
            question=f"{a} + {b}",
            answer=a + b,
            expires_at=time.time() + self._ttl,
        )
        self._items[ch.challenge_id] = ch
        return ch

    def verify(self, challenge_id: str, answer: int) -> None:
        ch = self._items.get(challenge_id)
        if ch is None:
            raise AppError("CAPTCHA_REQUIRED")
        if ch.consumed:
            raise AppError("CAPTCHA_ALREADY_USED")
        if time.time() > ch.expires_at:
            del self._items[challenge_id]
            raise AppError("CAPTCHA_EXPIRED")
        if int(answer) != ch.answer:
            raise AppError("CAPTCHA_WRONG_ANSWER")
        ch.consumed = True
        del self._items[challenge_id]

    def gc(self) -> None:
        now = time.time()
        for cid in [k for k, v in self._items.items() if v.expires_at < now]:
            self._items.pop(cid, None)
