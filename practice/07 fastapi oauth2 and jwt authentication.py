import datetime
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass

import bcrypt
import jwt
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Float, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# the doc 07 app in one file: models, security, domain, repository, service, dependencies, auth and accounts routers

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


# models.py
class Base(DeclarativeBase):
    pass


class AccountModel(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(100))


# security.py
SECRET_KEY = "demo-secret-key-do-not-use-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.timezone.utc) + (expires_delta or datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])


# domain, repository, service (same as doc 06)
@dataclass
class Account:
    id: int
    holder: str
    balance: float


class AccountRepository(ABC):
    @abstractmethod
    async def get(self, account_id: int) -> Account | None: ...

    @abstractmethod
    async def list(self, skip: int, limit: int) -> list[Account]: ...

    @abstractmethod
    async def add(self, holder: str, balance: float) -> Account: ...

    @abstractmethod
    async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...


class SqlAlchemyAccountRepository(AccountRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, row: AccountModel) -> Account:
        return Account(id=row.id, holder=row.holder, balance=row.balance)

    async def get(self, account_id: int) -> Account | None:
        row = await self._session.get(AccountModel, account_id)
        return self._to_domain(row) if row is not None else None

    async def list(self, skip: int, limit: int) -> list[Account]:
        result = await self._session.execute(select(AccountModel).order_by(AccountModel.id).offset(skip).limit(limit))
        return [self._to_domain(row) for row in result.scalars().all()]

    async def add(self, holder: str, balance: float) -> Account:
        row = AccountModel(holder=holder, balance=balance)
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return self._to_domain(row)

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        row = await self._session.get(AccountModel, account_id)
        if row is None:
            return None
        row.balance = new_balance
        await self._session.commit()
        await self._session.refresh(row)
        return self._to_domain(row)


class AccountService:
    def __init__(self, repo: AccountRepository):
        self._repo = repo

    async def get_account(self, account_id: int) -> Account | None:
        return await self._repo.get(account_id)

    async def list_accounts(self, skip: int, limit: int) -> list[Account]:
        return await self._repo.list(skip, limit)

    async def create_account(self, holder: str, balance: float) -> Account:
        return await self._repo.add(holder, balance)

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        return await self._repo.update_balance(account_id, new_balance)


# dependencies.py
class Pagination:
    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


