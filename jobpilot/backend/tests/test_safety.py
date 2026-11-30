from app.models import AgentRun, RunLock, uid
from app.safety import ApprovalRequiredError, EmergencyStopError, activate_emergency_stop, assert_sensitive_action_allowed, reset_emergency_stop
from app.services.agent_service import create_run, get_status
from app.db import SessionLocal


def test_emergency_stop_blocks_new_runs():
    db = SessionLocal()
    try:
        activate_emergency_stop(db, "test stop", "tester")
        try:
            create_run(db)
        except EmergencyStopError:
            pass
        else:
            raise AssertionError("Expected EmergencyStopError")
        try:
            assert_sensitive_action_allowed(db, "submit_application")
        except (EmergencyStopError, ApprovalRequiredError):
            pass
        else:
            raise AssertionError("Expected sensitive action block")
        reset_emergency_stop(db, "tester")
        status = get_status(db)
        assert status["emergency_stop"] is False
    finally:
        db.close()


def test_duplicate_run_prevention():
    db = SessionLocal()
    try:
        reset_emergency_stop(db, "tester")
        run = create_run(db, "test")
        try:
            create_run(db, "test")
        except RuntimeError:
            pass
        else:
            raise AssertionError("Expected duplicate run error")
        run.status = "completed"
        lock = db.get(RunLock, 1)
        lock.active_run_id = ""
        db.commit()
    finally:
        db.close()


def test_sensitive_action_requires_approval():
    db = SessionLocal()
    try:
        reset_emergency_stop(db, "tester")
        try:
            assert_sensitive_action_allowed(db, "submit_application")
        except ApprovalRequiredError:
            pass
        else:
            raise AssertionError("Expected ApprovalRequiredError")
    finally:
        db.close()