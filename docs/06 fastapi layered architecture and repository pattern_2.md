# 06 — Layered Architecture & the Repository Pattern, part 2 of 3: why a repository and a domain, a whole application end to end, and when you need them at all (FastAPI)

This is part 2 of doc 06. **Part 1**, `06 fastapi layered architecture and repository pattern_1.md`, covers why the code is split into layers (section 1) and the first follow-up question on it. This part has the second and third follow-up questions on section 1: why a repository and a domain are needed, with a whole application run end to end, and whether you need them at all. **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`, picks up at section 2 and ends with the interview and practice questions for the whole of doc 06.

Everything below was run for real, with FastAPI `0.165.0`, SQLAlchemy `2.1.9` and uvicorn `0.54.0`, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

**Follow-up question: "I understood that routers only handle HTTP and call the services, services call the repositories, and repositories then call the domain, or something like that. But I'm still confused: why do we need repositories, and why do we need the domain? What are they, and what is their use? I understand a repository is basically an abstract class that has to be implemented, but what is the use of that abstract class? And I still don't understand what the domain is. Can you show a whole application — the file structure, the code structure, what calls what, and how the flow goes end to end? Also: in `create_account`, you pass `service: AccountService = Depends(get_account_service)`, so `service` gets its value from `get_account_service` — but I couldn't find `get_account_service` anywhere. And the code in part 1 of doc 06 uses `AccountIn` and `AccountService` but doesn't show the `import` lines for them, which makes it hard to understand. Please add those too."**

### Simple version

**First, one small fix to the picture.** Routers call services, and services call repositories — that part is right. But repositories don't *call* the domain. The repository calls the **database**. The domain is not something anyone calls. It's the *thing* that gets handed back: a plain `Account` object (id, holder, balance). Think of the layers as people passing a parcel. The domain is the parcel.

**What a repository is, and why you need it.** A repository is the one place that knows *how* data is stored. The service just says "give me account 1" or "save this new balance", and the repository does the database work. You need it for two reasons:

- **The service stays about rules only.** `withdraw` reads like the rule itself: "amount must be more than zero, you can't take out more than the balance". No SQL, no sessions, no commits mixed in.
- **You can test the rules without a database.** Give the service the in-memory repository instead, and the rules run in a fraction of a millisecond, with no PostgreSQL and no server (proven below).

**Why the abstract class (`base.py`).** It's the job description every repository must match: `get`, `list`, `add`, `update_balance`. The service is written against that job description, not against PostgreSQL. The abstract class makes Python *check* the job description. If a repository forgets a method, Python refuses to even create it — the mistake shows up the moment the program starts. Without the abstract class, the forgotten method is only found when a real user hits it, as a `500 Internal Server Error` (proven below).

**What the domain is, and why you need it.** The domain `Account` is a plain copy of the account's facts. The database row (`models.py`) is the real record, connected to the database: if any code changes it, SQLAlchemy may save that change on the next commit, even if nobody meant to save it. Handing the service a plain copy means the service can work with the numbers freely, and the database changes only when the repository is *asked* to save (proven below: the row version silently saved a "preview" balance, and the domain version did not).

**Where `get_account_service` is.** It's in `app/dependencies.py`. The router gets it with `from app.dependencies import ... get_account_service`. `AccountIn` is defined inside `routers/accounts.py` itself, and `AccountService` comes from `app/services/account_service.py`. Below, every file of the app is shown in full, with its import lines, so you can see where every name comes from.

### Real-life example

A bank branch:

- **Teller = router.** Takes your withdrawal slip at the counter and gives you the cash or the "sorry" message.
- **Branch manager = service.** Knows the rules: "no negative amounts", "you can't take out more than you have". Every withdrawal goes past the manager.
- **Records clerk = repository.** The only person who goes into the records room. The manager asks "bring me account 1's details" or "write down the new balance: 3000".
- **The clerk's job description = `base.py`.** It lists exactly what a clerk must be able to do: fetch, list, add, update. When the bank hires a new clerk, HR checks the job description on day one — a clerk who can't "update" is not hired at all (`TypeError` at start-up). Without the job description, the bank finds out only when a customer is standing at the counter (`500` error).
- **A trainee clerk with a practice filing box = the in-memory repository.** New managers practise on this. Same requests, same answers, no real records room.
- **The original ledger page in the records room = the `models.py` row.**
- **A photocopy of that page = the domain `Account`.** The clerk always brings the manager a photocopy. The manager can scribble "what if we charge a 200 fee?" on it, and the real ledger stays untouched. If the clerk brought the original page, the scribble would *be* the record.

### Real-world use case

This is exactly why the NPR Intelligence Suite at work is split API → Services → Domain → Repositories. Business rules (like "you can't withdraw more than the balance") are tested with fake repositories, in milliseconds, in every CI run, without starting a database. The domain objects are what services, background jobs and API responses all agree on, so a change in how a table stores something (a renamed column, a new data source) is fixed inside one repository's conversion function, and nothing above it notices.

### Technical deep dive — proven for real

**1. What calls what.** Every arrow below is a real call in the code that follows:

```
client  --HTTP-->  router  --calls-->  service  --calls-->  repository  --SQL-->  PostgreSQL
                                                              |
