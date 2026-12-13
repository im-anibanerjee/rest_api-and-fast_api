from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Activity, ImportJob, Notification, User


class ActivityRepository:
    """ sql for the activity history; there is no update or delete here on purpose """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, entry: Activity) -> None:
        """ stages one history line """
        self.db.add(entry)

    async def page(self, wallet_id: int, actor_id: int | None, action: str | None, page: int, page_size: int) -> tuple[list[tuple[Activity, str | None]], int]:
        """ one page of history (newest first) with each actor's name, and the total count """
        query = select(Activity, User.display_name).outerjoin(User, User.id == Activity.actor_id).where(Activity.wallet_id == wallet_id)
        if actor_id:
            query = query.where(Activity.actor_id == actor_id)
        if action:
            # "expense" matches expense.added, expense.edited and expense.deleted
            query = query.where(Activity.action.startswith(action))
        total = await self.db.scalar(select(func.count()).select_from(query.subquery()))
        rows = await self.db.execute(query.order_by(Activity.id.desc()).offset((page - 1) * page_size).limit(page_size))
        return [(a, name) for a, name in rows.all()], total


class ImportRepository:
    """ sql for statement imports """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, job: ImportJob) -> None:
        """ stages a new import """
        self.db.add(job)

    async def get(self, job_id: int) -> ImportJob | None:
        """ one import by id """
        return await self.db.get(ImportJob, job_id)

    async def for_wallet(self, wallet_id: int) -> list[ImportJob]:
        """ a wallet's imports, newest first """
        rows = await self.db.scalars(select(ImportJob).where(ImportJob.wallet_id == wallet_id).order_by(ImportJob.id.desc()))
        return list(rows.all())


class NotificationRepository:
    """ sql for notifications """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, notification: Notification) -> None:
        """ stages one notification """
        self.db.add(notification)

    async def latest(self, user_id: int, limit: int = 50) -> list[Notification]:
        """ a person's newest notifications """
        rows = await self.db.scalars(
            select(Notification).where(Notification.user_id == user_id).order_by(Notification.id.desc()).limit(limit)
        )
        return list(rows.all())

    async def unread_count(self, user_id: int) -> int:
        """ the number on the bell """
        return await self.db.scalar(select(func.count()).where(Notification.user_id == user_id, Notification.read.is_(False)))

    async def get(self, user_id: int, notification_id: int) -> Notification | None:
        """ a notification, only if it belongs to this person """
        return await self.db.scalar(select(Notification).where(Notification.user_id == user_id, Notification.id == notification_id))

    async def mark_all_read(self, user_id: int) -> None:
        """ one update for all of a person's unread notifications """
        await self.db.execute(update(Notification).where(Notification.user_id == user_id, Notification.read.is_(False)).values(read=True))

    async def delete_older_than(self, cutoff: datetime) -> int:
        """ removes old notifications; returns how many went """
        result = await self.db.execute(delete(Notification).where(Notification.created_at < cutoff))
        return result.rowcount
