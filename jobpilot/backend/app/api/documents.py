from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.agents.cover_letter import generate_cover_letter
from app.agents.resume_customizer import customize_resume
from app.db import get_db
from app.deps import get_current_user
from app.models import Application, CandidateProfile, CandidateSkill, CoverLetter, Job, ResumeDraft, User, uid
from app.schemas import CoverLetterRequest, ResumeCustomizeRequest

router = APIRouter(prefix="/api", tags=["documents"])


def _profile_data(db: Session, user_id: str) -> dict:
    profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    skills = [s.name for s in db.query(CandidateSkill).filter(CandidateSkill.profile_id == profile.id).all()]
    return {
        "id": profile.id,
        "full_name": profile.full_name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "summary": profile.summary,
        "experience_years": profile.experience_years,
        "education": profile.education,
        "projects": profile.projects,
        "certifications": profile.certifications,
        "skills": skills,
    }


@router.post("/resume/customize")
def customize(payload: ResumeCustomizeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app = db.get(Application, payload.application_id)
    job = db.get(Job, payload.job_id)
    if not app or not job:
        raise HTTPException(status_code=404, detail="Application or job not found")
    result = customize_resume(_profile_data(db, user.id), {key: value for key, value in job.__dict__.items() if not key.startswith("_")})
    draft = ResumeDraft(
        id=uid(),
        application_id=app.id,
        job_id=job.id,
        docx_path=result["docx_path"],
        text_content=result["text_content"],
        changes=result["changes"],
    )
    db.add(draft)
    app.resume_draft_id = draft.id
    app.status = "draft_prepared"
    db.commit()
    return {"draft_id": draft.id, **result}


@router.post("/cover-letter/generate")
async def cover_letter(payload: CoverLetterRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app = db.get(Application, payload.application_id)
    job = db.get(Job, payload.job_id)
    if not app or not job:
        raise HTTPException(status_code=404, detail="Application or job not found")
    result = await generate_cover_letter(_profile_data(db, user.id), {key: value for key, value in job.__dict__.items() if not key.startswith("_")}, payload.tone)
    letter = CoverLetter(id=uid(), application_id=app.id, job_id=job.id, content=result["content"], tone=result["tone"])
    db.add(letter)
    app.cover_letter_id = letter.id
    db.commit()
    return {"cover_letter_id": letter.id, **result}


@router.get("/resume/drafts/{draft_id}/download")
def download_draft(draft_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    draft = db.get(ResumeDraft, draft_id)
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    if not draft.docx_path:
        raise HTTPException(status_code=404, detail="Draft file missing")
    return FileResponse(draft.docx_path, filename=f"jobpilot-resume-{draft_id}.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")