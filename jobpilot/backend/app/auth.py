import hashlib
import hmac
import secrets
from datetime import datetime

from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import SessionLocal
from app.models import User, uid

settings = get_settings()


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()
    return hmac.compare_digest(candidate, digest)


def get_or_create_demo_user(db: Session) -> User:
    user = db.query(User).filter(User.email == "demo@jobpilot.local").first()
    if user:
        return user
    user = User(
        id=uid(),
        email="demo@jobpilot.local",
        password_hash=hash_password(secrets.token_urlsafe(24)),
        display_name="Demo Candidate",
        is_demo=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_or_create_local_user(db: Session) -> User:
    user = db.query(User).filter(User.email == "local@jobpilot.local").first()
    if user:
        return user
    user = User(
        id=uid(),
        email="local@jobpilot.local",
        password_hash=hash_password(secrets.token_urlsafe(24)),
        display_name="Local Candidate",
        is_demo=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def current_user(request: Request) -> User:
    user_id = request.session.get("user_id") if hasattr(request, "session") else None
    db = SessionLocal()
    try:
        if user_id:
            user = db.get(User, user_id)
            if user:
                return user
        if not settings.jobpilot_admin_password:
            if settings.demo_mode:
                user = get_or_create_demo_user(db)
            else:
                user = get_or_create_local_user(db)
            request.session["user_id"] = user.id
            return user
        raise HTTPException(status_code=401, detail="Authentication required")
    finally:
        db.close()


def login_user(request: Request, email: str, password: str) -> User:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        request.session["user_id"] = user.id
        request.session["display_name"] = user.display_name
        return user
    finally:
        db.close()


def logout_user(request: Request) -> None:
    request.session.clear()


def ensure_admin_user(db: Session) -> User | None:
    if not settings.jobpilot_admin_password:
        return None
    user = db.query(User).filter(User.email == "admin@jobpilot.local").first()
    if user:
        return user
    user = User(
        id=uid(),
        email="admin@jobpilot.local",
        password_hash=hash_password(settings.jobpilot_admin_password),
        display_name="JobPilot Admin",
        is_demo=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user