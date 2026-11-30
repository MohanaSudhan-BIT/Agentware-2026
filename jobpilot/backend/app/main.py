import asyncio
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.api import (
    agent,
    applications,
    approvals,
    auth,
    documents,
    jobs,
    matches,
    preferences,
    profile,
    reports,
    resume,
    system,
)
from app.auth import get_or_create_demo_user, get_or_create_local_user
from app.config import get_settings
from app.db import SessionLocal, init_db
from app.safety import sync_emergency_event
from app.services.agent_service import get_status
from app.websocket import manager

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        from app.auth import ensure_admin_user

        ensure_admin_user(db)
        sync_emergency_event(db)
        from app.agents.job_discovery import ensure_sources

        ensure_sources(db, settings.demo_mode)
    finally:
        db.close()
    from app import scheduler

    if not settings.jobpilot_disable_scheduler:
        scheduler.start_scheduler()
    yield
    if not settings.jobpilot_disable_scheduler:
        scheduler.cancel_scheduled_run()


app = FastAPI(title="JobPilot AI", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.jobpilot_session_secret,
    same_site="none" if settings.cross_site_cookies else "lax",
    https_only=settings.cross_site_cookies,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resume.router)
app.include_router(profile.router)
app.include_router(preferences.router)
app.include_router(jobs.router)
app.include_router(matches.router)
app.include_router(applications.router)
app.include_router(documents.router)
app.include_router(approvals.router)
app.include_router(agent.router)
app.include_router(reports.router)
app.include_router(system.router)


@app.get("/")
def root():
    return {"name": "JobPilot AI", "docs": "/docs", "demo_mode": settings.demo_mode}


@app.websocket("/ws/agent")
async def agent_ws(websocket: WebSocket):
    user_id = websocket.session.get("user_id") if hasattr(websocket, "session") else None
    db = SessionLocal()
    try:
        if not user_id and not settings.jobpilot_admin_password:
            if settings.demo_mode:
                user = get_or_create_demo_user(db)
            else:
                user = get_or_create_local_user(db)
            websocket.session["user_id"] = user.id
        elif not user_id:
            await websocket.close(code=1008)
            return
    finally:
        db.close()
    await manager.connect(websocket)

    async def _heartbeat() -> None:
        try:
            while True:
                await asyncio.sleep(25)
                await websocket.send_text(json.dumps({"type": "ping"}))
        except Exception:
            pass

    heartbeat = asyncio.create_task(_heartbeat())
    try:
        db = SessionLocal()
        try:
            await websocket.send_text(json.dumps({"type": "status", "data": get_status(db)}, default=str))
        finally:
            db.close()
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        heartbeat.cancel()
        manager.disconnect(websocket)