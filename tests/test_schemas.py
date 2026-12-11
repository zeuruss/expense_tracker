from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas import ExpenseInput


def test_input_valid_strips():
    item = ExpenseInput(
        category_id=1,
        amount=Decimal("250.50"),
        spent_at=date(2026, 12, 1),
        description="  Кофе  ",
    )

    assert item.category_id == 1
    assert item.amount == Decimal("250.50")
    assert item.description == "Кофе"


@pytest.mark.parametrize("bad_amount", [Decimal("0"), Decimal("-10"), Decimal("12.345")])
def test_input_invalid_amount(bad_amount):
    with pytest.raises(ValidationError):
        ExpenseInput(
            category_id=1,
            amount=bad_amount,
            spent_at=date(2026, 12, 1),
        )



def test_input():
    with pytest.raises(ValidationError):
        ExpenseInput(
            category_id=0,
            amount=Decimal("100"),
            spent_at=date(2026, 12, 1),
        )

    with pytest.raises(ValidationError):
        ExpenseInput(
            category_id=1,
            amount=Decimal("100"),
            spent_at=date(2026, 12, 1),
            description="a" * 256,
        )