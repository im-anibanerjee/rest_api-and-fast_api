from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.config import settings
from app.core.errors import NotAuthenticated


def hash_password(password: str) -> str:
    """ turns a password into a bcrypt hash; the password itself is never stored """
    # bcrypt is slow on purpose; tests use the cheapest setting so the suite stays fast
    rounds = 4 if settings.testing else 12
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds)).decode()


def verify_password(password: str, hashed: str) -> bool:
    """ true if the typed password matches the stored hash """
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_access_token(user_id: int) -> str:
    """ a signed jwt holding the user id ("sub") and an expiry time ("exp") """
    expires = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires}, settings.secret_key, algorithm=settings.algorithm)


def read_access_token(token: str) -> int:
    """ checks the signature and expiry, then returns the user id inside the token """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.ExpiredSignatureError:
        raise NotAuthenticated("Token has expired")
    except jwt.InvalidTokenError:
        raise NotAuthenticated("Could not validate credentials")
    return int(payload["sub"])
