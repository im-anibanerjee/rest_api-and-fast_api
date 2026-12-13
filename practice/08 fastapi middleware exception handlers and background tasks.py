import datetime
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass

import bcrypt
import jwt
import time
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, Field, model_validator
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy import Float, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# the doc 08 app in one file: everything from doc 07, plus exceptions, middleware, the audit background task and the transfers router

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
VALID_API_KEY = "topsecret123"
AUDIT_LOG_PATH = "transfer_audit.log"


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
def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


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



# exceptions.py
class InsufficientFundsError(Exception):
    def __init__(self, account_id: int, requested: float, available: float):
        self.account_id = account_id
        self.requested = requested
        self.available = available
        super().__init__(f"Account {account_id} has {available}, cannot cover a transfer of {requested}")


#2. Add a second custom exception and handler.
MAX_TRANSFER = 10000.0


class TransferLimitExceededError(Exception):
    '''
    the rule: one transfer can move at most MAX_TRANSFER
    plain python, no fastapi inside, same as InsufficientFundsError
    '''

    def __init__(self, requested: float, limit: float):
        self.requested = requested
        self.limit = limit
        super().__init__(f"a single transfer can be at most {limit}, got {requested}")
'''
the rule: one transfer can move at most 10000 (MAX_TRANSFER)
TransferLimitExceededError is plain python like InsufficientFundsError, the route raises it, transfer_limit_handler at the bottom turns it into 422 json
the limit check runs before the balance check, so a huge transfer is refused for the limit even when the money is there

try_it_out 1 (over the limit):
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 3,
        "to_account_id": 1,
        "amount": 12000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 3,
                "to_account_id": 1,
                "amount": 12000
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (422; Error: Unprocessable Content):
    {
        "error": "transfer_limit_exceeded",
        "requested": 12000.0,
        "limit": 10000.0
    }

try_it_out 2 (under the limit):
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 3,
        "to_account_id": 1,
        "amount": 9000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 3,
                "to_account_id": 1,
                "amount": 9000
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (200):
    {
        "status": "ok",
        "transfer": {
            "from_account_id": 3,
            "to_account_id": 1,
            "amount": 9000.0
        }
    }

anjali has 12500, so she has the money for 12000, it was still refused: the limit rule came first
9000 is under the limit and she has it, so it went through
two exceptions, two handlers, each turns its own exception into its own json; the route only says raise
'''


# audit.py
def write_audit_log(from_account_id: int, to_account_id: int, amount: float) -> None:
    time.sleep(1)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(AUDIT_LOG_PATH, "a") as f:
        f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")


# middleware.py
class RequestTimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = str(uuid.uuid4())
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        print(f"[{request_id}] {request.method} {request.url.path} -> {response.status_code} ({duration_ms:.2f}ms)")
        return response


#3. Add a second piece of middleware that rejects any request whose User-Agent header is missing.
class RequireUserAgentMiddleware(BaseHTTPMiddleware):
    '''
    runs before routing: no user-agent means 400 straight away
    call_next is never called, so no route, no dependency, nothing else runs
    '''

    async def dispatch(self, request, call_next):
        if not request.headers.get("user-agent"):
            print(f"[user-agent check] {request.method} {request.url.path} -> 400, stopped before routing")
            return JSONResponse(status_code=400, content={"detail": "User-Agent header is required"})
        return await call_next(request)
