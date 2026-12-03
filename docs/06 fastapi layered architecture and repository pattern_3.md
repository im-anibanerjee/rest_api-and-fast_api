# 06 — Layered Architecture & the Repository Pattern, part 3 of 4: the whole application end to end, and why split into layers (FastAPI)

This is part 3 of doc 06. **Part 1**, `06 fastapi layered architecture and repository pattern_1.md`, and **part 2**, `06 fastapi layered architecture and repository pattern_2.md`, explain the ideas first: what each layer is, where the folders came from, how the router connects, and why a service, a repository and a domain (sections 1–8). This part puts them together as one whole application, run end to end (section 9), then the original "why split into layers" deep dive (section 10). **Part 4**, `06 fastapi layered architecture and repository pattern_4.md`, has sections 11–13 and the interview and practice questions.

Everything below was run for real, with FastAPI `0.165.0`, SQLAlchemy `2.1.9` and uvicorn `0.54.0`, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 9. The whole application, file by file, run end to end

### Simple version

This section puts everything from sections 1–8 together into one small, complete app you can run: every file in full, started with uvicorn, called with `curl`, and one request traced through every layer. It adds one new route, withdraw, because withdrawing has real rules.

### Real-life example

It's the restaurant from section 2 on a real evening: one customer's order (a withdraw request) followed from the table, to the chef, to the storeroom and back, with every hand-off written down.

### Real-world use case

This is how you'd walk a new teammate — or an interviewer — through a layered codebase: start at `main.py`, follow one request through each file, and show the real output.

### Technical deep dive — proven for real

**1. The whole application: every file, in full.** This is doc 06's accounts app with one new route, `POST /accounts/{account_id}/withdraw`, because withdrawing has real rules — a good reason for a service. (`get_account_or_404` and doc 04's `verify_api_key` are left out to keep it short; `routers/transfers.py` and `alembic/` are unchanged from doc 05 and not shown.) The folder:

```
fast_api/
    app/
        __init__.py                  <- empty
        main.py                      <- creates the app, plugs in the router
        models.py                    <- the database table (SQLAlchemy)
        dependencies.py              <- builds session -> repository -> service
        domain/
            __init__.py              <- empty
            account.py               <- the plain Account (the parcel)
        repositories/
            __init__.py              <- empty
            base.py                  <- the contract (abstract class)
            sqlalchemy_repo.py       <- keeps the contract with PostgreSQL
            in_memory.py             <- keeps the contract with a dict
        services/
            __init__.py              <- empty
            account_service.py       <- the rules
        routers/
            __init__.py              <- empty
            accounts.py              <- HTTP only
```

The files, in the order a request travels through them.

*`app/main.py`* — where the app starts:

```python
# app/main.py
from fastapi import FastAPI

from app.routers import accounts

app = FastAPI()
app.include_router(accounts.router)
```

What each part does:

- `from app.routers import accounts` — loads `routers/accounts.py`.
- `app.include_router(accounts.router)` — plugs that file's routes into the app (doc 03). This is the *only* thing `main.py` knows: it doesn't know services or repositories exist.

*`app/routers/accounts.py`* — HTTP only:

```python
# app/routers/accounts.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.dependencies import Pagination, get_account_service
from app.services.account_service import AccountService

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class WithdrawIn(BaseModel):
    amount: float


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router.get("", response_model=list[AccountOut])
async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
    return await service.list_accounts(pagination.skip, pagination.limit)


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
    account = await service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, service: AccountService = Depends(get_account_service)):
    return await service.create_account(account_in.holder, account_in.balance)


@router.post("/{account_id}/withdraw", response_model=AccountOut)
async def withdraw(account_id: int, body: WithdrawIn, service: AccountService = Depends(get_account_service)):
    '''
    http only: read the body, call the service, turn its answer into http
    '''
    try:
        account = await service.withdraw(account_id, body.amount)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
```

What each part does:

- The five `import` lines — see the table in section 3, piece 3 (in part 1).
- `AccountIn`, `WithdrawIn` — the shape of the JSON coming *in* (Pydantic checks it).
- `AccountOut` with `from_attributes=True` — the shape of the JSON going *out*; it reads `id`, `holder`, `balance` straight off the domain `Account`.
- `service: AccountService = Depends(get_account_service)` — in every route: FastAPI builds the service and hands it in.
- `withdraw(...)` — calls `service.withdraw(...)`, then translates the answer into HTTP: a `ValueError` (a broken rule) becomes `400`, `None` (no such account) becomes `404`, an `Account` becomes `200` JSON. That translation is the router's whole job.

