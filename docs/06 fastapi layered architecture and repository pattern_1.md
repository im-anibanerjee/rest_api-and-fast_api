# 06 — Layered Architecture & the Repository Pattern, part 1 of 3: what each layer is, how they connect, and why you'd use them (FastAPI)

This is doc 6, and it's a different kind of doc than 03–05. Those were each about one FastAPI *feature* (routers, async SQLAlchemy, Alembic). This one is about *how you organize the code around those features* once an app has more than a couple of routes — specifically, the pattern where routes don't talk to the database directly, but go through a **service** layer (business rules) which in turn goes through a **repository** (an interface, not a specific database) to actually read and write data. This is the same shape as the layered pattern used on the real NPR Intelligence Suite work codebase — API → Services → Domain → Repositories — so this doc builds a small, honest version of it instead of just describing it in the abstract.

Everything below is the real doc 04/05 Accounts API, restructured into these layers, run for real against the same PostgreSQL database — plus a real attempt (including a real bug that showed up and had to be fixed) at proving the whole point of the pattern: that the actual database can be swapped out for a fake one without touching a single route.

This is part 1 of doc 06. It explains the ideas first, before the full code: what doc 06 is doing (section 1), the four layers in plain words (section 2), where the new folders came from (section 3), how the router connects to every layer (section 4), why a service and not just `Depends` (section 5), why a repository (section 6), why a domain (section 7), and whether you need them at all (section 8). **Part 2**, `06 fastapi layered architecture and repository pattern_2.md`, puts it all together as one whole application, run end to end (section 9), then the original "why split into layers" deep dive (section 10). **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`, has the repository interface and its two implementations (section 11), wiring it together (section 12), swapping the repository (section 13), and the interview and practice questions.

**Your questions on this doc, and where each one is answered:**

- "Doc 06 says the rule 'an account's balance can never go negative' ends up copy-pasted into every route — but we have `Depends` for that, right? Then why split into layers again? Under the four-layers diagram, `class Account` is in `app/domain/account.py` — I thought classes like `Account` and `User` were in `models.py`, so why is it in `account.py`? And what is `base.py`? Before this, the folder was `app/` with `__init__.py`, `main.py`, `models.py`, `dependencies.py`, and `routers/` with `__init__.py`, `accounts.py`, `transfers.py`. Where did `repositories/sqlalchemy_repo.py`, `repositories/in_memory.py`, `repositories/base.py` and `services/account_service.py` suddenly come from? What is doc 06 doing, and how is it different from the others? I understood routers, but what is a service, what is a repository interface, and what is the domain? And docs 01–04 explained routers using the `app/` folder, where each router lives in `accounts.py`, `transfers.py` and so on — here, explain how the router is connected to the repositories, the domain and the services, and how it all gets connected in this layered architecture." — sections 1–5.
- "I understood that routers only handle HTTP and call the services, services call the repositories, and repositories then call the domain, or something like that. But I'm still confused: why do we need repositories, and why do we need the domain? What are they, and what is their use? I understand a repository is basically an abstract class that has to be implemented, but what is the use of that abstract class? And I still don't understand what the domain is. Can you show a whole application — the file structure, the code structure, what calls what, and how the flow goes end to end? Also: in `create_account`, you pass `service: AccountService = Depends(get_account_service)`, so `service` gets its value from `get_account_service` — but I couldn't find `get_account_service` anywhere. And the code in part 1 of doc 06 uses `AccountIn` and `AccountService` but doesn't show the `import` lines for them, which makes it hard to understand. Please add those too." — sections 2, 3, 6, 7 and 9.
- "Do we need the repository and the domain at all? Routers can simply have the functions and go to the database using SQLAlchemy. I understand that we keep the services separate from the routers, and the routers call the services using `Depends`. But what is the use of the domain and the repositories? I'm still not getting it." — section 8.

---

## 1. What doc 06 is doing, and how it's different

### Simple version

**What doc 06 is doing, and how it's different.** Docs 01–05 each taught one new FastAPI *feature*: routes, validation, routers, the database, Alembic. Doc 06 teaches no new feature. It takes the same Accounts app from docs 04/05 and *re-organizes the code inside it*. Same routes, same database, same JSON out. But the code that used to be piled into `routers/accounts.py` is now sorted into four jobs, and each job has its own folder. That's where the new folders come from. They are not new FastAPI features. They are new *drawers* for code that already existed.

### Real-life example

Think of a restaurant that gets busier. At first one cook takes the order, decides what's allowed, and fetches from the shelf. As it grows, the same kitchen is reorganised: a waiter takes orders, a chef decides, a storeroom keeper fetches. Same menu, same food — only who does which job has changed. Doc 06 does exactly that to the Accounts app.

### Real-world use case

At work on the NPR Intelligence Suite, the code is split exactly like this: API → Services → Domain → Repositories. The business rules live in services, so a scheduled job, a command-line script and an API route all follow the same rules. Tests replace the real repository with a fake one, so business-logic tests run with no database. And when a data source changes (a table moves to another service, or a cache is added in front of it), only the repository file changes. The routers and services don't change at all.

### Technical deep dive — proven for real

The four layers, bottom to top:

![The four layers top (HTTP) to bottom (plain data): ROUTER (routers/accounts.py, HTTP concerns only) calls down into SERVICE (AccountService, business rules like balance can never go negative) which calls down into the REPOSITORY interface (AccountRepository ABC, the "USB port": add/get/list/update_balance) which calls down into DOMAIN (Account @dataclass, plain Python with no SQLAlchemy or Pydantic) - and on the right, the same repository interface satisfied by two swappable implementations, SqlAlchemyAccountRepository for production against real PostgreSQL and InMemoryAccountRepository for tests against a plain dict, swapped in with one line of app.dependency_overrides and no change to any route, service, or domain code](../diagrams/doc06_layered_architecture.png)

### Connecting back

- **Doc 03** gave you routers (split by *topic*: accounts, transfers) and `Depends`. Doc 06 splits one topic by *job* (HTTP, rules, storage, the data's shape), and uses doc 03's `Depends` as the wiring between those jobs.
- **Doc 04** gave you `models.py` and `get_db`. Both are still here: in the accounts code, `models.py` is now read only by `sqlalchemy_repo.py`, and `get_db` is the first link of the chain.
- **Doc 05's** Alembic is untouched: it still reads `Base` from `models.py`.

---

## 2. The four layers in plain words

### Simple version

**The four jobs:**

- **Router** (`routers/accounts.py`) — the one you know. It speaks HTTP: it receives the request and sends back JSON. In doc 06 it does nothing else. It no longer touches the database.
- **Service** (`services/account_service.py`) — the rules of the business. "A balance can't be negative." "You can't transfer more money than you have." The service decides *whether* something is allowed. It doesn't know about HTTP, and it doesn't know which database is used.
- **Repository** (`repositories/`) — the only code that stores and fetches data. "Save this account." "Give me account 5."
  - `base.py` is the **repository interface**: a list of the methods every repository must have (`get`, `list`, `add`, `update_balance`), with no real code inside them. It's a promise, not a worker.
  - `sqlalchemy_repo.py` keeps that promise using the real PostgreSQL database.
  - `in_memory.py` keeps the same promise using a plain Python dict, for tests.
- **Domain** (`domain/account.py`) — the plain definition of what an account *is*: an id, a holder, a balance. Every layer hands this same object to the next one.

**A common mix-up.** Routers call services, and services call repositories — that part is right. But repositories don't *call* the domain. The repository calls the **database**. The domain is not something anyone calls. It's the *thing* that gets handed back: a plain `Account` object (id, holder, balance). Think of the layers as people passing a parcel. The domain is the parcel.

### Real-life example

A restaurant:

- **Waiter = router.** Takes your order at the table and brings the plate back. The waiter doesn't cook, and doesn't decide whether the kitchen is allowed to make it.
- **Head chef = service.** Knows the rules: "no peanuts for table 4, they're allergic", "no fish after 10pm". Every order goes through the chef, whether it came from a waiter, a phone call or a delivery app.
- **Storeroom keeper = repository.** Fetches ingredients and puts them away. The chef just says "give me 2 kg of rice". He doesn't care which shelf, fridge or supplier it comes from.
- **The storeroom's order form = `base.py`.** A printed form listing what you can ask the storeroom for: fetch, list, add, update. Whoever runs the storeroom — the main storeroom (PostgreSQL) or a small practice cupboard in the training kitchen (the in-memory dict) — must accept every request on that form.
- **The recipe card's description of "rice" = domain.** What rice *is*. It's the same description whether the rice is in the sack, on the chef's counter or on your plate.

### Real-world use case

Router, service, repository and domain are the standard names for these four jobs in layered backends. That's why, in an interview or in a new codebase, "which layer does this code belong in?" can be answered by asking one question: is it HTTP, a rule, storage, or the shape of the data?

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

**2. What each layer is, in code.** The full files are in section 9 (in part 2). Here is the one piece of each that shows its job.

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


# list_accounts, get_account, update_balance: see section 12 (in part 3)


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(
    account_in: AccountIn,
    service: AccountService = Depends(get_account_service),
):
    return await service.create_account(account_in.holder, account_in.balance)
```

