# 06 — Layered Architecture & the Repository Pattern, part 1 of 3: why layers, the new folders, and how the router connects to every layer (FastAPI)

This is doc 6, and it's a different kind of doc than 03–05. Those were each about one FastAPI *feature* (routers, async SQLAlchemy, Alembic). This one is about *how you organize the code around those features* once an app has more than a couple of routes — specifically, the pattern where routes don't talk to the database directly, but go through a **service** layer (business rules) which in turn goes through a **repository** (an interface, not a specific database) to actually read and write data. This is the same shape as the layered pattern used on the real NPR Intelligence Suite work codebase — API → Services → Domain → Repositories — so this doc builds a small, honest version of it instead of just describing it in the abstract.

Everything below is the real doc 04/05 Accounts API, restructured into these layers, run for real against the same PostgreSQL database — plus a real attempt (including a real bug that showed up and had to be fixed) at proving the whole point of the pattern: that the actual database can be swapped out for a fake one without touching a single route.

This is part 1 of doc 06. It covers why the code is split into layers (section 1), followed straight away by the first follow-up question on section 1 — where the new folders came from, what a router, a service, a repository interface and the domain each are, why there are two `Account` classes, how the router is connected to the service, the repository and the domain, and why the rule isn't just a `Depends`. **Part 2**, `06 fastapi layered architecture and repository pattern_2.md`, continues with the second and third follow-up questions on section 1: why a repository and a domain are needed, a whole application, file by file, run end to end, and whether you need them at all. **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`, covers the repository interface and its two implementations (section 2), wiring it all together (section 3), and swapping the repository (section 4), plus the interview and practice questions for the whole of doc 06.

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

**Follow-up question: "Doc 06 says the rule 'an account's balance can never go negative' ends up copy-pasted into every route — but we have `Depends` for that, right? Then why split into layers again? Under the four-layers diagram, `class Account` is in `app/domain/account.py` — I thought classes like `Account` and `User` were in `models.py`, so why is it in `account.py`? And what is `base.py`? Before this, the folder was `app/` with `__init__.py`, `main.py`, `models.py`, `dependencies.py`, and `routers/` with `__init__.py`, `accounts.py`, `transfers.py`. Where did `repositories/sqlalchemy_repo.py`, `repositories/in_memory.py`, `repositories/base.py` and `services/account_service.py` suddenly come from? What is doc 06 doing, and how is it different from the others? I understood routers, but what is a service, what is a repository interface, and what is the domain? And docs 01–04 explained routers using the `app/` folder, where each router lives in `accounts.py`, `transfers.py` and so on — here, explain how the router is connected to the repositories, the domain and the services, and how it all gets connected in this layered architecture."**

### Simple version

**What doc 06 is doing, and how it's different.** Docs 01–05 each taught one new FastAPI *feature*: routes, validation, routers, the database, Alembic. Doc 06 teaches no new feature. It takes the same Accounts app from docs 04/05 and *re-organizes the code inside it*. Same routes, same database, same JSON out. But the code that used to be piled into `routers/accounts.py` is now sorted into four jobs, and each job has its own folder. That's where the new folders come from. They are not new FastAPI features. They are new *drawers* for code that already existed.

**The four jobs:**

- **Router** (`routers/accounts.py`) — the one you know. It speaks HTTP: it receives the request and sends back JSON. In doc 06 it does nothing else. It no longer touches the database.
- **Service** (`services/account_service.py`) — the rules of the business. "A balance can't be negative." "You can't transfer more money than you have." The service decides *whether* something is allowed. It doesn't know about HTTP, and it doesn't know which database is used.
- **Repository** (`repositories/`) — the only code that stores and fetches data. "Save this account." "Give me account 5."
  - `base.py` is the **repository interface**: a list of the methods every repository must have (`get`, `list`, `add`, `update_balance`), with no real code inside them. It's a promise, not a worker.
  - `sqlalchemy_repo.py` keeps that promise using the real PostgreSQL database.
  - `in_memory.py` keeps the same promise using a plain Python dict, for tests.
