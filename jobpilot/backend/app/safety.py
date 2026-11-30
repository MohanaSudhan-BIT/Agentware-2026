import threading
from datetime import datetime

from sqlalchemy.orm import Session

from app.audit import log_safety
from app.models import AgentRun, AgentState, EmergencyStopState, RunLock

_emergency_event = threading.Event()

SENSITIVE_ACTIONS = {
    "submit_application",
    "send_recruiter_message",
    "upload_resume_external",
    "share_personal_information",
    "accept_offer",
    "financial_transaction",
}


class EmergencyStopError(RuntimeError):
    pass


class ApprovalRequiredError(RuntimeError):
    pass


class SafetyBlockedError(RuntimeError):
    pass


class PauseRequested(RuntimeError):
    pass


class StopRequested(RuntimeError):
    pass


def _state(db: Session) -> EmergencyStopState:
    state = db.get(EmergencyStopState, 1)
    if not state:
        state = EmergencyStopState(id=1)
        db.add(state)
        db.commit()
        db.refresh(state)
    return state


def is_emergency_stopped(db: Session | None = None) -> bool:
    if _emergency_event.is_set():
        return True
    if db is None:
        return False
    return bool(_state(db).active)


def sync_emergency_event(db: Session) -> None:
    if _state(db).active:
        _emergency_event.set()
    else:
        _emergency_event.clear()


def activate_emergency_stop(
    db: Session, reason: str, actor: str = "local-user", run_id: str | None = None
) -> EmergencyStopState:
    state = _state(db)
    state.active = True
    state.reason = reason or "Emergency stop activated"
    state.actor = actor
    state.triggered_at = datetime.utcnow()
    state.reset_at = None
    state.reset_by = ""
    _emergency_event.set()
    agent_state = db.get(AgentState, 1)
    if agent_state:
        agent_state.status = "emergency_stopped"
        agent_state.current_node = "emergency_stop"
        agent_state.updated_at = datetime.utcnow()
    if run_id:
        run = db.get(AgentRun, run_id)
        if run and run.status in {"running", "paused"}:
            run.status = "emergency_stopped"
            run.finished_at = datetime.utcnow()
            run.error = state.reason
    lock = db.get(RunLock, 1)
    if lock:
        lock.active_run_id = ""
    db.commit()
    log_safety(
        db,
        "emergency_stop_activated",
        state.reason,
        actor=actor,
        run_id=run_id,
        metadata={"source": "backend"},
    )
    try:
        from app import scheduler

        scheduler.cancel_scheduled_run()
    except Exception:
        pass
    return state


def reset_emergency_stop(db: Session, actor: str = "local-user") -> EmergencyStopState:
    state = _state(db)
    if not state.active:
        return state
    state.active = False
    state.reset_at = datetime.utcnow()
    state.reset_by = actor
    _emergency_event.clear()
    agent_state = db.get(AgentState, 1)
    if agent_state:
        agent_state.status = "idle"
        agent_state.current_node = ""
        agent_state.updated_at = datetime.utcnow()
    db.commit()
    log_safety(
        db,
        "emergency_stop_reset",
        "Explicit reset authorized",
        actor=actor,
        metadata={"requires_explicit_restart": True},
    )
    return state


def assert_can_execute(db: Session, run_id: str | None = None) -> None:
    if is_emergency_stopped(db):
        raise EmergencyStopError("Emergency stop is active; execution is blocked")


def assert_sensitive_action_allowed(db: Session, action: str, approved: bool = False) -> None:
    if is_emergency_stopped(db):
        raise EmergencyStopError("Emergency stop blocks all sensitive actions")
    if action not in SENSITIVE_ACTIONS:
        return
    if approved:
        return
    raise ApprovalRequiredError(f"Human approval required for {action}")


def set_agent_state(
    db: Session,
    status: str,
    current_node: str = "",
    active_run_id: str | None = None,
    scheduler_enabled: bool | None = None,
) -> AgentState:
    state = db.get(AgentState, 1)
    if not state:
        state = AgentState(id=1)
        db.add(state)
    state.status = status
    state.current_node = current_node
    state.active_run_id = active_run_id
    if scheduler_enabled is not None:
        state.scheduler_enabled = scheduler_enabled
    state.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(state)
    return state