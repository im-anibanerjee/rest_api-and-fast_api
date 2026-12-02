# 06 — Layered Architecture & the Repository Pattern (FastAPI)

This is doc 6, and it's a different kind of doc than 03–05. Those were each about one FastAPI *feature* (routers, async SQLAlchemy, Alembic). This one is about *how you organize the code around those features* once an app has more than a couple of routes — specifically, the pattern where routes don't talk to the database directly, but go through a **service** layer (business rules) which in turn goes through a **repository** (an interface, not a specific database) to actually read and write data. This is the same shape as the layered pattern used on the real NPR Intelligence Suite work codebase — API → Services → Domain → Repositories — so this doc builds a small, honest version of it instead of just describing it in the abstract.

Everything below is the real doc 04/05 Accounts API, restructured into these layers, run for real against the same PostgreSQL database — plus a real attempt (including a real bug that showed up and had to be fixed) at proving the whole point of the pattern: that the actual database can be swapped out for a fake one without touching a single route.

---

## 1. Why split into layers at all

### Simple version

Right now, in doc 05's `routers/accounts.py`, a route function does three things at once: it validates input (sort of — Pydantic mostly handles that), it decides what's *allowed* to happen, and it talks directly to SQLAlchemy to make it happen. That's fine for four routes. It stops being fine once "what's allowed to happen" gets complicated — for example, "an account's balance can never go negative" — because that rule ends up copy-pasted into every route that touches balance, instead of living in exactly one place.

### Real-life example

Think of a bank teller window. The teller (the route) takes your request. The teller doesn't personally walk into the vault and move cash around — there's a back-office process (the service) that checks the rules ("is this transfer actually allowed?"), and *that* process doesn't care whether your account record lives on paper, in a mainframe, or in a cloud database (the repository) — it just knows how to ask for an account and get one back.

### Real-world use case

This is exactly the shape used at work on the NPR Intelligence Suite: routers stay thin and only handle HTTP concerns, services hold the actual business logic, and repositories are the only code that knows what database (or API, or file, or cache) is really underneath. The practical payoff isn't philosophical — it's that tests for business logic don't need a real database at all, and swapping a data source (say, moving a table to a different service, or adding a cache in front of it) touches one file instead of every route that happens to use that data.

### Technical deep dive — proven for real

The four layers, bottom to top:

![The four layers top (HTTP) to bottom (plain data): ROUTER (routers/accounts.py, HTTP concerns only) calls down into SERVICE (AccountService, business rules like balance can never go negative) which calls down into the REPOSITORY interface (AccountRepository ABC, the "USB port": add/get/list/update_balance) which calls down into DOMAIN (Account @dataclass, plain Python with no SQLAlchemy or Pydantic) - and on the right, the same repository interface satisfied by two swappable implementations, SqlAlchemyAccountRepository for production against real PostgreSQL and InMemoryAccountRepository for tests against a plain dict, swapped in with one line of app.dependency_overrides and no change to any route, service, or domain code](../diagrams/doc06_layered_architecture.png)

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

## 2. The repository interface, and two real implementations of it

### Simple version

An "interface" in Python isn't a language keyword — it's a base class made of `@abstractmethod`s that can never be instantiated on its own (`ABC` enforces that). Anything that inherits from it and fills in every abstract method counts as "a valid `AccountRepository`," and nothing above it cares which one it actually got.

### Real-life example

A USB port is an interface. Your laptop doesn't need fifteen different kinds of ports for fifteen different kinds of mice — any device that honors the USB spec plugs into the one port. `AccountRepository` is the "spec"; `SqlAlchemyAccountRepository` and `InMemoryAccountRepository` below are two different "devices" that both honor it.

### Real-world use case

This is what makes a repository swappable in practice, not just in theory: a real PostgreSQL-backed one for production, and a plain-dict in-memory one for fast tests that don't need a real database spun up at all.

### Technical deep dive — proven for real

```python
# app/repositories/in_memory.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class InMemoryAccountRepository(AccountRepository):
    """A plain Python dict standing in for a database - same idea as
    doc 03's accounts dict, but now behind the same interface the real
    database-backed repository below also implements."""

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

```python
# app/repositories/sqlalchemy_repo.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.account import Account
from app.models import Account as AccountModel
from app.repositories.base import AccountRepository


class SqlAlchemyAccountRepository(AccountRepository):
    """The real database-backed repository - same interface as
    InMemoryAccountRepository above, but every method actually talks to
    PostgreSQL through the AsyncSession from doc 04/05."""

    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, row: AccountModel) -> Account:
        """Converts a SQLAlchemy ORM row into a plain domain Account -
        this is the one place the ORM-specific object type stops
        existing; everything above this repository only ever sees the
        plain Account dataclass."""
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

