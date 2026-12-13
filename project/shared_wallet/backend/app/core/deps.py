from dataclasses import dataclass
from datetime import date
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotAuthenticated, NotFound
from app.core.security import read_access_token
from app.database import get_db
from app.domain.roles import Role
from app.models import Membership, User, Wallet

# tells fastapi (and the /docs page) that the token comes from POST /auth/token
# auto_error=False: a missing token gives None here, and get_current_user raises our own error, so even this 401 has our json shape
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)

DB = Annotated[AsyncSession, Depends(get_db)]


async def get_current_user(db: DB, token: Annotated[str | None, Depends(oauth2_scheme)]) -> User:
    """ reads the bearer token and loads the user it belongs to """
    if token is None:
        raise NotAuthenticated("Not authenticated")
    user = await db.get(User, read_access_token(token))
    if user is None:
        raise NotAuthenticated("Could not validate credentials")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


@dataclass
class WalletAccess:
    """ everything a wallet route needs: the wallet, who is asking, and their role in it """

    wallet: Wallet
    user: User
    role: Role


async def load_wallet_access(db: AsyncSession, wallet_id: int, user: User) -> WalletAccess:
    """ 404 unless the user has a membership row in this wallet """
    role = await db.scalar(
        select(Membership.role).where(Membership.wallet_id == wallet_id, Membership.user_id == user.id)
    )
    wallet = await db.get(Wallet, wallet_id) if role else None
    if wallet is None:
        raise NotFound("Wallet not found")
    return WalletAccess(wallet=wallet, user=user, role=Role(role))


async def get_wallet_access(wallet_id: int, db: DB, user: CurrentUser) -> WalletAccess:
    """ dependency for every /wallets/{wallet_id}/... route """
    return await load_wallet_access(db, wallet_id, user)


Access = Annotated[WalletAccess, Depends(get_wallet_access)]


def get_today() -> date:
    """ today's date as a dependency, so tests can pretend it's any day (fastapi doc 10, dependency_overrides) """
    return date.today()


Today = Annotated[date, Depends(get_today)]