What each part does:

- `from app.dependencies import ... get_account_service` — `get_account_service` is defined in `app/dependencies.py` (section 4); this line brings it into the router.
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
    # __init__, _to_domain, get, list, update_balance: see section 11 (in part 3)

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
    # __init__, get, list, update_balance: see section 11 (in part 3)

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
- `@dataclass` — writes `__init__`, `__repr__` and `__eq__` for you (explained in section 10, in part 2).
- `id`, `holder`, `balance` — the three facts that make an account. No table name, no columns, no FastAPI, no Pydantic.

### Connecting back

- **The parcel** from the simple version is the domain `Account`: in section 9's trace (in part 2), it's the thing in steps 5 and 9 being handed back up.
- **The waiter, the chef and the storeroom keeper** are the router, the service and the repository: piece 1's arrows are them passing the order down and the dish back up.

---

## 3. Where the new folders came from, and the two `Account` classes

### Simple version

**The two `Account` classes.** `models.py` still exists, and it still has `Account`. That one is the *database table* (SQLAlchemy). `domain/account.py` has a *second*, plain `Account`: just three fields, with no database attached. In the accounts code, only `sqlalchemy_repo.py` uses the table one. Everything else uses the plain one.

**Where `get_account_service` is.** It's in `app/dependencies.py`. The router gets it with `from app.dependencies import ... get_account_service`. `AccountIn` is defined inside `routers/accounts.py` itself, and `AccountService` comes from `app/services/account_service.py`. Below, every file of the app is shown in full, with its import lines, so you can see where every name comes from.

