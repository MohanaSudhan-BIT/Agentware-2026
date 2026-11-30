import json
from pathlib import Path
from typing import Any

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.agents.resume_analyzer import build_profile, extract_text
from app.config import get_settings
from app.models import CandidateProfile, CandidateSkill, Resume, uid

settings = get_settings()


def save_resume(db: Session, user_id: str, upload: UploadFile) -> Resume:
    if upload.content_type not in {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}:
        raise ValueError("Unsupported resume format")
    data_dir = settings.data_dir / "resumes"
    data_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload.filename or "resume.pdf").suffix
    path = data_dir / f"{uid()}{suffix}"
    path.write_bytes(upload.file.read())
    text = extract_text(path, upload.content_type or "")
    resume = Resume(
        id=uid(),
        user_id=user_id,
        filename=upload.filename or "resume",
        mime=upload.content_type or "",
        storage_path=str(path),
        extracted_text=text,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    sample = json.loads((Path(__file__).resolve().parents[1] / "data" / "sample_profile.json").read_text(encoding="utf-8"))
    profile_data = build_profile(text, sample)
    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == user_id).first()
    if not profile:
        profile = CandidateProfile(id=uid(), user_id=user_id)
        db.add(profile)
    profile.resume_id = resume.id
    for key, value in profile_data.items():
        if key != "skills":
            setattr(profile, key, value)
    db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).delete()
    for skill in profile_data["skills"]:
        db.add(CandidateSkill(id=uid(), profile_id=profile.id, name=skill))
    db.commit()
    return resume


def get_resume(db: Session, user_id: str) -> Resume | None:
    return db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()


def delete_resume(db: Session, user_id: str) -> bool:
    resume = get_resume(db, user_id)
    if not resume:
        return False
    db.delete(resume)
    db.commit()
    return True