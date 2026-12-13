from datetime import date

from app.core.deps import WalletAccess
from app.domain.roles import Role
from app.models import Membership, User, Wallet
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseFilters, ExpenseRepository
from app.repositories.wallets import WalletRepository
from app.schemas.budgets import DashboardOut
from app.schemas.wallets import ArchiveIn, WalletCard, WalletCreate, WalletOut, WalletUpdate
from app.services.base import BaseService, ensure_open, load_balances, month_bounds, require_owner
from app.services.budgets import budget_statuses
from app.services.expenses import expenses_out


def wallet_out(wallet: Wallet, role: str) -> WalletOut:
    """ a wallet plus the asker's role """
    return WalletOut(id=wallet.id, name=wallet.name, description=wallet.description, archived=wallet.archived,
                     created_at=wallet.created_at, my_role=role)


class WalletService(BaseService):
    """ creating wallets, the my-wallets screen, settings and the dashboard """

    def __init__(self, db):
        super().__init__(db)
        self.wallets = WalletRepository(db)

    async def create(self, user: User, data: WalletCreate) -> WalletOut:
        """ the creator becomes the owner; the eight default categories are added """
        wallet = Wallet(name=data.name.strip(), description=data.description.strip())
        self.wallets.add(wallet)
        await self.db.flush()
        self.wallets.add(Membership(wallet_id=wallet.id, user_id=user.id, role=Role.OWNER))
        CategoryRepository(self.db).add_defaults(wallet.id)
        self.record(wallet.id, user.id, "wallet.created", "wallet", wallet.id, f'{user.display_name} created the wallet "{wallet.name}"')
        await self.commit()
        return wallet_out(wallet, Role.OWNER)

    async def mine(self, user: User) -> list[WalletCard]:
        """ one card per wallet the user is in, with their balance there """
        rows = await self.wallets.list_for_user(user.id)
        counts = await self.wallets.member_counts([w.id for w, _ in rows])
        cards = []
        for wallet, role in rows:
            balance = (await load_balances(self.db, wallet.id)).get(user.id, 0)
            cards.append(WalletCard(**wallet_out(wallet, role).model_dump(), my_balance_paise=balance, member_count=counts.get(wallet.id, 0)))
        return cards

    async def update(self, access: WalletAccess, data: WalletUpdate) -> WalletOut:
        """ renames the wallet or changes its description """
        require_owner(access, "change the wallet's details")
        ensure_open(access)
        wallet = access.wallet
        changes = {}
        for field in ("name", "description"):
            new = getattr(data, field)
            if new is not None and new.strip() != getattr(wallet, field):
                changes[field] = [getattr(wallet, field), new.strip()]
                setattr(wallet, field, new.strip())
        if changes:
            self.record(wallet.id, access.user.id, "wallet.edited", "wallet", wallet.id,
                        f"{access.user.display_name} changed the wallet's details", changes)
            self.broadcast(wallet.id, {"type": "wallet_updated"})
            await self.commit()
        return wallet_out(wallet, access.role)

    async def set_archived(self, access: WalletAccess, data: ArchiveIn) -> WalletOut:
        """ archives the wallet (read-only for everyone) or opens it again """
        require_owner(access, "archive the wallet")
        wallet = access.wallet
        if wallet.archived != data.archived:
            wallet.archived = data.archived
            word = "archived" if data.archived else "reopened"
            self.record(wallet.id, access.user.id, f"wallet.{word}", "wallet", wallet.id, f"{access.user.display_name} {word} the wallet",
                        {"archived": [not data.archived, data.archived]})
            self.broadcast(wallet.id, {"type": "wallet_updated"})
            await self.commit()
        return wallet_out(wallet, access.role)

    async def dashboard(self, access: WalletAccess, today: date) -> DashboardOut:
        """ the dashboard in one request: my balance, this month's budgets, the five newest expenses """
        latest, _ = await ExpenseRepository(self.db).page(access.wallet.id, ExpenseFilters(), page=1, page_size=5)
        return DashboardOut(
            month=month_bounds(today)[2], today=today,
            my_balance_paise=(await load_balances(self.db, access.wallet.id)).get(access.user.id, 0),
            budgets=await budget_statuses(self.db, access.wallet.id, today),
            latest_expenses=await expenses_out(self.db, latest),
        )
