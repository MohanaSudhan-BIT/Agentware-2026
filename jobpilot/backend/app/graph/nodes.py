import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.agents.application_manager import ensure_application
from app.agents.cover_letter import generate_cover_letter
from app.agents.duplicate_detector import detect_duplicates
from app.agents.job_discovery import discover_jobs, ensure_sources
from app.agents.job_extractor import extract_jobs
from app.agents.matcher import score_job
from app.agents.reporter import build_daily_report
from app.agents.resume_customizer import customize_resume
from app.agents.risk import analyze_risk
from app.audit import log_agent
from app.config import get_settings
from app.db import SessionLocal
from app.graph.state import JobPilotState
from app.models import (
    AgentCheckpoint,
    AgentRun,
    Application,
    ApprovalRequest,
    CandidateProfile,
    CandidateSkill,
    CoverLetter,
    DailyReport,
    Job,
    JobMatch,
    JobPreference,
    JobSource,
    ResumeDraft,
    SavedJob,
    User,
    uid,
)
from app.safety import PauseRequested, StopRequested, assert_can_execute, set_agent_state

settings = get_settings()


def _job_payload(job) -> dict:
    return {key: value for key, value in job.__dict__.items() if not key.startswith("_")}


def _checkpoint(db: Session, state: JobPilotState) -> None:
    entry = AgentCheckpoint(
        id=uid(),
        run_id=state["run_id"],
        checkpoint_id=state.get("current_node", "unknown"),
        state=json.loads(json.dumps(state, default=str)),
    )
    db.add(entry)
    db.commit()


def _node(db: Session, state: JobPilotState, name: str) -> None:
    assert_can_execute(db, state["run_id"])
    agent_state = db.get(__import__("app.models", fromlist=["AgentState"]).AgentState, 1)
    if agent_state and agent_state.status == "paused":
        raise PauseRequested("Agent paused")
    if agent_state and agent_state.status == "stopping":
        raise StopRequested("Agent stopped")
    state["current_node"] = name
    set_agent_state(db, "running", name, state["run_id"])
    run = db.get(AgentRun, state["run_id"])
    if run:
        run.current_node = name
        db.commit()


def _audit(db: Session, state: JobPilotState, agent: str, action: str, **kwargs: Any) -> None:
    log_agent(db, state["run_id"], agent, action, **kwargs)


def load_profile(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "load_profile")
        user = db.get(User, state["user_id"])
        profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == state["user_id"]).first()
        sample_path = Path(__file__).resolve().parents[1] / "data" / "sample_profile.json"
        sample = json.loads(sample_path.read_text(encoding="utf-8"))
        if not profile:
            profile = CandidateProfile(
                id=uid(),
                user_id=state["user_id"],
                full_name=sample["full_name"],
                email=sample["email"],
                phone=sample["phone"],
                location=sample["location"],
                summary=sample["summary"],
                experience_years=sample["experience_years"],
                education=sample["education"],
                projects=sample["projects"],
                certifications=sample["certifications"],
                missing_fields=[],
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)
            for skill in sample["skills"]:
                db.add(CandidateSkill(id=uid(), profile_id=profile.id, name=skill))
            db.commit()
        skills = [s.name for s in db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).all()]
        state["profile"] = {
            "id": profile.id,
            "full_name": profile.full_name,
            "email": profile.email,
            "phone": profile.phone,
            "location": profile.location,
            "summary": profile.summary,
            "experience_years": profile.experience_years,
            "education": profile.education,
            "projects": profile.projects,
            "certifications": profile.certifications,
            "skills": skills,
            "missing_fields": profile.missing_fields,
        }
        _audit(db, state, "ResumeAnalyzer", "Candidate profile loaded", result_summary=f"{len(skills)} skills")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def load_preferences(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "load_preferences")
        prefs = db.query(JobPreference).filter(JobPreference.user_id == state["user_id"]).first()
        if not prefs:
            sample = json.loads((Path(__file__).resolve().parents[1] / "data" / "sample_profile.json").read_text(encoding="utf-8"))["preferences"]
            prefs = JobPreference(id=uid(), user_id=state["user_id"], **sample)
            db.add(prefs)
            db.commit()
            db.refresh(prefs)
        state["prefs"] = {
            "roles": prefs.roles,
            "locations": prefs.locations,
            "work_arrangements": prefs.work_arrangements,
            "min_salary": prefs.min_salary,
            "max_salary": prefs.max_salary,
            "experience_min": prefs.experience_min,
            "experience_max": prefs.experience_max,
            "keywords": prefs.keywords,
            "exclude_keywords": prefs.exclude_keywords,
            "score_threshold": prefs.score_threshold,
            "max_jobs_per_run": prefs.max_jobs_per_run,
            "schedule_cron": prefs.schedule_cron,
        }
        _audit(db, state, "JobDiscovery", "Preferences loaded", result_summary=f"{len(prefs.roles)} roles")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def check_sources(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "check_sources")
        sources = ensure_sources(db, state["demo_mode"])
        state["health"] = [
            {"name": s.name, "mode": s.mode, "health": s.health, "error": s.last_error}
            for s in sources.values()
        ]
        _audit(db, state, "JobDiscovery", "Source health checked", result_summary=f"{len(sources)} sources")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


