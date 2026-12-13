from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.deps import DB, Access, CurrentUser
from app.schemas.wallets import InviteCreate, InviteOut, MemberOut, OwnershipTransfer, RoleChange
from app.services.members import InviteService, MemberService

router = APIRouter(tags=["members"])


def get_members(db: DB) -> MemberService:
    """ one service per request """
    return MemberService(db)


def get_invites(db: DB) -> InviteService:
    """ one service per request """
    return InviteService(db)


Members = Annotated[MemberService, Depends(get_members)]
Invites = Annotated[InviteService, Depends(get_invites)]


@router.get("/wallets/{wallet_id}/members", response_model=list[MemberOut])
async def list_members(access: Access, service: Members):
    """ everyone with their role and balance """
    return await service.list_members(access)


@router.patch("/wallets/{wallet_id}/members/{user_id}", response_model=MemberOut)
async def change_role(user_id: int, data: RoleChange, access: Access, service: Members):
    """ member <-> viewer (owner) """
    return await service.change_role(access, user_id, data.role)


@router.delete("/wallets/{wallet_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(user_id: int, access: Access, service: Members):
    """ take someone out at a zero balance (owner) """
    await service.remove(access, user_id)


@router.post("/wallets/{wallet_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
async def leave(access: Access, service: Members):
    """ leave at a zero balance (not the owner) """
    await service.leave(access)


@router.post("/wallets/{wallet_id}/transfer-ownership", status_code=status.HTTP_204_NO_CONTENT)
async def transfer_ownership(data: OwnershipTransfer, access: Access, service: Members):
    """ hand the owner role to a member (owner) """
    await service.transfer_ownership(access, data.user_id)


@router.post("/wallets/{wallet_id}/invites", response_model=InviteOut, status_code=status.HTTP_201_CREATED)
async def invite(data: InviteCreate, access: Access, service: Invites):
    """ invite a username (owner) """
    return await service.create(access, data)


@router.get("/wallets/{wallet_id}/invites", response_model=list[InviteOut])
async def wallet_invites(access: Access, service: Invites):
    """ the wallet's pending invites """
    return await service.for_wallet(access)


@router.delete("/wallets/{wallet_id}/invites/{invite_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_invite(invite_id: int, access: Access, service: Invites):
    """ take back a pending invite (owner) """
    await service.cancel(access, invite_id)


@router.get("/invites", response_model=list[InviteOut])
async def my_invites(user: CurrentUser, service: Invites):
    """ invites waiting for my answer """
    return await service.mine(user)


@router.post("/invites/{invite_id}/accept", status_code=status.HTTP_204_NO_CONTENT)
async def accept_invite(invite_id: int, user: CurrentUser, service: Invites):
    """ join the wallet """
    await service.accept(user, invite_id)


@router.post("/invites/{invite_id}/decline", status_code=status.HTTP_204_NO_CONTENT)
async def decline_invite(invite_id: int, user: CurrentUser, service: Invites):
    """ say no """
    await service.decline(user, invite_id)