*`app/dependencies.py`* — the wiring:

```python
# app/dependencies.py
from collections.abc import AsyncGenerator

from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.repositories.base import AccountRepository
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
from app.services.account_service import AccountService

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Pagination:
    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
    '''
    the one place that picks the real database
    '''
    return SqlAlchemyAccountRepository(db)


def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
    return AccountService(repo)
```

What each part does:

- `engine`, `SessionLocal`, `get_db()` — the database connection, same as doc 04.
- `get_account_repository(db = Depends(get_db))` — wraps the session in the real repository. The return type is `AccountRepository` — the contract — so nobody downstream depends on PostgreSQL by name.
- `get_account_service(repo = Depends(get_account_repository))` — wraps the repository in the service. **This is the `get_account_service` the router imports.**

*`app/services/account_service.py`* — the rules:

```python
# app/services/account_service.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class AccountService:
    '''
    the business rules live here
    it talks only to the repository contract, never to a database
    '''

    def __init__(self, repo: AccountRepository):
        self._repo = repo

    async def get_account(self, account_id: int) -> Account | None:
        return await self._repo.get(account_id)

    async def list_accounts(self, skip: int, limit: int) -> list[Account]:
        return await self._repo.list(skip, limit)

    async def create_account(self, holder: str, balance: float) -> Account:
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return await self._repo.add(holder, balance)

    async def withdraw(self, account_id: int, amount: float) -> Account | None:
        '''
        rule 1: the amount must be more than zero
        rule 2: you cannot take out more than the balance
        returns none when the account does not exist
        '''
        if amount <= 0:
            raise ValueError("amount must be more than zero")
        account = await self._repo.get(account_id)
        if account is None:
            return None
        if amount > account.balance:
            raise ValueError(f"not enough money: balance is {account.balance}, tried to withdraw {amount}")
        return await self._repo.update_balance(account_id, account.balance - amount)
```

What each part does:

- `from app.repositories.base import AccountRepository` — the service imports the *contract*, never `sqlalchemy_repo.py` or `in_memory.py`.
- `def __init__(self, repo: AccountRepository)` — whatever repository it's handed, it keeps in `self._repo`.
- `withdraw` — rule 1, then `self._repo.get(...)`, then rule 2, then `self._repo.update_balance(...)` with the new balance. It raises `ValueError`, not `HTTPException`, so the same rules work for a script or a background job too.

*`app/repositories/base.py`* — the contract:

```python
# app/repositories/base.py
from abc import ABC, abstractmethod

from app.domain.account import Account


class AccountRepository(ABC):
    '''
    the contract: every repository must have these four methods
    every method hands back the domain account, never a database row
    '''

    @abstractmethod
    async def get(self, account_id: int) -> Account | None: ...

    @abstractmethod
    async def list(self, skip: int, limit: int) -> list[Account]: ...

    @abstractmethod
    async def add(self, holder: str, balance: float) -> Account: ...

    @abstractmethod
    async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...
```

What each part does:

- `from abc import ABC, abstractmethod` — Python's built-in tools for "abstract base classes".
- `class AccountRepository(ABC)` with four `@abstractmethod`s — the job description. No real code inside (`...`).
- `-> Account` — every method promises to hand back the domain `Account`.

*`app/repositories/sqlalchemy_repo.py`* — the contract kept with PostgreSQL:

```python
# app/repositories/sqlalchemy_repo.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.account import Account
from app.models import Account as AccountModel
from app.repositories.base import AccountRepository


class SqlAlchemyAccountRepository(AccountRepository):
    '''
    keeps the same contract with the real postgresql database
    the only file that imports app.models
    '''

    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, row: AccountModel) -> Account:
        '''
        turns a database row into the plain domain account
        '''
        return Account(id=row.id, holder=row.holder, balance=row.balance)

    async def get(self, account_id: int) -> Account | None:
        row = await self._session.get(AccountModel, account_id)
        return self._to_domain(row) if row is not None else None

    async def list(self, skip: int, limit: int) -> list[Account]:
        result = await self._session.execute(select(AccountModel).offset(skip).limit(limit))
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
```

