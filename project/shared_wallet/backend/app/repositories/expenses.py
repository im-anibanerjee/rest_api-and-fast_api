from dataclasses import dataclass
from datetime import date

from sqlalchemy import Select, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Expense, ExpenseShare, Settlement


@dataclass
class ExpenseFilters:
    """ the filters on the expenses screen; None means "don't filter on this" """

    date_from: date | None = None
    date_to: date | None = None
    category_id: int | None = None
    paid_by_id: int | None = None
    amount_min: int | None = None
    amount_max: int | None = None
    text: str | None = None
    include_deleted: bool = False


class ExpenseRepository:
    """ sql for expenses, their shares, and settle-up payments """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, obj: Expense | Settlement) -> None:
        """ stages a new expense (with its shares) or settlement """
        self.db.add(obj)

    async def get(self, wallet_id: int, expense_id: int) -> Expense | None:
        """ an expense, only if it belongs to this wallet """
        return await self.db.scalar(select(Expense).where(Expense.wallet_id == wallet_id, Expense.id == expense_id))

    def _filtered(self, wallet_id: int, f: ExpenseFilters) -> Select:
        """ builds the where clause from the filters """
        query = select(Expense).where(Expense.wallet_id == wallet_id)
        if not f.include_deleted:
            query = query.where(Expense.deleted.is_(False))
        if f.date_from:
            query = query.where(Expense.expense_date >= f.date_from)
        if f.date_to:
            query = query.where(Expense.expense_date <= f.date_to)
        if f.category_id:
            query = query.where(Expense.category_id == f.category_id)
        if f.paid_by_id:
            query = query.where(Expense.paid_by_id == f.paid_by_id)
        if f.amount_min is not None:
            query = query.where(Expense.amount_paise >= f.amount_min)
        if f.amount_max is not None:
            query = query.where(Expense.amount_paise <= f.amount_max)
        if f.text:
            query = query.where(Expense.description.ilike(f"%{f.text}%"))
        return query

    async def page(self, wallet_id: int, f: ExpenseFilters, page: int, page_size: int) -> tuple[list[Expense], int]:
        """ one page of matching expenses (newest first) and how many match in total """
        query = self._filtered(wallet_id, f)
        total = await self.db.scalar(select(func.count()).select_from(query.subquery()))
        rows = await self.db.scalars(
            query.order_by(Expense.expense_date.desc(), Expense.id.desc()).offset((page - 1) * page_size).limit(page_size)
        )
        return list(rows.all()), total

    async def paid_totals(self, wallet_id: int) -> dict[int, int]:
        """ user id -> total they paid, over all non-deleted expenses """
        rows = await self.db.execute(
            select(Expense.paid_by_id, func.sum(Expense.amount_paise))
            .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False)).group_by(Expense.paid_by_id)
        )
        return {uid: int(total) for uid, total in rows.all()}

    async def share_totals(self, wallet_id: int) -> dict[int, int]:
        """ user id -> total of their shares, over all non-deleted expenses """
        rows = await self.db.execute(
            select(ExpenseShare.user_id, func.sum(ExpenseShare.share_paise)).join(Expense, Expense.id == ExpenseShare.expense_id)
            .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False)).group_by(ExpenseShare.user_id)
        )
        return {uid: int(total) for uid, total in rows.all()}

    async def spent_by_category(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
        """ category id -> total spent with expense_date in [start, end) """
        rows = await self.db.execute(
            select(Expense.category_id, func.sum(Expense.amount_paise))
            .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
                   Expense.expense_date >= start, Expense.expense_date < end)
            .group_by(Expense.category_id)
        )
        return {cid: int(total) for cid, total in rows.all()}

    async def month_count(self, wallet_id: int, start: date, end: date) -> int:
        """ how many non-deleted expenses fall in [start, end) """
        return await self.db.scalar(
            select(func.count()).where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
                                       Expense.expense_date >= start, Expense.expense_date < end)
        )

    async def paid_in(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
        """ user id -> what they paid in [start, end) """
        rows = await self.db.execute(
            select(Expense.paid_by_id, func.sum(Expense.amount_paise))
            .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
                   Expense.expense_date >= start, Expense.expense_date < end)
            .group_by(Expense.paid_by_id)
        )
        return {uid: int(total) for uid, total in rows.all()}

    async def shares_in(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
        """ user id -> their shares of expenses in [start, end) """
        rows = await self.db.execute(
            select(ExpenseShare.user_id, func.sum(ExpenseShare.share_paise)).join(Expense, Expense.id == ExpenseShare.expense_id)
            .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
                   Expense.expense_date >= start, Expense.expense_date < end)
            .group_by(ExpenseShare.user_id)
        )
        return {uid: int(total) for uid, total in rows.all()}

    async def is_duplicate(self, wallet_id: int, expense_date: date, amount_paise: int, description: str) -> bool:
        """ true if a non-deleted expense with the same date, amount and description already exists """
        return await self.db.scalar(select(exists().where(
            Expense.wallet_id == wallet_id, Expense.deleted.is_(False), Expense.expense_date == expense_date,
            Expense.amount_paise == amount_paise, func.lower(Expense.description) == description.lower(),
        )))

    async def recurring_occurrence_exists(self, bill_id: int, occurrence: date) -> bool:
        """ true if this bill was already added for this due date """
        return await self.db.scalar(select(exists().where(Expense.recurring_bill_id == bill_id, Expense.occurrence_date == occurrence)))

    async def get_settlement(self, wallet_id: int, settlement_id: int) -> Settlement | None:
        """ a settlement, only if it belongs to this wallet """
        return await self.db.scalar(select(Settlement).where(Settlement.wallet_id == wallet_id, Settlement.id == settlement_id))

    async def list_settlements(self, wallet_id: int) -> list[Settlement]:
        """ all settle-ups of a wallet, newest first, deleted ones included """
        rows = await self.db.scalars(
            select(Settlement).where(Settlement.wallet_id == wallet_id).order_by(Settlement.settled_on.desc(), Settlement.id.desc())
        )
        return list(rows.all())

    async def settlement_totals(self, wallet_id: int) -> tuple[dict[int, int], dict[int, int]]:
        """ (user id -> total sent, user id -> total received) over non-deleted settle-ups """
        rows = (await self.db.execute(
            select(Settlement.from_user_id, Settlement.to_user_id, Settlement.amount_paise)
            .where(Settlement.wallet_id == wallet_id, Settlement.deleted.is_(False))
        )).all()
        sent: dict[int, int] = {}
        received: dict[int, int] = {}
        for from_id, to_id, amount in rows:
            sent[from_id] = sent.get(from_id, 0) + amount
            received[to_id] = received.get(to_id, 0) + amount
        return sent, received
