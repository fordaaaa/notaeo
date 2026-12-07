"""Operator invite gate for hosted registration."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def raw_client(data_dir, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(data_dir))
    monkeypatch.delenv("RESEARCH_INVITE_CODE", raising=False)
    from api.main import create_app

    with TestClient(create_app()) as client:
        yield client


def test_registration_open_when_no_invite_code(raw_client) -> None:
    response = raw_client.post(
        "/api/auth/register",
        json={"email": "open@example.com", "password": "password123"},
    )
    assert response.status_code == 201, response.text


def test_registration_requires_matching_invite_code(raw_client, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RESEARCH_INVITE_CODE", "let-me-in")
    missing = raw_client.post(
        "/api/auth/register",
        json={"email": "missing@example.com", "password": "password123"},
    )
    assert missing.status_code == 403

    wrong = raw_client.post(
        "/api/auth/register",
        json={"email": "wrong@example.com", "password": "password123", "invite_code": "nope"},
    )
    assert wrong.status_code == 403

    right = raw_client.post(
        "/api/auth/register",
        json={"email": "right@example.com", "password": "password123", "invite_code": "let-me-in"},
    )
    assert right.status_code == 201, right.text


def test_registration_accepts_a_unicode_invite_code(raw_client, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RESEARCH_INVITE_CODE", "étude")
    response = raw_client.post(
        "/api/auth/register",
        json={"email": "student@example.com", "password": "password123", "invite_code": "étude"},
    )
    assert response.status_code == 201, response.text


def test_first_google_sign_in_requires_invite(raw_client, monkeypatch: pytest.MonkeyPatch) -> None:
    from api import auth

    monkeypatch.setattr(auth, "client_id", lambda: "test-client")
    monkeypatch.setattr(auth, "_verify_google_token", lambda _: ("student@example.com", "student-sub"))
    monkeypatch.setenv("RESEARCH_INVITE_CODE", "course-invite")
    credential = {"id_token": "google-test-token"}

    assert raw_client.post("/api/auth/google", json=credential).status_code == 403
    assert raw_client.post(
        "/api/auth/google", json=credential, headers={"X-Invite-Code": "course-invite"}
    ).status_code == 200
    assert raw_client.post("/api/auth/google", json=credential).status_code == 200


def test_new_google_account_uses_the_registration_limit(raw_client, monkeypatch: pytest.MonkeyPatch) -> None:
    from api import auth

    monkeypatch.setattr(auth, "_MAX_REGISTERS_PER_IP", 1)
    monkeypatch.setattr(auth, "client_id", lambda: "test-client")
    monkeypatch.setattr(auth, "_verify_google_token", lambda _: ("google@example.com", "student-sub"))
    monkeypatch.setenv("RESEARCH_INVITE_CODE", "course-invite")
    assert raw_client.post(
        "/api/auth/register",
        json={"email": "student@example.com", "password": "password123", "invite_code": "course-invite"},
    ).status_code == 201

    response = raw_client.post(
        "/api/auth/google",
        json={"id_token": "google-test-token"},
        headers={"X-Invite-Code": "course-invite"},
    )
    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) > 0
