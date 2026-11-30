import json
from pathlib import Path

import pytest

from app.auth import get_or_create_demo_user
from app.db import SessionLocal, init_db
from app.graph.workflow import run_workflow
from app.models import AgentRun, Application, ApprovalRequest, CandidateProfile, CandidateSkill, Job, JobMatch, JobPreference, ResumeDraft, uid


@pytest.mark.asyncio
async def test_full_autonomous_run():
    init_db()
    sample = json.loads((Path(__file__).resolve().parents[1] / "app" / "data" / "sample_profile.json").read_text(encoding="utf-8"))
    db = SessionLocal()
    try:
        user = get_or_create_demo_user(db)
        profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == user.id).first()
        if not profile:
            profile = CandidateProfile(
                id=uid(), user_id=user.id, full_name=sample["full_name"], email=sample["email"],
                phone=sample["phone"], location=sample["location"], summary=sample["summary"],
                experience_years=sample["experience_years"], education=sample["education"],
                projects=sample["projects"], certifications=sample["certifications"], missing_fields=[],
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)
            for skill in sample["skills"]:
                db.add(CandidateSkill(id=uid(), profile_id=profile.id, name=skill))
            db.commit()
        if not db.query(JobPreference).filter(JobPreference.user_id == user.id).first():
            db.add(JobPreference(id=uid(), user_id=user.id, **sample["preferences"]))
            db.commit()
        run = AgentRun(id=uid(), trigger="test", status="running", demo_mode=True, ai_mode="demo")
        db.add(run)
        db.commit()
        run_id = run.id
    finally:
        db.close()
    result = await run_workflow(run_id, "test", True)
    assert result["status"] == "completed", result
    db = SessionLocal()
    try:
        assert db.query(Job).count() >= 20
        assert db.query(JobMatch).count() >= 20
        assert db.query(ResumeDraft).count() >= 1
        assert db.query(ApprovalRequest).count() >= 1
        assert db.query(Application).count() >= 1
        run = db.get(AgentRun, run_id)
        assert run.status == "completed"
        assert run.jobs_discovered >= 20
    finally:
        db.close()