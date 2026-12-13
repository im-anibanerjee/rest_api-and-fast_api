from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.roles import Role
from app.models import Membership, User, Wallet

# owner first, then members, then viewers, on every member list
_ROLE_ORDER = case({Role.OWNER.value: 0, Role.MEMBER.value: 1}, value=Membership.role, else_=2)


class WalletRepository:
    """ sql for wallets and memberships """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, obj: Wallet | Membership) -> None:
        """ stages a new wallet or membership """
        self.db.add(obj)

    async def list_for_user(self, user_id: int) -> list[tuple[Wallet, str]]:
        """ every wallet the user is in, with their role, newest first """
        rows = await self.db.execute(
            select(Wallet, Membership.role).join(Membership, Membership.wallet_id == Wallet.id)
            .where(Membership.user_id == user_id).order_by(Wallet.archived, Wallet.id.desc())
        )
        return [(wallet, role) for wallet, role in rows.all()]

    async def member_counts(self, wallet_ids: list[int]) -> dict[int, int]:
        """ wallet id -> how many people are in it """
        if not wallet_ids:
            return {}
        rows = await self.db.execute(
            select(Membership.wallet_id, func.count()).where(Membership.wallet_id.in_(wallet_ids)).group_by(Membership.wallet_id)
        )
        return dict(rows.all())

    async def get_membership(self, wallet_id: int, user_id: int) -> Membership | None:
        """ one person's membership row, or None if they aren't in the wallet """
        return await self.db.scalar(select(Membership).where(Membership.wallet_id == wallet_id, Membership.user_id == user_id))

    async def list_members(self, wallet_id: int) -> list[tuple[Membership, User]]:
        """ everyone in the wallet with their user row, owner first """
        rows = await self.db.execute(
            select(Membership, User).join(User, User.id == Membership.user_id)
            .where(Membership.wallet_id == wallet_id).order_by(_ROLE_ORDER, User.display_name)
        )
        return [(m, u) for m, u in rows.all()]

    async def roles(self, wallet_id: int) -> dict[int, str]:
        """ user id -> role, for everyone currently in the wallet """
        rows = await self.db.execute(select(Membership.user_id, Membership.role).where(Membership.wallet_id == wallet_id))
        return dict(rows.all())

    async def money_member_ids(self, wallet_id: int) -> list[int]:
        """ owners and members (the people who can pay and owe), in a stable order """
        rows = await self.db.scalars(
            select(Membership.user_id).where(Membership.wallet_id == wallet_id, Membership.role != Role.VIEWER.value)
            .order_by(_ROLE_ORDER, Membership.id)
        )
        return list(rows.all())

    async def owner_id(self, wallet_id: int) -> int:
        """ the one owner of the wallet """
        return await self.db.scalar(
            select(Membership.user_id).where(Membership.wallet_id == wallet_id, Membership.role == Role.OWNER.value)
        )

    async def delete_membership(self, membership: Membership) -> None:
        """ takes someone out of the wallet """
        await self.db.delete(membership)
