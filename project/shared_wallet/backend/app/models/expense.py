from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, CreatedAtMixin


class Expense(CreatedAtMixin, Base):
    """ one thing someone paid for; amounts are whole paise """

    __tablename__ = "expenses"
    # a recurring bill can add only one expense per due date, even if the job runs twice
    __table_args__ = (UniqueConstraint("recurring_bill_id", "occurrence_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
    description: Mapped[str] = mapped_column(String(100))
    amount_paise: Mapped[int] = mapped_column(BigInteger)
    expense_date: Mapped[date] = mapped_column(Date, index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    paid_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    split_type: Mapped[str] = mapped_column(String(10))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    recurring_bill_id: Mapped[int | None] = mapped_column(ForeignKey("recurring_bills.id"))
    occurrence_date: Mapped[date | None] = mapped_column(Date)
    import_id: Mapped[int | None] = mapped_column(ForeignKey("import_jobs.id"))
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    # sqlalchemy adds "where version = n" to every update, so two people saving at once cannot both win
    version: Mapped[int] = mapped_column(Integer, default=1)
    __mapper_args__ = {"version_id_col": version}

    shares: Mapped[list["ExpenseShare"]] = relationship(cascade="all, delete-orphan", lazy="selectin", order_by="ExpenseShare.id")


class ExpenseShare(Base):
    """ one person's part of one expense; value is what was typed (paise or basis points), share_paise is the result """

    __tablename__ = "expense_shares"

    id: Mapped[int] = mapped_column(primary_key=True)
    expense_id: Mapped[int] = mapped_column(ForeignKey("expenses.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    value: Mapped[int] = mapped_column(BigInteger, default=0)
    share_paise: Mapped[int] = mapped_column(BigInteger)


class Settlement(CreatedAtMixin, Base):
    """ "from_user paid to_user back" - recorded only, no real money moves """

    __tablename__ = "settlements"

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
    from_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    to_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    amount_paise: Mapped[int] = mapped_column(BigInteger)
    settled_on: Mapped[date] = mapped_column(Date)
    note: Mapped[str] = mapped_column(String(100), default="")
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)
