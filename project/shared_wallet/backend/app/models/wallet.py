from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, CreatedAtMixin


class Wallet(CreatedAtMixin, Base):
    """ one group of people sharing money """

    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(200), default="")
    archived: Mapped[bool] = mapped_column(Boolean, default=False)


class Membership(CreatedAtMixin, Base):
    """ "this user is in this wallet with this role"; one row per person per wallet """

    __tablename__ = "memberships"
    __table_args__ = (UniqueConstraint("wallet_id", "user_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    role: Mapped[str] = mapped_column(String(10))


class Invite(CreatedAtMixin, Base):
    """ an invitation waiting for an answer: pending, accepted, declined or cancelled """

    __tablename__ = "invites"

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    invited_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    role: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(10), default="pending")


class Category(CreatedAtMixin, Base):
    """ a label for expenses inside one wallet, like groceries or rent """

    __tablename__ = "categories"
    __table_args__ = (UniqueConstraint("wallet_id", "name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
    name: Mapped[str] = mapped_column(String(30))
    hidden: Mapped[bool] = mapped_column(Boolean, default=False)
