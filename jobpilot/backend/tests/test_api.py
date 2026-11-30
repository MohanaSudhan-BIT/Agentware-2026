import asyncio
from datetime import datetime


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_agent_status(client):
    response = client.get("/api/agent/status")
    assert response.status_code == 200
    body = response.json()
    assert "status" in body
    assert "source_health" in body


def test_jobs_endpoint(client):
    response = client.get("/api/jobs?limit=5")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_jobs_search_and_source_labels(client):
    response = client.post("/api/jobs/search", json={"query": "", "limit": 5, "source": "mock"})
    assert response.status_code == 200
    body = response.json()
    assert body["data_mode"] == "demo"
    jobs = client.get("/api/jobs?limit=100").json()
    assert jobs, "expected demo jobs to be stored"
    assert all(job["data_mode"] == "demo" for job in jobs)
    assert all(job["source_name"] == "mock" for job in jobs)
    assert all(job["source_mode"] == "demo" for job in jobs)


def test_live_search_forces_arbeitnow_and_disables_mock(monkeypatch):
    from app.config import Settings
    from app.db import SessionLocal, init_db
    from app.services import job_service

    fake_settings = Settings(jobpilot_demo_mode=False, openrouter_api_key="")
    monkeypatch.setattr(job_service, "get_settings", lambda: fake_settings)

    async def fake_discover(db, prefs, demo_mode):
        assert demo_mode is False
        return [], [
            {"name": "mock", "mode": "demo", "health": "disabled", "error": "Source disabled"},
            {"name": "arbeitnow", "mode": "live", "health": "connected", "error": ""},
        ]

    monkeypatch.setattr(job_service, "discover_jobs", fake_discover)

    init_db()
    db = SessionLocal()
    try:
        result = asyncio.run(job_service.search_jobs(db, "", 5, "mock"))
    finally:
        db.close()

    assert result["data_mode"] == "live"
    mock_health = next(h for h in result["source_health"] if h["name"] == "mock")
    assert "disabled in live mode" in mock_health["error"]


def test_websocket_status_serializes_datetimes(client):
    from app.db import SessionLocal
    from app.models import AgentRun, AgentState, uid

    db = SessionLocal()
    try:
        db.add(AgentRun(id=uid(), trigger="test", status="completed", demo_mode=True, ai_mode="demo", started_at=datetime.utcnow()))
        state = db.get(AgentState, 1)
        state.last_run_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()

    with client.websocket_connect("/ws/agent") as ws:
        message = ws.receive_json()
        assert message["type"] == "status"
        assert "data" in message
        assert "last_run_at" in message["data"]


def test_get_or_create_local_user_is_idempotent():
    from app.auth import get_or_create_local_user
    from app.db import SessionLocal, init_db

    init_db()
    db = SessionLocal()
    try:
        first = get_or_create_local_user(db)
        second = get_or_create_local_user(db)
        assert first.id == second.id
        assert first.email == "local@jobpilot.local"
        assert first.is_demo is False
    finally:
        db.close()


def test_emergency_stop_endpoint(client):
    response = client.post("/api/agent/emergency-stop", json={"reason": "test", "actor": "tester"})
    assert response.status_code == 200
    assert response.json()["active"] is True
    blocked = client.post("/api/agent/start")
    assert blocked.status_code == 409
    reset = client.post("/api/agent/reset-emergency-stop", json={"reason": "done", "actor": "tester"})
    assert reset.status_code == 200
    assert reset.json()["active"] is False