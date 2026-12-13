from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import WalletAccess
from app.core.errors import Conflict, PermissionDenied
from app.core.realtime import manager
from app.domain.balances import compute_balances
from app.domain.roles import Role, can_handle_money
from app.models import Activity, Notification
from app.repositories.expenses import ExpenseRepository
from app.repositories.wallets import WalletRepository


def month_bounds(day: date) -> tuple[date, date, str]:
    """ first day of day's month, first day of the next month, and "YYYY-MM" """
    start = day.replace(day=1)
    end = date(start.year + 1, 1, 1) if start.month == 12 else date(start.year, start.month + 1, 1)
    return start, end, start.strftime("%Y-%m")


def ensure_open(access: WalletAccess) -> None:
    """ an archived wallet is read-only for everyone """
    if access.wallet.archived:
        raise Conflict("This wallet is archived")


def require_owner(access: WalletAccess, action: str) -> None:
    """ 403 unless the person asking is the owner """
    if access.role != Role.OWNER:
        raise PermissionDenied(f"Only the owner can {action}")


def require_money_role(access: WalletAccess, action: str) -> None:
    """ 403 for viewers """
    if not can_handle_money(access.role):
        raise PermissionDenied(f"Viewers can't {action}")


async def load_balances(db: AsyncSession, wallet_id: int) -> dict[int, int]:
    """ every relevant person's balance, worked out from saved expenses and settle-ups (never stored) """
    expenses = ExpenseRepository(db)
    paid = await expenses.paid_totals(wallet_id)
    owed = await expenses.share_totals(wallet_id)
    sent, received = await expenses.settlement_totals(wallet_id)
    people = set(await WalletRepository(db).money_member_ids(wallet_id)) | paid.keys() | owed.keys() | sent.keys() | received.keys()
    return compute_balances(paid, owed, sent, received, sorted(people))


class BaseService:
    """ shared plumbing: the session, history lines, notifications, and live messages sent only after commit """

    def __init__(self, db: AsyncSession):
        self.db = db
        self._outbox: list[tuple[str, int, dict]] = []

    def record(self, wallet_id: int, actor_id: int | None, action: str, entity_type: str, entity_id: int | None,
               summary: str, changes: dict | None = None) -> None:
        """ adds one line to the wallet's activity history (same transaction as the change itself) """
        self.db.add(Activity(wallet_id=wallet_id, actor_id=actor_id, action=action, entity_type=entity_type,
                             entity_id=entity_id, summary=summary, changes=changes or {}))

    def notify(self, user_ids, wallet_id: int | None, kind: str, message: str, link: str = "") -> None:
        """ a notification row per person, plus a live "your bell changed" message after commit """
        for user_id in set(user_ids):
            self.db.add(Notification(user_id=user_id, wallet_id=wallet_id, kind=kind, message=message, link=link))
            self._outbox.append(("user", user_id, {"type": "notification", "kind": kind, "message": message}))

    def broadcast(self, wallet_id: int, message: dict) -> None:
        """ queues a message for everyone with the wallet open """
        self._outbox.append(("wallet", wallet_id, message))

    async def commit(self) -> None:
        """ saves everything, then sends the queued messages; a rollback means nothing was announced (fastapi doc 09 section 10) """
        await self.db.commit()
        outbox, self._outbox = self._outbox, []
        for target, target_id, message in outbox:
            if target == "wallet":
                await manager.to_wallet(target_id, message)
            else:
                await manager.to_user(target_id, message)
