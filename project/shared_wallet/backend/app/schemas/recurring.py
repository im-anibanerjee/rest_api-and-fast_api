from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.domain.money import MAX_AMOUNT_PAISE
from app.schemas.common import Schema
from app.schemas.expenses import ShareIn


class RecurringIn(BaseModel):
    """ the recurring-bill form: an expense template plus how often it repeats """

    description: str = Field(min_length=1, max_length=100)
    amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
    category_id: int
    paid_by_id: int
    split_type: Literal["equal", "exact", "percent"]
    shares: list[ShareIn] = Field(min_length=1)
    frequency: Literal["monthly", "weekly"]
    # 1-28 for monthly (exists in every month), 0-6 for weekly (monday = 0)
    day: int
    start_date: date | None = None

    @model_validator(mode="after")
    def check_day(self):
        """ the allowed range of day depends on the frequency """
        low, high = (1, 28) if self.frequency == "monthly" else (0, 6)
        if not low <= self.day <= high:
            raise ValueError(f"day must be {low}-{high} for a {self.frequency} bill")
        return self


class RecurringStatus(BaseModel):
    """ pause, resume (active) or stop a bill """

    status: Literal["active", "paused", "stopped"]


class RecurringOut(Schema):
    """ one recurring bill """

    id: int
    description: str
    amount_paise: int
    category_id: int
    category_name: str
    paid_by_id: int
    paid_by_name: str
    split_type: str
    shares: list[ShareIn]
    frequency: str
    day: int
    next_due_date: date
    status: str