client  <--JSON--  router  <--Account-- service <--Account--  _to_domain(row)
```

What each part does:

- `--calls-->` — a Python method call: the router calls `service.withdraw(...)`, the service calls `self._repo.get(...)` and `self._repo.update_balance(...)`.
- `--SQL-->` — only the repository talks to PostgreSQL, through SQLAlchemy.
- `_to_domain(row)` — the repository turns the database row into a domain `Account`.
- `<--Account--` — the domain `Account` is handed back up, layer by layer. Nobody calls it; everybody passes it.
- `<--JSON--` — the router's `response_model=AccountOut` turns the `Account` into JSON.

**2. Where `get_account_service`, `AccountIn` and `AccountService` come from.** Every name the router uses, and the file it lives in:

| Name used in `routers/accounts.py` | Defined in | How the router gets it |
|---|---|---|
| `APIRouter`, `Depends`, `HTTPException` | FastAPI itself | `from fastapi import APIRouter, Depends, HTTPException` |
| `BaseModel`, `ConfigDict`, `Field` | Pydantic itself | `from pydantic import BaseModel, ConfigDict, Field` |
| `AccountIn`, `WithdrawIn`, `AccountOut` | `routers/accounts.py` itself | defined right there, above the routes — no import needed |
| `Pagination`, `get_account_service` | `app/dependencies.py` | `from app.dependencies import Pagination, get_account_service` |
| `AccountService` | `app/services/account_service.py` | `from app.services.account_service import AccountService` |

One more thing about `create_account(account_in: AccountIn, service: AccountService = Depends(get_account_service))`:

- `account_in: AccountIn` — not an integer. It's the JSON body, read and checked by Pydantic into an `AccountIn` object (`account_in.holder`, `account_in.balance`).
- `service: AccountService = Depends(get_account_service)` — FastAPI calls `get_account_service()` (in `dependencies.py`), and whatever it returns — an `AccountService` object — is put into `service`.

I've also added the missing `import` lines to the code pieces in the previous follow-up answer (in part 1), so every piece there now shows where its names come from.

**3. The whole application: every file, in full.** This is doc 06's accounts app with one new route, `POST /accounts/{account_id}/withdraw`, because withdrawing has real rules — a good reason for a service. (`get_account_or_404` and doc 04's `verify_api_key` are left out to keep it short; `routers/transfers.py` and `alembic/` are unchanged from doc 05 and not shown.) The folder:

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

- The five `import` lines — see the table in piece 2.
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

- `from dataclasses import dataclass` — Python's built-in helper that writes `__init__`, `__repr__` and `__eq__` for you (section 1, in part 1).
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

**4. Running it for real, end to end.** Starting from an empty `accounts` table, the app was started with `uvicorn app.main:app --port 8006`, and these `curl` commands were sent to it (`run_curls.sh`):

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

**5. The same kind of request, traced through every layer.** Here is one withdraw request going through the layers, step by step:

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

**6. Why a repository, and why the abstract class — proven.**

*(a) The rules can be tested with no database.* The same `AccountService`, handed the in-memory repository:

```python
# test_withdraw_rules.py
import asyncio
import time

from app.repositories.in_memory import InMemoryAccountRepository
from app.services.account_service import AccountService


