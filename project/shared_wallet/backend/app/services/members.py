from app.core.deps import WalletAccess
from app.core.errors import Conflict, NotFound, RuleBroken
from app.domain.money import format_rupees
from app.domain.roles import Role
from app.models import Invite, Membership, User, Wallet
from app.repositories.invites import InviteRepository
from app.repositories.users import UserRepository
from app.repositories.wallets import WalletRepository
from app.schemas.wallets import InviteCreate, InviteOut, MemberOut
from app.services.base import BaseService, ensure_open, load_balances, require_owner


def invite_out(row: tuple) -> InviteOut:
    """ (invite, wallet name, invitee username, inviter name) -> api object """
    invite, wallet_name, username, inviter = row
    return InviteOut(id=invite.id, wallet_id=invite.wallet_id, wallet_name=wallet_name, user_id=invite.user_id, username=username,
                     invited_by_name=inviter, role=invite.role, status=invite.status, created_at=invite.created_at)


class MemberService(BaseService):
    """ the members screen: roles, removing, leaving, handing over ownership """

    def __init__(self, db):
        super().__init__(db)
        self.wallets = WalletRepository(db)

    async def list_members(self, access: WalletAccess) -> list[MemberOut]:
        """ everyone in the wallet with their role and balance """
        balances = await load_balances(self.db, access.wallet.id)
        return [
            MemberOut(user_id=u.id, username=u.username, display_name=u.display_name, role=m.role, balance_paise=balances.get(u.id, 0))
            for m, u in await self.wallets.list_members(access.wallet.id)
        ]

    async def _other_member(self, access: WalletAccess, user_id: int) -> tuple[Membership, User]:
        """ someone else's membership in this wallet, or 404 """
        membership = await self.wallets.get_membership(access.wallet.id, user_id)
        if membership is None:
            raise NotFound("Member not found")
        return membership, await UserRepository(self.db).get(user_id)

    async def _require_zero_balance(self, wallet_id: int, user: User) -> None:
        """ nobody leaves or stops handling money while they still owe or are owed """
        balance = (await load_balances(self.db, wallet_id)).get(user.id, 0)
        if balance != 0:
            raise Conflict(f"Settle up first: {user.display_name}'s balance is {format_rupees(balance)}")

    async def change_role(self, access: WalletAccess, user_id: int, role: str) -> MemberOut:
        """ the owner switches someone between member and viewer """
        require_owner(access, "change roles")
        ensure_open(access)
        membership, user = await self._other_member(access, user_id)
        if membership.role == Role.OWNER:
            raise RuleBroken("Use hand over ownership to change the owner's role")
        if membership.role != role:
            if role == Role.VIEWER:
                await self._require_zero_balance(access.wallet.id, user)
            old, membership.role = membership.role, role
            self.record(access.wallet.id, access.user.id, "member.role_changed", "member", user.id,
                        f"{access.user.display_name} made {user.display_name} a {role}", {"role": [old, role]})
            self.notify([user.id], access.wallet.id, "role_changed", f"You are now a {role} in {access.wallet.name}", f"/wallets/{access.wallet.id}")
            self.broadcast(access.wallet.id, {"type": "members_changed"})
            await self.commit()
        balance = (await load_balances(self.db, access.wallet.id)).get(user.id, 0)
        return MemberOut(user_id=user.id, username=user.username, display_name=user.display_name, role=membership.role, balance_paise=balance)

    async def remove(self, access: WalletAccess, user_id: int) -> None:
        """ the owner takes someone out, only at a zero balance """
        require_owner(access, "remove people")
        ensure_open(access)
        membership, user = await self._other_member(access, user_id)
        if membership.role == Role.OWNER:
            raise RuleBroken("The owner can't be removed; hand over ownership first")
        await self._require_zero_balance(access.wallet.id, user)
        await self.wallets.delete_membership(membership)
        self.record(access.wallet.id, access.user.id, "member.removed", "member", user.id,
                    f"{access.user.display_name} removed {user.display_name}")
        self.notify([user.id], access.wallet.id, "removed", f"You were removed from {access.wallet.name}", "/")
        self.broadcast(access.wallet.id, {"type": "members_changed"})
        await self.commit()

    async def leave(self, access: WalletAccess) -> None:
        """ anyone but the owner can leave, at a zero balance """
        ensure_open(access)
        if access.role == Role.OWNER:
            raise RuleBroken("Hand over ownership before leaving")
        await self._require_zero_balance(access.wallet.id, access.user)
        membership = await self.wallets.get_membership(access.wallet.id, access.user.id)
        await self.wallets.delete_membership(membership)
        self.record(access.wallet.id, access.user.id, "member.left", "member", access.user.id, f"{access.user.display_name} left the wallet")
        owner_id = await self.wallets.owner_id(access.wallet.id)
        self.notify([owner_id], access.wallet.id, "member_left", f"{access.user.display_name} left {access.wallet.name}", f"/wallets/{access.wallet.id}/members")
        self.broadcast(access.wallet.id, {"type": "members_changed"})
        await self.commit()

    async def transfer_ownership(self, access: WalletAccess, user_id: int) -> None:
        """ a member becomes the owner; the old owner becomes a member """
        require_owner(access, "hand over ownership")
        ensure_open(access)
        if user_id == access.user.id:
            raise RuleBroken("You are already the owner")
        membership, user = await self._other_member(access, user_id)
        if membership.role != Role.MEMBER:
            raise RuleBroken("Only a member can become the owner; make them a member first")
        mine = await self.wallets.get_membership(access.wallet.id, access.user.id)
        mine.role, membership.role = Role.MEMBER, Role.OWNER
        self.record(access.wallet.id, access.user.id, "member.ownership_transferred", "member", user.id,
                    f"{access.user.display_name} handed ownership to {user.display_name}",
                    {"owner": [access.user.display_name, user.display_name]})
        self.notify([user.id], access.wallet.id, "ownership", f"You are now the owner of {access.wallet.name}", f"/wallets/{access.wallet.id}")
        self.broadcast(access.wallet.id, {"type": "members_changed"})
        await self.commit()


