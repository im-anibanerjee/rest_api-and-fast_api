from app.core.errors import Conflict, NotAuthenticated, RuleBroken
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.repositories.users import UserRepository
from app.schemas.auth import PasswordChange, ProfileUpdate, RegisterIn
from app.services.base import BaseService

# checked when the username doesn't exist, so a wrong username takes as long as a wrong password
_DUMMY_HASH = hash_password("not-a-real-password")


class AuthService(BaseService):
    """ register, log in, profile and password """

    def __init__(self, db):
        super().__init__(db)
        self.users = UserRepository(db)

    async def register(self, data: RegisterIn) -> User:
        """ creates an account; usernames and emails are unique, ignoring case """
        if await self.users.get_by_username(data.username):
            raise Conflict("That username is already taken")
        if await self.users.get_by_email(data.email):
            raise Conflict("That email is already registered")
        user = User(username=data.username, display_name=data.display_name.strip(), email=data.email.lower(),
                    hashed_password=hash_password(data.password))
        self.users.add(user)
        await self.commit()
        return user

    async def login(self, username: str, password: str) -> str:
        """ a token for a right username and password; one message for every kind of wrong """
        user = await self.users.get_by_username(username)
        if not verify_password(password, user.hashed_password if user else _DUMMY_HASH) or user is None:
            raise NotAuthenticated("Incorrect username or password")
        return create_access_token(user.id)

    async def update_profile(self, user: User, data: ProfileUpdate) -> User:
        """ changes the display name """
        user.display_name = data.display_name.strip()
        await self.commit()
        return user

    async def change_password(self, user: User, data: PasswordChange) -> None:
        """ the old password must be right before the new one is saved """
        if not verify_password(data.old_password, user.hashed_password):
            raise RuleBroken("The old password is incorrect")
        user.hashed_password = hash_password(data.new_password)
        await self.commit()
