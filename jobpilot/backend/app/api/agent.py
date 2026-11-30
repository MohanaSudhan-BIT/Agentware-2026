import asyncio

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.graph.workflow import run_workflow
from app.models import AgentCheckpoint, AgentLog, AgentRun, User
from app.schemas import AgentActionRequest, AgentLogOut, AgentRunOut, AgentStatusOut
from app.services import agent_service
from app.websocket import manager

router = APIRouter(prefix="/api/agent", tags=["agent"])


async def _launch(run_id: str, demo_mode: bool, user_id: str | None = None) -> None:
    await manager.broadcast({"type": "run_started", "run_id": run_id})
    asyncio.create_task(run_workflow(run_id, "manual", demo_mode, user_id=user_id))


@router.post("/start", response_model=AgentRunOut)
async def start(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        run = agent_service.start_agent(db, "manual")
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    await _launch(run.id, run.demo_mode, user.id)
    return run


@router.post("/pause")
def pause(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return agent_service.pause_agent(db)


@router.post("/resume", response_model=AgentRunOut)
async def resume(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        run = agent_service.resume_agent(db)
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    await _launch(run.id, run.demo_mode, user.id)
    return run


@router.post("/stop")
def stop(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return agent_service.stop_agent(db)


@router.post("/emergency-stop")
def emergency_stop(payload: AgentActionRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    state = agent_service.emergency_stop(db, payload.reason or "Emergency stop activated", user.display_name)
    return {"active": state.active, "reason": state.reason, "actor": state.actor}


@router.post("/reset-emergency-stop")
def reset_emergency_stop(payload: AgentActionRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not payload.reason:
        raise HTTPException(status_code=400, detail="Reset reason is required")
    state = agent_service.reset_emergency(db, user.display_name)
    return {"active": state.active, "reset_by": state.reset_by, "reset_at": state.reset_at}


@router.get("/status", response_model=AgentStatusOut)
def status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return agent_service.get_status(db)


@router.get("/history", response_model=list[AgentRunOut])
def history(limit: int = 50, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return agent_service.get_history(db, limit)


@router.get("/logs", response_model=list[AgentLogOut])
def logs(run_id: str | None = None, limit: int = 200, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return agent_service.get_logs(db, run_id, limit)


@router.get("/runs/{run_id}/trace")
def trace(run_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    run = db.get(AgentRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    logs = db.query(AgentLog).filter(AgentLog.run_id == run_id).order_by(AgentLog.timestamp.asc()).all()
    checkpoints = db.query(AgentCheckpoint).filter(AgentCheckpoint.run_id == run_id).order_by(AgentCheckpoint.created_at.asc()).all()
    return {"run": run, "logs": logs, "checkpoints": checkpoints}