Note `AccountModel._to_domain`: this is the one spot in the whole app where a SQLAlchemy ORM object (`app.models.Account`) gets converted into the framework-agnostic domain object (`app.domain.account.Account`). Everything above this repository — the service, the routers, the response models — only ever sees the plain dataclass.

### Connecting back

This directly extends doc 04's `Account` ORM model and doc 05's Alembic-managed `accounts` table — nothing about the database itself changed. What changed is that the router no longer imports `app.models.Account` or `AsyncSession` at all; it only knows about the domain `Account` and the `AccountService`.

---

## 3. Wiring it together: the one line that decides the backing store

### Simple version

`app/dependencies.py` already had `get_db` (doc 04) — a dependency that hands out a database session. This doc adds two more dependencies on top of it, the same "a dependency with its own dependency" pattern doc 03 introduced with `get_account_or_404(db: AsyncSession = Depends(get_db))`.

### Real-life example

It's a chain of hand-offs: FastAPI resolves `get_db` first (open a session), hands it to `get_account_repository` (wrap the session in the real repository), hands *that* to `get_account_service` (wrap the repository in the service) — and the route only ever asks for the last link in that chain.

### Real-world use case

Having this as its own small function, instead of constructing `SqlAlchemyAccountRepository(db)` inline inside every route, is what makes section 5's swap possible at all — there has to be a single named dependency to override.

### Technical deep dive — proven for real

```python
# app/dependencies.py (new additions)
from app.repositories.base import AccountRepository
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
from app.services.account_service import AccountService


def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
    """A dependency with its own dependency, same pattern as get_db itself:
    FastAPI resolves get_db first, hands the session here, and we wrap it in
    the SQLAlchemy-backed repository. This is the ONE place in the whole app
    that decides which concrete repository backs the interface - swap this
    one line (or override it, see section 5) and every route downstream is
    talking to a different backing store without knowing it."""
    return SqlAlchemyAccountRepository(db)


def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
    return AccountService(repo)


async def get_account_or_404(account_id: int, service: AccountService = Depends(get_account_service)):
    account = await service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
```

And the router, rewritten to go through the service instead of SQLAlchemy directly:

```python
# app/routers/accounts.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from app.dependencies import Pagination, get_account_or_404, get_account_service
from app.domain.account import Account
from app.services.account_service import AccountService

router = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    # from_attributes=True still matters here even though nothing SQLAlchemy
    # is involved anymore - it's what lets this model read fields off the
    # plain Account *dataclass* the service/repository hand back, not just
    # off a dict. The router has no idea (and no way to tell) whether that
    # dataclass came from Postgres or from a plain Python dict.
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router.get("", response_model=list[AccountOut])
async def list_accounts(
    pagination: Pagination = Depends(),
    service: AccountService = Depends(get_account_service),
):
    return await service.list_accounts(pagination.skip, pagination.limit)


@router.get("/{account_id}", response_model=AccountOut)
async def get_account(account: Account = Depends(get_account_or_404)):
    return account


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(
    account_in: AccountIn,
    service: AccountService = Depends(get_account_service),
):
    return await service.create_account(account_in.holder, account_in.balance)


@router.patch("/{account_id}/balance", response_model=AccountOut)
async def update_balance(
    new_balance: float,
    account: Account = Depends(get_account_or_404),
    service: AccountService = Depends(get_account_service),
):
    return await service.update_balance(account.id, new_balance)
```

Verified for real against the live PostgreSQL database, going through the full router → service → repository → SQLAlchemy chain:

```
CREATE 201 {'id': 1, 'holder': 'Layered Larry', 'balance': 500.0}
GET 200 {'id': 1, 'holder': 'Layered Larry', 'balance': 500.0}
LIST 200 [{'id': 1, 'holder': 'Layered Larry', 'balance': 500.0}]
PATCH 200 {'id': 1, 'holder': 'Layered Larry', 'balance': 750.0}
404 404 {'detail': 'Account 999999 not found'}
```

Identical behavior to doc 04/05's direct-SQLAlchemy version — which is the point: this refactor changed *where* the logic lives, not what the API does.

**Scope note:** `routers/transfers.py` was deliberately left talking to SQLAlchemy directly in this app, rather than also being pushed through a repository. Not every route earns this treatment — `transfers` is a single simple two-row update with no independent business rule of its own yet, and forcing every last endpoint through a repository "because the pattern exists" is how you end up with ceremony instead of value. Layer the parts of an app that actually benefit from it (here, `accounts`, because section 5 needs a swappable backing store); leave the rest alone until it actually grows a reason to change.

