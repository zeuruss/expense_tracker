from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import create_expense, get_category_by_id
from app.dependencies import require_user
from app.models.users import User
from app.schemas import ExpenseInput, ExpenseOutput

router = APIRouter()

@router.post("/api/expenses", response_model=ExpenseOutput, status_code=201)
def create_expense_api(
        expense_data: ExpenseInput,
        db: Session = Depends(get_db),
        user: User = Depends(require_user),
):
    if get_category_by_id(db, expense_data.category_id) is None:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    return create_expense(db, user.id, expense_data)