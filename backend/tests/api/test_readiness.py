"""Readiness contract: /api/ready reflects database availability."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_ready_is_public_and_reports_database(data_dir, monkeypatch) -> None:
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(data_dir))
    from api.main import app

    with TestClient(app) as client:
        response = client.get("/api/ready")
    assert response.status_code == 200
    assert response.json() == {"ready": True}


def test_ready_returns_503_when_database_is_unavailable(data_dir, monkeypatch) -> None:
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(data_dir))
    from api.main import app

    with TestClient(app) as client:
        monkeypatch.setattr(app.state.store, "ping", lambda: False)
        response = client.get("/api/ready")
    assert response.status_code == 503
    assert response.json() == {"ready": False}


def test_health_stays_shallow(data_dir, monkeypatch) -> None:
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(data_dir))
    from api.main import app

    with TestClient(app) as client:
        monkeypatch.setattr(app.state.store, "ping", lambda: False)
        assert client.get("/api/health").status_code == 200
        assert client.get("/api/ready").status_code == 503


def test_ready_does_not_recreate_a_missing_database(data_dir, monkeypatch) -> None:
    monkeypatch.setenv("RESEARCH_DATA_DIR", str(data_dir))
    from api.main import app

    with TestClient(app) as client:
        db_path = app.state.store.db_path
        db_path.unlink()
        assert client.get("/api/ready").status_code == 503
        assert not db_path.exists()
