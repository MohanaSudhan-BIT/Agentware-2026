from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import CandidateProfile, CandidateSkill, User, uid
from app.schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _profile(db: Session, user_id: str) -> CandidateProfile:
    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.get("")
def read(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile(db, user.id)
    skills = [s.name for s in db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).all()]
    data = ProfileOut.model_validate(profile).model_dump()
    data["skills"] = skills
    return data


@router.put("")
def update(payload: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile(db, user.id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key == "skills":
            db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).delete()
            for skill in value or []:
                db.add(CandidateSkill(id=uid(), profile_id=profile.id, name=skill))
        else:
            setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    skills = [s.name for s in db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).all()]
    data = ProfileOut.model_validate(profile).model_dump()
    data["skills"] = skills
    return data