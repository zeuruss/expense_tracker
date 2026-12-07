from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_expense_by_id, get_expenses_by_user, get_categories, delete_expense, get_category_by_id, \
    update_expense
from app.dependencies import require_user
from app.models.users import User
from app.templates import templates
from app.schemas import ExpenseInput
from pydantic import ValidationError

router = APIRouter()

@router.get("/expenses", response_class=HTMLResponse)
def expenses_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    expenses = get_expenses_by_user(db, user.id)
    return templates.TemplateResponse(request, "expenses.html", {"expenses": expenses, "user": user})

@router.get("/expenses/create", response_class=HTMLResponse)
def expense_new_page(
        request: Request,
        db: Session = Depends(get_db),
        user: User = Depends(require_user),
):
    all_categories = get_categories(db)
    return templates.TemplateResponse(request, "expense_new.html", {"all_categories": all_categories, "user": user})

@router.get("/expenses/{expense_id}", response_class=HTMLResponse)
def expense_page(
        request: Request,
        expense_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(require_user),
):
    expense = get_expense_by_id(db, expense_id, user.id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Неверный id расхода")
    return templates.TemplateResponse(request, "expense.html", {"expense": expense, "user": user})

@router.get("/expenses/{expense_id}/edit", response_class=HTMLResponse)
def expense_edit_page(
        request: Request,
        expense_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(require_user),
        error: str | None = None,
):
    expense = get_expense_by_id(db, expense_id, user.id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Неверный id расхода")
    all_categories = get_categories(db)
    return templates.TemplateResponse(
        request,
        "expense_edit.html",
        {"all_categories": all_categories, "expense": expense, "user": user,"error": error})

@router.post("/expenses/{expense_id}/delete", response_class=RedirectResponse)
def expense_delete(
        expense_id: int,
        db: Session = Depends(get_db),
        user: User = Depends(require_user),
):
    deleted = delete_expense(db, expense_id, user.id)
    if deleted is False:
        raise HTTPException(status_code=404, detail="Неверный id расхода")
    return RedirectResponse("/expenses", status_code=302)

@router.post("/expenses/{expense_id}/edit", response_class=RedirectResponse)
def expense_edit(
    expense_id: int,
    category_id: int = Form(),
    amount: Decimal = Form(),
    spent_at: date = Form(),
    description: str | None = Form(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(require_user)
):
    try:
        edit_expense = ExpenseInput(
            category_id = category_id,
            amount = amount,
            spent_at = spent_at,
            description = description or None,
        )
    except ValidationError:
        return RedirectResponse(f"/expenses/{expense_id}/edit?error=invalid", status_code=302)
    category = get_category_by_id(db, category_id)
    if category is None:
        return RedirectResponse(f"/expenses/{expense_id}/edit?error=invalid", status_code=302)
    updated_expense = update_expense(db, expense_id, user.id, edit_expense)
    if updated_expense is None:
        raise HTTPException(status_code=404, detail = "Неверный id расхода")
    return RedirectResponse(f"/expenses/{expense_id}", status_code=302)
