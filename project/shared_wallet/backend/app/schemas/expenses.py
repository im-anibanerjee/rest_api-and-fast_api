from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.money import MAX_AMOUNT_PAISE
from app.schemas.common import Schema


class ShareIn(BaseModel):
    """ one person in a split; value is paise for exact, basis points (1% = 100) for percent, 0 for equal """

    user_id: int
    value: int = 0


class ExpenseIn(BaseModel):
    """ the add-expense form; the frontend turns rupees into paise before sending """

    description: str = Field(min_length=1, max_length=100)
    amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
    expense_date: date
    category_id: int
    paid_by_id: int
    split_type: Literal["equal", "exact", "percent"]
    shares: list[ShareIn] = Field(min_length=1)


class ExpenseUpdate(ExpenseIn):
    """ the edit form also sends the version it loaded, so a clash with someone else's save is caught """

    version: int


class ShareOut(Schema):
    """ one person's part of a saved expense """

    user_id: int
    name: str
    value: int
    share_paise: int


class ExpenseOut(Schema):
    """ one expense with names filled in """

    id: int
    wallet_id: int
    description: str
    amount_paise: int
    expense_date: date
    category_id: int
    category_name: str
    paid_by_id: int
    paid_by_name: str
    split_type: str
    shares: list[ShareOut]
    created_by_id: int | None
    recurring_bill_id: int | None
    import_id: int | None
    deleted: bool
    version: int
    created_at: datetime


class BalanceOut(Schema):
    """ one person's balance; positive means the others owe them """

    user_id: int
    name: str
    role: str | None
    balance_paise: int


class PaymentSuggestion(Schema):
    """ one suggested settle-up payment """

    from_user_id: int
    from_name: str
    to_user_id: int
    to_name: str
    amount_paise: int


class BalancesOut(Schema):
    """ the balances screen """

    balances: list[BalanceOut]
    suggestions: list[PaymentSuggestion]


class SettlementIn(BaseModel):
    """ the record-a-payment form """

    from_user_id: int
    to_user_id: int
    amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
    settled_on: date
    note: str = Field(default="", max_length=100)


class SettlementOut(Schema):
    """ one recorded payment """

    id: int
    from_user_id: int
    from_name: str
    to_user_id: int
    to_name: str
    amount_paise: int
    settled_on: date
    note: str
    created_by_id: int
    deleted: bool
    created_at: datetime
