from datetime import date

from sqlalchemy import JSON, BigInteger, Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin


class RecurringBill(CreatedAtMixin, Base):
    """ an expense the scheduled job adds by itself on every due date """

    __tablename__ = "recurring_bills"

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
    description: Mapped[str] = mapped_column(String(100))
    amount_paise: Mapped[int] = mapped_column(BigInteger)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    paid_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    split_type: Mapped[str] = mapped_column(String(10))
    # the split to copy every time, as [{"user_id": 1, "value": 0}, ...]
    split: Mapped[list[dict]] = mapped_column(JSON)
    frequency: Mapped[str] = mapped_column(String(10))
    day: Mapped[int] = mapped_column(Integer)
    next_due_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(10), default="active")
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