### Real-life example

In the restaurant from section 2:

- **The warehouse's stock sheet = `models.py`.** How the warehouse records rice in its own system: shelf code, batch number. Only the storeroom keeper reads that sheet. The chef never sees it.

### Real-world use case

Opening an unfamiliar codebase at work usually starts exactly here: look at the folder names, then follow the imports. In a layered app, the imports tell you the rules — only the repository imports the database models, and everything else imports the domain.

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
- `routers/transfers.py` — left alone on purpose (see the scope note in section 12, in part 3).

The same files, sorted by layer:

![Doc 06's new folders sorted by layer](../diagrams/doc06_folders_and_layers.png)

**2. Why there are two `Account` classes.** `models.py` was not replaced. It still holds the table:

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

**3. Where `get_account_service`, `AccountIn` and `AccountService` come from.** Every name the router uses, and the file it lives in (this is the full router file from section 9, which also has a `withdraw` route):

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

Every code piece in this doc now shows its `import` lines, so you can always see where each name comes from.

### Connecting back

- **The warehouse stock sheet** is `models.py`, and the recipe card is `domain/account.py`: piece 2's `grep` showed that only the storeroom keeper (`sqlalchemy_repo.py`) reads the stock sheet.
- **The new drawers** from section 1 are the new folders in piece 1: nothing was taken out of `models.py`, and every name's home is in piece 3's table.

---

## 4. How the router connects to every layer

### Simple version

**How the router gets connected to all of this.** Through `Depends`, exactly like doc 03. The route asks for an `AccountService`. `dependencies.py` builds it in a chain: open a database session, wrap it in a repository, wrap the repository in a service, hand the service to the route. Then, when the route runs, each layer calls only the one below it: router → service → repository → database. The answer comes back up as a domain `Account`, and the router turns it into JSON.

### Real-life example

In the restaurant from section 2:

- **The shift rota = `Depends` in `dependencies.py`.** At the start of every order it decides who works with whom: "this waiter takes orders to this chef, and this chef uses this storeroom." The rota connects the people. It doesn't decide the rules for the food — that's the chef.

### Real-world use case

This chain is also what makes testing easy at work: the route only asks for `get_account_service`, so a test can replace one link of the chain (the repository) and the route never knows. Section 13 (in part 3) does exactly that.

### Technical deep dive — proven for real

**1. How the router is connected to the service, the repository and the domain.** `app/main.py` doesn't change in doc 06: it still plugs the router in with `app.include_router(accounts.router)`, the line from doc 03. The new connections are all in `dependencies.py`:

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
- `get_account_repository(db = Depends(get_db))` — receives that session and wraps it in the real repository. This is the *only* line in the app that picks PostgreSQL. Section 13 (in part 3) swaps it for the in-memory one without touching anything else.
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

Step B, proven for real. This script replaces the repository with a printing in-memory one (the same `dependency_overrides` as section 13, in part 3) and adds prints around the service's `create_account`:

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

### Connecting back

- **Section 13 (in part 3)** uses this wiring for its real purpose: one `dependency_overrides` line replaces the repository, and the router, the service and the domain don't change at all.
- **`get_account_service`** lives in `dependencies.py` (piece 1) and is the shift rota: the "who works with whom" wiring.

---

## 5. Why a service, and not just `Depends`

### Simple version

**`Depends` vs layers.** They don't compete. `Depends` is *how* a route gets something handed to it. Layers are *where* the code lives. Doc 06 still uses `Depends`: it uses it to hand the service to the route. The rule goes in the service, not in a dependency, because a dependency runs only when an HTTP request comes in. A nightly script or a background job never goes through a route, so it would skip a rule that lives in a dependency. A rule in the service runs no matter who calls it.

### Real-life example

A bank branch:

- **Teller = router.** Takes your withdrawal slip at the counter and gives you the cash or the "sorry" message.
- **Branch manager = service.** Knows the rules: "no negative amounts", "you can't take out more than you have". Every withdrawal goes past the manager.

### Real-world use case

At work, the same rules run from API routes, scheduled jobs and scripts. If a rule lived only in a route's dependency, every scheduled job would quietly skip it — that's exactly the bug this section reproduces.

### Technical deep dive — proven for real

**1. `Depends` vs layers: why the rule isn't just a dependency.** Here the rule is written both ways. First as a dependency, then the same rows go through the service:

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

- **The branch manager** is the service: in piece 1, the nightly import went past the manager when it used `AccountService`, and the bad row was rejected.
- **`Depends`** only delivers things to routes (section 4). The rule has to live in the service, so every caller — route, script, background job — hits it.

---

## 6. Why a repository, and why the abstract class in `base.py`

### Simple version

**What a repository is, and why you need it.** A repository is the one place that knows *how* data is stored. The service just says "give me account 1" or "save this new balance", and the repository does the database work. You need it for two reasons:

- **The service stays about rules only.** `withdraw` reads like the rule itself: "amount must be more than zero, you can't take out more than the balance". No SQL, no sessions, no commits mixed in.
- **You can test the rules without a database.** Give the service the in-memory repository instead, and the rules run in a fraction of a millisecond, with no PostgreSQL and no server (proven below).

**Why the abstract class (`base.py`).** It's the job description every repository must match: `get`, `list`, `add`, `update_balance`. The service is written against that job description, not against PostgreSQL. The abstract class makes Python *check* the job description. If a repository forgets a method, Python refuses to even create it — the mistake shows up the moment the program starts. Without the abstract class, the forgotten method is only found when a real user hits it, as a `500 Internal Server Error` (proven below).

### Real-life example

The bank branch from section 5:

- **Records clerk = repository.** The only person who goes into the records room. The manager asks "bring me account 1's details" or "write down the new balance: 3000".
- **The clerk's job description = `base.py`.** It lists exactly what a clerk must be able to do: fetch, list, add, update. When the bank hires a new clerk, HR checks the job description on day one — a clerk who can't "update" is not hired at all (`TypeError` at start-up). Without the job description, the bank finds out only when a customer is standing at the counter (`500` error).
- **A trainee clerk with a practice filing box = the in-memory repository.** New managers practise on this. Same requests, same answers, no real records room.

### Real-world use case

This is exactly why the NPR Intelligence Suite at work is split API → Services → Domain → Repositories. Business rules (like "you can't withdraw more than the balance") are tested with fake repositories, in milliseconds, in every CI run, without starting a database. The domain objects are what services, background jobs and API responses all agree on, so a change in how a table stores something (a renamed column, a new data source) is fixed inside one repository's conversion function, and nothing above it notices.

### Technical deep dive — proven for real

These proofs use the `withdraw` rule from the whole application in section 9 (in part 2): the amount must be more than zero, and you can't take out more than the balance.

**1. Why a repository, and why the abstract class — proven.**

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
- `app.dependency_overrides[get_account_repository] = lambda: repo` — plugs it into the real app (section 13, in part 3).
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

### Connecting back

- **The records clerk** is the repository: in section 9's trace (in part 2), it's the only layer talking to PostgreSQL (steps 3–4, 7–8).
- **The clerk's job description** is `base.py`: piece 1(b) showed HR (Python) rejecting a clerk who can't "update" on day one, instead of a customer finding out.
- **The trainee clerk** is `InMemoryAccountRepository`: piece 1(a) tested every rule with it, no database.

---

## 7. Why a domain

### Simple version

**What the domain is, and why you need it.** The domain `Account` is a plain copy of the account's facts. The database row (`models.py`) is the real record, connected to the database: if any code changes it, SQLAlchemy may save that change on the next commit, even if nobody meant to save it. Handing the service a plain copy means the service can work with the numbers freely, and the database changes only when the repository is *asked* to save (proven below: the row version silently saved a "preview" balance, and the domain version did not).

### Real-life example

The bank branch from section 5:

- **The original ledger page in the records room = the `models.py` row.**
- **A photocopy of that page = the domain `Account`.** The clerk always brings the manager a photocopy. The manager can scribble "what if we charge a 200 fee?" on it, and the real ledger stays untouched. If the clerk brought the original page, the scribble would *be* the record.

### Real-world use case

This is one of the main reasons layered codebases keep ORM objects inside the repository: a stray assignment in business code turns into a real database write on the next commit, and that kind of bug is very hard to spot in a code review.

### Technical deep dive — proven for real

**1. Why a domain — proven.** Here a "service" wants to show a preview: "what would the balance be after a 200 fee?" — without saving it. Then some other, unrelated save happens in the same session. Done once with the SQLAlchemy row, once with the domain `Account`, both against the real PostgreSQL database:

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

- **The photocopy vs the original ledger page** is piece 1: scribbling on the original (the row) changed the real record; scribbling on the photocopy (the domain `Account`) didn't.

---

## 8. Do you need a repository and a domain at all?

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
| Service | The nightly import job skipped the rule and saved `-750.0` | `depends_vs_service.py`, section 5 |
| Repository | Testing a rule needs a running database (`ConnectionRefusedError` above) | `no_layers.py` above, and `test_withdraw_rules.py` in section 6 |
| Repository's abstract class | A missing method shows up as a `500` for a real user | `no_contract.py` vs `with_contract.py`, in section 6 |
| Domain | A "preview" balance of `4800.0` was saved to PostgreSQL by an unrelated commit | `leaky_row.py`, in section 7 |

What each part does:

- **Layer** — the piece you'd be leaving out.
- **Without it, this happens** — the real problem, as it actually showed up in a run.
- **Proven in** — the script and its real output, so you can re-read the proof.

**4. When to skip them — honestly.**

- **Skip the repository** when the app is small, all tests can run against a real (test) database, and there's only one data source. Most of doc 10's tests do exactly that: they run against a real PostgreSQL test database (`fastapi_demo_test`).
- **Skip the domain** when you're happy passing SQLAlchemy objects around and you're careful about what gets committed. Many FastAPI apps do this, and `response_model` with `from_attributes=True` reads ORM objects just as well.
- **Keep the service** almost as soon as the same rule is needed in two places. It's the cheapest layer and the one that pays off first.
- **The cost of layers:** more files, more names to follow, and one more hop on every request. That's why doc 06 itself left `routers/transfers.py` without them (section 12's scope note, in part 3).

### Connecting back

- **"Do we need them?"** — no; the tea stall (doc 04) is fine without them. The table in piece 1 shows what each layer adds.
- **The repository** is the bank's practice system: piece 2 tested the rule with the database switched off, where the doc 04 version couldn't even reach the rule.
- **The domain** is the photocopy: piece 3 points to `leaky_row.py`, where the real ledger (the row) got the scribble saved.
- **The rule of thumb** is piece 4: add each layer when you feel the pain it fixes.

---

*Continued in part 2, `06 fastapi layered architecture and repository pattern_2.md`: the whole application, file by file, run end to end (section 9), and the original "why split into layers" deep dive (section 10). Sections 11–13 and the interview and practice questions are in part 3.*
