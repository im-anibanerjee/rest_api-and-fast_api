from datetime import UTC, date, datetime

from sqlalchemy.orm.exc import StaleDataError

from app.core.deps import WalletAccess
from app.core.errors import Conflict, NotFound, PermissionDenied, RuleBroken
from app.domain.money import format_rupees
from app.domain.roles import Role
from app.domain.splits import ShareInput, SplitError, SplitType, compute_shares
from app.models import Expense, ExpenseShare
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseFilters, ExpenseRepository
from app.repositories.users import UserRepository
from app.repositories.wallets import WalletRepository
from app.schemas.common import Page
from app.schemas.expenses import ExpenseIn, ExpenseOut, ExpenseUpdate, ShareOut
from app.services.base import BaseService, ensure_open, require_money_role
from app.services.budgets import check_budget

PAGE_SIZE = 20


async def expenses_out(db, expenses: list[Expense]) -> list[ExpenseOut]:
    """ turns expense rows into api objects, filling in people's and categories' names """
    user_ids = {e.paid_by_id for e in expenses} | {s.user_id for e in expenses for s in e.shares}
    names = await UserRepository(db).names(user_ids)
    categories = await CategoryRepository(db).names({e.category_id for e in expenses})
    return [
        ExpenseOut(
            id=e.id, wallet_id=e.wallet_id, description=e.description, amount_paise=e.amount_paise,
            expense_date=e.expense_date, category_id=e.category_id, category_name=categories.get(e.category_id, "?"),
            paid_by_id=e.paid_by_id, paid_by_name=names.get(e.paid_by_id, "?"), split_type=e.split_type,
            shares=[ShareOut(user_id=s.user_id, name=names.get(s.user_id, "?"), value=s.value, share_paise=s.share_paise) for s in e.shares],
            created_by_id=e.created_by_id, recurring_bill_id=e.recurring_bill_id, import_id=e.import_id,
            deleted=e.deleted, version=e.version, created_at=e.created_at,
        )
        for e in expenses
    ]


async def build_shares(db, wallet_id: int, amount_paise: int, split_type: str, shares, paid_by_id: int) -> list[ExpenseShare]:
    """ checks the payer and the people in the split, then works out every share (used by expenses and recurring bills) """
    roles = await WalletRepository(db).roles(wallet_id)
    names = await UserRepository(db).names({paid_by_id} | {s.user_id for s in shares})
    if roles.get(paid_by_id) not in (Role.OWNER, Role.MEMBER):
        raise RuleBroken(f"{names.get(paid_by_id, 'That person')} can't pay: only owners and members can")
    for s in shares:
        if roles.get(s.user_id) not in (Role.OWNER, Role.MEMBER):
            raise RuleBroken(f"{names.get(s.user_id, 'That person')} can't be in a split: only owners and members can")
    try:
        result = compute_shares(amount_paise, SplitType(split_type), [ShareInput(s.user_id, s.value) for s in shares], paid_by_id)
    except SplitError as exc:
        raise RuleBroken(str(exc).capitalize())
    return [ExpenseShare(user_id=s.user_id, value=s.value, share_paise=result[s.user_id]) for s in shares]


async def announce_new_expense(service: BaseService, expense: Expense, actor_id: int | None, actor_name: str) -> None:
    """ the history line, notifications and live message for a new expense (also used by recurring bills) """
    payer = (await UserRepository(service.db).names({expense.paid_by_id}))[expense.paid_by_id]
    summary = f'{actor_name} added "{expense.description}" {format_rupees(expense.amount_paise)}, paid by {payer}'
    service.record(expense.wallet_id, actor_id, "expense.added", "expense", expense.id, summary)
    others = {s.user_id for s in expense.shares} - {actor_id}
    service.notify(others, expense.wallet_id, "expense_added", summary, f"/wallets/{expense.wallet_id}/expenses/{expense.id}")
    service.broadcast(expense.wallet_id, {"type": "expense_added", "expense_id": expense.id})


