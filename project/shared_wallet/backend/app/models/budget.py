from sqlalchemy import BigInteger, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin


class Budget(CreatedAtMixin, Base):
    """ a monthly limit for one category of one wallet """

    __tablename__ = "budgets"
    __table_args__ = (UniqueConstraint("wallet_id", "category_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    limit_paise: Mapped[int] = mapped_column(BigInteger)


class BudgetAlert(CreatedAtMixin, Base):
    """ remembers that an alert was sent, so each level fires only once per category per month """

    __tablename__ = "budget_alerts"
    __table_args__ = (UniqueConstraint("wallet_id", "category_id", "month", "level"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    month: Mapped[str] = mapped_column(String(7))
    level: Mapped[int] = mapped_column(Integer)
