from enum import StrEnum


class Role(StrEnum):
    """ a person's role inside one wallet """

    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"


def can_handle_money(role: Role) -> bool:
    """ only owners and members can pay, owe or be owed; viewers only look """
    return role in (Role.OWNER, Role.MEMBER)
