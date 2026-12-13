from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.models import Invite, User, Wallet

Invitee = aliased(User)
Inviter = aliased(User)


class InviteRepository:
    """ sql for invites """

    def __init__(self, db: AsyncSession):
        self.db = db

    def add(self, invite: Invite) -> None:
        """ stages a new invite """
        self.db.add(invite)

    async def get(self, invite_id: int) -> Invite | None:
        """ one invite by id """
        return await self.db.get(Invite, invite_id)

    async def pending(self, wallet_id: int, user_id: int) -> Invite | None:
        """ the pending invite for this person in this wallet, if there is one """
        return await self.db.scalar(
            select(Invite).where(Invite.wallet_id == wallet_id, Invite.user_id == user_id, Invite.status == "pending")
        )

    def _with_names(self) -> Select:
        """ an invite plus the wallet name, the invitee's username and the inviter's name """
        return (
            select(Invite, Wallet.name, Invitee.username, Inviter.display_name)
            .join(Wallet, Wallet.id == Invite.wallet_id)
            .join(Invitee, Invitee.id == Invite.user_id)
            .join(Inviter, Inviter.id == Invite.invited_by_id)
            .where(Invite.status == "pending").order_by(Invite.id.desc())
        )

    async def pending_for_wallet(self, wallet_id: int) -> list[tuple]:
        """ invites waiting for an answer in one wallet """
        return list((await self.db.execute(self._with_names().where(Invite.wallet_id == wallet_id))).all())

    async def pending_for_user(self, user_id: int) -> list[tuple]:
        """ invites waiting for this person's answer """
        return list((await self.db.execute(self._with_names().where(Invite.user_id == user_id))).all())