What each part does:

- `from app.models import Account as AccountModel` — the only file that imports the database table.
- `class SqlAlchemyAccountRepository(AccountRepository)` — "I sign the contract", so it must have all four methods.
- `_to_domain(row)` — copies the three facts from the database row into a fresh domain `Account`.
- `get`, `update_balance` — read and write through the session, then return `self._to_domain(row)`, never the row itself.

*`app/repositories/in_memory.py`* — the same contract kept with a dict:

```python
# app/repositories/in_memory.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class InMemoryAccountRepository(AccountRepository):
    '''
    keeps the same contract with a plain dict
    used for tests, no database needed
    '''

    def __init__(self):
        self._accounts: dict[int, Account] = {}
        self._next_id = 1

    async def get(self, account_id: int) -> Account | None:
        return self._accounts.get(account_id)

    async def list(self, skip: int, limit: int) -> list[Account]:
        return list(self._accounts.values())[skip : skip + limit]

    async def add(self, holder: str, balance: float) -> Account:
        account = Account(id=self._next_id, holder=holder, balance=balance)
        self._accounts[self._next_id] = account
        self._next_id += 1
        return account

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        account = self._accounts.get(account_id)
        if account is None:
            return None
        account.balance = new_balance
        return account
```

What each part does:

- Same class header `(AccountRepository)`, same four methods, same return types — so the service can't tell it apart from the real one.
- `self._accounts: dict[int, Account]` — the "database" is a Python dict holding domain `Account`s.

*`app/domain/account.py`* — the parcel:

```python
# app/domain/account.py
from dataclasses import dataclass


@dataclass
class Account:
    '''
    what an account is: three facts, nothing else
    no fastapi, no sqlalchemy, no pydantic
    every layer passes this same object around
    '''

    id: int
    holder: str
    balance: float
```

What each part does:

- `from dataclasses import dataclass` — Python's built-in helper that writes `__init__`, `__repr__` and `__eq__` for you (section 10).
- `id`, `holder`, `balance` — the facts. No imports from FastAPI, SQLAlchemy or Pydantic, so every layer can use it without depending on any of them.

*`app/models.py`* — the database table (unchanged from doc 04):

```python
# app/models.py
from sqlalchemy import Float, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)
```

What each part does:

- `class Account(Base)` with `__tablename__ = "accounts"` — the table's shape, for SQLAlchemy and Alembic. Only `sqlalchemy_repo.py` uses it.

**2. Running it for real, end to end.** Starting from an empty `accounts` table, the app was started with `uvicorn app.main:app --port 8006`, and these `curl` commands were sent to it (`run_curls.sh`):

```bash
# run_curls.sh
echo '--- 1. create an account'
curl -s -X POST localhost:8006/accounts -H 'Content-Type: application/json' -d '{"holder": "Ravi Kumar", "balance": 5000}'; echo
echo '--- 2. withdraw 1500'
curl -s -X POST localhost:8006/accounts/1/withdraw -H 'Content-Type: application/json' -d '{"amount": 1500}'; echo
echo '--- 3. withdraw 10000 (more than the balance)'
curl -s -w ' [%{http_code}]' -X POST localhost:8006/accounts/1/withdraw -H 'Content-Type: application/json' -d '{"amount": 10000}'; echo
echo '--- 4. withdraw -5'
curl -s -w ' [%{http_code}]' -X POST localhost:8006/accounts/1/withdraw -H 'Content-Type: application/json' -d '{"amount": -5}'; echo
echo '--- 5. withdraw from an account that does not exist'
curl -s -w ' [%{http_code}]' -X POST localhost:8006/accounts/99/withdraw -H 'Content-Type: application/json' -d '{"amount": 100}'; echo
echo '--- 6. read the account back'
curl -s localhost:8006/accounts/1; echo
```

What each part does:

- `curl -s -X POST ... -H 'Content-Type: application/json' -d '...'` — sends a real HTTP POST with a JSON body, just like a frontend would.
- `-w ' [%{http_code}]'` — also prints the status code after the body.

Real output:

