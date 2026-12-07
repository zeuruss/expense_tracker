from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import check_credentials, get_current_user, hash_password, login_user, logout_user
from app.database import get_db
from app.models.users import User
from app.templates import templates


router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request, user: User | None = Depends(get_current_user), error: str | None = None):
    if user:
        return RedirectResponse("/expenses", status_code=302)
    return templates.TemplateResponse(request, "login.html", {"user": user, "error": error})

@router.post("/api/login", response_class=RedirectResponse)
def login(
        db: Session = Depends(get_db),
        username: str = Form(),
        password: str = Form(),
):
    user = check_credentials(db, username, password)
    if not user:
        return RedirectResponse("/login?error=wrong", status_code=302)
    response = RedirectResponse("/expenses", status_code=302)
    login_user(db, response, user)
    return response

@router.post("/api/logout", response_class=RedirectResponse)
def logout(
        request: Request,
        db: Session = Depends(get_db),
):
    response = RedirectResponse("/login", status_code=302)
    logout_user(db, response, request)
    return response

@router.get("/register", response_class=HTMLResponse)
def register_form(request: Request, user: User | None = Depends(get_current_user), error: str | None = None):
    if user:
        return RedirectResponse("/expenses", status_code=302)
    return templates.TemplateResponse(request, "register.html", {"user": user, "error": error})

@router.post("/api/register", response_class=RedirectResponse)
def register(
        db: Session = Depends(get_db),
        username: str = Form(),
        password: str = Form(),
):
    username = username.strip()
    existing_user = db.scalar(select(User).where(User.username == username))
    if len(username) < 4 or len(password) < 6 or len(username) > 50:
        return RedirectResponse("/register?error=invalid", status_code=302)
    if existing_user:
        return RedirectResponse("/register?error=exists", status_code=302)
    new_user = User(username=username, password_hash=hash_password(password), role="user")
    db.add(new_user)
    db.commit()
    response = RedirectResponse("/expenses", status_code=302)
    login_user(db, response, new_user)
    return response