class ExpenseService(BaseService):
    """ adding, listing, editing and deleting expenses """

    def __init__(self, db):
        super().__init__(db)
        self.expenses = ExpenseRepository(db)
        self.categories = CategoryRepository(db)

    async def _check_fields(self, access: WalletAccess, data: ExpenseIn, today: date, current_category: int | None = None) -> str:
        """ the date and category rules; returns the category name """
        if data.expense_date > today:
            raise RuleBroken("The date can't be in the future")
        category = await self.categories.get(access.wallet.id, data.category_id)
        if category is None:
            raise RuleBroken("Pick one of this wallet's categories")
        # an old expense may keep a category that was hidden later
        if category.hidden and category.id != current_category:
            raise RuleBroken(f"The {category.name} category is hidden")
        return category.name

    async def _load(self, access: WalletAccess, expense_id: int) -> Expense:
        """ a live expense of this wallet, or 404 """
        expense = await self.expenses.get(access.wallet.id, expense_id)
        if expense is None or expense.deleted:
            raise NotFound("Expense not found")
        return expense

    def _require_author_or_owner(self, access: WalletAccess, expense: Expense, action: str) -> None:
        """ members can change only what they added; the owner can change anything """
        if access.role != Role.OWNER and expense.created_by_id != access.user.id:
            raise PermissionDenied(f"You can only {action} expenses you added")

    async def create(self, access: WalletAccess, data: ExpenseIn, today: date) -> ExpenseOut:
        """ saves a new expense and its split, then checks the budget """
        require_money_role(access, "add expenses")
        ensure_open(access)
        await self._check_fields(access, data, today)
        shares = await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)
        expense = Expense(wallet_id=access.wallet.id, description=data.description.strip(), amount_paise=data.amount_paise,
                          expense_date=data.expense_date, category_id=data.category_id, paid_by_id=data.paid_by_id,
                          split_type=data.split_type, created_by_id=access.user.id, shares=shares)
        self.expenses.add(expense)
        await self.db.flush()
        await announce_new_expense(self, expense, access.user.id, access.user.display_name)
        await check_budget(self, access.wallet.id, expense.category_id, expense.expense_date)
        await self.commit()
        return (await expenses_out(self.db, [expense]))[0]

    async def search(self, access: WalletAccess, filters: ExpenseFilters, page: int) -> Page[ExpenseOut]:
        """ one filtered page, newest first """
        items, total = await self.expenses.page(access.wallet.id, filters, page, PAGE_SIZE)
        return Page[ExpenseOut](items=await expenses_out(self.db, items), total=total, page=page, page_size=PAGE_SIZE)

    async def get(self, access: WalletAccess, expense_id: int) -> ExpenseOut:
        """ one expense (deleted ones too, so old links still open) """
        expense = await self.expenses.get(access.wallet.id, expense_id)
        if expense is None:
            raise NotFound("Expense not found")
        return (await expenses_out(self.db, [expense]))[0]

    async def update(self, access: WalletAccess, expense_id: int, data: ExpenseUpdate, today: date) -> ExpenseOut:
        """ changes an expense and its split together; refuses if someone else saved it first """
        require_money_role(access, "edit expenses")
        ensure_open(access)
        expense = await self._load(access, expense_id)
        self._require_author_or_owner(access, expense, "edit")
        if data.version != expense.version:
            raise Conflict("This expense was changed by someone else, reload it")
        await self._check_fields(access, data, today, current_category=expense.category_id)
        shares = await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)

        before = (await expenses_out(self.db, [expense]))[0]
        old_category, old_date = expense.category_id, expense.expense_date
        expense.description = data.description.strip()
        expense.amount_paise = data.amount_paise
        expense.expense_date = data.expense_date
        expense.category_id = data.category_id
        expense.paid_by_id = data.paid_by_id
        expense.split_type = data.split_type
        expense.shares = shares
        # touching a column makes sure the row is updated, so its version goes up even if only the split changed
        expense.updated_at = datetime.now(UTC)
        try:
            await self.db.flush()
        except StaleDataError:
            raise Conflict("This expense was changed by someone else, reload it")

        after = (await expenses_out(self.db, [expense]))[0]
        changes = _diff(before, after)
        self.record(access.wallet.id, access.user.id, "expense.edited", "expense", expense.id,
                    f'{access.user.display_name} edited "{expense.description}"', changes)
        self.broadcast(access.wallet.id, {"type": "expense_updated", "expense_id": expense.id})
        await check_budget(self, access.wallet.id, expense.category_id, expense.expense_date)
        if (old_category, old_date.replace(day=1)) != (expense.category_id, expense.expense_date.replace(day=1)):
            self.broadcast(access.wallet.id, {"type": "budgets_changed"})
        await self.commit()
        return after

    async def delete(self, access: WalletAccess, expense_id: int) -> None:
        """ soft delete: the row stays, marked deleted, and stops counting everywhere """
        require_money_role(access, "delete expenses")
        ensure_open(access)
        expense = await self._load(access, expense_id)
        self._require_author_or_owner(access, expense, "delete")
        expense.deleted = True
        self.record(access.wallet.id, access.user.id, "expense.deleted", "expense", expense.id,
                    f'{access.user.display_name} deleted "{expense.description}" {format_rupees(expense.amount_paise)}',
                    {"deleted": [False, True]})
        self.broadcast(access.wallet.id, {"type": "expense_deleted", "expense_id": expense.id})
        await self.commit()


def _diff(before: ExpenseOut, after: ExpenseOut) -> dict:
    """ field -> [old, new] for every field the edit changed, in words a person can read """
    def split_text(e: ExpenseOut) -> str:
        return f"{e.split_type}: " + ", ".join(f"{s.name} {format_rupees(s.share_paise)}" for s in e.shares)

    pairs = {
        "description": (before.description, after.description),
        "amount": (format_rupees(before.amount_paise), format_rupees(after.amount_paise)),
        "date": (before.expense_date.isoformat(), after.expense_date.isoformat()),
        "category": (before.category_name, after.category_name),
        "paid by": (before.paid_by_name, after.paid_by_name),
        "split": (split_text(before), split_text(after)),
    }
    return {field: [old, new] for field, (old, new) in pairs.items() if old != new}
