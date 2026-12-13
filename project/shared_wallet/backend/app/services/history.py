from datetime import UTC, datetime, timedelta

from app.config import settings
from app.core.deps import WalletAccess
from app.core.errors import NotFound
from app.models import User
from app.repositories.history import ActivityRepository, NotificationRepository
from app.schemas.common import Page
from app.schemas.misc import ActivityOut, NotificationOut, NotificationsOut
from app.services.base import BaseService

ACTIVITY_PAGE_SIZE = 30


class ActivityService(BaseService):
    """ reading the activity history (nothing here writes to it) """

    async def page(self, access: WalletAccess, actor_id: int | None, action: str | None, page: int) -> Page[ActivityOut]:
        """ newest first, 30 per page, optionally for one person or one kind of change """
        rows, total = await ActivityRepository(self.db).page(access.wallet.id, actor_id, action, page, ACTIVITY_PAGE_SIZE)
        items = [ActivityOut(id=a.id, actor_id=a.actor_id, actor_name=name or "Shared Wallet", action=a.action, entity_type=a.entity_type,
                             entity_id=a.entity_id, summary=a.summary, changes=a.changes, created_at=a.created_at) for a, name in rows]
        return Page[ActivityOut](items=items, total=total, page=page, page_size=ACTIVITY_PAGE_SIZE)


class NotificationService(BaseService):
    """ the bell """

    def __init__(self, db):
        super().__init__(db)
        self.notifications = NotificationRepository(db)

    async def mine(self, user: User) -> NotificationsOut:
        """ the newest 50 and the unread count """
        items = [NotificationOut.model_validate(n) for n in await self.notifications.latest(user.id)]
        return NotificationsOut(items=items, unread=await self.notifications.unread_count(user.id))

    async def mark_read(self, user: User, notification_id: int) -> None:
        """ one notification read """
        notification = await self.notifications.get(user.id, notification_id)
        if notification is None:
            raise NotFound("Notification not found")
        notification.read = True
        await self.commit()

    async def mark_all_read(self, user: User) -> None:
        """ every notification read """
        await self.notifications.mark_all_read(user.id)
        await self.commit()

    async def cleanup(self) -> int:
        """ the scheduled job: deletes notifications older than 90 days """
        removed = await self.notifications.delete_older_than(datetime.now(UTC) - timedelta(days=settings.notification_keep_days))
        await self.commit()
        return removed
