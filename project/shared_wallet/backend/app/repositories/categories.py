from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Category

DEFAULT_CATEGORIES = ["Rent", "Groceries", "Electricity", "Internet", "Eating out", "Travel", "Shopping", "Other"]


class CategoryRepository:
    """ sql for categories """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, category: Category) -> None:
        """ stages a new category """
        self.db.add(category)

    def add_defaults(self, wallet_id: int) -> None:
        """ the eight categories every new wallet starts with """
        for name in DEFAULT_CATEGORIES:
            self.db.add(Category(wallet_id=wallet_id, name=name))

    async def for_wallet(self, wallet_id: int) -> list[Category]:
        """ all of a wallet's categories, hidden ones included """
        return list((await self.db.scalars(select(Category).where(Category.wallet_id == wallet_id).order_by(Category.id))).all())

    async def get(self, wallet_id: int, category_id: int) -> Category | None:
        """ a category, only if it belongs to this wallet """
        return await self.db.scalar(select(Category).where(Category.wallet_id == wallet_id, Category.id == category_id))

    async def get_by_name(self, wallet_id: int, name: str) -> Category | None:
        """ case-insensitive name lookup inside one wallet """
        return await self.db.scalar(
            select(Category).where(Category.wallet_id == wallet_id, func.lower(Category.name) == name.strip().lower())
        )

    async def names(self, category_ids: set[int]) -> dict[int, str]:
        """ category id -> name """
        if not category_ids:
            return {}
        rows = await self.db.execute(select(Category.id, Category.name).where(Category.id.in_(category_ids)))
        return dict(rows.all())