async def main():
    '''
    tests the business rules with no database at all
    '''
    service = AccountService(InMemoryAccountRepository())
    await service.create_account("Ravi Kumar", 5000.0)

    print("withdraw 1500 :", await service.withdraw(1, 1500.0))
    for amount in (10000.0, -5.0):
        try:
            await service.withdraw(1, amount)
        except ValueError as exc:
            print(f"withdraw {amount}:", "rejected ->", exc)
    print("missing acc 99:", await service.withdraw(99, 100.0))


start = time.perf_counter()
asyncio.run(main())
print(f"took {time.perf_counter() - start:.4f} seconds, no database, no server")
```

What each part does:

- `AccountService(InMemoryAccountRepository())` — the real service, the fake storage.
- `await service.withdraw(...)` — the exact same `withdraw` the HTTP route uses.
- `except ValueError as exc` — catches a broken rule, the same way the router does.
- `time.perf_counter()` — measures how long the whole test takes.

Real output:

```
withdraw 1500 : Account(id=1, holder='Ravi Kumar', balance=3500.0)
withdraw 10000.0: rejected -> not enough money: balance is 3500.0, tried to withdraw 10000.0
withdraw -5.0: rejected -> amount must be more than zero
missing acc 99: None
took 0.0004 seconds, no database, no server
```

Every rule checked, with no PostgreSQL, no uvicorn, no HTTP — in under a millisecond. Without a repository, the database code would sit inside `withdraw` itself, and testing these rules would need a running database.

*(b) Without the abstract class, a missing method is found late — by a user.* A repository that does *not* inherit from `AccountRepository`, and forgets `update_balance`:

```python
# no_contract.py
from fastapi.testclient import TestClient

from app.dependencies import get_account_repository
from app.domain.account import Account
from app.main import app


class ForgetfulRepository:
    '''
    no abc here, and update_balance is forgotten
    '''

    def __init__(self):
        self._accounts = {}

    async def get(self, account_id):
        return self._accounts.get(account_id)

    async def add(self, holder, balance):
        account = Account(id=len(self._accounts) + 1, holder=holder, balance=balance)
        self._accounts[account.id] = account
        return account


repo = ForgetfulRepository()
print("1. building the repository:", "worked, no error")
app.dependency_overrides[get_account_repository] = lambda: repo

with TestClient(app, raise_server_exceptions=False) as client:
    r = client.post("/accounts", json={"holder": "Ravi Kumar", "balance": 5000})
    print("2. create account         :", r.status_code, r.json())
    r = client.post("/accounts/1/withdraw", json={"amount": 500})
    print("3. withdraw               :", r.status_code, r.text)
app.dependency_overrides.clear()

try:
    repo.update_balance
except AttributeError as exc:
    print("   the hidden reason       :", "AttributeError:", exc)
```

What each part does:

- `class ForgetfulRepository:` — no `(AccountRepository)`, so nobody checks it.
- `app.dependency_overrides[get_account_repository] = lambda: repo` — plugs it into the real app (section 4, in part 3).
- `TestClient(app, raise_server_exceptions=False)` — lets us see the response a real user would get, instead of the test crashing.
- `repo.update_balance` in the `try` — shows the hidden error behind the `500`.

Real output:

```
1. building the repository: worked, no error
2. create account         : 201 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
3. withdraw               : 500 Internal Server Error
   the hidden reason       : AttributeError: 'ForgetfulRepository' object has no attribute 'update_balance'
```

It was created without complaint, and "create" even worked. The bug only appeared when someone tried to withdraw. The same forgetful repository, but signing the contract:

```python
# with_contract.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class ForgetfulRepository(AccountRepository):
    '''
    the same forgetful repository, but now it signs the contract
    '''

    def __init__(self):
        self._accounts = {}

    async def get(self, account_id):
        return self._accounts.get(account_id)

    async def list(self, skip, limit):
        return list(self._accounts.values())[skip : skip + limit]

    async def add(self, holder, balance):
        account = Account(id=len(self._accounts) + 1, holder=holder, balance=balance)
        self._accounts[account.id] = account
        return account


try:
    ForgetfulRepository()
except TypeError as exc:
    print("1. building the repository: TypeError:", exc)
