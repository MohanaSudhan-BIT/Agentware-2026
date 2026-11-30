from datetime import datetime

from sqlalchemy.orm import Session

from app.models import AgentLog, AgentRun, SafetyEvent, uid


def log_agent(
    db: Session,
    run_id: str,
    agent: str,
    action: str,
    input_summary: str = "",
    tool_name: str = "",
    decision: str = "",
    result_summary: str = "",
    duration_ms: int = 0,
    success: bool = True,
    error: str = "",
) -> AgentLog:
    entry = AgentLog(
        id=uid(),
        run_id=run_id,
        timestamp=datetime.utcnow(),
        agent=agent,
        action=action,
        input_summary=input_summary[:4000],
        tool_name=tool_name,
        decision=decision[:4000],
        result_summary=result_summary[:4000],
        duration_ms=duration_ms,
        success=success,
        error=error[:4000],
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def log_safety(
    db: Session,
    event_type: str,
    reason: str,
    actor: str = "system",
    run_id: str | None = None,
    metadata: dict | None = None,
) -> SafetyEvent:
    event = SafetyEvent(
        id=uid(),
        run_id=run_id,
        event_type=event_type,
        reason=reason,
        actor=actor,
        event_metadata=metadata or {},
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def finish_run(db: Session, run: AgentRun, status: str, error: str = "") -> None:
    run.status = status
    run.finished_at = datetime.utcnow()
    run.error = error
    db.commit()