def get_account_service(db: AsyncSession = Depends(get_db)) -> AccountService:
    return AccountService(SqlAlchemyAccountRepository(db))


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    credentials_error = HTTPException(status_code=401, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired", headers={"WWW-Authenticate": "Bearer"})
    except jwt.InvalidTokenError:
        raise credentials_error
    username = payload.get("sub")
    if username is None:
        raise credentials_error
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_error
    return user


# routers/auth.py
router_auth = APIRouter(tags=["auth"])


class RegisterIn(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router_auth.post("/register", status_code=201)
async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.username == body.username))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=400, detail="Username already taken")
    user = User(username=body.username, hashed_password=hash_password(body.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {"id": user.id, "username": user.username}


@router_auth.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()
    if user is None or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return Token(access_token=create_access_token(data={"sub": user.username}))


#1. Add a /me route.
class MeOut(BaseModel):
    id: int
    username: str


@router_auth.get("/me", response_model=MeOut)
async def read_me(current_user: User = Depends(get_current_user)):
    '''
    get_current_user already loaded the user from the token
    the route only hands back two of its fields, never the password hash
    '''
    return MeOut(id=current_user.id, username=current_user.username)
'''
GET /me, protected by Depends(get_current_user)
get_current_user decodes the token, finds the user in the database, and hands the User row to the route
MeOut has only id and username, so the hashed password can never leave through this route
first made a user and logged in, to get a token:

try_it_out 1 (register):
    edit_value:
    {
        "username": "ani",
        "password": "anipassword1"
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/register' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "username": "ani",
                "password": "anipassword1"
            }'

    request url: http://127.0.0.1:8000/register
    response body (201):
    {
        "id": 1,
        "username": "ani"
    }

try_it_out 2 (log in):
    username: ani
    password: anipassword1   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/token' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/x-www-form-urlencoded' \
        -d 'username=ani&password=anipassword1'

    request url: http://127.0.0.1:8000/token
    response body (200):
    {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTcxNjk5NTV9.84FAsaYbAeTcjdJprqHsIcjewkVubLMu_ebmc0DKBoo",
        "token_type": "bearer"
    }

(in the curl lines below the long token is written as <the token from try_it_out 2>, swagger puts the whole token there)

try_it_out 3 (with the token):
    Authorization: Bearer <the token from try_it_out 2>   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/me' \
        -H 'accept: application/json' \
        -H 'Authorization: Bearer <the token from try_it_out 2>'

    request url: http://127.0.0.1:8000/me
    response body (200):
    {
        "id": 1,
        "username": "ani"
    }

try_it_out 4 (no token):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/me' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/me
    response body (401; Error: Unauthorized):
    {
        "detail": "Not authenticated"
    }

with the token: 200 with the user's id and username
no token: 401 "Not authenticated", that one comes from OAuth2PasswordBearer itself, before get_current_user even runs its own checks
'''


#4. Add a route-level dependency instead of a per-route one.
# every route on this router now needs a valid token, none of them says Depends(get_current_user) itself
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"], dependencies=[Depends(get_current_user)])
'''
moved Depends(get_current_user) off the single routes and onto the router:
    router_accounts = APIRouter(prefix="/accounts", tags=["accounts"], dependencies=[Depends(get_current_user)])
and took current_user out of create_account and update_balance, they do not need it any more

try_it_out (no token) GET /accounts:
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts
    response body (401; Error: Unauthorized):
    {
        "detail": "Not authenticated"
    }

try_it_out (no token) GET /accounts/1:
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1
    response body (401; Error: Unauthorized):
    {
        "detail": "Not authenticated"
    }

try_it_out (no token) POST /accounts:
    edit_value:
    {
        "holder": "Nobody",
        "balance": 1
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "holder": "Nobody",
                "balance": 1
            }'

    request url: http://127.0.0.1:8000/accounts
    response body (401; Error: Unauthorized):
    {
        "detail": "Not authenticated"
    }

try_it_out (with token) GET /accounts:
    Authorization: Bearer <token>   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json' \
        -H 'Authorization: Bearer <a fresh token from /token>'

    request url: http://127.0.0.1:8000/accounts
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar",
            "balance": 5000.0
        },
        {
            "id": 2,
            "holder": "Priya Shah",
            "balance": 3200.0
        },
        {
            "id": 3,
            "holder": "Anjali Mehta",
            "balance": 12500.0
        }
    ]

now every route under /accounts answers 401 without a token, the GETs too, and works with one
same idea as transfers.router with verify_api_key, one line protects the whole router
the difference: with dependencies=[...] the route can not get the User object; if a route needs to know who is calling, it still adds current_user: User = Depends(get_current_user) (fastapi runs it only once per request, doc 03 section 8)
'''


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router_accounts.get("", response_model=list[AccountOut])
async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
    return await service.list_accounts(pagination.skip, pagination.limit)


@router_accounts.get("/{account_id}", response_model=AccountOut)
async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
    account = await service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


@router_accounts.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, service: AccountService = Depends(get_account_service)):
    return await service.create_account(account_in.holder, account_in.balance)


#2. Protect PATCH /accounts/{id}/balance the same way create_account is protected.
@router_accounts.patch("/{account_id}/balance", response_model=AccountOut)
async def update_balance(account_id: int, new_balance: float, service: AccountService = Depends(get_account_service)):
    account = await service.update_balance(account_id, new_balance)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
'''
in the first version (before Q4) the patch route got the same extra parameter create_account had:
    async def update_balance(account_id: int, new_balance: float, service: AccountService = Depends(get_account_service), current_user: User = Depends(get_current_user)):
the route never uses current_user, the parameter is there only so fastapi runs get_current_user first
(the code above shows the final version, after Q4 moved the check onto the whole router)

try_it_out 1 (with the token):
    Authorization: Bearer <the token>
    account_id: 2
    new_balance: 3200   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/2/balance?new_balance=3200' \
        -H 'accept: application/json' \
        -H 'Authorization: Bearer <the token from try_it_out 2>'

    request url: http://127.0.0.1:8000/accounts/2/balance?new_balance=3200
    response body (200):
    {
        "id": 2,
        "holder": "Priya Shah",
        "balance": 3200.0
    }

try_it_out 2 (no token):
    account_id: 2
    new_balance: 0   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/2/balance?new_balance=0' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/2/balance?new_balance=0
    response body (401; Error: Unauthorized):
    {
        "detail": "Not authenticated"
    }

try_it_out 3 (GET, no token, still open in this version):
    account_id: 2   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/2' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/2
    response body (200):
    {
        "id": 2,
        "holder": "Priya Shah",
        "balance": 3200.0
    }

valid token: the balance changed to 3200; no token: 401 and nothing changed
the GET was still open in this version, only create and patch were protected, that is what Q4 changes
'''


#3. Reproduce the expired-token proof yourself with a different expiry window.
'''
made a token by hand with create_access_token and expires_delta of 2 seconds, used it right away, waited 2.5 seconds, used it again

    """
    q3: a token that lives 2 seconds, used before and after it runs out
    """
    import datetime
    import importlib
    import time

    from fastapi.testclient import TestClient

    m = importlib.import_module("07 fastapi oauth2 and jwt authentication")

    token = m.create_access_token({"sub": "ani"}, expires_delta=datetime.timedelta(seconds=2))
    print("token made at", datetime.datetime.now(datetime.timezone.utc).strftime("%H:%M:%S.%f")[:-3], "expires at", datetime.datetime.fromtimestamp(m.decode_access_token(token)["exp"], datetime.timezone.utc).strftime("%H:%M:%S"))

    with TestClient(m.app) as client:
        start = time.perf_counter()
        r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
        print(f"t={time.perf_counter() - start:.2f}s  GET /me -> {r.status_code} {r.json()}")
        time.sleep(2.5)
        r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
        print(f"t={time.perf_counter() - start:.2f}s  GET /me -> {r.status_code} {r.json()}  www-authenticate: {r.headers.get('www-authenticate')}")

    output:
        token made at 13:22:52.945 expires at 13:22:54
        t=0.02s  GET /me -> 200 {'id': 1, 'username': 'ani'}
        t=2.52s  GET /me -> 401 {'detail': 'Token has expired'}  www-authenticate: Bearer

first call at 0.02s: 200, second call at 2.52s: 401 "Token has expired"
the expiry is stored in the token as whole seconds (exp), that is why it prints 13:22:54 and not the exact .945
nobody had to delete the token anywhere, the server only compares exp with the clock on every request
the message is the special one from the jwt.ExpiredSignatureError branch in get_current_user, not the general "Could not validate credentials"
'''


#5. Prove a tampered signature is rejected distinctly from a malformed token.
'''
    """
    q5: a real token, the same token with one signature character changed, and garbage
    """
    import importlib

    import jwt
    from fastapi.testclient import TestClient

    m = importlib.import_module("07 fastapi oauth2 and jwt authentication")

    good = m.create_access_token({"sub": "ani"})
    header, payload, signature = good.split(".")
    flipped = "A" if signature[5] != "A" else "B"
    tampered = f"{header}.{payload}.{signature[:5]}{flipped}{signature[6:]}"
    garbage = "this-is-not-a-jwt"
    print("signature before:", signature)
    print("signature after: ", tampered.split(".")[2], f"(character 6 changed from {signature[5]!r} to {flipped!r})")

    print("\nwhat the app answers:")
    with TestClient(m.app) as client:
        for label, token in (("real token", good), ("tampered signature", tampered), ("garbage", garbage)):
            r = client.get("/me", headers={"Authorization": f"Bearer {token}"})
            print(f"   {label:<20} -> {r.status_code} {r.json()}")

    print("\nwhat pyjwt itself raises, before the app's except turns both into the same answer:")
    for label, token in (("tampered signature", tampered), ("garbage", garbage)):
        try:
            m.decode_access_token(token)
        except jwt.InvalidTokenError as exc:
            chain = [c.__name__ for c in type(exc).__mro__ if c.__name__.endswith("Error") and c.__module__.startswith("jwt")]
            print(f"   {label:<20} -> {type(exc).__name__}: {exc}")
            print(f"   {'':<20}    is a kind of: {' -> '.join(chain)}")

    output:
        signature before: 3L0OGfDBx4L2tBDGfIX53nVlx2y17yjnov3gwBiQRHQ
        signature after:  3L0OGADBx4L2tBDGfIX53nVlx2y17yjnov3gwBiQRHQ (character 6 changed from 'f' to 'A')

        what the app answers:
           real token           -> 200 {'id': 1, 'username': 'ani'}
           tampered signature   -> 401 {'detail': 'Could not validate credentials'}
           garbage              -> 401 {'detail': 'Could not validate credentials'}

        what pyjwt itself raises, before the app's except turns both into the same answer:
           tampered signature   -> InvalidSignatureError: Signature verification failed
                                   is a kind of: InvalidSignatureError -> DecodeError -> InvalidTokenError -> PyJWTError
           garbage              -> DecodeError: Not enough segments
                                   is a kind of: DecodeError -> InvalidTokenError -> PyJWTError

one changed character in the signature is enough: 401 "Could not validate credentials", same answer as the garbage string
why pyjwt can still tell them apart:
    the garbage string does not even have the shape of a jwt (three base64 parts with two dots), so pyjwt stops at reading it: DecodeError "Not enough segments"
    the tampered token has the right shape, header and payload read fine, then pyjwt signs header.payload again with the secret key and the result does not match the signature: InvalidSignatureError
    so one fails at "can i read this", the other at "did our server sign this"
why the app still gives one answer for both:
    InvalidSignatureError is a kind of DecodeError, and both are kinds of InvalidTokenError, the except jwt.InvalidTokenError in get_current_user catches the whole family
    for the client it does not matter which one, the token is no good either way, and telling an attacker which check failed would only help them
    the only one the app treats differently is ExpiredSignatureError, because "log in again" is useful to an honest user
'''


# main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    added so this one file runs on its own: makes the tables if they are missing
    '''
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Demo Accounts API - oauth2 and jwt", lifespan=lifespan)
app.include_router(router_auth)
app.include_router(router_accounts)

'''
to run the code and try the execution:
   needs postgres with the fastapi_layers database (the tables are created on startup if missing)
   PS D:\interview prep\fast_api\practice> uvicorn "07 fastapi oauth2 and jwt authentication:app" --reload

   open http://127.0.0.1:8000/docs -> SwaggerUI, use the Authorize button with the user from /register to get the token into every request

   q3_expiry.py and q5_tamper.py are the scripts in Q3 and Q5, saved as their own files, they need no server (they need the user ani from Q1 in the database)

   the outputs above were captured by sending the same curl commands swagger shows, to a real running uvicorn
'''