```

What each part does:

- `class ForgetfulRepository(AccountRepository):` — now it inherits from the abstract class.
- `ForgetfulRepository()` — Python checks the contract right here, at creation.

Real output:

```
1. building the repository: TypeError: Can't instantiate abstract class ForgetfulRepository without an implementation for abstract method 'update_balance'
```

Same bug, caught at step 1 instead of by a user at the counter. That is the use of the abstract class.

**7. Why a domain — proven.** Here a "service" wants to show a preview: "what would the balance be after a 200 fee?" — without saving it. Then some other, unrelated save happens in the same session. Done once with the SQLAlchemy row, once with the domain `Account`, both against the real PostgreSQL database:

```python
# leaky_row.py
import asyncio

from sqlalchemy import text

from app.dependencies import SessionLocal
from app.models import Account as AccountModel
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository


async def read_balance(account_id):
    async with SessionLocal() as session:
        return (await session.execute(text("SELECT balance FROM accounts WHERE id = :i"), {"i": account_id})).scalar_one()


async def without_domain():
    '''
    the service is handed the real database row
    '''
    async with SessionLocal() as session:
        row = AccountModel(holder="Ravi Kumar", balance=5000.0)
        session.add(row)
        await session.commit()
        row.balance = row.balance - 200
        print("   preview after a 200 fee  :", row.balance, "(only meant to be shown, not saved)")
        session.add(AccountModel(holder="Priya Shah", balance=3000.0))
        await session.commit()
        return row.id


async def with_domain():
    '''
    the service is handed the plain domain account
    '''
    async with SessionLocal() as session:
        repo = SqlAlchemyAccountRepository(session)
        account = await repo.add("Ravi Kumar", 5000.0)
        account.balance = account.balance - 200
        print("   preview after a 200 fee  :", account.balance, "(only meant to be shown, not saved)")
        await repo.add("Priya Shah", 3000.0)
        return account.id


async def main():
    print("=== 1. service works on the SQLAlchemy row ===")
    account_id = await without_domain()
    print("   balance in PostgreSQL now:", await read_balance(account_id))
    print("=== 2. service works on the domain Account ===")
    account_id = await with_domain()
    print("   balance in PostgreSQL now:", await read_balance(account_id))


asyncio.run(main())
```

What each part does:

- `read_balance(...)` — reads the balance straight from PostgreSQL in a fresh session, with plain SQL, so we see what was really saved.
- `without_domain()` — the service works on the `models.py` row itself: `row.balance = row.balance - 200` for the preview, then an unrelated `session.add(...)` and `commit()`.
- `with_domain()` — the same steps, but through the repository, so the service holds a domain `Account` and changes `account.balance` for the preview.

Real output:

```
=== 1. service works on the SQLAlchemy row ===
   preview after a 200 fee  : 4800.0 (only meant to be shown, not saved)
   balance in PostgreSQL now: 4800.0
=== 2. service works on the domain Account ===
   preview after a 200 fee  : 4800.0 (only meant to be shown, not saved)
   balance in PostgreSQL now: 5000.0
