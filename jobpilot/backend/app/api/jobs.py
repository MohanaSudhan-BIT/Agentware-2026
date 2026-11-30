from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import JobOut, JobSearchRequest, MessageOut
from app.services.job_service import get_job, list_jobs, search_jobs, shortlist_job

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("", response_model=list[JobOut])
def read(query: str = "", limit: int = 50, source: str = "all", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_jobs(db, query, limit, source)


@router.post("/search")
async def search(payload: JobSearchRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return await search_jobs(db, payload.query, payload.limit, payload.source)


@router.get("/{job_id}", response_model=JobOut)
def read_one(job_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/{job_id}/shortlist", response_model=MessageOut)
def shortlist(job_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not get_job(db, job_id):
        raise HTTPException(status_code=404, detail="Job not found")
    shortlist_job(db, user.id, job_id)
    return MessageOut(message="Job shortlisted")