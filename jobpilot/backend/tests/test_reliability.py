from app.agents.duplicate_detector import detect_duplicates
from app.agents.base import fingerprint_job
from app.models import AgentRun, RunLock, uid
from app.db import SessionLocal
from app.services.agent_service import create_run


def test_duplicate_detection():
    job = {
        "id": "a",
        "title": "Backend Engineer",
        "company": "Acme",
        "location": "Remote",
        "description": "Python and FastAPI",
        "apply_url": "https://example.com/a",
        "fingerprint": fingerprint_job("Backend Engineer", "Acme", "Remote", "Python and FastAPI"),
    }
    duplicate = {**job, "id": "b", "apply_url": "https://example.com/b"}
    unique, duplicates = detect_duplicates([job, duplicate])
    assert len(unique) == 1
    assert len(duplicates) == 1
    assert duplicates[0]["duplicate_of"] == "a"


def test_recovery_clears_stale_lock():
    db = SessionLocal()
    try:
        lock = db.get(RunLock, 1)
        lock.active_run_id = "missing"
        lock.heartbeat_at = __import__("datetime").datetime.utcnow() - __import__("datetime").timedelta(hours=1)
        db.commit()
        run = create_run(db, "recovery")
        assert run.id
        run.status = "completed"
        lock = db.get(RunLock, 1)
        lock.active_run_id = ""
        db.commit()
    finally:
        db.close()