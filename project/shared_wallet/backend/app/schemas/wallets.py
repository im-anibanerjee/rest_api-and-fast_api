from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import Schema


class WalletCreate(BaseModel):
    """ the new-wallet form """

    name: str = Field(min_length=1, max_length=50)
    description: str = Field(default="", max_length=200)


class WalletUpdate(BaseModel):
    """ rename a wallet or change its description; leave a field out to keep it """

    name: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=200)


class ArchiveIn(BaseModel):
    """ true archives the wallet, false opens it again """

    archived: bool


class WalletOut(Schema):
    """ one wallet, plus the role of the person asking """

    id: int
    name: str
    description: str
    archived: bool
    created_at: datetime
    my_role: str


class WalletCard(WalletOut):
    """ one card on the my-wallets screen """

    my_balance_paise: int
    member_count: int


class MemberOut(Schema):
    """ one row on the members screen """

    user_id: int
    username: str
    display_name: str
    role: str
    balance_paise: int


class RoleChange(BaseModel):
    """ the owner switches someone between member and viewer """

    role: Literal["member", "viewer"]


class OwnershipTransfer(BaseModel):
    """ who becomes the new owner """

    user_id: int


class InviteCreate(BaseModel):
    """ the invite form: a username and the role they'll get """

    username: str
    role: Literal["member", "viewer"]


class InviteOut(Schema):
    """ one invite, with names filled in for the screen """

    id: int
    wallet_id: int
    wallet_name: str
    user_id: int
    username: str
    invited_by_name: str
    role: str
    status: str
    created_at: datetime


class CategoryCreate(BaseModel):
    """ a new category name """

    name: str = Field(min_length=1, max_length=30)


class CategoryUpdate(BaseModel):
    """ rename, hide or unhide a category """

    name: str | None = Field(default=None, min_length=1, max_length=30)
    hidden: bool | None = None


class CategoryOut(Schema):
    """ one category """

    id: int
    name: str
    hidden: bool