class InviteService(BaseService):
    """ sending, cancelling, accepting and declining invites """

    def __init__(self, db):
        super().__init__(db)
        self.invites = InviteRepository(db)
        self.wallets = WalletRepository(db)

    async def create(self, access: WalletAccess, data: InviteCreate) -> InviteOut:
        """ the owner invites a username as member or viewer """
        require_owner(access, "invite people")
        ensure_open(access)
        user = await UserRepository(self.db).get_by_username(data.username)
        if user is None:
            raise NotFound(f"No account with the username {data.username!r}")
        if await self.wallets.get_membership(access.wallet.id, user.id):
            raise Conflict(f"{user.display_name} is already in this wallet")
        if await self.invites.pending(access.wallet.id, user.id):
            raise Conflict(f"{user.display_name} already has a pending invite")
        invite = Invite(wallet_id=access.wallet.id, user_id=user.id, invited_by_id=access.user.id, role=data.role)
        self.invites.add(invite)
        await self.db.flush()
        self.record(access.wallet.id, access.user.id, "invite.sent", "invite", invite.id,
                    f"{access.user.display_name} invited {user.display_name} as {data.role}")
        self.notify([user.id], access.wallet.id, "invite", f"{access.user.display_name} invited you to {access.wallet.name}", "/")
        self.broadcast(access.wallet.id, {"type": "members_changed"})
        await self.commit()
        return InviteOut(id=invite.id, wallet_id=access.wallet.id, wallet_name=access.wallet.name, user_id=user.id, username=user.username,
                         invited_by_name=access.user.display_name, role=invite.role, status=invite.status, created_at=invite.created_at)

    async def for_wallet(self, access: WalletAccess) -> list[InviteOut]:
        """ the wallet's invites still waiting for an answer """
        return [invite_out(row) for row in await self.invites.pending_for_wallet(access.wallet.id)]

    async def cancel(self, access: WalletAccess, invite_id: int) -> None:
        """ the owner takes back a pending invite """
        require_owner(access, "cancel invites")
        ensure_open(access)
        invite = await self.invites.get(invite_id)
        if invite is None or invite.wallet_id != access.wallet.id or invite.status != "pending":
            raise NotFound("Invite not found")
        invite.status = "cancelled"
        self.record(access.wallet.id, access.user.id, "invite.cancelled", "invite", invite.id, f"{access.user.display_name} cancelled an invite")
        self.broadcast(access.wallet.id, {"type": "members_changed"})
        await self.commit()

    async def mine(self, user: User) -> list[InviteOut]:
        """ invites waiting for this person's answer """
        return [invite_out(row) for row in await self.invites.pending_for_user(user.id)]

    async def _my_pending(self, user: User, invite_id: int) -> Invite:
        """ a pending invite addressed to this person, or 404 """
        invite = await self.invites.get(invite_id)
        if invite is None or invite.user_id != user.id or invite.status != "pending":
            raise NotFound("Invite not found")
        return invite

    async def accept(self, user: User, invite_id: int) -> None:
        """ joins the wallet with the invited role """
        invite = await self._my_pending(user, invite_id)
        wallet = await self.db.get(Wallet, invite.wallet_id)
        if wallet.archived:
            raise Conflict("This wallet is archived")
        invite.status = "accepted"
        if await self.wallets.get_membership(wallet.id, user.id) is None:
            self.wallets.add(Membership(wallet_id=wallet.id, user_id=user.id, role=invite.role))
        self.record(wallet.id, user.id, "invite.accepted", "member", user.id, f"{user.display_name} joined as {invite.role}")
        self.notify([invite.invited_by_id], wallet.id, "invite_accepted", f"{user.display_name} joined {wallet.name}", f"/wallets/{wallet.id}/members")
        self.broadcast(wallet.id, {"type": "members_changed"})
        await self.commit()

    async def decline(self, user: User, invite_id: int) -> None:
        """ says no; the invite is closed """
        invite = await self._my_pending(user, invite_id)
        invite.status = "declined"
        self.record(invite.wallet_id, user.id, "invite.declined", "invite", invite.id, f"{user.display_name} declined the invite")
        self.broadcast(invite.wallet_id, {"type": "members_changed"})
        await self.commit()
