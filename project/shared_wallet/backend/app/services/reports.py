import re
from datetime import date

from app.core.deps import WalletAccess
from app.core.errors import RuleBroken
from app.repositories.budgets import BudgetRepository
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseRepository
from app.repositories.users import UserRepository
from app.schemas.misc import CategoryTotal, MonthlyReport, PersonTotal
from app.services.base import BaseService, month_bounds


class ReportService(BaseService):
    """ the monthly report """

    async def monthly(self, access: WalletAccess, month: str) -> MonthlyReport:
        """ totals by category (with budget use) and by person (paid vs share) for one month """
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
            raise RuleBroken("Month must look like 2027-01")
        start, end, month = month_bounds(date.fromisoformat(month + "-01"))
        wallet_id = access.wallet.id
        expenses = ExpenseRepository(self.db)
        spent = await expenses.spent_by_category(wallet_id, start, end)
        limits = {b.category_id: b.limit_paise for b, _ in await BudgetRepository(self.db).list_with_categories(wallet_id)}
        categories = await CategoryRepository(self.db).names(set(spent) | set(limits))
        by_category = [
            CategoryTotal(category_id=cid, name=categories[cid], spent_paise=spent.get(cid, 0), limit_paise=limits.get(cid),
                          percent=spent.get(cid, 0) * 100 // limits[cid] if cid in limits else None)
            for cid in sorted(categories, key=lambda c: (-spent.get(c, 0), categories[c]))
        ]
        paid = await expenses.paid_in(wallet_id, start, end)
        shares = await expenses.shares_in(wallet_id, start, end)
        names = await UserRepository(self.db).names(set(paid) | set(shares))
        by_person = [
            PersonTotal(user_id=uid, name=names[uid], paid_paise=paid.get(uid, 0), share_paise=shares.get(uid, 0),
                        difference_paise=paid.get(uid, 0) - shares.get(uid, 0))
            for uid in sorted(names, key=lambda u: names[u])
        ]
        return MonthlyReport(month=month, total_paise=sum(spent.values()), expense_count=await expenses.month_count(wallet_id, start, end),
                             by_category=by_category, by_person=by_person)
