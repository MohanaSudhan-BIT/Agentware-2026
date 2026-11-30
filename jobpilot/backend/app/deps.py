from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.auth import current_user
from app.db import get_db
from app.models import User
from app.safety import assert_can_execute


def get_current_user(request: Request) -> User:
    return current_user(request)


def db_session(db: Session = Depends(get_db)) -> Session:
    return db


def require_execution(db: Session = Depends(get_db)) -> None:
    assert_can_execute(db)