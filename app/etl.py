import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import BASE_DIR
from app.models.categories import Category
from app.models.etl_run import EtlRun
from app.models.expenses import Expense

DATA_DIR = BASE_DIR / "app" / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_CSV = DATA_DIR / "sample" / "expenses.csv"


def extract_csv(path: Path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_amount(v):
    try:
        amount = Decimal(v.strip())
    except InvalidOperation:
        return None
    if not amount.is_finite() or amount <= Decimal("0") or amount > Decimal("99999999.99"):
        return None
    if amount != round(amount, 2):
        return None
    return amount


def parse_date(v):
    try:
        return datetime.strptime(v.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def transform_dataframe(raw: pd.DataFrame, category_ids: dict):
    df = raw.fillna("")
    df["category"] = df["category"].str.strip()
    df["description"] = df["description"].str.strip()
    df["amount"] = pd.Series([parse_amount(v) for v in df["amount"]])
    df["spent_at"] = pd.Series([parse_date(v) for v in df["spent_at"]])

    valid = df["category"].isin(category_ids)
    valid &= df["amount"].notna()
    valid &= df["spent_at"].notna()
    valid &= df["description"].str.len() <= 255

    clean = df[valid]
    rejected = df[~valid]
    return clean, rejected

def load_expenses(db: Session, clean: pd.DataFrame, user_id: int, category_ids: dict):
    expenses = [
        Expense(
            user_id=user_id,
            category_id=category_ids[row.category],
            amount=row.amount,
            spent_at=row.spent_at,
            description=row.description or None,
        )
        for row in clean.itertuples(index=False)
    ]
    db.add_all(expenses)
    db.commit()
    return len(expenses)


def create_run(db: Session, file_name: str, user_id: int):
    run = EtlRun(file_name=file_name, user_id=user_id)
    db.add(run)
    db.commit()
    return run


def finish_run(db: Session, run: EtlRun, extracted: int, loaded: int, rejected: int):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = extracted
    run.rows_loaded = loaded
    run.rows_rejected = rejected
    db.commit()


def fail_run(db: Session, run: EtlRun, error: Exception):
    db.rollback()
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()


def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, path.name, user_id)
    try:
        rows = extract_csv(path)
        categories = db.scalars(select(Category)).all()
        category_ids = {c.name: c.id for c in categories}
        raw = pd.DataFrame(rows, columns=["spent_at", "category", "amount", "description"])
        clean, rejected = transform_dataframe(raw, category_ids)
        loaded = load_expenses(db, clean, user_id, category_ids)
        finish_run(db, run, len(rows), loaded, len(rejected))
    except Exception as e:
        fail_run(db, run, e)
    return run


def list_sources():
    sources = ["sample"]
    if UPLOAD_DIR.exists():
        sources += sorted(
            p.name for p in UPLOAD_DIR.iterdir()
            if p.is_file() and p.suffix.lower() == ".csv"
        )
    return sources


def resolve_source(name: str):
    if name:
        candidate = UPLOAD_DIR / Path(name).name
        if candidate.exists() and candidate.is_file():
            return candidate
    return SAMPLE_CSV