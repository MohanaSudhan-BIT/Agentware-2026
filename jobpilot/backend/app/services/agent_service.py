from datetime import datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import SessionLocal
from app.models import (
    AgentLog,
    AgentRun,
    AgentState,
    EmergencyStopState,
    JobSource,
    RunLock,
    uid,
)
from app.safety import (
    activate_emergency_stop,
    assert_can_execute,
    is_emergency_stopped,
    reset_emergency_stop,
    set_agent_state,
)

settings = get_settings()


def _lock_is_active(db: Session, lock: RunLock) -> bool:
    if not lock.active_run_id:
        return False
    run = db.get(AgentRun, lock.active_run_id)
    if not run:
        return False
    if run.status in {"running", "paused"}:
        return True
    return lock.heartbeat_at and lock.heartbeat_at > datetime.utcnow() - timedelta(minutes=10)


def create_run(db: Session, trigger: str = "manual") -> AgentRun:
    assert_can_execute(db)
    lock = db.get(RunLock, 1)
    if lock and _lock_is_active(db, lock):
        raise RuntimeError("An agent run is already active")
    run = AgentRun(
        id=uid(),
        trigger=trigger,
        status="running",
        current_node="load_profile",
        demo_mode=settings.demo_mode,
        ai_mode=settings.ai_mode,
    )
    db.add(run)
    if lock:
        lock.active_run_id = run.id
        lock.acquired_at = datetime.utcnow()
        lock.heartbeat_at = datetime.utcnow()
    db.commit()
    db.refresh(run)
    set_agent_state(db, "running", "load_profile", run.id)
    state = db.get(AgentState, 1)
    if state:
        state.last_run_at = datetime.utcnow()
        db.commit()
    return run


def start_agent(db: Session, trigger: str = "manual") -> AgentRun:
    return create_run(db, trigger)


def pause_agent(db: Session) -> AgentState:
    assert_can_execute(db)
    state = set_agent_state(db, "paused", "paused")
    if state.active_run_id:
        run = db.get(AgentRun, state.active_run_id)
        if run and run.status == "running":
            run.status = "paused"
            db.commit()
    return state


def resume_agent(db: Session) -> AgentRun:
    assert_can_execute(db)
    set_agent_state(db, "idle", "")
    return create_run(db, "resume")


def stop_agent(db: Session) -> AgentState:
    state = db.get(AgentState, 1)
    active_run_id = state.active_run_id if state else None
    if active_run_id:
        run = db.get(AgentRun, active_run_id)
        if run and run.status in {"running", "paused"}:
            run.status = "stopped"
            run.finished_at = datetime.utcnow()
            db.commit()
    lock = db.get(RunLock, 1)
    if lock:
        lock.active_run_id = ""
        db.commit()
    return set_agent_state(db, "stopping", "")


def emergency_stop(db: Session, reason: str, actor: str = "local-user") -> EmergencyStopState:
    state = db.get(AgentState, 1)
    return activate_emergency_stop(db, reason, actor, state.active_run_id if state else None)


def reset_emergency(db: Session, actor: str = "local-user") -> EmergencyStopState:
    return reset_emergency_stop(db, actor)


def get_status(db: Session) -> dict[str, Any]:
    state = db.get(AgentState, 1)
    emergency = db.get(EmergencyStopState, 1)
    sources = db.query(JobSource).all()
    connected = sum(1 for s in sources if s.enabled and s.health in {"connected", "available", "demo_mode"})
    return {
        "status": state.status if state else "idle",
        "current_node": state.current_node if state else "",
        "active_run_id": state.active_run_id if state else None,
        "last_run_at": state.last_run_at if state else None,
        "next_run_at": state.next_run_at if state else None,
        "scheduler_enabled": state.scheduler_enabled if state else False,
        "emergency_stop": bool(emergency.active) if emergency else False,
        "emergency_reason": emergency.reason if emergency else "",
        "emergency_actor": emergency.actor if emergency else "",
        "emergency_triggered_at": emergency.triggered_at if emergency else None,
        "demo_mode": settings.demo_mode,
        "ai_mode": settings.ai_mode,
        "data_mode": "demo" if settings.demo_mode else "live",
        "connected_sources": connected,
        "source_health": [
            {"name": s.name, "mode": s.mode, "health": s.health, "error": s.last_error}
            for s in sources
        ],
    }


def get_history(db: Session, limit: int = 50) -> list[AgentRun]:
    return db.query(AgentRun).order_by(AgentRun.started_at.desc()).limit(limit).all()


def get_logs(db: Session, run_id: str | None = None, limit: int = 200) -> list[AgentLog]:
    query = db.query(AgentLog)
    if run_id:
        query = query.filter(AgentLog.run_id == run_id)
    return query.order_by(AgentLog.timestamp.desc()).limit(limit).all()