```
--- 1. create an account
{"id":1,"holder":"Ravi Kumar","balance":5000.0}
--- 2. withdraw 1500
{"id":1,"holder":"Ravi Kumar","balance":3500.0}
--- 3. withdraw 10000 (more than the balance)
{"detail":"not enough money: balance is 3500.0, tried to withdraw 10000.0"} [400]
--- 4. withdraw -5
{"detail":"amount must be more than zero"} [400]
--- 5. withdraw from an account that does not exist
{"detail":"Account 99 not found"} [404]
--- 6. read the account back
{"id":1,"holder":"Ravi Kumar","balance":3500.0}
```

And uvicorn's own log for those six requests:

```
INFO:     Started server process [365]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8006 (Press CTRL+C to quit)
INFO:     127.0.0.1:53956 - "POST /accounts HTTP/1.1" 201 Created
INFO:     127.0.0.1:53958 - "POST /accounts/1/withdraw HTTP/1.1" 200 OK
INFO:     127.0.0.1:53964 - "POST /accounts/1/withdraw HTTP/1.1" 400 Bad Request
INFO:     127.0.0.1:53980 - "POST /accounts/1/withdraw HTTP/1.1" 400 Bad Request
INFO:     127.0.0.1:53992 - "POST /accounts/99/withdraw HTTP/1.1" 404 Not Found
INFO:     127.0.0.1:54000 - "GET /accounts/1 HTTP/1.1" 200 OK
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [365]
```

Then, read straight from PostgreSQL with `psql -c "SELECT * FROM accounts;"`:

```
 id |   holder   | balance 
----+------------+---------
  1 | Ravi Kumar |    3500
(1 row)
```

Both rules worked (`400` twice), the missing account gave `404`, and only the valid withdrawal changed the database.

**3. The same kind of request, traced through every layer.** Here is one withdraw request going through the layers, step by step:

![One withdraw request, end to end: who calls whom, and what comes back](../diagrams/doc06_withdraw_end_to_end.png)

This script wraps the real service and repository methods with prints (no app file is changed), then sends one withdraw of 500 to the real app against PostgreSQL, right after the `curl` run above:

```python
# trace_withdraw.py
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
from app.services.account_service import AccountService

real_withdraw = AccountService.withdraw
real_get = SqlAlchemyAccountRepository.get
real_update = SqlAlchemyAccountRepository.update_balance
real_to_domain = SqlAlchemyAccountRepository._to_domain
to_domain_steps = [4, 8]


async def traced_withdraw(self, account_id, amount):
    print(f"  2. SERVICE   withdraw({account_id}, {amount}): checking rule 1 (amount > 0)")
    result = await real_withdraw(self, account_id, amount)
    print(f"  9. SERVICE   withdraw(): hands back {type(result).__name__} -> {result}")
    return result


async def traced_get(self, account_id):
    print(f"  3. REPOSITORY get({account_id}): asking PostgreSQL for the row")
    result = await real_get(self, account_id)
    print(f"  5. REPOSITORY get(): hands back {type(result).__name__} -> {result}")
    print(f"  6. SERVICE   withdraw(): checking rule 2 (amount <= balance {result.balance})")
    return result


async def traced_update(self, account_id, new_balance):
    print(f"  7. REPOSITORY update_balance({account_id}, {new_balance}): saving to PostgreSQL")
    result = await real_update(self, account_id, new_balance)
    return result


def traced_to_domain(self, row):
    result = real_to_domain(self, row)
    step = to_domain_steps.pop(0)
    print(f"  {step}. REPOSITORY _to_domain(): got {type(row).__module__}.{type(row).__name__} row, made {type(result).__module__}.{type(result).__name__}")
    return result


AccountService.withdraw = traced_withdraw
SqlAlchemyAccountRepository.get = traced_get
SqlAlchemyAccountRepository.update_balance = traced_update
SqlAlchemyAccountRepository._to_domain = traced_to_domain

with TestClient(app) as client:
    print("  1. ROUTER    POST /accounts/1/withdraw {'amount': 500}: Pydantic reads the body, the route calls the service")
    r = client.post("/accounts/1/withdraw", json={"amount": 500})
    print(f" 10. ROUTER    response_model=AccountOut turns the Account into JSON -> {r.status_code} {r.json()}")
```

