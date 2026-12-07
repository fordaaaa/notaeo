"""AI cost controls: per-user window, concurrency, and output cap."""
from __future__ import annotations

import pytest

from core.api import AIError, AIRateLimited, AIService


def test_per_user_rate_limit_trips_and_is_isolated() -> None:
    now = {"t": 1000.0}
    calls: list[str] = []

    def handler(user_id: str, prompt: str) -> tuple[str, str]:
        calls.append(user_id)
        return "ok", "m"

    service = AIService(
        model="m",
        handler=handler,
        rate_limit=2,
        window_seconds=60,
        clock=lambda: now["t"],
    )
    assert service.generate("a", "1")[0] == "ok"
    assert service.generate("a", "2")[0] == "ok"
    with pytest.raises(AIRateLimited):
        service.generate("a", "3")
    assert service.generate("b", "4")[0] == "ok"
    assert len(calls) == 3

    now["t"] += 61
    assert service.generate("a", "5")[0] == "ok"


def test_rate_limit_env_defaults_are_bounded(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RESEARCH_AI_RATE_LIMIT", "1")
    monkeypatch.setenv("RESEARCH_AI_RATE_WINDOW_SECONDS", "60")
    service = AIService(model="m", handler=lambda uid, prompt: ("ok", "m"))
    service.generate("a", "1")
    with pytest.raises(AIRateLimited):
        service.generate("a", "2")


def test_oversized_answer_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("core.api.MAX_ANSWER_CHARS", 100)
    service = AIService(model="m", handler=lambda uid, prompt: ("x" * 101, "m"))
    with pytest.raises(AIError):
        service.generate("a", "1")


def test_rate_limit_is_reported_as_429(client) -> None:
    service = AIService(
        model="m",
        handler=lambda uid, prompt: ("answer [1]", "m"),
        rate_limit=1,
        window_seconds=60,
    )
    client.app.state.ai_service = service
    notebook = client.post("/api/notebooks", json={"name": "Limits"}).json()
    client.post(
        f"/api/notebooks/{notebook['id']}/sources/text",
        json={"title": "T", "text": "Some facts here."},
    )
    assert client.post(f"/api/notebooks/{notebook['id']}/chat", json={"message": "hi"}).status_code == 200
    limited = client.post(f"/api/notebooks/{notebook['id']}/chat", json={"message": "again"})
    assert limited.status_code == 429
    assert limited.headers.get("Retry-After")
