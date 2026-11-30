from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models import Application, ApprovalRequest, Job, User
from app.safety import assert_sensitive_action_allowed


def list_applications(db: Session, user_id: str) -> list[Application]:
    return db.query(Application).filter(Application.user_id == user_id).order_by(Application.updated_at.desc()).all()


def update_application(db: Session, app: Application, status: str | None, notes: str | None) -> Application:
    if status == "submitted":
        assert_sensitive_action_allowed(db, "submit_application", approved=app.status == "approved")
        if app.status != "approved":
            raise ValueError("Only approved applications can be marked submitted")
        app.submitted_at = datetime.utcnow()
    if status:
        app.status = status
    if notes is not None:
        app.notes = notes
    app.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(app)
    return app


def confirm_submission(db: Session, app: Application) -> Application:
    assert_sensitive_action_allowed(db, "submit_application", approved=app.status == "approved")
    if app.status != "approved":
        raise ValueError("Application must be approved before submission")
    app.status = "submitted"
    app.submitted_at = datetime.utcnow()
    app.notes = (app.notes + " | submitted manually by candidate").strip(" |")
    db.commit()
    db.refresh(app)
    return app