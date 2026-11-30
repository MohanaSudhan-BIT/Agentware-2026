from typing import Any

from sqlalchemy.orm import Session

from app.agents.job_discovery import discover_jobs
from app.agents.job_extractor import extract_jobs
from app.config import get_settings
from app.models import (
    AgentLog,
    Application,
    ApprovalRequest,
    Job,
    JobMatch,
    JobSource,
    ResumeDraft,
    SavedJob,
    uid,
)


def _attach_source_labels(db: Session, jobs: list[Job]) -> list[Job]:
    if not jobs:
        return jobs
    source_map = {s.id: s for s in db.query(JobSource).all()}
    for job in jobs:
        src = source_map.get(job.source_id)
        job.source_name = src.name if src else ""
        job.source_mode = src.mode if src else ""
        job.data_mode = "demo" if (src and src.mode == "demo") else "live"
    return jobs


def list_jobs(db: Session, query: str = "", limit: int = 50, source: str = "all") -> list[Job]:
    q = db.query(Job)
    if query:
        q = q.filter(Job.title.ilike(f"%{query}%") | Job.company.ilike(f"%{query}%"))
    if source != "all":
        q = q.join(JobSource, Job.source_id == JobSource.id).filter(JobSource.name == source)
    rows = q.order_by(Job.created_at.desc()).limit(limit).all()
    return _attach_source_labels(db, rows)


def get_job(db: Session, job_id: str) -> Job | None:
    job = db.get(Job, job_id)
    if job:
        _attach_source_labels(db, [job])
    return job


async def search_jobs(db: Session, query: str, limit: int, source: str) -> dict[str, Any]:
    settings = get_settings()
    demo_mode = settings.demo_mode
    requested_source = source
    if not demo_mode and source in {"all", "mock"}:
        source = "arbeitnow"
    prefs = {"roles": [query] if query else [], "locations": [], "max_jobs_per_run": limit}
    raw, health = await discover_jobs(db, prefs, demo_mode)
    if not demo_mode and requested_source == "mock":
        entry = next((h for h in health if h.get("name") == "mock"), None)
        if entry:
            entry["error"] = "Demo source is disabled in live mode"
        else:
            health.append({"name": "mock", "mode": "demo", "health": "disabled", "error": "Demo source is disabled in live mode"})
    source_map = {s.name: s.id for s in db.query(JobSource).all()}
    jobs, errors = extract_jobs(raw, source_map)
    saved = 0
    for job in jobs[:limit]:
        if db.query(Job).filter(Job.fingerprint == job["fingerprint"]).first():
            continue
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
        saved += 1
    db.commit()
    return {"discovered": len(raw), "saved": saved, "errors": errors, "source_health": health, "data_mode": "demo" if demo_mode else "live"}


def shortlist_job(db: Session, user_id: str, job_id: str) -> SavedJob:
    exists = db.query(SavedJob).filter(SavedJob.user_id == user_id, SavedJob.job_id == job_id).first()
    if exists:
        return exists
    saved = SavedJob(id=uid(), user_id=user_id, job_id=job_id)
    db.add(saved)
    job = db.get(Job, job_id)
    if job and job.status not in {"suspicious", "duplicate"}:
        job.status = "shortlisted"
    db.commit()
    db.refresh(saved)
    return saved


def dashboard_stats(db: Session) -> dict[str, Any]:
    total_jobs = db.query(Job).count()
    analyzed = db.query(JobMatch).count()
    excellent = db.query(JobMatch).filter(JobMatch.score >= 85).count()
    prepared = db.query(ResumeDraft).count()
    pending = db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").count()
    submitted = db.query(Application).filter(Application.status == "submitted").count()
    matches = db.query(JobMatch).all()
    buckets = {"0-39": 0, "40-59": 0, "60-74": 0, "75-84": 0, "85-100": 0}
    for match in matches:
        score = match.score
        if score < 40:
            buckets["0-39"] += 1
        elif score < 60:
            buckets["40-59"] += 1
        elif score < 75:
            buckets["60-74"] += 1
        elif score < 85:
            buckets["75-84"] += 1
        else:
            buckets["85-100"] += 1
    statuses = ["discovered", "shortlisted", "draft_prepared", "awaiting_approval", "approved", "submitted", "interview", "offer"]
    progress = [{"status": s, "count": db.query(Application).filter(Application.status == s).count()} for s in statuses]
    latest = db.query(Job).order_by(Job.created_at.desc()).limit(5).all()
    _attach_source_labels(db, latest)
    actions = db.query(AgentLog).order_by(AgentLog.timestamp.desc()).limit(8).all()
    return {
        "total_jobs": total_jobs,
        "jobs_analyzed": analyzed,
        "excellent_matches": excellent,
        "applications_prepared": prepared,
        "pending_approvals": pending,
        "applications_submitted": submitted,
        "match_distribution": [{"bucket": k, "count": v} for k, v in buckets.items()],
        "application_progress": progress,
        "latest_jobs": latest,
        "recent_actions": actions,
        "data_mode": "demo" if get_settings().demo_mode else "live",
    }