from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.schemas import HealthOut
from app.services.agent_service import get_status

router = APIRouter(prefix="/api", tags=["system"])
settings = get_settings()


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:
        database = "error"
    return HealthOut(status="ok" if database == "ok" else "degraded", database=database, demo_mode=settings.demo_mode, ai_mode=settings.ai_mode, version="0.1.0")


@router.get("/system/status")
def system_status(db: Session = Depends(get_db)):
    return {"agent": get_status(db), "demo_mode": settings.demo_mode, "ai_mode": settings.ai_mode, "version": "0.1.0"}