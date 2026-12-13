from datetime import date

from app.core.deps import WalletAccess
from app.core.errors import NotFound, PermissionDenied, RuleBroken
from app.domain.balances import suggest_payments
from app.domain.money import format_rupees
from app.domain.roles import Role
from app.models import Settlement
from app.repositories.expenses import ExpenseRepository
from app.repositories.users import UserRepository
from app.repositories.wallets import WalletRepository
from app.schemas.expenses import BalanceOut, BalancesOut, PaymentSuggestion, SettlementIn, SettlementOut
from app.services.base import BaseService, ensure_open, load_balances, require_money_role


class BalanceService(BaseService):
    """ balances, suggestions and recorded settle-up payments """

    def __init__(self, db):
        super().__init__(db)
        self.expenses = ExpenseRepository(db)

    async def balances(self, access: WalletAccess) -> BalancesOut:
        """ each person's balance and the fewest payments that clear them all """
        balances = await load_balances(self.db, access.wallet.id)
        roles = await WalletRepository(self.db).roles(access.wallet.id)
        names = await UserRepository(self.db).names(set(balances))
        # people who left only appear if they still have a balance, which the leave rule prevents
        shown = [uid for uid in balances if roles.get(uid) in (Role.OWNER, Role.MEMBER) or balances[uid] != 0]
        return BalancesOut(
            balances=[BalanceOut(user_id=uid, name=names[uid], role=roles.get(uid), balance_paise=balances[uid])
                      for uid in sorted(shown, key=lambda u: (-balances[u], names[u]))],
            suggestions=[PaymentSuggestion(from_user_id=p.from_user_id, from_name=names[p.from_user_id], to_user_id=p.to_user_id,
                                           to_name=names[p.to_user_id], amount_paise=p.amount_paise)
                         for p in suggest_payments(balances)],
        )

    async def _settlements_out(self, settlements: list[Settlement]) -> list[SettlementOut]:
        """ settlement rows -> api objects with names """
        names = await UserRepository(self.db).names({s.from_user_id for s in settlements} | {s.to_user_id for s in settlements})
        return [SettlementOut(id=s.id, from_user_id=s.from_user_id, from_name=names[s.from_user_id], to_user_id=s.to_user_id,
                              to_name=names[s.to_user_id], amount_paise=s.amount_paise, settled_on=s.settled_on, note=s.note,
                              created_by_id=s.created_by_id, deleted=s.deleted, created_at=s.created_at) for s in settlements]

    async def settlements(self, access: WalletAccess) -> list[SettlementOut]:
        """ every recorded payment, newest first """
        return await self._settlements_out(await self.expenses.list_settlements(access.wallet.id))

    async def record_payment(self, access: WalletAccess, data: SettlementIn, today: date) -> SettlementOut:
        """ records "from paid to" outside the app; balances move by that amount """
        require_money_role(access, "record payments")
        ensure_open(access)
        if data.from_user_id == data.to_user_id:
            raise RuleBroken("A payment needs two different people")
        if data.settled_on > today:
            raise RuleBroken("The date can't be in the future")
        roles = await WalletRepository(self.db).roles(access.wallet.id)
        if any(roles.get(uid) not in (Role.OWNER, Role.MEMBER) for uid in (data.from_user_id, data.to_user_id)):
            raise RuleBroken("Both people must be owners or members of this wallet")
        if access.role != Role.OWNER and access.user.id not in (data.from_user_id, data.to_user_id):
            raise PermissionDenied("You can only record payments you're part of")
        settlement = Settlement(wallet_id=access.wallet.id, from_user_id=data.from_user_id, to_user_id=data.to_user_id,
                                amount_paise=data.amount_paise, settled_on=data.settled_on, note=data.note.strip(), created_by_id=access.user.id)
        self.expenses.add(settlement)
        await self.db.flush()
        out = (await self._settlements_out([settlement]))[0]
        summary = f"{out.from_name} paid {out.to_name} {format_rupees(out.amount_paise)}"
        self.record(access.wallet.id, access.user.id, "settlement.recorded", "settlement", settlement.id, summary)
        self.notify({data.from_user_id, data.to_user_id} - {access.user.id}, access.wallet.id, "settlement", summary, f"/wallets/{access.wallet.id}/balances")
        self.broadcast(access.wallet.id, {"type": "settlement_added", "settlement_id": settlement.id})
        await self.commit()
        return out

    async def delete_payment(self, access: WalletAccess, settlement_id: int) -> None:
        """ soft delete, by whoever recorded it or the owner """
        require_money_role(access, "delete payments")
        ensure_open(access)
        settlement = await self.expenses.get_settlement(access.wallet.id, settlement_id)
        if settlement is None or settlement.deleted:
            raise NotFound("Payment not found")
        if access.role != Role.OWNER and settlement.created_by_id != access.user.id:
            raise PermissionDenied("You can only delete payments you recorded")
        settlement.deleted = True
        out = (await self._settlements_out([settlement]))[0]
        self.record(access.wallet.id, access.user.id, "settlement.deleted", "settlement", settlement.id,
                    f"{access.user.display_name} deleted the payment {out.from_name} → {out.to_name} {format_rupees(out.amount_paise)}",
                    {"deleted": [False, True]})
        self.broadcast(access.wallet.id, {"type": "settlement_deleted", "settlement_id": settlement.id})
        await self.commit()
