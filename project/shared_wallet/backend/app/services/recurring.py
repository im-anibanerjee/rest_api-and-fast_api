import logging
from datetime import date

from app.core.deps import WalletAccess
from app.core.errors import Conflict, NotFound, RuleBroken
from app.domain.money import format_rupees
from app.domain.roles import Role
from app.domain.schedule import Frequency, first_due_on_or_after, next_due
from app.models import Expense, RecurringBill, Wallet
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseRepository
from app.repositories.recurring import RecurringRepository
from app.repositories.users import UserRepository
from app.repositories.wallets import WalletRepository
from app.schemas.expenses import ShareIn
from app.schemas.recurring import RecurringIn, RecurringOut
from app.services.base import BaseService, ensure_open, require_owner
from app.services.budgets import check_budget
from app.services.expenses import announce_new_expense, build_shares

log = logging.getLogger("shared_wallet")
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def schedule_text(bill: RecurringBill) -> str:
    """ "monthly on day 1" or "weekly on Friday", for history lines """
    return f"monthly on day {bill.day}" if bill.frequency == Frequency.MONTHLY else f"weekly on {WEEKDAYS[bill.day]}"


class RecurringService(BaseService):
    """ recurring bills, and the scheduled job that turns due bills into expenses """

    def __init__(self, db):
        super().__init__(db)
        self.bills = RecurringRepository(db)

    async def _validate(self, access: WalletAccess, data: RecurringIn) -> None:
        """ the same checks as an expense: a visible category, money people, a split that adds up """
        category = await CategoryRepository(self.db).get(access.wallet.id, data.category_id)
        if category is None or category.hidden:
            raise RuleBroken("Pick one of this wallet's visible categories")
        await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)

    async def _out(self, bills: list[RecurringBill]) -> list[RecurringOut]:
        """ bill rows -> api objects with names """
        names = await UserRepository(self.db).names({b.paid_by_id for b in bills})
        categories = await CategoryRepository(self.db).names({b.category_id for b in bills})
        return [RecurringOut(id=b.id, description=b.description, amount_paise=b.amount_paise, category_id=b.category_id,
                             category_name=categories[b.category_id], paid_by_id=b.paid_by_id, paid_by_name=names[b.paid_by_id],
                             split_type=b.split_type, shares=[ShareIn(**s) for s in b.split], frequency=b.frequency, day=b.day,
                             next_due_date=b.next_due_date, status=b.status) for b in bills]

    async def for_wallet(self, access: WalletAccess) -> list[RecurringOut]:
        """ every bill of the wallet """
        return await self._out(await self.bills.for_wallet(access.wallet.id))

    async def create(self, access: WalletAccess, data: RecurringIn, today: date) -> RecurringOut:
        """ the owner adds a bill; its first due date is worked out from the start date """
        require_owner(access, "add recurring bills")
        ensure_open(access)
        start = data.start_date or today
        if start < today:
            raise RuleBroken("The start date can't be in the past")
        await self._validate(access, data)
        bill = RecurringBill(wallet_id=access.wallet.id, description=data.description.strip(), amount_paise=data.amount_paise,
                             category_id=data.category_id, paid_by_id=data.paid_by_id, split_type=data.split_type,
                             split=[s.model_dump() for s in data.shares], frequency=data.frequency, day=data.day,
                             next_due_date=first_due_on_or_after(start, Frequency(data.frequency), data.day), created_by_id=access.user.id)
        self.bills.add(bill)
        await self.db.flush()
        self.record(access.wallet.id, access.user.id, "recurring.added", "recurring", bill.id,
                    f'{access.user.display_name} added the recurring bill "{bill.description}" {format_rupees(bill.amount_paise)}, {schedule_text(bill)}')
        self.broadcast(access.wallet.id, {"type": "recurring_changed"})
        await self.commit()
        return (await self._out([bill]))[0]

    async def _load_changeable(self, access: WalletAccess, bill_id: int) -> RecurringBill:
        """ an owner-only, not-stopped bill of this wallet """
        require_owner(access, "change recurring bills")
        ensure_open(access)
        bill = await self.bills.get(access.wallet.id, bill_id)
        if bill is None:
            raise NotFound("Recurring bill not found")
        if bill.status == "stopped":
            raise Conflict("A stopped bill can't be changed")
        return bill

    async def update(self, access: WalletAccess, bill_id: int, data: RecurringIn, today: date) -> RecurringOut:
        """ edits a bill; already-added expenses are not touched """
        bill = await self._load_changeable(access, bill_id)
        await self._validate(access, data)
        before = (await self._out([bill]))[0]
        schedule_changed = (bill.frequency, bill.day) != (data.frequency, data.day)
        for field in ("amount_paise", "category_id", "paid_by_id", "split_type", "frequency", "day"):
            setattr(bill, field, getattr(data, field))
        bill.description = data.description.strip()
        bill.split = [s.model_dump() for s in data.shares]
        if schedule_changed:
            bill.next_due_date = first_due_on_or_after(today, Frequency(bill.frequency), bill.day)
        await self.db.flush()
        after = (await self._out([bill]))[0]
        names = await UserRepository(self.db).names({x.user_id for x in before.shares + after.shares})
        changes = _diff(before, after, names)
        self.record(access.wallet.id, access.user.id, "recurring.edited", "recurring", bill.id,
                    f'{access.user.display_name} edited the recurring bill "{bill.description}"', changes)
        self.broadcast(access.wallet.id, {"type": "recurring_changed"})
        await self.commit()
        return after

    async def set_status(self, access: WalletAccess, bill_id: int, status: str, today: date) -> RecurringOut:
        """ pause, resume or stop; resuming skips the dates missed while paused """
        bill = await self._load_changeable(access, bill_id)
        if status == bill.status:
            return (await self._out([bill]))[0]
        if status == "active":
            await build_shares(self.db, access.wallet.id, bill.amount_paise, bill.split_type, [ShareIn(**s) for s in bill.split], bill.paid_by_id)
            if bill.next_due_date < today:
                bill.next_due_date = first_due_on_or_after(today, Frequency(bill.frequency), bill.day)
        old, bill.status = bill.status, status
        word = {"active": "resumed", "paused": "paused", "stopped": "stopped"}[status]
        self.record(access.wallet.id, access.user.id, f"recurring.{word}", "recurring", bill.id,
                    f'{access.user.display_name} {word} the recurring bill "{bill.description}"', {"status": [old, status]})
        self.broadcast(access.wallet.id, {"type": "recurring_changed"})
        await self.commit()
        return (await self._out([bill]))[0]

    async def run_due(self, today: date) -> int:
        """ the scheduled job: adds every due bill as an expense, exactly once per due date; returns how many were added """
        added = 0
        for bill_id in await self.bills.due_ids(today):
            bill = await self.bills.lock(bill_id)
            if bill is None or bill.status != "active" or bill.next_due_date > today:
                # another worker has it, or it changed since the list was read
                await self.db.rollback()
                continue
            added += await self._catch_up(bill, today)
            await self.commit()
        return added

    async def _catch_up(self, bill: RecurringBill, today: date) -> int:
        """ adds every missed due date up to today (after a server outage there may be several) """
        wallet = await self.db.get(Wallet, bill.wallet_id)
        if wallet.archived:
            return 0
        roles = await WalletRepository(self.db).roles(bill.wallet_id)
        people = {bill.paid_by_id} | {s["user_id"] for s in bill.split}
        gone = [uid for uid in people if roles.get(uid) not in (Role.OWNER, Role.MEMBER)]
        if gone:
            await self._pause_for_missing(bill, gone)
            return 0
        added = 0
        expenses = ExpenseRepository(self.db)
        while bill.next_due_date <= today:
            due = bill.next_due_date
            if not await expenses.recurring_occurrence_exists(bill.id, due):
                shares = await build_shares(self.db, bill.wallet_id, bill.amount_paise, bill.split_type,
                                            [ShareIn(**s) for s in bill.split], bill.paid_by_id)
                expense = Expense(wallet_id=bill.wallet_id, description=bill.description, amount_paise=bill.amount_paise,
                                  expense_date=due, category_id=bill.category_id, paid_by_id=bill.paid_by_id, split_type=bill.split_type,
                                  created_by_id=None, recurring_bill_id=bill.id, occurrence_date=due, shares=shares)
                expenses.add(expense)
                await self.db.flush()
                await announce_new_expense(self, expense, None, "Recurring bill")
                await check_budget(self, bill.wallet_id, bill.category_id, due)
                added += 1
            bill.next_due_date = next_due(due, Frequency(bill.frequency), bill.day)
        log.info("recurring bill %s: added %s, next due %s", bill.id, added, bill.next_due_date)
        return added

    async def _pause_for_missing(self, bill: RecurringBill, gone: list[int]) -> None:
        """ the payer or someone in the split can no longer pay or owe: pause and tell the owner """
        names = await UserRepository(self.db).names(set(gone))
        who = ", ".join(names[uid] for uid in gone)
        bill.status = "paused"
        message = f'The recurring bill "{bill.description}" was paused: {who} is no longer a member'
        self.record(bill.wallet_id, None, "recurring.paused", "recurring", bill.id, message, {"status": ["active", "paused"]})
        owner_id = await WalletRepository(self.db).owner_id(bill.wallet_id)
        self.notify([owner_id], bill.wallet_id, "recurring_paused", message, f"/wallets/{bill.wallet_id}/recurring")
        self.broadcast(bill.wallet_id, {"type": "recurring_changed"})


def _diff(before: RecurringOut, after: RecurringOut, names: dict[int, str]) -> dict:
    """ field -> [old, new] for every field an edit changed, in words a person can read """
    def schedule(b: RecurringOut) -> str:
        return f"monthly on day {b.day}" if b.frequency == Frequency.MONTHLY else f"weekly on {WEEKDAYS[b.day]}"

    def split(b: RecurringOut) -> str:
        return f"{b.split_type}: " + ", ".join(names.get(s.user_id, "?") + (f" ({s.value})" if s.value else "") for s in b.shares)

    pairs = {
        "description": (before.description, after.description),
        "amount": (format_rupees(before.amount_paise), format_rupees(after.amount_paise)),
        "category": (before.category_name, after.category_name),
        "paid by": (before.paid_by_name, after.paid_by_name),
        "split": (split(before), split(after)),
        "schedule": (schedule(before), schedule(after)),
        "next due": (before.next_due_date.isoformat(), after.next_due_date.isoformat()),
    }
    return {field: [old, new] for field, (old, new) in pairs.items() if old != new}
