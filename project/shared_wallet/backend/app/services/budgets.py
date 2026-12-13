from datetime import date

from app.core.deps import WalletAccess
from app.core.errors import NotFound
from app.domain.money import format_rupees
from app.models import Budget
from app.repositories.budgets import BudgetRepository
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseRepository
from app.repositories.wallets import WalletRepository
from app.schemas.budgets import BudgetIn, BudgetsOut, BudgetStatus
from app.services.base import BaseService, ensure_open, month_bounds, require_owner

ALERT_LEVELS = (80, 100)


async def budget_statuses(db, wallet_id: int, day: date) -> list[BudgetStatus]:
    """ every budget of the wallet with what was spent in day's month """
    start, end, _ = month_bounds(day)
    spent = await ExpenseRepository(db).spent_by_category(wallet_id, start, end)
    return [
        BudgetStatus(category_id=c.id, category_name=c.name, limit_paise=b.limit_paise,
                     spent_paise=spent.get(c.id, 0), percent=spent.get(c.id, 0) * 100 // b.limit_paise)
        for b, c in await BudgetRepository(db).list_with_categories(wallet_id)
    ]


async def check_budget(service: BaseService, wallet_id: int, category_id: int, day: date) -> None:
    """ after spending changes: sends the 80% and 100% alerts, each at most once per category per month """
    budgets = BudgetRepository(service.db)
    budget = await budgets.for_category(wallet_id, category_id)
    if budget is None:
        return
    start, end, month = month_bounds(day)
    spent = (await ExpenseRepository(service.db).spent_by_category(wallet_id, start, end)).get(category_id, 0)
    percent = spent * 100 // budget.limit_paise
    category = await CategoryRepository(service.db).get(wallet_id, category_id)
    for level in ALERT_LEVELS:
        if percent >= level and await budgets.record_alert(wallet_id, category_id, month, level):
            word = "reached" if level == 100 else "passed 80% of"
            message = f"{category.name} has {word} its {month} budget: {format_rupees(spent)} of {format_rupees(budget.limit_paise)}"
            people = (await WalletRepository(service.db).roles(wallet_id)).keys()
            service.notify(people, wallet_id, "budget_alert", message, f"/wallets/{wallet_id}/budgets")
            service.broadcast(wallet_id, {"type": "budget_alert", "category": category.name, "percent": percent, "level": level})


class BudgetService(BaseService):
    """ the budgets screen """

    def __init__(self, db):
        super().__init__(db)
        self.budgets = BudgetRepository(db)

    async def for_month(self, access: WalletAccess, day: date) -> BudgetsOut:
        """ every budget with this month's spending """
        return BudgetsOut(month=month_bounds(day)[2], items=await budget_statuses(self.db, access.wallet.id, day))

    async def set(self, access: WalletAccess, category_id: int, data: BudgetIn, today: date) -> BudgetsOut:
        """ creates or changes a category's limit, then rechecks alerts """
        require_owner(access, "set budgets")
        ensure_open(access)
        wallet_id = access.wallet.id
        category = await CategoryRepository(self.db).get(wallet_id, category_id)
        if category is None:
            raise NotFound("Category not found")
        budget = await self.budgets.for_category(wallet_id, category_id)
        old = budget.limit_paise if budget else None
        if budget is None:
            budget = Budget(wallet_id=wallet_id, category_id=category_id, limit_paise=data.limit_paise)
            self.budgets.add(budget)
        budget.limit_paise = data.limit_paise
        await self.db.flush()
        before = format_rupees(old) if old is not None else "none"
        self.record(wallet_id, access.user.id, "budget.set", "budget", budget.id,
                    f"{access.user.display_name} set the {category.name} budget to {format_rupees(data.limit_paise)}",
                    {"limit": [before, format_rupees(data.limit_paise)]})
        await check_budget(self, wallet_id, category_id, today)
        self.broadcast(wallet_id, {"type": "budgets_changed"})
        await self.commit()
        return await self.for_month(access, today)

    async def delete(self, access: WalletAccess, category_id: int) -> None:
        """ removes a category's limit """
        require_owner(access, "remove budgets")
        ensure_open(access)
        budget = await self.budgets.for_category(access.wallet.id, category_id)
        if budget is None:
            raise NotFound("This category has no budget")
        category = await CategoryRepository(self.db).get(access.wallet.id, category_id)
        await self.budgets.delete(budget)
        self.record(access.wallet.id, access.user.id, "budget.removed", "budget", budget.id,
                    f"{access.user.display_name} removed the {category.name} budget",
                    {"limit": [format_rupees(budget.limit_paise), "none"]})
        self.broadcast(access.wallet.id, {"type": "budgets_changed"})
        await self.commit()