async def discover(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "discover_jobs")
        raw, health = await discover_jobs(db, state.get("prefs", {}), state["demo_mode"])
        state["raw_jobs"] = raw
        state["health"] = health
        run = db.get(AgentRun, state["run_id"])
        if run:
            run.jobs_discovered = len(raw)
            db.commit()
        _audit(db, state, "JobDiscovery", "Job discovery completed", result_summary=f"{len(raw)} listings")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def extract(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "extract_jobs")
        source_map = {s.name: s.id for s in db.query(JobSource).all()}
        jobs, errors = extract_jobs(state.get("raw_jobs", []), source_map)
        state["jobs"] = jobs
        state["errors"].extend(errors)
        _audit(db, state, "JobExtractor", "Job details extracted", result_summary=f"{len(jobs)} jobs")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def validate(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "validate_jobs")
        valid = []
        for job in state.get("jobs", []):
            if not job.get("title") or not job.get("company"):
                state["errors"].append({"job": job.get("source_job_id"), "error": "Missing required job fields"})
                continue
            valid.append(job)
        state["jobs"] = valid
        _audit(db, state, "JobExtractor", "Job validation complete", result_summary=f"{len(valid)} valid")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def duplicates(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "detect_duplicates")
        unique, dupes = detect_duplicates(state.get("jobs", []))
        state["jobs"] = unique
        state["duplicates"] = dupes
        _audit(db, state, "DuplicateDetector", "Duplicate detection complete", result_summary=f"{len(dupes)} duplicates")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def analyze(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "analyze_jobs")
        risks = []
        for job in state.get("jobs", []):
            risk = analyze_risk(job)
            job["risk"] = risk
            risks.append({"job_id": job.get("id"), **risk})
        state["risks"] = risks
        _audit(db, state, "RiskAgent", "Risk analysis complete", result_summary=f"{len(risks)} jobs screened")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def score(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "score_matches")
        profile = state["profile"]
        matches = []
        for job in state.get("jobs", []):
            existing = db.query(Job).filter(Job.fingerprint == job["fingerprint"]).first()
            if existing:
                job["id"] = existing.id
                job["source_id"] = existing.source_id
            else:
                row = Job(
                    id=uid(),
                    source_id=job["source_id"],
                    source_job_id=job["source_job_id"],
                    title=job["title"],
                    company=job["company"],
                    location=job.get("location", ""),
                    work_arrangement=job.get("work_arrangement", ""),
                    description=job.get("description", ""),
                    requirements=job.get("requirements", []),
                    preferred_skills=job.get("preferred_skills", []),
                    salary_min=job.get("salary_min"),
                    salary_max=job.get("salary_max"),
                    apply_url=job.get("apply_url", ""),
                    posted_at=job.get("posted_at"),
                    deadline=job.get("deadline"),
                    fingerprint=job["fingerprint"],
                    status="discovered",
                    raw_payload=job.get("raw_payload", {}),
                )
                db.add(row)
                db.commit()
                db.refresh(row)
                job["id"] = row.id
                job["source_id"] = row.source_id
            result = score_job(job, profile, state.get("prefs", {}))
            match = db.query(JobMatch).filter(JobMatch.job_id == job["id"]).first()
            if not match:
                match = JobMatch(id=uid(), job_id=job["id"], profile_id=profile["id"], **result)
                db.add(match)
            else:
                for key, value in result.items():
                    setattr(match, key, value)
            db.commit()
            job["match"] = result
            matches.append({"job_id": job["id"], **result})
        state["matches"] = matches
        run = db.get(AgentRun, state["run_id"])
        if run:
            run.jobs_evaluated = len(matches)
            run.matches = sum(1 for m in matches if m["score"] >= state.get("prefs", {}).get("score_threshold", 60))
            db.commit()
        _audit(db, state, "Matcher", "Match scores calculated", result_summary=f"{len(matches)} scored")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def quality(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "check_quality")
        for job in state.get("jobs", []):
            risk = job.get("risk", {})
            if risk.get("risk_level") == "high":
                row = db.get(Job, job.get("id", ""))
                if row:
                    row.status = "suspicious"
                    db.commit()
        _audit(db, state, "RiskAgent", "Quality checks complete", result_summary="Flagged listings updated")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def save_opportunities(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "save_opportunities")
        threshold = state.get("prefs", {}).get("score_threshold", 60)
        saved = 0
        for match in state.get("matches", []):
            if match["score"] < threshold:
                continue
            job_id = match["job_id"]
            exists = db.query(SavedJob).filter(SavedJob.user_id == state["user_id"], SavedJob.job_id == job_id).first()
            if not exists:
                db.add(SavedJob(id=uid(), user_id=state["user_id"], job_id=job_id))
                saved += 1
            row = db.get(Job, job_id)
            if row and row.status not in {"suspicious", "duplicate"}:
                row.status = "shortlisted"
        db.commit()
        _audit(db, state, "ApplicationManager", "Opportunities saved", result_summary=f"{saved} shortlisted")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


