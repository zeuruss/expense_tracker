import hashlib
import secrets

from fastapi import Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sessions import UserSession
from app.models.users import User


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def check_credentials(db: Session, username: str, password: str) -> User | None:
    user = db.scalar(
        select(User).where(
            User.username == username,
            User.password_hash == hash_password(password)
        )
    )
    if user is None:
        return None
    return user

def login_user(db: Session, response: Response, user: User):
    session_id = secrets.token_hex(16)
    user_session = UserSession(session_id=session_id, user_id=user.id)
    db.add(user_session)
    db.commit()
    response.set_cookie("session_id", session_id, httponly=True)
    return session_id

def get_current_user(
        request: Request,
        db: Session = Depends(get_db),
):
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None
    user_session = db.scalar(select(UserSession).where(UserSession.session_id == session_id))
    if not user_session:
        return None
    return user_session.user

def logout_user(db: Session, response: Response, request: Request) -> None:
    session_id = request.cookies.get("session_id")
    if session_id:
        user_session = db.scalar(select(UserSession).where(UserSession.session_id == session_id))
        if user_session:
            db.delete(user_session)
            db.commit()
        response.delete_cookie("session_id")