- **Domain** (`domain/account.py`) — the plain definition of what an account *is*: an id, a holder, a balance. Every layer hands this same object to the next one.

**The two `Account` classes.** `models.py` still exists, and it still has `Account`. That one is the *database table* (SQLAlchemy). `domain/account.py` has a *second*, plain `Account`: just three fields, with no database attached. In the accounts code, only `sqlalchemy_repo.py` uses the table one. Everything else uses the plain one.

**How the router gets connected to all of this.** Through `Depends`, exactly like doc 03. The route asks for an `AccountService`. `dependencies.py` builds it in a chain: open a database session, wrap it in a repository, wrap the repository in a service, hand the service to the route. Then, when the route runs, each layer calls only the one below it: router → service → repository → database. The answer comes back up as a domain `Account`, and the router turns it into JSON.

**`Depends` vs layers.** They don't compete. `Depends` is *how* a route gets something handed to it. Layers are *where* the code lives. Doc 06 still uses `Depends`: it uses it to hand the service to the route. The rule goes in the service, not in a dependency, because a dependency runs only when an HTTP request comes in. A nightly script or a background job never goes through a route, so it would skip a rule that lives in a dependency. A rule in the service runs no matter who calls it.

### Real-life example

A restaurant:

- **Waiter = router.** Takes your order at the table and brings the plate back. The waiter doesn't cook, and doesn't decide whether the kitchen is allowed to make it.
- **Head chef = service.** Knows the rules: "no peanuts for table 4, they're allergic", "no fish after 10pm". Every order goes through the chef, whether it came from a waiter, a phone call or a delivery app.
- **Storeroom keeper = repository.** Fetches ingredients and puts them away. The chef just says "give me 2 kg of rice". He doesn't care which shelf, fridge or supplier it comes from.
- **The storeroom's order form = `base.py`.** A printed form listing what you can ask the storeroom for: fetch, list, add, update. Whoever runs the storeroom — the main storeroom (PostgreSQL) or a small practice cupboard in the training kitchen (the in-memory dict) — must accept every request on that form.
- **The recipe card's description of "rice" = domain.** What rice *is*. It's the same description whether the rice is in the sack, on the chef's counter or on your plate.
- **The warehouse's stock sheet = `models.py`.** How the warehouse records rice in its own system: shelf code, batch number. Only the storeroom keeper reads that sheet. The chef never sees it.
- **The shift rota = `Depends` in `dependencies.py`.** At the start of every order it decides who works with whom: "this waiter takes orders to this chef, and this chef uses this storeroom." The rota connects the people. It doesn't decide the rules for the food — that's the chef.

### Real-world use case

At work on the NPR Intelligence Suite, the code is split exactly like this: API → Services → Domain → Repositories. The business rules live in services, so a scheduled job, a command-line script and an API route all follow the same rules. Tests replace the real repository with a fake one, so business-logic tests run with no database. And when a data source changes (a table moves to another service, or a cache is added in front of it), only the repository file changes. The routers and services don't change at all.

### Technical deep dive — proven for real

**1. The folders: before (doc 04/05) and after (doc 06).**

Before, as doc 04's "The folder layout now" showed it, with `alembic.ini` and `alembic/` added next to `app/` in doc 05:

```
fast_api/
    alembic.ini
    alembic/
    app/
        __init__.py
        main.py
        models.py
        dependencies.py
        routers/
            __init__.py
            accounts.py
            transfers.py
```

After, in doc 06:

```
fast_api/
    alembic.ini                 <- kept from doc 05
    alembic/                    <- kept from doc 05
    app/
        __init__.py
        main.py                 <- kept from doc 04/05, no changes
        models.py               <- kept: the SQLAlchemy Account table (doc 04)
        dependencies.py         <- kept, plus 2 new functions
        domain/                 <- NEW
            __init__.py
            account.py          <- the plain Account @dataclass
        repositories/           <- NEW
            __init__.py
            base.py             <- the repository interface (AccountRepository)
            sqlalchemy_repo.py  <- the real one: PostgreSQL
            in_memory.py        <- the fake one: a dict
        services/               <- NEW
            __init__.py
            account_service.py  <- AccountService: the business rules
        routers/
            __init__.py
            accounts.py         <- rewritten: calls the service, no SQLAlchemy
            transfers.py        <- unchanged: still uses SQLAlchemy directly
```

