from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


class UserRepository:
    """ every sql query about users """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, user: User) -> None:
        """ stages a new user; the service commits """
        self.db.add(user)

    async def get(self, user_id: int) -> User | None:
        """ one user by id """
        return await self.db.get(User, user_id)

    async def get_by_username(self, username: str) -> User | None:
        """ case-insensitive, so "Ravi" and "ravi" are the same person """
        return await self.db.scalar(select(User).where(func.lower(User.username) == username.lower()))

    async def get_by_email(self, email: str) -> User | None:
        """ case-insensitive email lookup """
        return await self.db.scalar(select(User).where(func.lower(User.email) == email.lower()))

    async def names(self, user_ids: set[int]) -> dict[int, str]:
        """ user id -> display name, for filling names into responses """
        if not user_ids:
            return {}
        rows = await self.db.execute(select(User.id, User.display_name).where(User.id.in_(user_ids)))
        return dict(rows.all())
