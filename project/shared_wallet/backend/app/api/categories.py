from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import DB, Access
from app.schemas.wallets import CategoryCreate, CategoryOut, CategoryUpdate
from app.services.categories import CategoryService

router = APIRouter(prefix="/wallets/{wallet_id}/categories", tags=["categories"])


def get_service(db: DB) -> CategoryService:
    """ one service per request """
    return CategoryService(db)


Service = Annotated[CategoryService, Depends(get_service)]


@router.get("", response_model=list[CategoryOut])
async def list_categories(access: Access, service: Service):
    """ all categories, hidden ones too """
    return await service.for_wallet(access)


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def add_category(data: CategoryCreate, access: Access, service: Service):
    """ a new category (owner) """
    return await service.create(access, data)


@router.patch("/{category_id}", response_model=CategoryOut)
async def update_category(category_id: int, data: CategoryUpdate, access: Access, service: Service):
    """ rename, hide or unhide (owner) """
    return await service.update(access, category_id, data)
