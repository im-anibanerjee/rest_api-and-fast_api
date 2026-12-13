from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import DB, CurrentUser
from app.schemas.auth import PasswordChange, ProfileUpdate, RegisterIn, TokenOut, UserOut
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_service(db: DB) -> AuthService:
    """ one service per request, sharing the request's session """
    return AuthService(db)


Service = Annotated[AuthService, Depends(get_service)]


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterIn, service: Service):
    """ creates an account """
    return await service.register(data)


@router.post("/token", response_model=TokenOut)
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], service: Service):
    """ the oauth2 password flow: form fields username and password in, a jwt out (fastapi doc 07) """
    return TokenOut(access_token=await service.login(form.username, form.password))


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser):
    """ the logged-in user """
    return user


@router.patch("/me", response_model=UserOut)
async def update_me(data: ProfileUpdate, user: CurrentUser, service: Service):
    """ changes the display name """
    return await service.update_profile(user, data)


@router.post("/me/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(data: PasswordChange, user: CurrentUser, service: Service):
    """ changes the password after checking the old one """
    await service.change_password(user, data)
