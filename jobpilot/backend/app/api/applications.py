from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Application, User
from app.schemas import ApplicationOut, ApplicationUpdate, MessageOut
from app.services.application_service import confirm_submission, list_applications, update_application

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationOut])
def read(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_applications(db, user.id)


@router.put("/{application_id}", response_model=ApplicationOut)
def update(application_id: str, payload: ApplicationUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if not app or app.user_id != user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    try:
        return update_application(db, app, payload.status, payload.notes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{application_id}/confirm-submission", response_model=MessageOut)
def confirm(application_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app = db.get(Application, application_id)
    if not app or app.user_id != user.id:
        raise HTTPException(status_code=404, detail="Application not found")
    try:
        confirm_submission(db, app)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return MessageOut(message="Submission confirmed")