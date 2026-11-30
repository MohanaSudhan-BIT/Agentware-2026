from sqlalchemy.orm import Session

from app.agents.reporter import build_daily_report
from app.models import DailyReport, uid


def get_daily_report(db: Session, user_id: str, report_date: str | None = None) -> DailyReport:
    data = build_daily_report(db, user_id, report_date)
    report = DailyReport(id=uid(), user_id=user_id, report_date=data["report_date"], metrics=data["metrics"], errors=data["errors"])
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def latest_daily_report(db: Session, user_id: str) -> DailyReport | None:
    return db.query(DailyReport).filter(DailyReport.user_id == user_id).order_by(DailyReport.created_at.desc()).first()