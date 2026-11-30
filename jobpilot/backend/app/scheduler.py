from datetime import datetime
from typing import Any

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import get_settings
from app.db import SessionLocal
from app.models import AgentState
from app.safety import is_emergency_stopped, set_agent_state

settings = get_settings()
scheduler = AsyncIOScheduler()
JOB_ID = "jobpilot_scheduled_run"


def _set_next_run(next_run: datetime | None) -> None:
    db = SessionLocal()
    try:
        state = db.get(AgentState, 1)
        if state:
            state.next_run_at = next_run
            db.commit()
    finally:
        db.close()


def start_scheduler() -> None:
    db = SessionLocal()
    try:
        if is_emergency_stopped(db):
            return
        trigger = CronTrigger.from_crontab(settings.jobpilot_schedule_cron)
        scheduler.add_job(run_scheduled, trigger=trigger, id=JOB_ID, replace_existing=True, max_instances=1)
        if not scheduler.running:
            scheduler.start()
        state = db.get(AgentState, 1)
        if state:
            state.scheduler_enabled = True
            db.commit()
        job = scheduler.get_job(JOB_ID)
        _set_next_run(job.next_run_time if job else None)
    finally:
        db.close()


def cancel_scheduled_run() -> None:
    try:
        if scheduler.get_job(JOB_ID):
            scheduler.remove_job(JOB_ID)
    except Exception:
        pass
    db = SessionLocal()
    try:
        set_agent_state(db, "idle" if not is_emergency_stopped(db) else "emergency_stopped", "", scheduler_enabled=False)
        state = db.get(AgentState, 1)
        if state:
            state.next_run_at = None
            db.commit()
    finally:
        db.close()


async def run_scheduled() -> dict[str, Any]:
    db = SessionLocal()
    try:
        if is_emergency_stopped(db):
            return {"status": "blocked", "reason": "emergency_stop"}
        from app.services.agent_service import create_run
        from app.graph.workflow import run_workflow

        run = create_run(db, "scheduled")
        return await run_workflow(run.id, "scheduled", run.demo_mode)
    except Exception as exc:
        return {"status": "failed", "error": str(exc)}
    finally:
        db.close()


def pause_scheduler() -> None:
    try:
        scheduler.pause_job(JOB_ID)
    except Exception:
        pass
    db = SessionLocal()
    try:
        state = db.get(AgentState, 1)
        if state:
            state.scheduler_enabled = False
            db.commit()
    finally:
        db.close()


def resume_scheduler() -> None:
    start_scheduler()