What each part does:

- `domain/`, `repositories/`, `services/` — three ordinary folders, made by hand. Nothing generated them. FastAPI doesn't know these folders exist, and the names are a common convention, not something FastAPI requires.
- `__init__.py` in each new folder — the same empty marker file doc 03 explained, so `from app.services.account_service import AccountService` works.
- `models.py` — still here, still the database table. Nothing moved out of it.
- `routers/accounts.py` — same routes as before, but its body now calls the service instead of SQLAlchemy.
- `routers/transfers.py` — left alone on purpose (see the scope note in section 3, in part 3).

The same files, sorted by layer:

![Doc 06's new folders sorted by layer](../diagrams/doc06_folders_and_layers.png)

**2. What each layer is, in code.** The full files are in section 1 above and sections 2–3 (in part 3). Here is the one piece of each that shows its job.

*Router* — HTTP only:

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
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


# list_accounts, get_account, update_balance: see section 3 (in part 3)


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(
    account_in: AccountIn,
    service: AccountService = Depends(get_account_service),
):
    return await service.create_account(account_in.holder, account_in.balance)
```

What each part does:

- `from app.dependencies import ... get_account_service` — `get_account_service` is defined in `app/dependencies.py` (piece 4 below); this line brings it into the router.
- `from app.services.account_service import AccountService` — the service class, used as the type of `service`.
- `from app.domain.account import Account` — the domain `Account`, used as a type in the other routes.
- `class AccountIn(BaseModel)`, `class AccountOut(BaseModel)` — defined right here in the router file, so they need no import: `AccountIn` is the JSON coming in, `AccountOut` the JSON going out.
- `@router.post("", status_code=201, response_model=AccountOut)` — HTTP things: the method, the status code, the JSON shape going out.
- `account_in: AccountIn` — Pydantic reads and checks the JSON body into an `AccountIn` object, same as doc 02. It's not an integer: it holds `account_in.holder` and `account_in.balance`.
- `service: AccountService = Depends(get_account_service)` — the route asks FastAPI to hand it a service. It never builds one itself.
- `return await service.create_account(...)` — the route's whole body. It passes the data on and returns whatever comes back. No `AsyncSession`, no `select`, no `commit` anywhere.

*Service* — the rules:

```python
# app/services/account_service.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class AccountService:
    def __init__(self, repo: AccountRepository):
        self._repo = repo

    async def create_account(self, holder: str, balance: float) -> Account:
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return await self._repo.add(holder, balance)
```

What each part does:

- `from app.repositories.base import AccountRepository` — the service imports the *contract* from `base.py`, never a specific repository. `from app.domain.account import Account` is for the return type.
- `def __init__(self, repo: AccountRepository)` — the service is handed a repository when it's built. The type is `AccountRepository`, the interface from `base.py`, so any repository that keeps the promise is accepted.
- `if balance < 0: raise ValueError(...)` — the business rule. Notice it raises a plain Python `ValueError`, not an `HTTPException`. The service doesn't know HTTP exists.
- `return await self._repo.add(holder, balance)` — once the rule passes, it asks the repository to store the account. It doesn't know which database is underneath.

*Repository interface* — the promise:

```python
# app/repositories/base.py
from abc import ABC, abstractmethod

from app.domain.account import Account


class AccountRepository(ABC):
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

- `from abc import ABC, abstractmethod` — Python's built-in tools for abstract classes. `from app.domain.account import Account` is for the return types.
- `class AccountRepository(ABC)` — a class that can never be used on its own. It only exists to be inherited from.
- `@abstractmethod` on each method — "every repository must write its own version of this". The `...` body means "no code here, on purpose".
- `-> Account` / `-> Account | None` / `-> list[Account]` — every method hands back the *domain* `Account`, never a database row. That's what lets the service stay database-free.

The promise is enforced by Python, not by memory. A repository that forgets one method:

```python
# broken_repo.py
from app.repositories.base import AccountRepository


class HalfFinishedRepository(AccountRepository):
    '''
    forgets update_balance on purpose
    '''

    async def get(self, account_id): ...
    async def list(self, skip, limit): ...
    async def add(self, holder, balance): ...


try:
    HalfFinishedRepository()
except TypeError as exc:
    print("TypeError:", exc)
```

Real output:

```
TypeError: Can't instantiate abstract class HalfFinishedRepository without an implementation for abstract method 'update_balance'
```

*Repository implementations* — two ways to keep the same promise:

```python
# app/repositories/sqlalchemy_repo.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.account import Account
from app.models import Account as AccountModel
from app.repositories.base import AccountRepository


class SqlAlchemyAccountRepository(AccountRepository):
    # __init__, _to_domain, get, list, update_balance: see section 2 (in part 3)

    async def add(self, holder: str, balance: float) -> Account:
        row = AccountModel(holder=holder, balance=balance)
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return self._to_domain(row)
```

```python
# app/repositories/in_memory.py
from app.domain.account import Account
from app.repositories.base import AccountRepository


class InMemoryAccountRepository(AccountRepository):
    # __init__, get, list, update_balance: see section 2 (in part 3)

    async def add(self, holder: str, balance: float) -> Account:
        account = Account(id=self._next_id, holder=holder, balance=balance)
        self._accounts[self._next_id] = account
        self._next_id += 1
        return account
```

What each part does:

- `class ...(AccountRepository)` in both, after `from app.repositories.base import AccountRepository` — both sign the contract from `base.py`.
- `from app.models import Account as AccountModel` — only in `sqlalchemy_repo.py`: the database table, nicknamed `AccountModel` so it doesn't clash with the domain `Account`.
- Same method name, same arguments, same return type (`Account`) in both — that's the promise from `base.py`.
- `AccountModel(...)`, `commit`, `refresh` — the real one writes a row to PostgreSQL through SQLAlchemy (doc 04).
- `return self._to_domain(row)` — converts the database row into a plain domain `Account` before handing it back.
- `self._accounts[self._next_id] = account` — the fake one just puts it in a dict.

*Domain* — what an account is:

```python
# app/domain/account.py
from dataclasses import dataclass


@dataclass
class Account:
    id: int
    holder: str
    balance: float
```

What each part does:

- `from dataclasses import dataclass` — Python's built-in `dataclass` helper; the only import this file has.
- `@dataclass` — writes `__init__`, `__repr__` and `__eq__` for you (explained in section 1 above).
- `id`, `holder`, `balance` — the three facts that make an account. No table name, no columns, no FastAPI, no Pydantic.

**3. Why there are two `Account` classes.** `models.py` was not replaced. It still holds the table:

```python
# app/models.py (unchanged from doc 04)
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

Side by side, the two classes behave very differently:

```python
# two_accounts.py
from app.domain.account import Account
from app.models import Account as AccountModel

print("=== app/models.py Account (the database table) ===")
print("table name:", AccountModel.__tablename__)
print("columns   :", [c.name for c in AccountModel.__table__.columns])
row = AccountModel(holder="Ravi Kumar", balance=5000.0)
print("new row   :", row, "| id before saving:", row.id)
print("hidden SQLAlchemy state attached:", hasattr(row, "_sa_instance_state"))

print("=== app/domain/account.py Account (plain Python) ===")
a = Account(id=1, holder="Ravi Kumar", balance=5000.0)
print("object    :", a)
print("equal to an identical one:", a == Account(id=1, holder="Ravi Kumar", balance=5000.0))
print("knows about any table?   :", hasattr(Account, "__tablename__"))
```

What each part does:

- `from app.models import Account as AccountModel` — both classes are called `Account`, so one gets a nickname when both are imported in the same file. `sqlalchemy_repo.py` uses the exact same nickname.
- `AccountModel.__tablename__`, `__table__.columns` — the table version knows its table and its columns.
- `row.id` before saving — the database hasn't given it an id yet.
- `_sa_instance_state` — a hidden attribute SQLAlchemy attaches to every row object to track changes.
- `a == Account(...)` and `hasattr(Account, "__tablename__")` — the domain version compares by value and knows nothing about any table.

Real output:

```
=== app/models.py Account (the database table) ===
table name: accounts
columns   : ['id', 'holder', 'balance']
new row   : <app.models.Account object at 0x7f57e6b76510> | id before saving: None
hidden SQLAlchemy state attached: True
=== app/domain/account.py Account (plain Python) ===
object    : Account(id=1, holder='Ravi Kumar', balance=5000.0)
equal to an identical one: True
knows about any table?   : False
```

And who imports which one, searched for real across the doc 06 accounts code with `grep -rn "^from app.domain.account import\|^from app.models import" app`:

```
app/repositories/base.py:3:from app.domain.account import Account
app/repositories/in_memory.py:1:from app.domain.account import Account
app/repositories/sqlalchemy_repo.py:4:from app.domain.account import Account
app/repositories/sqlalchemy_repo.py:5:from app.models import Account as AccountModel
app/routers/accounts.py:5:from app.domain.account import Account
app/services/account_service.py:1:from app.domain.account import Account
```

Only one line in the accounts code imports `app.models`: line 5 of `sqlalchemy_repo.py`. That file is the border. Its `_to_domain()` turns the table row into the plain `Account`, and nothing above it ever sees a database object. (Outside the accounts code, `alembic/env.py` still imports `Base` from `app.models` to read the table shapes, and `routers/transfers.py` still uses it directly — both unchanged from doc 05.)

**4. How the router is connected to the service, the repository and the domain.** `app/main.py` doesn't change in doc 06: it still plugs the router in with `app.include_router(accounts.router)`, the line from doc 03. The new connections are all in `dependencies.py`:

```python
# app/dependencies.py (the parts used here; Pagination, verify_api_key and get_account_or_404 are in the same file)
from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.repositories.base import AccountRepository
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
from app.services.account_service import AccountService

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
    return SqlAlchemyAccountRepository(db)


def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
    return AccountService(repo)
```

What each part does:

- The `from app.repositories...` and `from app.services...` lines — `dependencies.py` is the one file that imports the real repository *and* the service, because it's the file that connects them.
- `DATABASE_URL`, `engine`, `SessionLocal` — unchanged from doc 04.
- `get_db()` — unchanged from doc 04. Opens one database session per request.
- `get_account_repository(db = Depends(get_db))` — receives that session and wraps it in the real repository. This is the *only* line in the app that picks PostgreSQL. Section 4 (in part 3) swaps it for the in-memory one without touching anything else.
- `get_account_service(repo = Depends(get_account_repository))` — receives the repository and wraps it in the service. **This is the `get_account_service` that `routers/accounts.py` imports.**
- And in the router, `service: AccountService = Depends(get_account_service)` — the route asks for the last link of the chain. FastAPI walks the chain backwards for it: to build the service it needs a repository, to build the repository it needs a session.

So there are two steps on every request. Step A: FastAPI builds the chain. Step B: the route runs and each layer calls the one below it:

![How routers/accounts.py is connected to the service, the repository and the domain](../diagrams/doc06_how_router_connects.png)

Step A, proven for real. This script adds one print inside the repository's and the service's `__init__`, then sends one request to the real app against PostgreSQL:

```python
# wiring_chain.py
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
from app.services.account_service import AccountService

original_repo_init = SqlAlchemyAccountRepository.__init__
original_service_init = AccountService.__init__


def traced_repo_init(self, session):
    print(f"  b. get_account_repository(): got {type(session).__name__} from get_db, building {type(self).__name__}")
    original_repo_init(self, session)


def traced_service_init(self, repo):
    print(f"  c. get_account_service(): got {type(repo).__name__}, building {type(self).__name__}")
    original_service_init(self, repo)


SqlAlchemyAccountRepository.__init__ = traced_repo_init
AccountService.__init__ = traced_service_init

with TestClient(app) as client:
    print("  a. POST /accounts arrives; FastAPI sees create_account needs Depends(get_account_service)")
    r = client.post("/accounts", json={"holder": "Ravi Kumar", "balance": 5000})
    print(f"  d. route create_account() ran with the service -> {r.status_code} {r.json()}")
```

What each part does:

- `original_repo_init = ...__init__` — keeps the real `__init__` so the traced one can still call it.
- `traced_repo_init`, `traced_service_init` — print what they were handed, then do the normal work.
- `SqlAlchemyAccountRepository.__init__ = traced_repo_init` — swaps in the printing version for this test only. No app file was changed.
- Line `a.` is printed by the test script just before sending; `d.` just after the response comes back.

Real output:

```
  a. POST /accounts arrives; FastAPI sees create_account needs Depends(get_account_service)
  b. get_account_repository(): got AsyncSession from get_db, building SqlAlchemyAccountRepository
  c. get_account_service(): got SqlAlchemyAccountRepository, building AccountService
  d. route create_account() ran with the service -> 201 {'id': 2, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

(The `id` is 2 because an earlier test had already saved one account in this database.) The session went into the repository, the repository went into the service, and the service went into the route — all by `Depends`, with no `SqlAlchemyAccountRepository(...)` or `AccountService(...)` written inside any route.

Step B, proven for real. This script replaces the repository with a printing in-memory one (the same `dependency_overrides` as section 4, in part 3) and adds prints around the service's `create_account`:

```python
# trace_one_request.py
from fastapi.testclient import TestClient

from app.dependencies import get_account_repository
from app.main import app
from app.repositories.in_memory import InMemoryAccountRepository
from app.services.account_service import AccountService


class TracedRepository(InMemoryAccountRepository):
    '''
    the in-memory repository, plus one print per call
    '''

    async def add(self, holder, balance):
        print(f"  3. REPOSITORY add(): storing holder={holder!r}, balance={balance}")
        account = await super().add(holder, balance)
        print(f"  4. REPOSITORY add(): stored, handing back {account}")
        return account


original_create = AccountService.create_account


async def traced_create(self, holder, balance):
    print(f"  2. SERVICE create_account(): checking the rule (balance={balance} must not be negative)")
    account = await original_create(self, holder, balance)
    print(f"  5. SERVICE create_account(): rule passed, returning {account}")
    return account


AccountService.create_account = traced_create
repo = TracedRepository()
app.dependency_overrides[get_account_repository] = lambda: repo

with TestClient(app) as client:
    print("  1. ROUTER: POST /accounts arrives, Pydantic checks the JSON body, the route calls the service")
    r = client.post("/accounts", json={"holder": "Ravi Kumar", "balance": 5000})
    print(f"  6. ROUTER: response_model=AccountOut turns the Account into JSON -> {r.status_code} {r.json()}")
app.dependency_overrides.clear()
```

What each part does:

- `class TracedRepository(InMemoryAccountRepository)` — the in-memory repository with a print before and after `add()`. `super().add(...)` does the real storing.
- `traced_create` — prints before and after the real `AccountService.create_account`.
- `app.dependency_overrides[get_account_repository] = lambda: repo` — Step A now builds the service around this repository instead of the PostgreSQL one.
- Lines 1 and 6 are printed by the test script, just before sending and just after the response.

Real output:

```
  1. ROUTER: POST /accounts arrives, Pydantic checks the JSON body, the route calls the service
  2. SERVICE create_account(): checking the rule (balance=5000.0 must not be negative)
  3. REPOSITORY add(): storing holder='Ravi Kumar', balance=5000.0
  4. REPOSITORY add(): stored, handing back Account(id=1, holder='Ravi Kumar', balance=5000.0)
  5. SERVICE create_account(): rule passed, returning Account(id=1, holder='Ravi Kumar', balance=5000.0)
  6. ROUTER: response_model=AccountOut turns the Account into JSON -> 201 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

Down through router → service → repository, and the same domain `Account(id=1, ...)` object handed back up through every layer until `response_model=AccountOut` turns it into JSON.

**5. `Depends` vs layers: why the rule isn't just a dependency.** Here the rule is written both ways. First as a dependency, then the same rows go through the service:

```python
# depends_vs_service.py
import asyncio

from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.repositories.in_memory import InMemoryAccountRepository
from app.services.account_service import AccountService


class NewAccount(BaseModel):
    holder: str
    balance: float


def balance_not_negative(body: NewAccount) -> NewAccount:
    '''
    the same rule, written as a dependency instead
    '''
    if body.balance < 0:
        raise HTTPException(status_code=400, detail="balance cannot be negative")
    return body


repo = InMemoryAccountRepository()
app = FastAPI()


@app.post("/accounts", status_code=201)
async def create_account(body: NewAccount = Depends(balance_not_negative)):
    return await repo.add(body.holder, body.balance)


rows = [("Priya Shah", 3000.0), ("Bad Import", -750.0)]


async def nightly_import_without_service():
    '''
    a plain python job, no http request involved
    '''
    for holder, balance in rows:
        print("  saved:", await repo.add(holder, balance))


async def nightly_import_with_service():
    '''
    the same job, but going through the service
    '''
    service = AccountService(InMemoryAccountRepository())
    for holder, balance in rows:
        try:
            print("  saved:", await service.create_account(holder, balance))
        except ValueError as exc:
            print("  rejected:", holder, "->", exc)


print("=== 1. an HTTP request: the dependency runs ===")
with TestClient(app) as client:
    r = client.post("/accounts", json={"holder": "Ravi Kumar", "balance": -500})
    print(" ", r.status_code, r.json())

print("=== 2. the nightly import job, with the rule only in the dependency ===")
asyncio.run(nightly_import_without_service())

print("=== 3. the same job, going through AccountService ===")
asyncio.run(nightly_import_with_service())
```

What each part does:

- `balance_not_negative` — the rule as a dependency. It raises `HTTPException`, because a dependency lives in the HTTP world.
- `Depends(balance_not_negative)` — the route gets the rule for free. This part works fine.
- `nightly_import_without_service()` — a plain Python job, like a script that loads accounts from a bank's CSV file every night. It calls the repository directly. There is no request, so no dependency runs.
- `nightly_import_with_service()` — the same rows, but through `AccountService`.
- `asyncio.run(...)` — runs an `async` function from plain Python, outside FastAPI.

Real output:

```
=== 1. an HTTP request: the dependency runs ===
  400 {'detail': 'balance cannot be negative'}
=== 2. the nightly import job, with the rule only in the dependency ===
  saved: Account(id=1, holder='Priya Shah', balance=3000.0)
  saved: Account(id=2, holder='Bad Import', balance=-750.0)
=== 3. the same job, going through AccountService ===
  saved: Account(id=1, holder='Priya Shah', balance=3000.0)
  rejected: Bad Import -> balance cannot be negative
```

The dependency protected the HTTP route (400), but the nightly job saved `-750.0`, because dependencies only run for requests. Through the service, the same bad row was rejected. That's the whole answer: `Depends` *delivers* things to routes, including the service itself (`get_account_service`). The service is where the rule *lives*, so every caller — route, script, background job — hits it.

### Connecting back

- **Doc 03** gave you routers (split by *topic*: accounts, transfers) and `Depends`. Doc 06 splits one topic by *job* (HTTP, rules, storage, the data's shape), and uses doc 03's `Depends` as the wiring between those jobs.
- **Doc 04** gave you `models.py` and `get_db`. Both are still here: in the accounts code, `models.py` is now read only by `sqlalchemy_repo.py`, and `get_db` is the first link of the chain.
- **Doc 05's** Alembic is untouched: it still reads `Base` from `models.py`.
- **Section 4 (in part 3)** uses this wiring for its real purpose: one `dependency_overrides` line replaces the repository, and the router, the service and the domain don't change at all.

---

*Continued in part 2, `06 fastapi layered architecture and repository pattern_2.md`: the second follow-up question on section 1 — why a repository and a domain are needed, and a whole application run end to end. Sections 2–4 and the interview and practice questions are in part 3.*