```

With the row, the preview of `4800.0` was **saved to the database** by the unrelated commit — SQLAlchemy tracks every change to a row object and writes it on the next commit. With the domain `Account`, the database stayed at `5000.0`, because a dataclass is just a plain copy with no connection to the database. That is the use of the domain: the layers above the repository can work with the data freely, and only an explicit repository call changes the database.

### Connecting back

- **The parcel** from the simple version is the domain `Account`: in piece 5, it's the thing in steps 5 and 9 being handed back up.
- **The records clerk** is the repository: in piece 5, it's the only layer talking to PostgreSQL (steps 3–4, 7–8).
- **The clerk's job description** is `base.py`: piece 6(b) showed HR (Python) rejecting a clerk who can't "update" on day one, instead of a customer finding out.
- **The trainee clerk** is `InMemoryAccountRepository`: piece 6(a) tested every rule with it, no database.
- **The photocopy vs the original ledger page** is piece 7: scribbling on the original (the row) changed the real record; scribbling on the photocopy (the domain `Account`) didn't.
- **`get_account_service`** lives in `dependencies.py` (piece 3) and is the "who works with whom" wiring from the previous follow-up answer (in part 1).

**Follow-up question: "Do we need the repository and the domain at all? Routers can simply have the functions and go to the database using SQLAlchemy. I understand that we keep the services separate from the routers, and the routers call the services using `Depends`. But what is the use of the domain and the repositories? I'm still not getting it."**

### Simple version

**Short answer: no, you don't *need* them.** Docs 04 and 05 had none of them, and that app worked perfectly. Layers are not required by FastAPI. They are a tool you pick up when an app grows. Each one solves one specific problem:

- **Service** — puts the rules in one place, so every caller (a route, a nightly script, a background job) follows the same rules. You already got this one.
- **Repository** — lets you run the service *without the real database*. That matters for two things: testing the rules quickly (no PostgreSQL needed), and changing where the data lives later (only one class changes).
- **Domain** — gives the service a plain copy of the data instead of the live database row, so rules code can never change the database by accident.

If none of those problems exist in your app yet — small app, few rules, one database, few tests — skip the repository and the domain. Putting SQLAlchemy straight into the router, or into a service, is a normal, fine choice. Many real FastAPI projects stop at "router + service" and never add a repository.

**A rule of thumb:** add a layer when you feel the pain it fixes, not before.

- Rules being copy-pasted → add a **service**.
- Tests needing a real database just to check a rule, or a second data source coming → add a **repository**.
- Rules code working on data it shouldn't save → add a **domain**.

### Real-life example

A small tea stall vs a bank:

- **The tea stall** has one person who takes the order, knows the prices, and makes the tea from the shelf behind them. Adding a manager, a records clerk and photocopies of everything would just slow it down. That's the doc 04 app: one router file that does everything.
- **A bank** has rules that must be the same at every counter, ATM and phone line (service). It trains new staff on a practice system instead of real accounts (repository). And it never lets anyone scribble "what-if" sums on the real ledger (domain). The bank needs this because it's big, it's risky, and mistakes cost money — not because it's "the right way" for everyone.

### Real-world use case

The NPR Intelligence Suite at work uses all four layers because it has many routes, many rules, scheduled jobs that reuse those rules, more than one data source, and a big test suite that must run fast in CI. A small internal tool with three routes and one table would usually be written the doc 04 way. In an interview, the strong answer isn't "always use repositories"; it's "I add a service when rules repeat, a repository when I need to test or swap storage, and a domain when I don't want ORM objects leaking out — and I can explain the cost of each."

### Technical deep dive — proven for real

**1. Three ways to write the same app, and what each one gives you.**

| | (a) everything in the router (doc 04) | (b) router + service, service uses SQLAlchemy directly | (c) router + service + repository + domain (doc 06) |
|---|---|---|---|
| Rules in one place for every caller | No — copied into each route and each script | Yes | Yes |
| Test the rules with no database | No | No — the service itself needs a database session | Yes — hand it `InMemoryAccountRepository()` |
| Change where data lives (PostgreSQL → another source) | Edit every route | Edit every service method | Write one new repository class, change one line in `dependencies.py` |
| Rules code can change the database row by accident | Yes | Yes | No — rules only ever see the domain copy |
| Number of files | Fewest | More | Most |

What each part does:

- **Column (a)** — the doc 04/05 app. Simplest. Fine while rules are few and you test through a real database.
- **Column (b)** — the middle step. The service gets an `AsyncSession` and calls SQLAlchemy itself. You get "rules in one place" but not "test without a database".
- **Column (c)** — doc 06. The repository and the domain are what turn the last three rows into "yes".

**2. Proof: the same rule, with and without layers, with the database switched off.** The `withdraw` route is written the doc 04 way — rules and SQLAlchemy all inside the route — and pointed at a database that isn't running (port 5999, where nothing listens). Then the same rule is checked through the doc 06 service:

```python
# no_layers.py
import asyncio

from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.models import Account as AccountModel
from app.repositories.in_memory import InMemoryAccountRepository
from app.services.account_service import AccountService

'''
no service, no repository, no domain: the doc 04 way
the database below is switched off on purpose, nothing listens on port 5999
'''
engine = create_async_engine("postgresql+asyncpg://postgres:postgres@localhost:5999/fastapi_layers")
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with SessionLocal() as session:
        yield session


class WithdrawIn(BaseModel):
    amount: float


app = FastAPI()


