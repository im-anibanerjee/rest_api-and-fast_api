from app.core.deps import WalletAccess
from app.core.errors import Conflict, NotFound
from app.models import Category
from app.repositories.categories import CategoryRepository
from app.schemas.wallets import CategoryCreate, CategoryOut, CategoryUpdate
from app.services.base import BaseService, ensure_open, require_owner


class CategoryService(BaseService):
    """ adding, renaming and hiding categories """

    def __init__(self, db):
        super().__init__(db)
        self.categories = CategoryRepository(db)

    async def for_wallet(self, access: WalletAccess) -> list[CategoryOut]:
        """ all categories; the screen greys out hidden ones """
        return [CategoryOut.model_validate(c) for c in await self.categories.for_wallet(access.wallet.id)]

    async def _require_free_name(self, wallet_id: int, name: str, except_id: int | None = None) -> None:
        """ names are unique inside a wallet, ignoring case """
        existing = await self.categories.get_by_name(wallet_id, name)
        if existing and existing.id != except_id:
            raise Conflict(f"A category named {existing.name!r} already exists")

    async def create(self, access: WalletAccess, data: CategoryCreate) -> CategoryOut:
        """ the owner adds a category """
        require_owner(access, "add categories")
        ensure_open(access)
        await self._require_free_name(access.wallet.id, data.name)
        category = Category(wallet_id=access.wallet.id, name=data.name.strip())
        self.categories.add(category)
        await self.db.flush()
        self.record(access.wallet.id, access.user.id, "category.added", "category", category.id,
                    f"{access.user.display_name} added the category {category.name}")
        self.broadcast(access.wallet.id, {"type": "categories_changed"})
        await self.commit()
        return CategoryOut.model_validate(category)

    async def update(self, access: WalletAccess, category_id: int, data: CategoryUpdate) -> CategoryOut:
        """ the owner renames, hides or unhides a category; old expenses keep it either way """
        require_owner(access, "change categories")
        ensure_open(access)
        category = await self.categories.get(access.wallet.id, category_id)
        if category is None:
            raise NotFound("Category not found")
        changes = {}
        if data.name is not None and data.name.strip() != category.name:
            await self._require_free_name(access.wallet.id, data.name, except_id=category.id)
            changes["name"] = [category.name, data.name.strip()]
            category.name = data.name.strip()
        if data.hidden is not None and data.hidden != category.hidden:
            changes["hidden"] = [category.hidden, data.hidden]
            category.hidden = data.hidden
        if changes:
            self.record(access.wallet.id, access.user.id, "category.edited", "category", category.id,
                        f"{access.user.display_name} changed the category {category.name}", changes)
            self.broadcast(access.wallet.id, {"type": "categories_changed"})
            await self.commit()
        return CategoryOut.model_validate(category)