'''
RequireUserAgentMiddleware: if the request has no User-Agent, answer 400 and never call call_next
curl sends a User-Agent by itself (curl/...), -A '' makes it send none; a browser and swagger always send one

try_it_out 1 (no User-Agent, everything else right):
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 3,
        "to_account_id": 1,
        "amount": 9000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 3,
                "to_account_id": 1,
                "amount": 9000
            }' \
        -A ''

    request url: http://127.0.0.1:8000/transfers
    response body (400; Error: Bad Request):
    {
        "detail": "User-Agent header is required"
    }

try_it_out 2 (no User-Agent and no API key):
    edit_value:
    {
        "from_account_id": 3,
        "to_account_id": 1,
        "amount": 9000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 3,
                "to_account_id": 1,
                "amount": 9000
            }' \
        -A ''

    request url: http://127.0.0.1:8000/transfers
    response body (400; Error: Bad Request):
    {
        "detail": "User-Agent header is required"
    }

try_it_out 3 (no User-Agent, a route that does not exist):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/no-such-route' \
        -H 'accept: application/json' \
        -A ''

    request url: http://127.0.0.1:8000/no-such-route
    response body (400; Error: Bad Request):
    {
        "detail": "User-Agent header is required"
    }

try_it_out 4 (with curl's normal User-Agent, no API key):
    edit_value:
    {
        "from_account_id": 3,
        "to_account_id": 1,
        "amount": 9000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 3,
                "to_account_id": 1,
                "amount": 9000
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (401; Error: Unauthorized):
    {
        "detail": "X-API-Key header is required"
    }

server log for these four requests:
    [user-agent check] POST /transfers -> 400, stopped before routing
    INFO:     127.0.0.1:33566 - "POST /transfers HTTP/1.1" 400 Bad Request
    [user-agent check] POST /transfers -> 400, stopped before routing
    INFO:     127.0.0.1:33580 - "POST /transfers HTTP/1.1" 400 Bad Request
    [user-agent check] GET /no-such-route -> 400, stopped before routing
    INFO:     127.0.0.1:33592 - "GET /no-such-route HTTP/1.1" 400 Bad Request
    [a47a1f44-4dc4-4afa-9a4a-619da0a43700] POST /transfers -> 401 (1.34ms)
    INFO:     127.0.0.1:33606 - "POST /transfers HTTP/1.1" 401 Unauthorized

proof it runs before fastapi's own routing and dependencies:
    2: no api key and no user-agent gives 400 from the middleware, not the 401 from verify_api_key, the dependency never ran
    3: a route that does not exist gives 400, not 404, routing never ran
    4: with a user-agent the request goes on, and now verify_api_key gives its 401
in the log, the three stopped requests have no [request-id] line from RequestTimingMiddleware either
that is because RequireUserAgentMiddleware was added last with add_middleware, and the last one added is the outermost, it runs first
'''


# routers/accounts.py
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"])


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



#4. Add a background task to account creation (POST /accounts).
ACCOUNT_AUDIT_LOG_PATH = "account_audit.log"


def write_account_audit_log(account_id: int, holder: str) -> None:
    '''
    same shape as write_audit_log: wait 1 second on purpose, then write one line
    '''
    time.sleep(1)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(ACCOUNT_AUDIT_LOG_PATH, "a") as f:
        f.write(f"{timestamp} account created id={account_id} holder={holder}\n")


@router_accounts.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, background_tasks: BackgroundTasks, service: AccountService = Depends(get_account_service), current_user: User = Depends(get_current_user)):
    account = await service.create_account(account_in.holder, account_in.balance)
    background_tasks.add_task(write_account_audit_log, account.id, account.holder)
    return account
'''
create_account now takes background_tasks: BackgroundTasks and adds write_account_audit_log after the account is saved
write_account_audit_log waits 1 second on purpose and then writes one line, same as the transfer audit
tested against the real running uvicorn with httpx, not TestClient:

    """
    q4: against the real running server: is account_audit.log written before or after the answer arrives?
    """
    import os
    import time

    import httpx

    LOG = "account_audit.log"
    with httpx.Client(base_url="http://127.0.0.1:8000") as client:
        client.post("/register", json={"username": "teller1", "password": "tellerpass1"})
        token = client.post("/token", data={"username": "teller1", "password": "tellerpass1"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        start = time.perf_counter()
        r = client.post("/accounts", json={"holder": "Background Bina", "balance": 100}, headers=headers)
        took = time.perf_counter() - start
        print(f"POST /accounts -> {r.status_code} {r.json()} in {took:.3f}s")
        print(f"right after the answer:  {LOG} exists? {os.path.exists(LOG)}")
        time.sleep(1.5)
        print(f"1.5 seconds later:       {LOG} exists? {os.path.exists(LOG)}")
        print("   ", open(LOG).read().strip())

    output:
        POST /accounts -> 201 {'id': 4, 'holder': 'Background Bina', 'balance': 100.0} in 0.011s
        right after the answer:  account_audit.log exists? False
        1.5 seconds later:       account_audit.log exists? True
            2026-12-13T13:24:48.796366+00:00 account created id=4 holder=Background Bina

the answer came back in 0.011s and at that moment the log file did not exist yet
1.5 seconds later it was there with the line: the task ran after the response was already sent
the server log says the same, the request took 8.44ms even though the audit takes a full second
'''


# routers/transfers.py
router_transfers = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float = Field(gt=0)

    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("from_account_id and to_account_id must be different")
        return self


