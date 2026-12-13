from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import DB, Access, Today
from app.schemas.expenses import BalancesOut, SettlementIn, SettlementOut
from app.services.balances import BalanceService

router = APIRouter(prefix="/wallets/{wallet_id}", tags=["balances"])


def get_service(db: DB) -> BalanceService:
    """ one service per request """
    return BalanceService(db)


Service = Annotated[BalanceService, Depends(get_service)]


@router.get("/balances", response_model=BalancesOut)
async def balances(access: Access, service: Service):
    """ balances and who should pay whom """
    return await service.balances(access)


@router.get("/settlements", response_model=list[SettlementOut])
async def settlements(access: Access, service: Service):
    """ recorded payments, newest first """
    return await service.settlements(access)


@router.post("/settlements", response_model=SettlementOut, status_code=status.HTTP_201_CREATED)
async def record_payment(data: SettlementIn, access: Access, service: Service, today: Today):
    """ record a payment made outside the app """
    return await service.record_payment(access, data, today)


@router.delete("/settlements/{settlement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_payment(settlement_id: int, access: Access, service: Service):
    """ soft delete a payment """
    await service.delete_payment(access, settlement_id)
