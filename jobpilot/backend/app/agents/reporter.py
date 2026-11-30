from datetime import datetime
from typing import Any

from sqlalchemy import func

from app.models import AgentLog, AgentRun, Application, ApprovalRequest, Job, JobMatch, ResumeDraft


def build_daily_report(db, user_id: str, report_date: str | None = None) -> dict[str, Any]:
    report_date = report_date or datetime.utcnow().strftime("%Y-%m-%d")
    start = datetime.fromisoformat(f"{report_date}T00:00:00")
    end = datetime.fromisoformat(f"{report_date}T23:59:59")
    jobs = db.query(Job).filter(Job.created_at >= start, Job.created_at <= end).count()
    runs = db.query(AgentRun).filter(AgentRun.started_at >= start, AgentRun.started_at <= end).all()
    matches = db.query(JobMatch).filter(JobMatch.created_at >= start, JobMatch.created_at <= end).all()
    drafts = db.query(ResumeDraft).filter(ResumeDraft.created_at >= start, ResumeDraft.created_at <= end).count()
    approvals = db.query(ApprovalRequest).filter(ApprovalRequest.created_at >= start, ApprovalRequest.created_at <= end).count()
    submitted = db.query(Application).filter(Application.submitted_at >= start, Application.submitted_at <= end).count()
    errors = [
        {"run_id": log.run_id, "agent": log.agent, "error": log.error}
        for log in db.query(AgentLog)
        .filter(AgentLog.created_at >= start, AgentLog.created_at <= end, AgentLog.success == False)
        .limit(20)
        .all()
    ]
    return {
        "report_date": report_date,
        "metrics": {
            "jobs_discovered": jobs,
            "runs": len(runs),
            "jobs_evaluated": sum(r.jobs_evaluated for r in runs),
            "excellent_matches": sum(1 for m in matches if m.score >= 85),
            "drafts_prepared": drafts,
            "pending_approvals": approvals,
            "applications_submitted": submitted,
            "agent_errors": len(errors),
        },
        "errors": errors,
    }