from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models import Application, ApprovalRequest
from app.safety import assert_can_execute


def list_approvals(db: Session, user_id: str) -> list[ApprovalRequest]:
    return db.query(ApprovalRequest).filter(ApprovalRequest.user_id == user_id).order_by(ApprovalRequest.created_at.desc()).all()


def decide_approval(db: Session, approval: ApprovalRequest, approve: bool, reason: str, actor: str) -> ApprovalRequest:
    assert_can_execute(db)
    if approval.status != "pending":
        raise ValueError("Approval is not pending")
    if approval.expires_at < datetime.utcnow():
        approval.status = "expired"
        approval.decision_reason = "Approval expired"
        db.commit()
        raise ValueError("Approval expired")
    approval.status = "approved" if approve else "rejected"
    approval.decided_at = datetime.utcnow()
    approval.decided_by = actor
    approval.decision_reason = reason
    app = db.get(Application, approval.application_id)
    if app:
        app.status = "approved" if approve else "rejected"
        app.approval_id = approval.id
        app.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(approval)
    return approval