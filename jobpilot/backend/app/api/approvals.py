from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import ApprovalRequest, User
from app.schemas import ApprovalDecision, ApprovalOut
from app.services.approval_service import decide_approval, list_approvals

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalOut])
def read(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_approvals(db, user.id)


@router.post("/{approval_id}/approve", response_model=ApprovalOut)
def approve(approval_id: str, payload: ApprovalDecision, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    approval = db.get(ApprovalRequest, approval_id)
    if not approval or approval.user_id != user.id:
        raise HTTPException(status_code=404, detail="Approval not found")
    try:
        return decide_approval(db, approval, True, payload.reason, user.display_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{approval_id}/reject", response_model=ApprovalOut)
def reject(approval_id: str, payload: ApprovalDecision, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    approval = db.get(ApprovalRequest, approval_id)
    if not approval or approval.user_id != user.id:
        raise HTTPException(status_code=404, detail="Approval not found")
    try:
        return decide_approval(db, approval, False, payload.reason, user.display_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))