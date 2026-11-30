import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.auth import get_or_create_demo_user
from app.db import SessionLocal, init_db
from app.models import CandidateProfile, CandidateSkill, JobPreference, JobSource, uid


def main() -> None:
    init_db()
    sample = json.loads((Path(__file__).resolve().parents[1] / "backend" / "app" / "data" / "sample_profile.json").read_text(encoding="utf-8"))
    db = SessionLocal()
    try:
        user = get_or_create_demo_user(db)
        profile = db.query(CandidateProfile).filter(CandidateProfile.user_id == user.id).first()
        if not profile:
            profile = CandidateProfile(
                id=uid(),
                user_id=user.id,
                full_name=sample["full_name"],
                email=sample["email"],
                phone=sample["phone"],
                location=sample["location"],
                summary=sample["summary"],
                experience_years=sample["experience_years"],
                education=sample["education"],
                projects=sample["projects"],
                certifications=sample["certifications"],
                missing_fields=[],
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)
            for skill in sample["skills"]:
                db.add(CandidateSkill(id=uid(), profile_id=profile.id, name=skill))
            db.commit()
        prefs = db.query(JobPreference).filter(JobPreference.user_id == user.id).first()
        if not prefs:
            db.add(JobPreference(id=uid(), user_id=user.id, **sample["preferences"]))
            db.commit()
        for name, kind, enabled, mode, health in [
            ("mock", "demo", True, "demo", "demo_mode"),
            ("arbeitnow", "public_api", False, "live", "available"),
        ]:
            source = db.query(JobSource).filter(JobSource.name == name).first()
            if not source:
                db.add(JobSource(name=name, kind=kind, enabled=enabled, mode=mode, health=health))
        db.commit()
        print(f"Seeded demo user {user.email} and profile {profile.full_name}")
    finally:
        db.close()


if __name__ == "__main__":
    main()