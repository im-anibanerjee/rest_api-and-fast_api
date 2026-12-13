from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.deps import DB, Access, Today
from app.repositories.expenses import ExpenseFilters
from app.schemas.common import Page
from app.schemas.expenses import ExpenseIn, ExpenseOut, ExpenseUpdate
from app.services.expenses import ExpenseService

router = APIRouter(prefix="/wallets/{wallet_id}/expenses", tags=["expenses"])


def get_service(db: DB) -> ExpenseService:
    """ one service per request """
    return ExpenseService(db)


Service = Annotated[ExpenseService, Depends(get_service)]


def get_filters(
    date_from: date | None = None, date_to: date | None = None, category_id: int | None = None, paid_by_id: int | None = None,
    amount_min: Annotated[int | None, Query(ge=0)] = None, amount_max: Annotated[int | None, Query(ge=0)] = None,
    q: Annotated[str | None, Query(max_length=100)] = None, include_deleted: bool = False,
) -> ExpenseFilters:
    """ the query string's filters as one object (fastapi doc 03, a class-like dependency) """
    return ExpenseFilters(date_from, date_to, category_id, paid_by_id, amount_min, amount_max, q, include_deleted)


@router.get("", response_model=Page[ExpenseOut])
async def list_expenses(access: Access, service: Service, filters: Annotated[ExpenseFilters, Depends(get_filters)],
                        page: Annotated[int, Query(ge=1)] = 1):
    """ filtered, newest first, 20 per page """
    return await service.search(access, filters, page)


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
async def add_expense(data: ExpenseIn, access: Access, service: Service, today: Today):
    """ a new expense (owner or member) """
    return await service.create(access, data, today)


@router.get("/{expense_id}", response_model=ExpenseOut)
async def get_expense(expense_id: int, access: Access, service: Service):
    """ one expense """
    return await service.get(access, expense_id)


@router.put("/{expense_id}", response_model=ExpenseOut)
async def edit_expense(expense_id: int, data: ExpenseUpdate, access: Access, service: Service, today: Today):
    """ replace an expense and its split; send back the version you loaded """
    return await service.update(access, expense_id, data, today)


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(expense_id: int, access: Access, service: Service):
    """ soft delete """
    await service.delete(access, expense_id)
