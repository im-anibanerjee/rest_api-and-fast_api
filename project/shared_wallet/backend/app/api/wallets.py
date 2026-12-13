from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import DB, Access, CurrentUser, Today
from app.schemas.budgets import DashboardOut
from app.schemas.wallets import ArchiveIn, WalletCard, WalletCreate, WalletOut, WalletUpdate
from app.services.wallets import WalletService, wallet_out

router = APIRouter(prefix="/wallets", tags=["wallets"])


def get_service(db: DB) -> WalletService:
    """ one service per request, sharing the request's session """
    return WalletService(db)


Service = Annotated[WalletService, Depends(get_service)]


@router.get("", response_model=list[WalletCard])
async def my_wallets(user: CurrentUser, service: Service):
    """ the my-wallets screen """
    return await service.mine(user)


@router.post("", response_model=WalletOut, status_code=status.HTTP_201_CREATED)
async def create_wallet(data: WalletCreate, user: CurrentUser, service: Service):
    """ a new wallet, owned by the caller """
    return await service.create(user, data)


@router.get("/{wallet_id}", response_model=WalletOut)
async def get_wallet(access: Access):
    """ one wallet; 404 if you're not in it """
    return wallet_out(access.wallet, access.role)


@router.patch("/{wallet_id}", response_model=WalletOut)
async def update_wallet(data: WalletUpdate, access: Access, service: Service):
    """ rename or re-describe (owner) """
    return await service.update(access, data)


@router.put("/{wallet_id}/archive", response_model=WalletOut)
async def archive_wallet(data: ArchiveIn, access: Access, service: Service):
    """ archive or reopen (owner) """
    return await service.set_archived(access, data)


@router.get("/{wallet_id}/dashboard", response_model=DashboardOut)
async def dashboard(access: Access, service: Service, today: Today):
    """ everything the dashboard shows """
    return await service.dashboard(access, today)
