from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Budget, BudgetAlert, Category


class BudgetRepository:
    """ sql for budgets and the alerts already sent """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, budget: Budget) -> None:
        """ stages a new budget """
        self.db.add(budget)

    async def list_with_categories(self, wallet_id: int) -> list[tuple[Budget, Category]]:
        """ every budget of a wallet with its category """
        rows = await self.db.execute(
            select(Budget, Category).join(Category, Category.id == Budget.category_id)
            .where(Budget.wallet_id == wallet_id).order_by(Category.name)
        )
        return [(b, c) for b, c in rows.all()]

    async def for_category(self, wallet_id: int, category_id: int) -> Budget | None:
        """ the budget of one category, if it has one """
        return await self.db.scalar(select(Budget).where(Budget.wallet_id == wallet_id, Budget.category_id == category_id))

    async def delete(self, budget: Budget) -> None:
        """ removes a budget """
        await self.db.delete(budget)

    async def record_alert(self, wallet_id: int, category_id: int, month: str, level: int) -> bool:
        """ saves "this alert was sent"; returns False if it was already saved (the unique key stops a second one) """
        result = await self.db.execute(
            insert(BudgetAlert).values(wallet_id=wallet_id, category_id=category_id, month=month, level=level)
            .on_conflict_do_nothing().returning(BudgetAlert.id)
        )
        return result.scalar() is not None
