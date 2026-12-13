""" importing this package loads every table into Base.metadata, which alembic and the tests need """

from app.models.activity import Activity
from app.models.base import Base
from app.models.budget import Budget, BudgetAlert
from app.models.expense import Expense, ExpenseShare, Settlement
from app.models.notification import Notification
from app.models.recurring import RecurringBill
from app.models.statement_import import ImportJob
from app.models.user import User
from app.models.wallet import Category, Invite, Membership, Wallet

__all__ = ["Activity", "Base", "Budget", "BudgetAlert", "Category", "Expense", "ExpenseShare", "ImportJob",
           "Invite", "Membership", "Notification", "RecurringBill", "Settlement", "User", "Wallet"]
