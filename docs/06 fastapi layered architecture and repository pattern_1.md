# 06 — Layered Architecture & the Repository Pattern, part 1 of 5: what doc 06 is doing, the four layers, the folders, and how they connect (FastAPI)

This is doc 6, and it's a different kind of doc than 03–05. Those were each about one FastAPI *feature* (routers, async SQLAlchemy, Alembic). This one is about *how you organize the code around those features* once an app has more than a couple of routes — specifically, the pattern where routes don't talk to the database directly, but go through a **service** layer (business rules) which in turn goes through a **repository** (an interface, not a specific database) to actually read and write data. This is the same shape as the layered pattern used on the real NPR Intelligence Suite work codebase — API → Services → Domain → Repositories — so this doc builds a small, honest version of it instead of just describing it in the abstract.

Everything below is the real doc 04/05 Accounts API, restructured into these layers, run for real against the same PostgreSQL database — plus a real attempt (including a real bug that showed up and had to be fixed) at proving the whole point of the pattern: that the actual database can be swapped out for a fake one without touching a single route.

This is part 1 of doc 06, which has five parts. **Part 1**, `06 fastapi layered architecture and repository pattern_1.md`: what doc 06 is doing, the four layers, the new folders, how the router connects, and why a service (sections [1](#1-what-doc-06-is-doing-and-how-its-different)–[5](#5-why-a-service-and-not-just-depends)). **Part 2**, `06 fastapi layered architecture and repository pattern_2.md`: why a repository, why a domain, and whether you need them at all (sections [6](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy)–[8](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#8-do-you-need-a-repository-and-a-domain-at-all)). **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`: the whole application, file by file, run end to end ([section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)). **Part 4**, `06 fastapi layered architecture and repository pattern_4.md`: three routes followed line by line — easy, intermediate and advanced ([section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced)). **Part 5**, `06 fastapi layered architecture and repository pattern_5.md`: why split into layers, the repository interface, the wiring, swapping the repository (sections [11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all)–[14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)), and the interview and practice questions.

**Common questions about this doc, and where each one is answered:**

- Doc 06 adds no new FastAPI feature — so what is it doing, and how is it different from docs 01–05? → [section 1](#1-what-doc-06-is-doing-and-how-its-different)
- What exactly are a router, a service, a repository interface and the domain, and what does each one do? → [section 2](#2-the-four-layers-in-plain-words)
- Where did the `domain/`, `repositories/` and `services/` folders suddenly come from, and why is `Account` in `domain/account.py` when it's already in `models.py`? → [section 3](#3-where-the-new-folders-came-from-and-the-two-account-classes)
- How is the router connected to the service, the repository and the domain — and where does `get_account_service` come from? → [section 4](#4-how-the-router-connects-to-every-layer), [section 3](#3-where-the-new-folders-came-from-and-the-two-account-classes)
- We already have `Depends` — why not just put the rules in a dependency? → [section 5](#5-why-a-service-and-not-just-depends)
- What is `base.py`, why is the repository an abstract class, and why do we need a repository at all? → [section 6 (part 2)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy)
- What is the domain for — why not pass the database row around? → [section 7 (part 2)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#7-why-a-domain)
- Do we need a repository and a domain at all, or can routes simply use SQLAlchemy? → [section 8 (part 2)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#8-do-you-need-a-repository-and-a-domain-at-all)
- What does a whole layered app look like, file by file, and how does one request flow end to end? → [section 9 (part 3)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)
- What exactly runs, line by line, when a request comes in — what is passed into each function, and what comes back? → [section 10 (part 4)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced)
- Why split the code into layers at all? → [section 11 (part 5)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all)
- How do you actually swap PostgreSQL for the in-memory repository — by code, or some other way? → [section 12 (part 5)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#12-the-repository-interface-and-two-real-implementations-of-it), [section 13 (part 5)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store), [section 14 (part 5)](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)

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

**2. What each layer is, in code.** The full files are in [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end) (in part 3). Here is the one piece of each that shows its job.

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


# list_accounts, get_account, update_balance: see section 13 (in part 5)


@router.post("", status_code=201, response_model=AccountOut)
async def create_account(
    account_in: AccountIn,
    service: AccountService = Depends(get_account_service),
):
    return await service.create_account(account_in.holder, account_in.balance)
```

What each part does:

- `from app.dependencies import ... get_account_service` — `get_account_service` is defined in `app/dependencies.py` ([section 4](#4-how-the-router-connects-to-every-layer)); this line brings it into the router.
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
    # __init__, _to_domain, get, list, update_balance: see section 12 (in part 5)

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
    # __init__, get, list, update_balance: see section 12 (in part 5)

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
- `@dataclass` — writes `__init__`, `__repr__` and `__eq__` for you (explained in [section 11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all), in part 5).
- `id`, `holder`, `balance` — the three facts that make an account. No table name, no columns, no FastAPI, no Pydantic.

### Connecting back

- **The parcel** from the simple version is the domain `Account`: in [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)'s trace (in part 3), it's the thing in steps 5 and 9 being handed back up.
- **The waiter, the chef and the storeroom keeper** are the router, the service and the repository: piece 1's arrows are them passing the order down and the dish back up.

---

## 3. Where the new folders came from, and the two `Account` classes

### Simple version

**The two `Account` classes.** `models.py` still exists, and it still has `Account`. That one is the *database table* (SQLAlchemy). `domain/account.py` has a *second*, plain `Account`: just three fields, with no database attached. In the accounts code, only `sqlalchemy_repo.py` uses the table one. Everything else uses the plain one.

**Where `get_account_service` is.** It's in `app/dependencies.py`. The router gets it with `from app.dependencies import ... get_account_service`. `AccountIn` is defined inside `routers/accounts.py` itself, and `AccountService` comes from `app/services/account_service.py`. Below, every file of the app is shown in full, with its import lines, so you can see where every name comes from.

### Real-life example

In the restaurant from [section 2](#2-the-four-layers-in-plain-words):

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
- `routers/transfers.py` — left alone on purpose (see the scope note in [section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store), in part 5).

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

**3. Where `get_account_service`, `AccountIn` and `AccountService` come from.** Every name the router uses, and the file it lives in (this is the full router file from [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end), which also has a `withdraw` route):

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
- **The new drawers** from [section 1](#1-what-doc-06-is-doing-and-how-its-different) are the new folders in piece 1: nothing was taken out of `models.py`, and every name's home is in piece 3's table.

---

## 4. How the router connects to every layer

### Simple version

**How the router gets connected to all of this.** Through `Depends`, exactly like doc 03. The route asks for an `AccountService`. `dependencies.py` builds it in a chain: open a database session, wrap it in a repository, wrap the repository in a service, hand the service to the route. Then, when the route runs, each layer calls only the one below it: router → service → repository → database. The answer comes back up as a domain `Account`, and the router turns it into JSON.

### Real-life example

In the restaurant from [section 2](#2-the-four-layers-in-plain-words):

- **The shift rota = `Depends` in `dependencies.py`.** At the start of every order it decides who works with whom: "this waiter takes orders to this chef, and this chef uses this storeroom." The rota connects the people. It doesn't decide the rules for the food — that's the chef.

### Real-world use case

This chain is also what makes testing easy at work: the route only asks for `get_account_service`, so a test can replace one link of the chain (the repository) and the route never knows. [Section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) (in part 5) does exactly that.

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
- `get_account_repository(db = Depends(get_db))` — receives that session and wraps it in the real repository. This is the *only* line in the app that picks PostgreSQL. [Section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) (in part 5) swaps it for the in-memory one without touching anything else.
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

Step B, proven for real. This script replaces the repository with a printing in-memory one (the same `dependency_overrides` as [section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides), in part 5) and adds prints around the service's `create_account`:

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

- **[Section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) (in part 5)** uses this wiring for its real purpose: one `dependency_overrides` line replaces the repository, and the router, the service and the domain don't change at all.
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
- **`Depends`** only delivers things to routes ([section 4](#4-how-the-router-connects-to-every-layer)). The rule has to live in the service, so every caller — route, script, background job — hits it.

---

*Continued in part 2, `06 fastapi layered architecture and repository pattern_2.md`: why a repository ([section 6](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy)), why a domain ([section 7](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#7-why-a-domain)), and whether you need them at all ([section 8](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#8-do-you-need-a-repository-and-a-domain-at-all)).*
