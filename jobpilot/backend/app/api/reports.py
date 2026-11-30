from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import DailyReportOut
from app.services.report_service import get_daily_report, latest_daily_report

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/daily", response_model=DailyReportOut)
def daily(report_date: str | None = Query(default=None), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if report_date:
        return get_daily_report(db, user.id, report_date)
    report = latest_daily_report(db, user.id)
    if report:
        return report
    return get_daily_report(db, user.id)