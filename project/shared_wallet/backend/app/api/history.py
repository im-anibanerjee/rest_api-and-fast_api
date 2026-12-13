from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.deps import DB, Access, CurrentUser
from app.schemas.common import Page
from app.schemas.misc import ActivityOut, MonthlyReport, NotificationsOut
from app.services.history import ActivityService, NotificationService
from app.services.reports import ReportService

router = APIRouter(tags=["history"])


def get_activity(db: DB) -> ActivityService:
    """ one service per request """
    return ActivityService(db)


def get_notifications(db: DB) -> NotificationService:
    """ one service per request """
    return NotificationService(db)


def get_reports(db: DB) -> ReportService:
    """ one service per request """
    return ReportService(db)


@router.get("/wallets/{wallet_id}/activity", response_model=Page[ActivityOut])
async def activity(access: Access, service: Annotated[ActivityService, Depends(get_activity)],
                   actor_id: int | None = None, action: Annotated[str | None, Query(max_length=40)] = None,
                   page: Annotated[int, Query(ge=1)] = 1):
    """ the wallet's history, newest first, 30 per page """
    return await service.page(access, actor_id, action, page)


@router.get("/wallets/{wallet_id}/reports/monthly", response_model=MonthlyReport)
async def monthly_report(month: str, access: Access, service: Annotated[ReportService, Depends(get_reports)]):
    """ totals by category and by person for ?month=YYYY-MM """
    return await service.monthly(access, month)


@router.get("/notifications", response_model=NotificationsOut)
async def notifications(user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
    """ the bell's list """
    return await service.mine(user)


@router.post("/notifications/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
async def mark_read(notification_id: int, user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
    """ one notification read """
    await service.mark_read(user, notification_id)


@router.post("/notifications/read-all", status_code=status.HTTP_204_NO_CONTENT)
async def mark_all_read(user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
    """ all notifications read """
    await service.mark_all_read(user)