#1. Reproduce the overdraft bug and the fix yourself, from scratch.
@router_transfers.post("")
async def create_transfer(transfer: TransferRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    from_acc = await db.get(AccountModel, transfer.from_account_id)
    to_acc = await db.get(AccountModel, transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")

    if transfer.amount > MAX_TRANSFER:
        raise TransferLimitExceededError(transfer.amount, MAX_TRANSFER)

    if from_acc.balance < transfer.amount:
        raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)

    from_acc.balance -= transfer.amount
    to_acc.balance += transfer.amount
    await db.commit()
    background_tasks.add_task(write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount)
    return {"status": "ok", "transfer": transfer.model_dump()}
'''
step 1: commented out the two lines of the check (a copy of this file with only that change):
    # if from_acc.balance < transfer.amount:
    #     raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
priya (account 2) has 3000, tried to send 4000

try_it_out 1 (check commented out):
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 2,
        "to_account_id": 1,
        "amount": 4000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 2,
                "to_account_id": 1,
                "amount": 4000
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (200):
    {
        "status": "ok",
        "transfer": {
            "from_account_id": 2,
            "to_account_id": 1,
            "amount": 4000.0
        }
    }

    id |    holder    | balance 
    ----+--------------+---------
      1 | Ravi Kumar   |    9000
      2 | Priya Shah   |   -1000
      3 | Anjali Mehta |   12500
    (3 rows)

the overdraft went through: priya is at -1000 and ravi got 4000 that did not exist, and the client was told "ok"

step 2: put the check back (the code above), reset the three accounts to 5000 / 3000 / 12500, same request:

try_it_out 2 (check restored):
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 2,
        "to_account_id": 1,
        "amount": 4000
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 2,
                "to_account_id": 1,
                "amount": 4000
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (422; Error: Unprocessable Content):
    {
        "error": "insufficient_funds",
        "account_id": 2,
        "requested": 4000.0,
        "available": 3000.0
    }

422 with insufficient_funds, account 2 has 3000 and asked for 4000, and nothing was changed
the 422 comes from insufficient_funds_handler at the bottom of the file, the route only raises
'''


#5. Deliberately reproduce this doc's TestClient-vs-real-server timing discrepancy on your own background task.
'''
the same POST /accounts, timed twice with TestClient and twice with a real http client against the running uvicorn

    """
    q5: the same POST /accounts, timed with TestClient and with a real http client against uvicorn
    """
    import importlib
    import time

    import httpx
    from fastapi.testclient import TestClient

    m = importlib.import_module("08 fastapi middleware exception handlers and background tasks")
    body = {"holder": "Timing Tara", "balance": 10}

    with TestClient(m.app) as client:
        token = client.post("/token", data={"username": "teller1", "password": "tellerpass1"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        for i in (1, 2):
            start = time.perf_counter()
            r = client.post("/accounts", json=body, headers=headers)
            print(f"TestClient          run {i}: {r.status_code} in {time.perf_counter() - start:.3f}s")

    with httpx.Client(base_url="http://127.0.0.1:8000") as real:
        for i in (1, 2):
            start = time.perf_counter()
            r = real.post("/accounts", json=body, headers=headers)
            print(f"real uvicorn + httpx run {i}: {r.status_code} in {time.perf_counter() - start:.3f}s")

    output:
        TestClient          run 1: 201 in 1.018s
        TestClient          run 2: 201 in 1.012s
        real uvicorn + httpx run 1: 201 in 0.015s
        real uvicorn + httpx run 2: 201 in 0.025s

TestClient: about 1.0s every time, real server: about 0.02s
same code, same background task
TestClient only gives back the response after the whole app call is finished, and the background tasks are part of that call, so the 1 second sleep is inside its timing
a real server sends the response to the network first and runs the background task afterwards, so the client never waits for it
so TestClient is fine for checking what a route answers, but not for checking timing; for timing, test against a real server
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


app = FastAPI(title="Demo Accounts API - middleware, handlers, background tasks", lifespan=lifespan)
app.add_middleware(RequestTimingMiddleware)
app.add_middleware(RequireUserAgentMiddleware)
app.include_router(router_auth)
app.include_router(router_accounts)
app.include_router(router_transfers)


@app.exception_handler(InsufficientFundsError)
async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
    return JSONResponse(status_code=422, content={"error": "insufficient_funds", "account_id": exc.account_id, "requested": exc.requested, "available": exc.available})


# the handler for Q2
@app.exception_handler(TransferLimitExceededError)
async def transfer_limit_handler(request: Request, exc: TransferLimitExceededError):
    return JSONResponse(status_code=422, content={"error": "transfer_limit_exceeded", "requested": exc.requested, "limit": exc.limit})

'''
to run the code and try the execution:
   needs postgres with the fastapi_layers database (the tables are created on startup if missing)
   PS D:\interview prep\fast_api\practice> uvicorn "08 fastapi middleware exception handlers and background tasks:app" --reload

   open http://127.0.0.1:8000/docs -> SwaggerUI (swagger sends a User-Agent, so the middleware from Q3 lets it through)
   transfer_audit.log and account_audit.log are written in the folder uvicorn was started from

   q4_background.py and q5_timing.py are the scripts in Q4 and Q5, saved as their own files, both need the server running

   the outputs above were captured by sending the same curl commands swagger shows, to a real running uvicorn
'''
