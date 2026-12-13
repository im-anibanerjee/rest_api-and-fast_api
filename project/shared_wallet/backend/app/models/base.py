from datetime import datetime

from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# gives every index and constraint a predictable name, so later migrations can find them by name
NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """ parent of every table; Base.metadata is what alembic reads """

    metadata = MetaData(naming_convention=NAMING)


class CreatedAtMixin:
    """ adds a created_at column that the database fills in itself """

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
