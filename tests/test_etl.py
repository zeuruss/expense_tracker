from datetime import date
from decimal import Decimal

import pandas as pd

from app import etl


def test_parse_amount():
    assert etl.parse_amount(" 350.50 ") == Decimal("350.50")
    assert etl.parse_amount("0") is None
    assert etl.parse_amount("-50") is None
    assert etl.parse_amount("12.345") is None
    assert etl.parse_amount("abc") is None


def test_parse_date():
    assert etl.parse_date(" 2026-12-01 ") == date(2026, 12, 1)
    assert etl.parse_date("2026-13-01") is None
    assert etl.parse_date("01.12.2026") is None


def test_transform_dataframe():
    raw = pd.DataFrame([
        {"spent_at": "2026-12-01", "category": " Еда ", "amount": "150.50", "description": " Обед "},
        {"spent_at": "2026-12-02", "category": "Игры", "amount": "500", "description": "Нет категории"},
        {"spent_at": "2026-13-01", "category": "Еда", "amount": "100", "description": "Плохая дата"},
    ])
    category_ids = {"Еда": 1}

    clean, rejected = etl.transform_dataframe(raw, category_ids)

    assert len(clean) == 1
    assert len(rejected) == 2
    assert clean.iloc[0]["category"] == "Еда"
    assert clean.iloc[0]["description"] == "Обед"



def test_resolve_source(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    uploaded = uploads / "my.csv"
    uploaded.write_text("spent_at,category,amount,description\n", encoding="utf-8")

    sample = tmp_path / "sample.csv"
    sample.write_text("spent_at,category,amount,description\n", encoding="utf-8")

    monkeypatch.setattr(etl, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(etl, "SAMPLE_CSV", sample)

    assert etl.resolve_source("my.csv") == uploaded
    assert etl.resolve_source("../../secret.csv") == sample