async def prepare_drafts(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "prepare_drafts")
        threshold = state.get("prefs", {}).get("score_threshold", 60)
        top = sorted(state.get("matches", []), key=lambda m: m["score"], reverse=True)[:3]
        drafts = []
        approvals = []
        for match in top:
            if match["score"] < threshold:
                continue
            job = db.get(Job, match["job_id"])
            if not job:
                continue
            app = ensure_application(db, db.get(User, state["user_id"]), job)
            resume = customize_resume(state["profile"], {**_job_payload(job), "id": job.id})
            draft = ResumeDraft(
                id=uid(),
                application_id=app.id,
                job_id=job.id,
                original_resume_id=None,
                docx_path=resume["docx_path"],
                text_content=resume["text_content"],
                changes=resume["changes"],
            )
            db.add(draft)
            letter = await generate_cover_letter(state["profile"], {**_job_payload(job), "id": job.id})
            cover = CoverLetter(id=uid(), application_id=app.id, job_id=job.id, content=letter["content"])
            db.add(cover)
            db.commit()
            db.refresh(draft)
            db.refresh(cover)
            app.resume_draft_id = draft.id
            app.cover_letter_id = cover.id
            app.status = "awaiting_approval"
            content_hash = hashlib.sha256(
                f"{job.id}|{app.id}|submit_application|{job.apply_url}|{draft.text_content}|{cover.content}".encode()
            ).hexdigest()
            approval = db.query(ApprovalRequest).filter(ApprovalRequest.content_hash == content_hash).first()
            if not approval:
                approval = ApprovalRequest(
                    id=uid(),
                    user_id=state["user_id"],
                    application_id=app.id,
                    job_id=job.id,
                    action="submit_application",
                    company=job.company,
                    external_destination=job.apply_url,
                    data_shared=["resume_draft", "cover_letter"],
                    content_hash=content_hash,
                    status="pending",
                    expires_at=datetime.utcnow() + timedelta(hours=settings.jobpilot_approval_ttl_hours),
                )
                db.add(approval)
            app.approval_id = approval.id
            db.commit()
            drafts.append({"application_id": app.id, "job_id": job.id, "draft_id": draft.id})
            approvals.append({"approval_id": approval.id, "job_id": job.id})
        state["drafts"] = drafts
        state["approvals"] = approvals
        run = db.get(AgentRun, state["run_id"])
        if run:
            run.drafts = len(drafts)
            db.commit()
        _audit(db, state, "ResumeCustomizer", "Drafts prepared", result_summary=f"{len(drafts)} drafts")
        _audit(db, state, "ApprovalManager", "Approval requested", result_summary=f"{len(approvals)} pending")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def request_approval(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "request_approval")
        _audit(db, state, "ApprovalManager", "Human approval gate reached", result_summary="Awaiting candidate")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def update_tracker(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "update_tracker")
        apps = db.query(Application).filter(Application.user_id == state["user_id"]).all()
        _audit(db, state, "ApplicationManager", "Tracker updated", result_summary=f"{len(apps)} applications")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def report(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "generate_report")
        data = build_daily_report(db, state["user_id"])
        db.add(DailyReport(id=uid(), user_id=state["user_id"], report_date=data["report_date"], metrics=data["metrics"], errors=data["errors"]))
        db.commit()
        state["report"] = data
        _audit(db, state, "Reporter", "Daily report generated", result_summary="Report saved")
        _checkpoint(db, state)
        return state
    finally:
        db.close()


def save_audit(state: JobPilotState) -> JobPilotState:
    db = SessionLocal()
    try:
        _node(db, state, "save_audit")
        _audit(db, state, "AuditTrail", "Run completed", result_summary=f"{len(state.get('jobs', []))} jobs processed")
        _checkpoint(db, state)
        return state
    finally:
        db.close()