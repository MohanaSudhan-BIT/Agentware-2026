from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import MessageOut, ResumeOut
from app.services.resume_service import delete_resume, get_resume, save_resume

router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.post("/upload", response_model=ResumeOut)
async def upload(file: UploadFile = File(...), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return save_resume(db, user.id, file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("", response_model=ResumeOut)
def read(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume = get_resume(db, user.id)
    if not resume:
        raise HTTPException(status_code=404, detail="No resume uploaded")
    return resume


@router.delete("", response_model=MessageOut)
def remove(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not delete_resume(db, user.id):
        raise HTTPException(status_code=404, detail="No resume uploaded")
    return MessageOut(message="Resume deleted")