What each part does:

- `real_withdraw = AccountService.withdraw` (and the other `real_...` lines) — keeps the real methods so the traced ones can call them.
- `traced_...` functions — print what came in and what goes out, then call the real method.
- `AccountService.withdraw = traced_withdraw` (and the lines after it) — swaps in the printing versions for this run only.
- `to_domain_steps = [4, 8]` — `_to_domain` runs twice (once for `get`, once for `update_balance`), so this just numbers its two prints.
- Lines 1 and 10 are printed by the test script, just before sending and just after the response.

Real output:

```
  1. ROUTER    POST /accounts/1/withdraw {'amount': 500}: Pydantic reads the body, the route calls the service
  2. SERVICE   withdraw(1, 500.0): checking rule 1 (amount > 0)
  3. REPOSITORY get(1): asking PostgreSQL for the row
  4. REPOSITORY _to_domain(): got app.models.Account row, made app.domain.account.Account
  5. REPOSITORY get(): hands back Account -> Account(id=1, holder='Ravi Kumar', balance=3500.0)
  6. SERVICE   withdraw(): checking rule 2 (amount <= balance 3500.0)
  7. REPOSITORY update_balance(1, 3000.0): saving to PostgreSQL
  8. REPOSITORY _to_domain(): got app.models.Account row, made app.domain.account.Account
  9. SERVICE   withdraw(): hands back Account -> Account(id=1, holder='Ravi Kumar', balance=3000.0)
 10. ROUTER    response_model=AccountOut turns the Account into JSON -> 200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 3000.0}
```

What it shows:

- The router (1, 10) only talks HTTP. The service (2, 6, 9) only checks rules and calls the repository. The repository (3–5, 7–8) is the only one talking to PostgreSQL.
- Steps 4 and 8: the repository got an `app.models.Account` row and made an `app.domain.account.Account`. Above the repository, only the domain `Account` ever appears.

### Connecting back

- **Piece 1** is every drawer from section 3, opened, with every import shown.
- **Piece 2** is the app doing what section 1 promised: the same kind of behaviour as before, with the code sorted by job.
- **Piece 3** is section 4's two steps on a real request — the chain is built, then each layer calls the one below — with the domain `Account` handed back up as in section 2.

---

## 10. Why split into layers at all

### Simple version

Right now, in doc 05's `routers/accounts.py`, a route function does three things at once: it validates input (sort of — Pydantic mostly handles that), it decides what's *allowed* to happen, and it talks directly to SQLAlchemy to make it happen. That's fine for four routes. It stops being fine once "what's allowed to happen" gets complicated — for example, "an account's balance can never go negative" — because that rule ends up copy-pasted into every route that touches balance, instead of living in exactly one place.

### Real-life example

Think of a bank teller window. The teller (the route) takes your request. The teller doesn't personally walk into the vault and move cash around — there's a back-office process (the service) that checks the rules ("is this transfer actually allowed?"), and *that* process doesn't care whether your account record lives on paper, in a mainframe, or in a cloud database (the repository) — it just knows how to ask for an account and get one back.

### Real-world use case

This is exactly the shape used at work on the NPR Intelligence Suite: routers stay thin and only handle HTTP concerns, services hold the actual business logic, and repositories are the only code that knows what database (or API, or file, or cache) is really underneath. The practical payoff isn't philosophical — it's that tests for business logic don't need a real database at all, and swapping a data source (say, moving a table to a different service, or adding a cache in front of it) touches one file instead of every route that happens to use that data.

### Technical deep dive — proven for real

The four-layer diagram is at the start of this doc, in section 1 (in part 1). Here is the code of each layer, one file at a time.

```python
# app/domain/account.py
from dataclasses import dataclass


@dataclass
class Account:
    """The domain entity. Plain Python, no SQLAlchemy, no Pydantic - this
    is what an 'account' IS, independent of how it's stored or how it
    travels over HTTP."""

    id: int
    holder: str
    balance: float
```

Before anything about layers: what `@dataclass` itself is actually buying you here. Without it, this class's three type-hinted lines (`id: int`, `holder: str`, `balance: float`) are just annotations sitting there doing nothing — there's no `__init__` yet, so `Account(id=1, holder="Ravi", balance=500.0)` would fail outright. Verified directly:

