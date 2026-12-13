import asyncio
import logging
from datetime import date

from app.database import SessionLocal

log = logging.getLogger("shared_wallet")


async def run_jobs_once(today: date | None = None) -> dict:
    """ one pass of the scheduled work: due recurring bills, then old notifications """
    # imported here because services import core; importing at the top would make a circle
    from app.services.history import NotificationService
    from app.services.recurring import RecurringService

    async with SessionLocal() as db:
        added = await RecurringService(db).run_due(today or date.today())
    async with SessionLocal() as db:
        removed = await NotificationService(db).cleanup()
    log.info("scheduled jobs: %s recurring expenses added, %s old notifications removed", added, removed)
    return {"recurring_added": added, "notifications_removed": removed}


async def scheduler_loop(interval_seconds: int) -> None:
    """ runs the jobs at start-up and then every interval; one failure doesn't stop the loop """
    while True:
        try:
            await run_jobs_once()
        except Exception:
            log.exception("scheduled jobs failed; trying again next time")
        await asyncio.sleep(interval_seconds)
