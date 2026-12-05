import hashlib
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from app.database import engine, Base, SessionLocal
from app.models import Category, Expense, User


USERS = [
    ('KhafizovAmir', hashlib.sha256('admin123'.encode()).hexdigest(), "admin"),
    ('IvanovIvan', hashlib.sha256('user123'.encode()).hexdigest(), "user"),
    ('PetrovPetr', hashlib.sha256('user456'.encode()).hexdigest(), "user"),
]

DEFAULT_CATEGORIES = ["Еда", "Транспорт", "Жилье", "Развлечения", "Подписки", "Другое"]

DEFAULT_EXPENSES = [
    ("IvanovIvan", "Еда", Decimal("450.00"), date(2026, 12, 1), "Продукты в супермаркете"),
    ("IvanovIvan", "Транспорт", Decimal("520.00"), date(2026, 12, 2), "Такси"),
    ("IvanovIvan", "Жилье", Decimal("4600.00"), date(2026, 12, 3), "Коммуналка"),
    ("IvanovIvan", "Развлечения", Decimal("750.00"), date(2026, 12, 4), "Кинотеатр"),
    ("PetrovPetr", "Еда", Decimal("690.00"), date(2026, 12, 1), "Продукты в супермаркете"),
    ("PetrovPetr", "Транспорт", Decimal("130.00"), date(2026, 12, 2), "Автобус"),
    ("PetrovPetr", "Подписки", Decimal("799.00"), date(2026, 12, 3), "Яндекс Плюс"),
    ("PetrovPetr", "Другое", Decimal("1200.00"), date(2026, 12, 5), "Лекарства"),
]

def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(User)) == 0:
            for username, password_hash, role in USERS:
                db.add(User(username=username, password_hash=password_hash, role=role))

        if db.scalar(select(func.count()).select_from(Category)) == 0:
            for category_name in DEFAULT_CATEGORIES:
                db.add(Category(name=category_name))

        db.flush()

        if db.scalar(select(func.count()).select_from(Expense)) == 0:
            for username, category_name, amount, spent_at, description in DEFAULT_EXPENSES:
                user = db.scalar(select(User).where(User.username == username))
                category = db.scalar(select(Category).where(Category.name == category_name))
                if user and category:
                    expense = Expense(
                        user_id=user.id,
                        category_id=category.id,
                        amount=amount,
                        spent_at=spent_at,
                        description=description
                    )
                    db.add(expense)
        db.commit()

if __name__ == "__main__":
    init_db()