```
>>> class Account:
...     id: int
...     holder: str
...     balance: float
>>> Account(id=1, holder="Ravi", balance=500.0)
TypeError: Account() takes no arguments
```

What `@dataclass` writes for you, from those same three type-hinted lines:

- `__init__(self, id, holder, balance)` — a real constructor that assigns each argument to `self`.
- `__repr__` — a readable text form, so printing an instance shows `Account(id=1, holder='Ravi', balance=500.0)` instead of a bare memory address.
- `__eq__` — compares two instances field-by-field instead of by identity.

Verified for real:

```
>>> a = Account(id=1, holder="Ravi", balance=500.0)
>>> a
Account(id=1, holder='Ravi', balance=500.0)
>>> a == Account(id=1, holder="Ravi", balance=500.0)
True
```

That's the entire reason `Account` can be built this way, in three lines, with no hand-written `__init__` anywhere in this file — `@dataclass` is doing exactly the mechanical work a regular class would need written out by hand.

```python
# app/repositories/base.py
from abc import ABC, abstractmethod

from app.domain.account import Account


class AccountRepository(ABC):
    """The interface. Every concrete repository below promises to
    implement these four methods - the service layer (and the routes)
    will only ever talk to THIS, never to a specific database."""

    @abstractmethod
    async def get(self, account_id: int) -> Account | None: ...

    @abstractmethod
    async def list(self, skip: int, limit: int) -> list[Account]: ...

    @abstractmethod
    async def add(self, holder: str, balance: float) -> Account: ...

    @abstractmethod
    async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...
```

Two small syntax things worth naming before moving on, since neither has come up before in this series:

- The bare `...` after each method's signature (`-> Account | None: ...`) — Python's literal `Ellipsis` object, commonly used exactly like this as a placeholder body meaning "no real implementation here". It's valid, parseable Python, just like `pass` would be, but reads as "intentionally left blank, on purpose" rather than "an empty no-op."
- `@abstractmethod` together with inheriting from `ABC` — `@abstractmethod` only has a real effect in combination with inheriting from `ABC` (as `AccountRepository` does). Together, they make Python itself refuse to create an instance of `AccountRepository()` directly, and refuse to create an instance of *any* subclass that doesn't override every single `@abstractmethod`, with a real `TypeError` at the moment you try. Verified directly:

```
>>> AccountRepository()
TypeError: Can't instantiate abstract class AccountRepository without an implementation for abstract methods 'add', 'get', 'list', 'update_balance'
```

That error is the actual enforcement mechanism behind "every concrete repository promises to implement these four methods" — it isn't a convention anyone has to remember to follow, Python refuses to let an incomplete one exist at all.

```python
# app/services/account_service.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class AccountService:
    """Business logic lives here, not in the router and not in the
    repository. The service only ever talks to the AccountRepository
    interface - it has no idea whether that's the in-memory one or the
    real database one underneath."""

    def __init__(self, repo: AccountRepository):
        self._repo = repo

    async def get_account(self, account_id: int) -> Account | None:
        return await self._repo.get(account_id)

    async def list_accounts(self, skip: int, limit: int) -> list[Account]:
        return await self._repo.list(skip, limit)

    async def create_account(self, holder: str, balance: float) -> Account:
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return await self._repo.add(holder, balance)

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        return await self._repo.update_balance(account_id, new_balance)
```

Notice the business rule — `balance` can't go negative — lives in exactly one place: `AccountService.create_account`. (Doc 04's `AccountIn` Pydantic model already enforces `balance: float = Field(ge=0)` at the HTTP boundary too; this is a second, independent check at the business-logic boundary, which matters because `AccountService` could one day be called from somewhere that isn't a FastAPI route at all — a background job, a script, another service — and the rule still holds.)

### Connecting back

Doc 03 introduced `APIRouter` to split routes by *topic*. This doc splits each topic by *responsibility* — HTTP in the router, rules in the service, storage behind the repository. The two are independent: you can (and this app does) have multiple routers, each one wired to its own service/repository stack.

---

*Continued in part 4, `06 fastapi layered architecture and repository pattern_4.md`: section 11 (the repository interface and its two implementations) onward, plus the interview and practice questions for all of doc 06.*
