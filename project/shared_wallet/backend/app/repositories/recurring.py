from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RecurringBill


class RecurringRepository:
    """ sql for recurring bills """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, bill: RecurringBill) -> None:
        """ stages a new bill """
        self.db.add(bill)

    async def get(self, wallet_id: int, bill_id: int) -> RecurringBill | None:
        """ a bill, only if it belongs to this wallet """
        return await self.db.scalar(select(RecurringBill).where(RecurringBill.wallet_id == wallet_id, RecurringBill.id == bill_id))

    async def for_wallet(self, wallet_id: int) -> list[RecurringBill]:
        """ all bills of a wallet, stopped ones last """
        rows = await self.db.scalars(
            select(RecurringBill).where(RecurringBill.wallet_id == wallet_id)
            .order_by(RecurringBill.status == "stopped", RecurringBill.next_due_date)
        )
        return list(rows.all())

    async def due_ids(self, today: date) -> list[int]:
        """ ids of active bills whose next due date has come """
        rows = await self.db.scalars(
            select(RecurringBill.id).where(RecurringBill.status == "active", RecurringBill.next_due_date <= today)
            .order_by(RecurringBill.id)
        )
        return list(rows.all())

    async def lock(self, bill_id: int) -> RecurringBill | None:
        """ loads one bill and locks its row until commit; another worker skips it instead of waiting """
        return await self.db.scalar(
            select(RecurringBill).where(RecurringBill.id == bill_id).with_for_update(skip_locked=True)
        )