### Connecting back

This is the dependency-injection mechanism from doc 03 section 7 (`app.dependency_overrides`), used here for the first time for its real purpose instead of just being described.

---

## 4. The actual proof: swapping the repository with `app.dependency_overrides`

### Simple version

The whole reason this pattern exists is the claim "you can swap the backing store without touching a route." A claim like that is worth actually testing, not just believing.

### Real-life example

It's like unplugging a real keyboard and plugging in a different brand, mid-task, and checking the laptop still types correctly — if it only works with one specific keyboard, the "interface" wasn't really an interface.

### Real-world use case

This is exactly what you'd do in a real test suite: override `get_account_repository` to return `InMemoryAccountRepository()` so your tests for the *business logic* run in milliseconds and need no real database at all, while production keeps using the real `SqlAlchemyAccountRepository`.

### Technical deep dive — tested for real, including a real bug

First attempt — override the dependency with a plain `lambda` that builds a fresh repository:

```python
from app.dependencies import get_account_repository
from app.repositories.in_memory import InMemoryAccountRepository

app.dependency_overrides[get_account_repository] = lambda: InMemoryAccountRepository()

with TestClient(app) as client:
    r = client.post("/accounts", json={"holder": "In-Memory Ivy", "balance": 100})
    print("CREATE", r.status_code, r.json())
    acc_id = r.json()["id"]
    r = client.get(f"/accounts/{acc_id}")
    print("GET", r.status_code, r.json())
```

Real output:

```
CREATE (in-memory) 201 {'id': 1, 'holder': 'In-Memory Ivy', 'balance': 100.0}
GET (in-memory)    404 {'detail': 'Account 1 not found'}
LIST (in-memory)   200 []
```

That's a real bug, caught by actually running it rather than assuming the pattern "just works": `GET` immediately after `CREATE` couldn't find the account it had just created. The reason is the same mechanism that makes dependency injection useful in the first place — FastAPI calls `get_account_repository` fresh, once per request, exactly like it calls the real one. `lambda: InMemoryAccountRepository()` builds a *brand-new, empty* dict on every single call. The `CREATE` request got its own private dict with one account in it; the `GET` request got a *different*, empty dict a moment later. The real `SqlAlchemyAccountRepository` doesn't have this problem because its "memory" is the actual Postgres database — a single shared thing sitting outside the app entirely — not something that lives inside the repository object itself.

The fix: override with a function that always returns the *same* instance, so the in-memory dict is shared across requests the same way the real database is:

```python
shared_repo = InMemoryAccountRepository()
app.dependency_overrides[get_account_repository] = lambda: shared_repo

with TestClient(app) as client:
    r = client.post("/accounts", json={"holder": "In-Memory Ivy", "balance": 100})
    print("CREATE", r.status_code, r.json())
    acc_id = r.json()["id"]
    r = client.get(f"/accounts/{acc_id}")
    print("GET", r.status_code, r.json())
    r = client.get("/accounts")
    print("LIST", r.status_code, r.json())
    r = client.patch(f"/accounts/{acc_id}/balance", params={"new_balance": 999})
    print("PATCH", r.status_code, r.json())
    r = client.get("/accounts/999999")
    print("404", r.status_code, r.json())
```

Real output, this time correct:

```
CREATE (in-memory) 201 {'id': 1, 'holder': 'In-Memory Ivy', 'balance': 100.0}
GET (in-memory)    200 {'id': 1, 'holder': 'In-Memory Ivy', 'balance': 100.0}
LIST (in-memory)   200 [{'id': 1, 'holder': 'In-Memory Ivy', 'balance': 100.0}]
PATCH (in-memory)  200 {'id': 1, 'holder': 'In-Memory Ivy', 'balance': 999.0}
404 (in-memory)    404 {'detail': 'Account 999999 not found'}
```

Same routes, same service, same `AccountOut` response model, same 404 behavior — running against a plain Python dict with no database involved at all. Then, clearing the override and confirming the real Postgres data was never touched by any of this:

```python
app.dependency_overrides.clear()

with TestClient(app) as client:
    r = client.get("/accounts/1")
    print(r.status_code, r.json())
```

```
200 {'id': 1, 'holder': 'Layered Larry', 'balance': 750.0}
```

The Postgres-backed account from section 3 is exactly as it was left — the in-memory detour never touched it, because it's a completely separate repository instance behind the same interface.

### Connecting back

