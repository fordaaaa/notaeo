"""Per-app AI service facade (BYOK removed).

The hosted/private integration injects a ready handler per app via
``app.state.ai_service``. Local default is disabled (handler None).

Every call is bounded: a per-user sliding window, a global concurrency cap, and
a maximum answer size. Limits are operator-configurable through environment
variables so a homelab deployment can trade cost against throughput.
"""
from __future__ import annotations

import os
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field

class AIError(Exception):
    pass


class AIRateLimited(AIError):
    def __init__(self, message: str, retry_after: int = 60) -> None:
        super().__init__(message)
        self.retry_after = max(1, retry_after)


def _env_int(name: str, default: int, minimum: int = 1) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return max(minimum, int(raw))
    except ValueError:
        return default


MAX_ANSWER_CHARS = _env_int("RESEARCH_AI_MAX_ANSWER_CHARS", 40_000)


@dataclass
class AIService:
    model: str | None = None
    handler: Callable[[str, str], tuple[str, str]] | None = None
    rate_limit: int | None = None
    window_seconds: int | None = None
    max_concurrency: int | None = None
    clock: Callable[[], float] = time.monotonic
    _requests: dict[str, deque[float]] = field(default_factory=dict, init=False, repr=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)
    _slots: threading.BoundedSemaphore | None = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        if self.rate_limit is None:
            self.rate_limit = _env_int("RESEARCH_AI_RATE_LIMIT", 30)
        if self.window_seconds is None:
            self.window_seconds = _env_int("RESEARCH_AI_RATE_WINDOW_SECONDS", 300)
        if self.max_concurrency is None:
            self.max_concurrency = _env_int("RESEARCH_AI_MAX_CONCURRENCY", 2)
        self._slots = threading.BoundedSemaphore(self.max_concurrency)

    @property
    def enabled(self) -> bool:
        return self.handler is not None

    def _check_rate(self, user_id: str) -> None:
        assert self.rate_limit is not None and self.window_seconds is not None
        now = self.clock()
        cutoff = now - self.window_seconds
        with self._lock:
            bucket = self._requests.setdefault(user_id, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.rate_limit:
                retry_after = max(1, int(bucket[0] + self.window_seconds - now) + 1)
                raise AIRateLimited(
                    "AI request limit reached. Try again shortly.",
                    retry_after=retry_after,
                )
            bucket.append(now)

    def generate(self, user_id: str, prompt: str) -> tuple[str, str]:
        """Return (answer, model_that_answered) via the injected handler."""
        if self.handler is None:
            raise AIError("AI is unavailable right now. Try again later.")
        self._check_rate(user_id)
        assert self._slots is not None
        if not self._slots.acquire(blocking=False):
            raise AIRateLimited("AI is busy right now. Try again shortly.", retry_after=5)
        try:
            try:
                result = self.handler(user_id, prompt)
            except AIRateLimited:
                raise
            except Exception as exc:
                raise AIError("AI could not answer right now. Try again later.") from exc
        finally:
            self._slots.release()
        if not isinstance(result, (tuple, list)) or len(result) != 2:
            raise AIError("AI could not answer right now. Try again later.")
        answer, used_model = result
        if not isinstance(answer, str) or not answer.strip():
            raise AIError("AI could not answer right now. Try again later.")
        if not isinstance(used_model, str) or not used_model.strip():
            raise AIError("AI could not answer right now. Try again later.")
        if len(answer) > MAX_ANSWER_CHARS:
            raise AIError("AI could not answer right now. Try again later.")
        return answer, used_model


__all__ = ["AIService", "AIError", "AIRateLimited", "MAX_ANSWER_CHARS"]
