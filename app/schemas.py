from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExpenseInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    category_id: int = Field(ge=1)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    spent_at: date
    description: str | None = Field(default=None, max_length=255)

class ExpenseOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    category_id: int
    amount: Decimal
    spent_at: date
    description: str | None