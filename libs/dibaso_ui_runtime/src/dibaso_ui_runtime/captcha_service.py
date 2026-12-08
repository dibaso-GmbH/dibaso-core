"""In-process math CAPTCHA: one-shot ``a + b`` challenges with a TTL; not shared across workers (bootstrap warns)."""

import secrets
import time
from dataclasses import dataclass

from dibaso_common.errors import AppError


@dataclass(slots=True)
class CaptchaChallenge:
    challenge_id: str
    question: str
    answer: int
    expires_at: float


class CaptchaService:
    def __init__(self, ttl_seconds: int = 120) -> None:
        self._items: dict[str, CaptchaChallenge] = {}
        self._ttl = ttl_seconds

    def issue(self) -> CaptchaChallenge:
        now = time.time()
        self._items = {k: v for k, v in self._items.items() if v.expires_at >= now}
        a = secrets.randbelow(12) + 1
        b = secrets.randbelow(12) + 1
        ch = CaptchaChallenge(
            challenge_id=secrets.token_urlsafe(16),
            question=f"{a} + {b}",
            answer=a + b,
            expires_at=now + self._ttl,
        )
        self._items[ch.challenge_id] = ch
        return ch

    def verify(self, challenge_id: str, answer: int) -> None:
        ch = self._items.get(challenge_id)
        if ch is None:
            raise AppError("CAPTCHA_REQUIRED")
        if time.time() > ch.expires_at:
            del self._items[challenge_id]
            raise AppError("CAPTCHA_EXPIRED")
        if int(answer) != ch.answer:
            raise AppError("CAPTCHA_WRONG_ANSWER")
        del self._items[challenge_id]
