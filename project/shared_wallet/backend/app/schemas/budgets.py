from datetime import date

from pydantic import BaseModel, Field

from app.domain.money import MAX_AMOUNT_PAISE
from app.schemas.common import Schema
from app.schemas.expenses import ExpenseOut


class BudgetIn(BaseModel):
    """ a category's monthly limit """

    limit_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)


class BudgetStatus(Schema):
    """ one budget bar: limit, spent this month, and how full it is """

    category_id: int
    category_name: str
    limit_paise: int
    spent_paise: int
    percent: int


class BudgetsOut(Schema):
    """ the budgets screen for one month """

    month: str
    items: list[BudgetStatus]


class DashboardOut(Schema):
    """ everything the wallet dashboard shows in one request """

    month: str
    today: date
    my_balance_paise: int
    budgets: list[BudgetStatus]
    latest_expenses: list[ExpenseOut]
