from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import Schema


class RegisterIn(BaseModel):
    """ the register form """

    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,30}$")
    display_name: str = Field(min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserOut(Schema):
    """ a user as the api shows it; never the password hash """

    id: int
    username: str
    display_name: str
    email: str


class TokenOut(BaseModel):
    """ the answer to a correct log in (fastapi doc 07) """

    access_token: str
    token_type: str = "bearer"


class ProfileUpdate(BaseModel):
    """ the profile form """

    display_name: str = Field(min_length=1, max_length=50)


class PasswordChange(BaseModel):
    """ the change-password form; the old password must be typed again """

    old_password: str
    new_password: str = Field(min_length=8, max_length=72)
