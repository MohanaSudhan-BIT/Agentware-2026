from datetime import datetime
from typing import Any

from langgraph.graph import END, StateGraph

from app.audit import finish_run
from app.config import get_settings
from app.db import SessionLocal
from app.graph import nodes
from app.graph.state import JobPilotState
from app.models import AgentRun, RunLock
from app.safety import EmergencyStopError, PauseRequested, StopRequested, set_agent_state

settings = get_settings()


def build_graph():
    builder = StateGraph(JobPilotState)
    builder.add_node("load_profile", nodes.load_profile)
    builder.add_node("load_preferences", nodes.load_preferences)
    builder.add_node("check_sources", nodes.check_sources)
    builder.add_node("discover_jobs", nodes.discover)
    builder.add_node("extract_jobs", nodes.extract)
    builder.add_node("validate_jobs", nodes.validate)
    builder.add_node("detect_duplicates", nodes.duplicates)
    builder.add_node("analyze_jobs", nodes.analyze)
    builder.add_node("score_matches", nodes.score)
    builder.add_node("check_quality", nodes.quality)
    builder.add_node("save_opportunities", nodes.save_opportunities)
    builder.add_node("prepare_drafts", nodes.prepare_drafts)
    builder.add_node("request_approval", nodes.request_approval)
    builder.add_node("update_tracker", nodes.update_tracker)
    builder.add_node("generate_report", nodes.report)
    builder.add_node("save_audit", nodes.save_audit)
    builder.set_entry_point("load_profile")
    builder.add_edge("load_profile", "load_preferences")
    builder.add_edge("load_preferences", "check_sources")
    builder.add_edge("check_sources", "discover_jobs")
    builder.add_edge("discover_jobs", "extract_jobs")
    builder.add_edge("extract_jobs", "validate_jobs")
    builder.add_edge("validate_jobs", "detect_duplicates")
    builder.add_edge("detect_duplicates", "analyze_jobs")
    builder.add_edge("analyze_jobs", "score_matches")
    builder.add_edge("score_matches", "check_quality")
    builder.add_edge("check_quality", "save_opportunities")
    builder.add_edge("save_opportunities", "prepare_drafts")
    builder.add_edge("prepare_drafts", "request_approval")
    builder.add_edge("request_approval", "update_tracker")
    builder.add_edge("update_tracker", "generate_report")
    builder.add_edge("generate_report", "save_audit")
    builder.add_edge("save_audit", END)
    return builder.compile()


async def run_workflow(run_id: str, trigger: str = "manual", demo_mode: bool | None = None, user_id: str | None = None) -> dict[str, Any]:
    db = SessionLocal()
    run = db.get(AgentRun, run_id)
    if not run:
        raise ValueError("Run not found")
    demo_mode = run.demo_mode if demo_mode is None else demo_mode
    set_agent_state(db, "running", "load_profile", run_id)
    resolved_user_id = user_id
    if not resolved_user_id:
        profile = db.query(__import__("app.models", fromlist=["CandidateProfile"]).CandidateProfile).first()
        if profile:
            resolved_user_id = profile.user_id
        else:
            from app.models import User

            user = db.query(User).first()
            resolved_user_id = user.id if user else "demo-user"
    state: JobPilotState = {
        "run_id": run_id,
        "user_id": resolved_user_id,
        "errors": [],
        "demo_mode": demo_mode,
        "ai_mode": settings.ai_mode,
        "current_node": "load_profile",
    }
    db.close()
    try:
        graph = build_graph()
        await graph.ainvoke(state)
        db = SessionLocal()
        run = db.get(AgentRun, run_id)
        finish_run(db, run, "completed")
        set_agent_state(db, "idle", "", None)
        db.close()
        return {"run_id": run_id, "status": "completed"}
    except PauseRequested as exc:
        db = SessionLocal()
        run = db.get(AgentRun, run_id)
        finish_run(db, run, "paused", str(exc))
        set_agent_state(db, "paused", "paused")
        db.close()
        return {"run_id": run_id, "status": "paused", "error": str(exc)}
    except StopRequested as exc:
        db = SessionLocal()
        run = db.get(AgentRun, run_id)
        finish_run(db, run, "stopped", str(exc))
        set_agent_state(db, "idle", "")
        db.close()
        return {"run_id": run_id, "status": "stopped", "error": str(exc)}
    except EmergencyStopError as exc:
        db = SessionLocal()
        run = db.get(AgentRun, run_id)
        finish_run(db, run, "emergency_stopped", str(exc))
        set_agent_state(db, "emergency_stopped", "emergency_stop")
        db.close()
        return {"run_id": run_id, "status": "emergency_stopped", "error": str(exc)}
    except Exception as exc:
        db = SessionLocal()
        run = db.get(AgentRun, run_id)
        finish_run(db, run, "failed", str(exc))
        set_agent_state(db, "failed", "", None)
        db.close()
        return {"run_id": run_id, "status": "failed", "error": str(exc)}
    finally:
        db = SessionLocal()
        lock = db.get(RunLock, 1)
        if lock:
            lock.active_run_id = ""
            lock.heartbeat_at = datetime.utcnow()
            db.commit()
        db.close()