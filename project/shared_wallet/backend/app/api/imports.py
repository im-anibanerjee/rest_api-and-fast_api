from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, UploadFile, status

from app.config import settings
from app.core.deps import DB, Access, Today
from app.schemas.misc import ImportOut
from app.services.imports import ImportService, run_import

router = APIRouter(prefix="/wallets/{wallet_id}/imports", tags=["imports"])


def get_service(db: DB) -> ImportService:
    """ one service per request """
    return ImportService(db)


Service = Annotated[ImportService, Depends(get_service)]


@router.get("", response_model=list[ImportOut])
async def list_imports(access: Access, service: Service):
    """ past imports and their results """
    return await service.for_wallet(access)


@router.post("", response_model=ImportOut, status_code=status.HTTP_202_ACCEPTED)
async def upload_statement(file: UploadFile, access: Access, service: Service, background: BackgroundTasks, today: Today):
    """ saves the file and answers at once; the rows are processed after the response (fastapi doc 08 section 9) """
    # read one byte more than allowed, so a too-big file is caught without reading all of it
    content = await file.read(settings.max_import_bytes + 1)
    job = await service.start(access, file.filename or "statement", content)
    background.add_task(run_import, job.id, today)
    return job
