# 06 — Layered Architecture & the Repository Pattern, part 2 of 5: why a repository, why a domain, and do you need them at all (FastAPI)

This is part 2 of doc 06, which has five parts. **Part 1**, `06 fastapi layered architecture and repository pattern_1.md`: what doc 06 is doing, the four layers, the new folders, how the router connects, and why a service (sections [1](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#1-what-doc-06-is-doing-and-how-its-different)–[5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends)). **Part 2**, `06 fastapi layered architecture and repository pattern_2.md`: why a repository, why a domain, and whether you need them at all (sections [6](#6-why-a-repository-and-why-the-abstract-class-in-basepy)–[8](#8-do-you-need-a-repository-and-a-domain-at-all)). **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`: the whole application, file by file, run end to end ([section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)). **Part 4**, `06 fastapi layered architecture and repository pattern_4.md`: three routes followed line by line — easy, intermediate and advanced ([section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced)). **Part 5**, `06 fastapi layered architecture and repository pattern_5.md`: why split into layers, the repository interface, the wiring, swapping the repository (sections [11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all)–[14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)), and the interview and practice questions.

Everything below was run for real, with FastAPI `0.165.0`, SQLAlchemy `2.1.9` and uvicorn `0.54.0`, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 6. Why a repository, and why the abstract class in `base.py`

### Simple version

**What a repository is, and why you need it.** A repository is the one place that knows *how* data is stored. The service just says "give me account 1" or "save this new balance", and the repository does the database work. You need it for two reasons:

- **The service stays about rules only.** `withdraw` reads like the rule itself: "amount must be more than zero, you can't take out more than the balance". No SQL, no sessions, no commits mixed in.
- **You can test the rules without a database.** Give the service the in-memory repository instead, and the rules run in a fraction of a millisecond, with no PostgreSQL and no server (proven below).

**Why the abstract class (`base.py`).** It's the job description every repository must match: `get`, `list`, `add`, `update_balance`. The service is written against that job description, not against PostgreSQL. The abstract class makes Python *check* the job description. If a repository forgets a method, Python refuses to even create it — the mistake shows up the moment the program starts. Without the abstract class, the forgotten method is only found when a real user hits it, as a `500 Internal Server Error` (proven below).

### Real-life example

The bank branch from [section 5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends):

- **Records clerk = repository.** The only person who goes into the records room. The manager asks "bring me account 1's details" or "write down the new balance: 3000".
- **The clerk's job description = `base.py`.** It lists exactly what a clerk must be able to do: fetch, list, add, update. When the bank hires a new clerk, HR checks the job description on day one — a clerk who can't "update" is not hired at all (`TypeError` at start-up). Without the job description, the bank finds out only when a customer is standing at the counter (`500` error).
- **A trainee clerk with a practice filing box = the in-memory repository.** New managers practise on this. Same requests, same answers, no real records room.

### Real-world use case

This is exactly why the NPR Intelligence Suite at work is split API → Services → Domain → Repositories. Business rules (like "you can't withdraw more than the balance") are tested with fake repositories, in milliseconds, in every CI run, without starting a database. The domain objects are what services, background jobs and API responses all agree on, so a change in how a table stores something (a renamed column, a new data source) is fixed inside one repository's conversion function, and nothing above it notices.

### Technical deep dive — proven for real

These proofs use the `withdraw` rule from the whole application in [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end) (in part 3): the amount must be more than zero, and you can't take out more than the balance.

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
- `app.dependency_overrides[get_account_repository] = lambda: repo` — plugs it into the real app ([section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides), in part 5).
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

- **The records clerk** is the repository: in [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)'s trace (in part 3), it's the only layer talking to PostgreSQL (steps 3–4, 7–8).
- **The clerk's job description** is `base.py`: piece 1(b) showed HR (Python) rejecting a clerk who can't "update" on day one, instead of a customer finding out.
- **The trainee clerk** is `InMemoryAccountRepository`: piece 1(a) tested every rule with it, no database.

---

## 7. Why a domain

### Simple version

**What the domain is, and why you need it.** The domain `Account` is a plain copy of the account's facts. The database row (`models.py`) is the real record, connected to the database: if any code changes it, SQLAlchemy may save that change on the next commit, even if nobody meant to save it. Handing the service a plain copy means the service can work with the numbers freely, and the database changes only when the repository is *asked* to save (proven below: the row version silently saved a "preview" balance, and the domain version did not).

### Real-life example

The bank branch from [section 5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends):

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
| Service | The nightly import job skipped the rule and saved `-750.0` | `depends_vs_service.py`, [section 5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends) |
| Repository | Testing a rule needs a running database (`ConnectionRefusedError` above) | `no_layers.py` above, and `test_withdraw_rules.py` in [section 6](#6-why-a-repository-and-why-the-abstract-class-in-basepy) |
| Repository's abstract class | A missing method shows up as a `500` for a real user | `no_contract.py` vs `with_contract.py`, in [section 6](#6-why-a-repository-and-why-the-abstract-class-in-basepy) |
| Domain | A "preview" balance of `4800.0` was saved to PostgreSQL by an unrelated commit | `leaky_row.py`, in [section 7](#7-why-a-domain) |

What each part does:

- **Layer** — the piece you'd be leaving out.
- **Without it, this happens** — the real problem, as it actually showed up in a run.
- **Proven in** — the script and its real output, so you can re-read the proof.

**4. When to skip them — honestly.**

- **Skip the repository** when the app is small, all tests can run against a real (test) database, and there's only one data source. Most of doc 10's tests do exactly that: they run against a real PostgreSQL test database (`fastapi_demo_test`).
- **Skip the domain** when you're happy passing SQLAlchemy objects around and you're careful about what gets committed. Many FastAPI apps do this, and `response_model` with `from_attributes=True` reads ORM objects just as well.
- **Keep the service** almost as soon as the same rule is needed in two places. It's the cheapest layer and the one that pays off first.
- **The cost of layers:** more files, more names to follow, and one more hop on every request. That's why doc 06 itself left `routers/transfers.py` without them ([section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store)'s scope note, in part 5).

### Connecting back

- **"Do we need them?"** — no; the tea stall (doc 04) is fine without them. The table in piece 1 shows what each layer adds.
- **The repository** is the bank's practice system: piece 2 tested the rule with the database switched off, where the doc 04 version couldn't even reach the rule.
- **The domain** is the photocopy: piece 3 points to `leaky_row.py`, where the real ledger (the row) got the scribble saved.
- **The rule of thumb** is piece 4: add each layer when you feel the pain it fixes.

---

*Continued in part 3, `06 fastapi layered architecture and repository pattern_3.md`: the whole application, file by file, run end to end ([section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)).*
