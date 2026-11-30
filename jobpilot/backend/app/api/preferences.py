from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import JobPreference, User, uid
from app.schemas import PreferenceOut, PreferenceUpdate

router = APIRouter(prefix="/api/preferences", tags=["preferences"])


def _prefs(db: Session, user_id: str) -> JobPreference:
    prefs = db.query(JobPreference).filter(JobPreference.user_id == user_id).first()
    if not prefs:
        prefs = JobPreference(id=uid(), user_id=user_id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    return prefs


@router.get("", response_model=PreferenceOut)
def read(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _prefs(db, user.id)


@router.put("", response_model=PreferenceOut)
def update(payload: PreferenceUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prefs = _prefs(db, user.id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(prefs, key, value)
    db.commit()
    db.refresh(prefs)
    return prefs