@app.post("/accounts/{account_id}/withdraw")
async def withdraw(account_id: int, body: WithdrawIn, db: AsyncSession = Depends(get_db)):
    '''
    the rules and the database code, all inside the route
    '''
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="amount must be more than zero")
    row = await db.get(AccountModel, account_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    if body.amount > row.balance:
        raise HTTPException(status_code=400, detail="not enough money")
    row.balance = row.balance - body.amount
    await db.commit()
    return {"id": row.id, "balance": row.balance}


print("=== 1. no layers: test the rule 'cannot withdraw more than the balance' ===")
with TestClient(app) as client:
    try:
        r = client.post("/accounts/1/withdraw", json={"amount": 10000})
        print("  ", r.status_code, r.json())
    except Exception as exc:
        print("   could not even reach the rule:", type(exc).__name__, "-", exc)


async def layered_test():
    service = AccountService(InMemoryAccountRepository())
    await service.create_account("Ravi Kumar", 5000.0)
    try:
        await service.withdraw(1, 10000.0)
    except ValueError as exc:
        print("   rule checked:", exc)


print("=== 2. with layers: the same rule, same switched-off database ===")
asyncio.run(layered_test())
```

What each part does:

- `create_async_engine("...localhost:5999/...")` — a database address where no database is running, like a laptop without PostgreSQL, or a CI machine.
- `withdraw(...)` route — the doc 04 style: both rules and `db.get(...)` / `db.commit()` in one function. To reach rule 2 (`body.amount > row.balance`), it *must* first read the row from the database.
- `client.post(...)` inside `try` — tries to test rule 2 through the route.
- `layered_test()` — the doc 06 service with the in-memory repository: the same rule, no database involved.

Real output:

```
=== 1. no layers: test the rule 'cannot withdraw more than the balance' ===
   could not even reach the rule: ConnectionRefusedError - [Errno 111] Connect call failed ('127.0.0.1', 5999)
=== 2. with layers: the same rule, same switched-off database ===
   rule checked: not enough money: balance is 5000.0, tried to withdraw 10000.0
```

Without layers, the rule can't be tested at all until a real database is running and has an account in it. With the repository, the rule is tested on its own. That is the repository's whole use, in one run.

**3. What each layer stops, and where it was proven.**

| Layer | Without it, this happens | Proven in |
|---|---|---|
| Service | The nightly import job skipped the rule and saved `-750.0` | `depends_vs_service.py`, first follow-up (in part 1) |
| Repository | Testing a rule needs a running database (`ConnectionRefusedError` above) | `no_layers.py` above, and `test_withdraw_rules.py` in the follow-up before this one |
| Repository's abstract class | A missing method shows up as a `500` for a real user | `no_contract.py` vs `with_contract.py`, in the follow-up before this one |
| Domain | A "preview" balance of `4800.0` was saved to PostgreSQL by an unrelated commit | `leaky_row.py`, in the follow-up before this one |

What each part does:

- **Layer** — the piece you'd be leaving out.
- **Without it, this happens** — the real problem, as it actually showed up in a run.
- **Proven in** — the script and its real output, so you can re-read the proof.

**4. When to skip them — honestly.**

- **Skip the repository** when the app is small, all tests can run against a real (test) database, and there's only one data source. Most of doc 10's tests do exactly that: they run against a real PostgreSQL test database (`fastapi_demo_test`).
- **Skip the domain** when you're happy passing SQLAlchemy objects around and you're careful about what gets committed. Many FastAPI apps do this, and `response_model` with `from_attributes=True` reads ORM objects just as well.
- **Keep the service** almost as soon as the same rule is needed in two places. It's the cheapest layer and the one that pays off first.
- **The cost of layers:** more files, more names to follow, and one more hop on every request. That's why doc 06 itself left `routers/transfers.py` without them (section 3's scope note, in part 3).

### Connecting back

- **"Do we need them?"** — no; the tea stall (doc 04) is fine without them. The table in piece 1 shows what each layer adds.
- **The repository** is the bank's practice system: piece 2 tested the rule with the database switched off, where the doc 04 version couldn't even reach the rule.
- **The domain** is the photocopy: piece 3 points to `leaky_row.py`, where the real ledger (the row) got the scribble saved.
- **The rule of thumb** is piece 4: add each layer when you feel the pain it fixes.

---

*Continued in part 3, `06 fastapi layered architecture and repository pattern_3.md`: section 2 (the repository interface and its two implementations) onward, plus the interview and practice questions for all of doc 06.*
