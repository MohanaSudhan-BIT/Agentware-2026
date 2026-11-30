from datetime import datetime
from typing import Any

from app.models import Application, Job, User
from app.safety import assert_sensitive_action_allowed

VALID_STATUSES = {
    "discovered", "shortlisted", "draft_prepared", "awaiting_approval", "approved",
    "submitted", "screening", "interview", "offer", "rejected", "accepted",
}


def ensure_application(db, user: User, job: Job) -> Application:
    app = db.query(Application).filter(Application.user_id == user.id, Application.job_id == job.id).first()
    if app:
        return app
    app = Application(id=__import__("uuid").uuid4().hex, user_id=user.id, job_id=job.id, status="discovered")
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def update_application(db, app: Application, status: str | None, notes: str | None) -> Application:
    if status:
        if status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {status}")
        if status == "submitted":
            assert_sensitive_action_allowed(db, "submit_application")
            app.submitted_at = datetime.utcnow()
        app.status = status
    if notes is not None:
        app.notes = notes
    app.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(app)
    return app