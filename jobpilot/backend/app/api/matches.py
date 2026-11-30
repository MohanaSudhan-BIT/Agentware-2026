from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import JobMatch, User
from app.schemas import MatchOut

router = APIRouter(prefix="/api/matches", tags=["matches"])


@router.get("", response_model=list[MatchOut])
def read(limit: int = 50, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(JobMatch).order_by(JobMatch.score.desc()).limit(limit).all()


@router.get("/{match_id}", response_model=MatchOut)
def read_one(match_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    match = db.get(JobMatch, match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match