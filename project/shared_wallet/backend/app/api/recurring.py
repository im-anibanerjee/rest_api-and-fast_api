from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import DB, Access, Today
from app.schemas.recurring import RecurringIn, RecurringOut, RecurringStatus
from app.services.recurring import RecurringService

router = APIRouter(prefix="/wallets/{wallet_id}/recurring", tags=["recurring"])


def get_service(db: DB) -> RecurringService:
    """ one service per request """
    return RecurringService(db)


Service = Annotated[RecurringService, Depends(get_service)]


@router.get("", response_model=list[RecurringOut])
async def list_bills(access: Access, service: Service):
    """ every recurring bill """
    return await service.for_wallet(access)


@router.post("", response_model=RecurringOut, status_code=status.HTTP_201_CREATED)
async def add_bill(data: RecurringIn, access: Access, service: Service, today: Today):
    """ a new recurring bill (owner) """
    return await service.create(access, data, today)


@router.put("/{bill_id}", response_model=RecurringOut)
async def edit_bill(bill_id: int, data: RecurringIn, access: Access, service: Service, today: Today):
    """ change a bill from its next due date on (owner) """
    return await service.update(access, bill_id, data, today)


@router.patch("/{bill_id}/status", response_model=RecurringOut)
async def set_bill_status(bill_id: int, data: RecurringStatus, access: Access, service: Service, today: Today):
    """ pause, resume or stop (owner) """
    return await service.set_status(access, bill_id, data.status, today)
