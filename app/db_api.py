from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.categories import Category
from app.models.expenses import Expense
from app.schemas import ExpenseInput
from app.models.etl_run import EtlRun

def get_etl_runs(db: Session, limit: int = 20):
    return db.scalars(
        select(EtlRun).order_by(EtlRun.finished_at.desc()).limit(limit)
    ).all()

def get_categories(db: Session):
    return db.scalars(select(Category).order_by(Category.id)).all()

def get_category_by_id(db: Session, category_id: int):
    return db.scalar(select(Category).where(Category.id == category_id))

def get_expenses_by_user(db: Session, user_id: int):
    return db.scalars(select(Expense).where(Expense.user_id == user_id).order_by(Expense.spent_at.desc())).all()

def get_expense_by_id(db: Session, expense_id: int, user_id: int):
    return db.scalar(select(Expense).where(Expense.id == expense_id, Expense.user_id == user_id))

def create_expense(db: Session, user_id: int, expense_data: ExpenseInput):
    new_expense = Expense(**expense_data.model_dump(), user_id=user_id)
    db.add(new_expense)
    db.commit()
    return new_expense

def update_expense(db: Session, expense_id: int, user_id: int, expense_data: ExpenseInput):
    expense = get_expense_by_id(db, expense_id, user_id)
    if expense is None:
        return None
    expense.category_id = expense_data.category_id
    expense.amount = expense_data.amount
    expense.spent_at = expense_data.spent_at
    expense.description = expense_data.description
    db.commit()
    return expense

def delete_expense(db: Session, expense_id: int, user_id: int):
    expense = get_expense_by_id(db, expense_id, user_id)
    if expense is None:
        return False
    db.delete(expense)
    db.commit()
    return True