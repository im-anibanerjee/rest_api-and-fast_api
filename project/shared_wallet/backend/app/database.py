from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings

# tests open a new event loop per test, so they must not reuse pooled connections (fastapi doc 10 section 6)
_engine_kwargs = {"poolclass": NullPool} if settings.testing else {}
engine = create_async_engine(settings.database_url, **_engine_kwargs)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """ one database session per request, closed after the response """
    async with SessionLocal() as session:
        yield session