This is the concrete version of the sentence from doc 03 section 7 about `verify_api_key`/`get_db` overrides being "handy for testing" — here it's not a side note, it's the entire reason this doc's architecture exists. This is also, practically, how the real NPR Intelligence Suite codebase's test suite avoids needing a real database for most of its tests: the same override mechanism, against the same kind of repository interface.

---

## Interview questions

1. What's the actual difference between a service and a repository in this pattern — why aren't they the same layer?
2. Why does `AccountRepository` inherit from `ABC`, and what would happen if you tried to instantiate `AccountRepository()` directly?
3. Where exactly does the conversion from a SQLAlchemy ORM row to a plain domain object happen, and why does it matter that it happens in exactly one place?
4. Why does `AccountService.create_account` check `balance < 0` even though `AccountIn` (the Pydantic model) already enforces `ge=0` at the HTTP boundary?
5. What does `ConfigDict(from_attributes=True)` actually require of the object passed into a response model — does it have to be a SQLAlchemy row specifically?
6. Explain, in your own words, why `lambda: InMemoryAccountRepository()` produced a different result than `lambda: shared_repo` when both were used as a `dependency_overrides` value.
7. Why doesn't the real `SqlAlchemyAccountRepository` have the same "fresh instance per request" problem the first in-memory attempt did?
8. What's the actual mechanism that makes `app.dependency_overrides[get_account_repository] = ...` affect `get_account_service` and `get_account_or_404`, when neither of those was overridden directly?
9. Why was `routers/transfers.py` deliberately left out of this refactor — what would justify giving it its own repository later?
10. If `AccountService` needed to call a second repository (say, a `TransactionLogRepository`) in addition to `AccountRepository`, where would that second dependency be wired in, and would anything about the router need to change?

## Practice questions

1. **Add a `TransferService` behind a `TransferRepository` interface**, following the exact same four-layer shape as `AccountService`/`AccountRepository`, and rewire `routers/transfers.py` to use it instead of calling SQLAlchemy directly. Verify the transfer route still works identically against the real Postgres database.
2. **Add a business rule that can only live in the service layer.** Make `AccountService.update_balance` reject a balance that would put the account below some minimum (say, an overdraft limit of your choosing) by raising a `ValueError`, and update the route to turn that into an HTTP 400. Prove it rejects the bad update and still allows a valid one, against the real database.
3. **Write your own second repository.** Implement a `JsonFileAccountRepository` that persists accounts to a local JSON file instead of a dict or a database, implementing the exact same `AccountRepository` interface. Swap it in with `dependency_overrides` the same way this doc swapped in the in-memory one, and prove the same routes work against it.
4. **Reproduce the "fresh instance" bug yourself, on purpose, in a new spot.** Add a second in-memory-backed dependency somewhere in the app (your choice), override it with a lambda that builds a fresh instance each time, and show — with real captured output — the same kind of data loss this doc's section 4 found. Then fix it the same way.
5. **Make `get_account_service` itself overridable instead of `get_account_repository`.** Override `get_account_service` directly with a lambda returning `AccountService(InMemoryAccountRepository())`, and explain in writing why this produces the exact same result as overriding `get_account_repository` — and under what circumstances overriding the *service* instead of the *repository* would actually be the more useful choice (hint: think about what you'd do if the service's business logic itself needed to be faked, not just its data).

### How to run the practice code and test

Same two app-running options as every doc before this one (`TestClient`, or a real `uvicorn` server — see doc 04's "How to run" section for both). The `dependency_overrides` swap only makes sense with `TestClient` (or any in-process test), since it's a Python-level override of the running `app` object:

```python
from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_account_repository
from app.repositories.in_memory import InMemoryAccountRepository

shared_repo = InMemoryAccountRepository()
app.dependency_overrides[get_account_repository] = lambda: shared_repo

with TestClient(app) as client:
    ...  # exercise routes here, against the fake repository

app.dependency_overrides.clear()  # always clear it when you're done
```

## How the output in this doc was actually captured

Every CRUD call shown — both the Postgres-backed run in section 3 and both in-memory runs in section 4 (the buggy first attempt and the fixed second attempt) — was actually executed with `TestClient` against the real running app, with the real PostgreSQL database from docs 04/05 behind it. The bug in section 4 wasn't written to illustrate a point; it's exactly what happened the first time this doc's demo was run, caught by the mismatch between `CREATE`'s response and the immediately following `GET`'s 404, and then root-caused and fixed before being written up. The final `GET /accounts/1` call showing the Postgres account untouched after the in-memory detour was also run for real, confirming the two repositories never shared any state.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 07 (OAuth2 & JWT authentication) without waiting.*
