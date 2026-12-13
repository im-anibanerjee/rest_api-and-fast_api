from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.deps import DB, Access, Today
from app.schemas.budgets import BudgetIn, BudgetsOut
from app.services.budgets import BudgetService

router = APIRouter(prefix="/wallets/{wallet_id}/budgets", tags=["budgets"])


def get_service(db: DB) -> BudgetService:
    """ one service per request """
    return BudgetService(db)


Service = Annotated[BudgetService, Depends(get_service)]


@router.get("", response_model=BudgetsOut)
async def budgets(access: Access, service: Service, today: Today,
                  month: Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")] = None):
    """ every budget with spending for the month (this month if none is given) """
    return await service.for_month(access, date.fromisoformat(month + "-01") if month else today)


@router.put("/{category_id}", response_model=BudgetsOut)
async def set_budget(category_id: int, data: BudgetIn, access: Access, service: Service, today: Today):
    """ set or change a category's limit (owner) """
    return await service.set(access, category_id, data, today)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_budget(category_id: int, access: Access, service: Service):
    """ remove a category's limit (owner) """
    await service.delete(access, category_id)
