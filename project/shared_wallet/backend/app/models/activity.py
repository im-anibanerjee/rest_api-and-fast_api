from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin


class Activity(CreatedAtMixin, Base):
    """ one line of a wallet's permanent history; rows are only ever added, never changed """

    __tablename__ = "activity"

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
    # empty when the app itself did it (a recurring bill, for example)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(40))
    entity_type: Mapped[str] = mapped_column(String(20))
    entity_id: Mapped[int | None] = mapped_column(Integer)
    summary: Mapped[str] = mapped_column(String(300))
    # for edits: {"amount": ["900.00", "950.00"]}
    changes: Mapped[dict] = mapped_column(JSON, default=dict)
