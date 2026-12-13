# 06 — Layered Architecture & the Repository Pattern, part 4 of 5: three routes followed line by line (FastAPI)

This is part 4 of doc 06, which has five parts. **Part 1**, `06 fastapi layered architecture and repository pattern_1.md`: what doc 06 is doing, the four layers, the new folders, how the router connects, and why a service (sections [1](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#1-what-doc-06-is-doing-and-how-its-different)–[5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends)). **Part 2**, `06 fastapi layered architecture and repository pattern_2.md`: why a repository, why a domain, and whether you need them at all (sections [6](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy)–[8](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#8-do-you-need-a-repository-and-a-domain-at-all)). **Part 3**, `06 fastapi layered architecture and repository pattern_3.md`: the whole application, file by file, run end to end ([section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)). **Part 4**, `06 fastapi layered architecture and repository pattern_4.md`: three routes followed line by line — easy, intermediate and advanced ([section 10](#10-three-routes-followed-line-by-line-easy-intermediate-advanced)). **Part 5**, `06 fastapi layered architecture and repository pattern_5.md`: why split into layers, the repository interface, the wiring, swapping the repository (sections [11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all)–[14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)), and the interview and practice questions.

Everything below was run for real, with FastAPI `0.165.0`, SQLAlchemy `2.1.9` and uvicorn `0.54.0`, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 10. Three routes, followed line by line: easy, intermediate, advanced

### Simple version

[Section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end) showed the whole app and one request. This section slows right down and follows three requests through every file and every line that runs, with the real value passed into each function, the real value each one hands back, and the real SQL sent to PostgreSQL:

| Level | Request | What it exercises |
|---|---|---|
| Easy | `GET /accounts/1` | one read: router → service → repository → one `SELECT` → back up |
| Intermediate | `POST /accounts/1/withdraw` | a read, two rules, a write (`UPDATE` + `COMMIT`), and the error path (`400`) |
| Advanced | `POST /transfers` (new) | two reads, three rules, two writes in **one** commit, a second service, and the error path |

### Real-life example

It's like the tracking history of a courier parcel: picked up at your door, scanned at the local office, sorted at the hub, loaded on a truck, delivered — and at every scan you can see where it is and what's written on its label. Each trace below is that tracking history for one request: every hand-off from one layer to the next, and what was handed over.

### Real-world use case

This is exactly how you debug a layered app at work: when a request gives a wrong answer, you follow it hop by hop — route, service, repository, SQL — checking the value at each hop until you find the one where it went wrong. Debuggers, logs and tracing tools all show you this same path.

### Technical deep dive — proven for real

**1. The code the traces walk through, with line numbers.** For the advanced route, the app from [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end) gets these additions (doc 04's `routers/transfers.py` talked to SQLAlchemy directly; this is the layered version of the same idea):

- a new file `app/services/transfer_service.py` — `TransferService`, the transfer rules;
- a new file `app/routers/transfers.py` — the `POST /transfers` route;
- one new method, `update_balances`, in `app/repositories/base.py`, `sqlalchemy_repo.py` and `in_memory.py` — it changes several balances and saves them in a single commit, so money can never leave one account without arriving in the other;
- one new function, `get_transfer_service`, in `app/dependencies.py`;
- `app/main.py` plugs in the second router.

Here is every file a trace walks through, **with line numbers**, so each `line N` in the traces below points at a real line you can find.

*`app/main.py`*:

```
 1  from fastapi import FastAPI
 2
 3  from app.routers import accounts, transfers
 4
 5  app = FastAPI()
 6  app.include_router(accounts.router)
 7  app.include_router(transfers.router)
```

*`app/dependencies.py`*:

```
 1  from collections.abc import AsyncGenerator
 2
 3  from fastapi import Depends, Query
 4  from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 5
 6  from app.repositories.base import AccountRepository
 7  from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
 8  from app.services.account_service import AccountService
 9  from app.services.transfer_service import TransferService
10
11  DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
12
13  engine = create_async_engine(DATABASE_URL)
14  SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
15
16
17  class Pagination:
18      def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
19          self.skip = skip
20          self.limit = limit
21
22
23  async def get_db() -> AsyncGenerator[AsyncSession, None]:
24      async with SessionLocal() as session:
25          yield session
26
27
28  def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
29      '''
30      the one place that picks the real database
31      '''
32      return SqlAlchemyAccountRepository(db)
33
34
35  def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
36      return AccountService(repo)
37
38
39  def get_transfer_service(repo: AccountRepository = Depends(get_account_repository)) -> TransferService:
40      return TransferService(repo)
```

*`app/routers/accounts.py`* (unchanged from [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)):

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from pydantic import BaseModel, ConfigDict, Field
 3
 4  from app.dependencies import Pagination, get_account_service
 5  from app.services.account_service import AccountService
 6
 7  router = APIRouter(prefix="/accounts", tags=["accounts"])
 8
 9
10  class AccountIn(BaseModel):
11      holder: str = Field(min_length=2, max_length=50)
12      balance: float = Field(ge=0)
13
14
15  class WithdrawIn(BaseModel):
16      amount: float
17
18
19  class AccountOut(BaseModel):
20      model_config = ConfigDict(from_attributes=True)
21
22      id: int
23      holder: str
24      balance: float
25
26
27  @router.get("", response_model=list[AccountOut])
28  async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
29      return await service.list_accounts(pagination.skip, pagination.limit)
30
31
32  @router.get("/{account_id}", response_model=AccountOut)
33  async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
34      account = await service.get_account(account_id)
35      if account is None:
36          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
37      return account
38
39
40  @router.post("", status_code=201, response_model=AccountOut)
41  async def create_account(account_in: AccountIn, service: AccountService = Depends(get_account_service)):
42      return await service.create_account(account_in.holder, account_in.balance)
43
44
45  @router.post("/{account_id}/withdraw", response_model=AccountOut)
46  async def withdraw(account_id: int, body: WithdrawIn, service: AccountService = Depends(get_account_service)):
47      '''
48      http only: read the body, call the service, turn its answer into http
49      '''
50      try:
51          account = await service.withdraw(account_id, body.amount)
52      except ValueError as exc:
53          raise HTTPException(status_code=400, detail=str(exc))
54      if account is None:
55          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
56      return account
```

*`app/routers/transfers.py`* (new):

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from pydantic import BaseModel
 3
 4  from app.dependencies import get_transfer_service
 5  from app.routers.accounts import AccountOut
 6  from app.services.transfer_service import TransferService
 7
 8  router = APIRouter(prefix="/transfers", tags=["transfers"])
 9
10
11  class TransferIn(BaseModel):
12      from_account_id: int
13      to_account_id: int
14      amount: float
15
16
17  class TransferOut(BaseModel):
18      sender: AccountOut
19      receiver: AccountOut
20
21
22  @router.post("", response_model=TransferOut)
23  async def create_transfer(body: TransferIn, service: TransferService = Depends(get_transfer_service)):
24      '''
25      http only: read the body, call the service, turn its answer into http
26      '''
27      try:
28          accounts = await service.transfer(body.from_account_id, body.to_account_id, body.amount)
29      except ValueError as exc:
30          raise HTTPException(status_code=400, detail=str(exc))
31      if accounts is None:
32          raise HTTPException(status_code=404, detail="One or both accounts not found")
33      sender, receiver = accounts
34      return TransferOut(sender=sender, receiver=receiver)
```

*`app/services/account_service.py`* (unchanged from [section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end)):

```
 1  from app.domain.account import Account
 2  from app.repositories.base import AccountRepository
 3
 4
 5  class AccountService:
 6      '''
 7      the business rules live here
 8      it talks only to the repository contract, never to a database
 9      '''
10
11      def __init__(self, repo: AccountRepository):
12          self._repo = repo
13
14      async def get_account(self, account_id: int) -> Account | None:
15          return await self._repo.get(account_id)
16
17      async def list_accounts(self, skip: int, limit: int) -> list[Account]:
18          return await self._repo.list(skip, limit)
19
20      async def create_account(self, holder: str, balance: float) -> Account:
21          if balance < 0:
22              raise ValueError("balance cannot be negative")
23          return await self._repo.add(holder, balance)
24
25      async def withdraw(self, account_id: int, amount: float) -> Account | None:
26          '''
27          rule 1: the amount must be more than zero
28          rule 2: you cannot take out more than the balance
29          returns none when the account does not exist
30          '''
31          if amount <= 0:
32              raise ValueError("amount must be more than zero")
33          account = await self._repo.get(account_id)
34          if account is None:
35              return None
36          if amount > account.balance:
37              raise ValueError(f"not enough money: balance is {account.balance}, tried to withdraw {amount}")
38          return await self._repo.update_balance(account_id, account.balance - amount)
```

*`app/services/transfer_service.py`* (new):

```
 1  from app.domain.account import Account
 2  from app.repositories.base import AccountRepository
 3
 4
 5  class TransferService:
 6      '''
 7      moves money from one account to another
 8      uses the same account repository contract as AccountService
 9      '''
10
11      def __init__(self, repo: AccountRepository):
12          self._repo = repo
13
14      async def transfer(self, from_id: int, to_id: int, amount: float) -> tuple[Account, ...] | None:
15          '''
16          rule 1: the amount must be more than zero
17          rule 2: the two accounts must be different
18          rule 3: the sender must have enough money
19          returns none when either account does not exist
20          '''
21          if amount <= 0:
22              raise ValueError("amount must be more than zero")
23          if from_id == to_id:
24              raise ValueError("cannot transfer to the same account")
25          sender = await self._repo.get(from_id)
26          receiver = await self._repo.get(to_id)
27          if sender is None or receiver is None:
28              return None
29          if amount > sender.balance:
30              raise ValueError(f"not enough money: balance is {sender.balance}, tried to send {amount}")
31          return await self._repo.update_balances(
32              {from_id: sender.balance - amount, to_id: receiver.balance + amount}
33          )
```

*`app/repositories/base.py`* (one new method at the end):

```
 1  from abc import ABC, abstractmethod
 2
 3  from app.domain.account import Account
 4
 5
 6  class AccountRepository(ABC):
 7      '''
 8      the contract: every repository must have these five methods
 9      every method hands back the domain account, never a database row
10      '''
11
12      @abstractmethod
13      async def get(self, account_id: int) -> Account | None: ...
14
15      @abstractmethod
16      async def list(self, skip: int, limit: int) -> list[Account]: ...
17
18      @abstractmethod
19      async def add(self, holder: str, balance: float) -> Account: ...
20
21      @abstractmethod
22      async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...
23
24      @abstractmethod
25      async def update_balances(self, new_balances: dict[int, float]) -> tuple[Account, ...]: ...
```

*`app/repositories/sqlalchemy_repo.py`* (one new method at the end):

```
 1  from sqlalchemy import select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3
 4  from app.domain.account import Account
 5  from app.models import Account as AccountModel
 6  from app.repositories.base import AccountRepository
 7
 8
 9  class SqlAlchemyAccountRepository(AccountRepository):
10      '''
11      keeps the same contract with the real postgresql database
12      the only file that imports app.models
13      '''
14
15      def __init__(self, session: AsyncSession):
16          self._session = session
17
18      def _to_domain(self, row: AccountModel) -> Account:
19          '''
20          turns a database row into the plain domain account
21          '''
22          return Account(id=row.id, holder=row.holder, balance=row.balance)
23
24      async def get(self, account_id: int) -> Account | None:
25          row = await self._session.get(AccountModel, account_id)
26          return self._to_domain(row) if row is not None else None
27
28      async def list(self, skip: int, limit: int) -> list[Account]:
29          result = await self._session.execute(select(AccountModel).offset(skip).limit(limit))
30          return [self._to_domain(row) for row in result.scalars().all()]
31
32      async def add(self, holder: str, balance: float) -> Account:
33          row = AccountModel(holder=holder, balance=balance)
34          self._session.add(row)
35          await self._session.commit()
36          await self._session.refresh(row)
37          return self._to_domain(row)
38
39      async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
40          row = await self._session.get(AccountModel, account_id)
41          if row is None:
42              return None
43          row.balance = new_balance
44          await self._session.commit()
45          await self._session.refresh(row)
46          return self._to_domain(row)
47
48      async def update_balances(self, new_balances: dict[int, float]) -> tuple[Account, ...]:
49          '''
50          changes several balances and saves them in one commit
51          either all of them are saved, or none of them
52          '''
53          rows = []
54          for account_id, new_balance in new_balances.items():
55              row = await self._session.get(AccountModel, account_id)
56              row.balance = new_balance
57              rows.append(row)
58          await self._session.commit()
59          return tuple(self._to_domain(row) for row in rows)
```

*`app/repositories/in_memory.py`* (one new method at the end; not used by the traces, but it must keep the contract):

```
 1  from app.domain.account import Account
 2  from app.repositories.base import AccountRepository
 3
 4
 5  class InMemoryAccountRepository(AccountRepository):
 6      '''
 7      keeps the same contract with a plain dict
 8      used for tests, no database needed
 9      '''
10
11      def __init__(self):
12          self._accounts: dict[int, Account] = {}
13          self._next_id = 1
14
15      async def get(self, account_id: int) -> Account | None:
16          return self._accounts.get(account_id)
17
18      async def list(self, skip: int, limit: int) -> list[Account]:
19          return list(self._accounts.values())[skip : skip + limit]
20
21      async def add(self, holder: str, balance: float) -> Account:
22          account = Account(id=self._next_id, holder=holder, balance=balance)
23          self._accounts[self._next_id] = account
24          self._next_id += 1
25          return account
26
27      async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
28          account = self._accounts.get(account_id)
29          if account is None:
30              return None
31          account.balance = new_balance
32          return account
33
34      async def update_balances(self, new_balances: dict[int, float]) -> tuple[Account, ...]:
35          for account_id, new_balance in new_balances.items():
36              self._accounts[account_id].balance = new_balance
37          return tuple(self._accounts[account_id] for account_id in new_balances)
```

What each new part does:

- `main.py` lines 3 and 7 — import the second router file and plug its routes in, the same way as `accounts.router`.
- `dependencies.py` lines 13–14 — `engine` and `SessionLocal` are created **once**, when the app starts (when Python first imports this file), not on every request. `engine` is the connection to PostgreSQL; `SessionLocal` is the factory that makes a new session for each request.
- `dependencies.py` lines 39–40 — `get_transfer_service` builds a `TransferService` around the same repository chain as `get_account_service`. Two services, one repository.
- `transfers.py` lines 11–19 — `TransferIn` is the JSON coming in; `TransferOut` is the JSON going out, made of two `AccountOut`s (imported from `accounts.py` line 5).
- `transfers.py` lines 22–34 — the route, HTTP only: read the body, call `service.transfer(...)`, turn a `ValueError` into `400`, `None` into `404`, and two `Account`s into a `TransferOut`.
- `transfer_service.py` lines 21–30 — the three rules, in order: amount more than zero (line 21), two different accounts (line 23), enough money (line 29). Lines 25–28 fetch both accounts and stop with `None` if either is missing.
- `transfer_service.py` lines 31–33 — one call that sets both new balances at once.
- `base.py` line 25 — the new promise every repository must keep. It returns `tuple[Account, ...]` (a tuple of domain `Account`s) instead of `list[Account]`, because inside the class body the name `list` already means the `list` *method* defined on line 16, and `list[Account]` there fails with `TypeError: 'function' object is not subscriptable` (this happened for real while writing it).
- `sqlalchemy_repo.py` lines 48–59 — gets each row, sets its new balance, and only then commits **once** (line 58). Until that commit, nothing is saved; if anything fails before it, PostgreSQL throws both changes away.

**2. How the traces were made.** Every line of the traces in pieces 3–5 was printed by this script while the real app handled a real request against the real PostgreSQL database. It uses `sys.monitoring` (built into Python 3.12+), which lets a script be told every time a function starts, a line runs, a function returns, or an exception is raised — and it only prints the ones inside the `app/` folder. It also prints every SQL statement SQLAlchemy sends:

```python
# trace_route.py
import linecache
import logging
import os
import sys

from fastapi.testclient import TestClient

from app.main import app
from app.models import Account as AccountModel

APP_DIR = os.path.abspath("app") + os.sep
mon = sys.monitoring
TOOL = mon.PROFILER_ID
depth = 0
step = 0
paused = set()


def short(value):
    '''
    turns any value into a short, readable text
    '''
    if isinstance(value, AccountModel):
        return f"AccountModel row(id={value.id}, holder={value.holder!r}, balance={value.balance})"
    if isinstance(value, list):
        return "[" + ", ".join(short(v) for v in value) + "]"
    if isinstance(value, tuple):
        return "(" + ", ".join(short(v) for v in value) + ")"
    if isinstance(value, dict):
        return "{" + ", ".join(f"{short(k)}: {short(v)}" for k, v in value.items()) + "}"
    text = repr(value)
    if text.startswith("<") and " object at 0x" in text:
        return f"<{type(value).__name__} object>"
    return text


def say(text):
    global step
    step += 1
    print(f"{step:3}. {'    ' * depth}{text}")


def ours(code):
    return code.co_filename.startswith(APP_DIR) and "<genexpr>" not in code.co_qualname


seen_errors = set()


def where(code, line):
    return f"{os.path.relpath(code.co_filename)}:{line}"


def on_start(code, offset):
    global depth
    if not ours(code):
        return
    frame = sys._getframe(1)
    names = code.co_varnames[: code.co_argcount + code.co_kwonlyargcount]
    args = ", ".join(f"{n}={short(frame.f_locals[n])}" for n in names if n != "self" and n in frame.f_locals)
    say(f"CALL   {code.co_qualname}({args})   [{where(code, code.co_firstlineno)}]")
    depth += 1


def on_line(code, line):
    global depth
    if not ours(code):
        return
    if code in paused:
        paused.discard(code)
        say(f"RESUME {code.co_qualname}   (the route is done, FastAPI finishes the dependency)")
        depth += 1
    say(f"line {line:<3} {linecache.getline(code.co_filename, line).strip()}")


def on_return(code, offset, value):
    global depth
    if not ours(code):
        return
    depth -= 1
    say(f"RETURN {code.co_qualname} -> {short(value)}")


def on_yield(code, offset, value):
    global depth
    if not ours(code) or code.co_qualname != "get_db":
        return
    frame = sys._getframe(1)
    if "yield session" not in linecache.getline(code.co_filename, frame.f_lineno):
        return
    depth -= 1
    paused.add(code)
    say(f"YIELD  {code.co_qualname} -> {short(frame.f_locals['session'])}   (FastAPI keeps it open until the response is sent)")


def on_raise(code, offset, exc):
    if ours(code) and id(exc) not in seen_errors:
        seen_errors.add(id(exc))
        say(f"RAISE  {type(exc).__name__}: {exc}")


def on_unwind(code, offset, exc):
    global depth
    if not ours(code):
        return
    depth -= 1
    say(f"EXIT   {code.co_qualname} because of {type(exc).__name__} (it passes up to the caller)")


class SqlToTrace(logging.Handler):
    '''
    prints every sql statement sqlalchemy sends, in the same numbered list
    '''

    def emit(self, record):
        text = record.getMessage().replace("\n", " ")
        if text.startswith("[") or text.startswith("("):
            say(f"  SQL values: {text}")
        else:
            say(f"  SQL -> PostgreSQL: {text}")


def trace(method, url, body=None):
    global step, depth
    step, depth = 0, 0
    sql = logging.getLogger("sqlalchemy.engine.Engine")
    sql.propagate = False
    with TestClient(app) as client:
        client.get("/accounts/1")
        sql.setLevel(logging.INFO)
        sql.addHandler(SqlToTrace())
        print(f"  0. CLIENT sends {method} {url}" + (f" with JSON {body}" if body else ""))
        mon.use_tool_id(TOOL, "route-trace")
        mon.register_callback(TOOL, mon.events.PY_START, on_start)
        mon.register_callback(TOOL, mon.events.LINE, on_line)
        mon.register_callback(TOOL, mon.events.PY_RETURN, on_return)
        mon.register_callback(TOOL, mon.events.PY_YIELD, on_yield)
        mon.register_callback(TOOL, mon.events.RAISE, on_raise)
        mon.register_callback(TOOL, mon.events.PY_UNWIND, on_unwind)
        mon.set_events(TOOL, mon.events.PY_START | mon.events.LINE | mon.events.PY_RETURN | mon.events.PY_YIELD | mon.events.RAISE | mon.events.PY_UNWIND)
        r = client.request(method, url, json=body)
        mon.set_events(TOOL, 0)
        mon.free_tool_id(TOOL)
        print(f"  => CLIENT receives {r.status_code} {r.json()}")


if __name__ == "__main__":
    import json

    method, url = sys.argv[1], sys.argv[2]
    body = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
    trace(method, url, body)
```

What each part does:

- `short(value)` — makes each value readable: a database row is shown as `AccountModel row(id=..., holder=..., balance=...)`, a domain `Account` as `Account(...)`, and objects with no readable form as `<ClassName object>`.
- `on_start` → prints `CALL name(arguments)   [file:line]` with the real argument values, then indents everything inside it.
- `on_line` → prints `line N   the code on that line` each time a line inside `app/` runs.
- `on_return` → prints `RETURN name -> the value it handed back`.
- `on_yield` → for `get_db`, prints the session it hands to FastAPI (`YIELD`), and later `RESUME` when FastAPI comes back to finish it after the route.
- `on_raise`, `on_unwind` → print `RAISE` when an error is created, and `EXIT` when a function is left because of it.
- `SqlToTrace` → prints each SQL statement (`SQL -> PostgreSQL: ...`) and the values sent with it (`SQL values: ...`).
- `trace(...)` — sends one warm-up `GET /accounts/1` first (so the one-time "open a connection" SQL isn't mixed into the trace), then switches tracing on, sends the real request, and prints what the client got back.

It was run like this, starting from two accounts (Ravi Kumar with 5000, Priya Shah with 3000):

```bash
# run_traces.sh
PGPASSWORD=postgres psql -h localhost -U postgres -d fastapi_layers -qc "TRUNCATE accounts RESTART IDENTITY; INSERT INTO accounts (holder, balance) VALUES ('Ravi Kumar', 5000), ('Priya Shah', 3000);"
python3 trace_route.py GET /accounts/1 > out_easy.txt 2>&1
python3 trace_route.py POST /accounts/1/withdraw '{"amount": 500}' > out_mid.txt 2>&1
python3 trace_route.py POST /accounts/1/withdraw '{"amount": 99999}' > out_mid_fail.txt 2>&1
python3 trace_route.py POST /transfers '{"from_account_id": 1, "to_account_id": 2, "amount": 1000}' > out_adv.txt 2>&1
python3 trace_route.py POST /transfers '{"from_account_id": 1, "to_account_id": 2, "amount": 10000}' > out_adv_fail.txt 2>&1
PGPASSWORD=postgres psql -h localhost -U postgres -d fastapi_layers -c "SELECT * FROM accounts ORDER BY id;" > out_psql_after.txt
```

How to read a trace:

| You see | It means |
|---|---|
| `CALL get_account(account_id=1, service=<AccountService object>)   [app/routers/accounts.py:32]` | the function that starts at that file and line (for a route, the line of its `@router...` decorator) runs, and these are the real values it was given |
| `line 34  account = await service.get_account(account_id)` | that line of the same file runs now |
| `RETURN ... -> Account(id=1, ...)` | the function finishes and hands back this value |
| indentation | a call made from inside the line above it |
| `SQL -> PostgreSQL: ...` / `SQL values: (1,)` | the exact SQL sent, and the values put into its `$1`, `$2` placeholders |
| `YIELD` / `RESUME get_db` | `get_db` hands the session to FastAPI, then finishes after the route is done |
| `RAISE` / `EXIT` | an error is created, and a function is left because of it |

**3. Easy route: `GET /accounts/1`.**

Before step 1 (FastAPI's own work, not in `app/`): uvicorn receives the HTTP request; FastAPI matches the path `/accounts/1` to `@router.get("/{account_id}")` in `accounts.py` line 32, turns the text `"1"` into the integer `1` (because of `account_id: int`), and sees `service: AccountService = Depends(get_account_service)` — so it must build the service first. That's why the trace starts in `dependencies.py`, not in the router.

![Easy: GET /accounts/1 — every hand-off, with the real values](../diagrams/doc06_flow_easy_get.png)

Real trace:

```
  0. CLIENT sends GET /accounts/1
  1. CALL   get_db()   [app/dependencies.py:23]
  2.     line 24  async with SessionLocal() as session:
  3.     line 25  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:28]
  6.     line 32  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:35]
 12.     line 36  return AccountService(repo)
 13.     CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN AccountService.__init__ -> None
 16. RETURN get_account_service -> <AccountService object>
 17. CALL   get_account(account_id=1, service=<AccountService object>)   [app/routers/accounts.py:32]
 18.     line 34  account = await service.get_account(account_id)
 19.     CALL   AccountService.get_account(account_id=1)   [app/services/account_service.py:14]
 20.         line 15  return await self._repo.get(account_id)
 21.         CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 22.             line 25  row = await self._session.get(AccountModel, account_id)
 23.               SQL -> PostgreSQL: BEGIN (implicit)
 24.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 25.               SQL values: [cached since 0.01018s ago] (1,)
 26.             line 26  return self._to_domain(row) if row is not None else None
 27.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0))   [app/repositories/sqlalchemy_repo.py:18]
 28.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 29.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 30.         RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 31.     RETURN AccountService.get_account -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 32.     line 35  if account is None:
 33.     line 37  return account
 34. RETURN get_account -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 35. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 36.     line 24  async with SessionLocal() as session:
 37.       SQL -> PostgreSQL: ROLLBACK
 38. RETURN get_db -> None
  => CLIENT receives 200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

Reading it:

- **Steps 1–4 — the session.** FastAPI calls `get_db()` (`dependencies.py` line 23). Line 24 asks `SessionLocal` for a new `AsyncSession`; line 25 hands it to FastAPI and pauses there (`YIELD`). No SQL is sent yet — a session only talks to PostgreSQL when it's first used.
- **Steps 5–10 — the repository.** FastAPI calls `get_account_repository(db=<AsyncSession>)`; line 32 builds `SqlAlchemyAccountRepository`, whose `__init__` (line 16) keeps the session in `self._session`.
- **Steps 11–16 — the service.** FastAPI calls `get_account_service(repo=<SqlAlchemyAccountRepository>)`; line 36 builds `AccountService`, whose `__init__` keeps the repository in `self._repo`. This `AccountService` is what gets put into the route's `service` parameter.
- **Steps 17–18 — the router.** `get_account(account_id=1, service=<AccountService>)` runs; line 34 calls the service.
- **Steps 19–20 — the service.** `AccountService.get_account(account_id=1)` has no rules here, so line 15 just asks the repository.
- **Steps 21–25 — the repository and the database.** `get(account_id=1)`, line 25: `self._session.get(AccountModel, 1)`. This is where SQL is finally sent: `BEGIN`, then `SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1` with the value `(1,)`. PostgreSQL sends back the row, and SQLAlchemy turns it into an `AccountModel` object (the `models.py` table class).
- **Steps 26–29 — row → domain.** Line 26 calls `_to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0))`; line 22 builds the plain `Account(id=1, holder='Ravi Kumar', balance=5000.0)`.
- **Steps 30–34 — handed back up.** The same `Account` goes repository → service → router. The router checks it isn't `None` (line 35) and returns it (line 37).
- **Steps 35–38 — closing the session.** After the route, FastAPI resumes `get_db`; leaving the `async with` on line 24 closes the session. Nothing was changed, so SQLAlchemy ends the transaction with `ROLLBACK` (for a read, that's normal and harmless).
- **After step 38 (FastAPI's own work):** `response_model=AccountOut` reads `id`, `holder`, `balance` off the `Account` and turns them into JSON; the client gets `200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}`.

**4. Intermediate route: `POST /accounts/1/withdraw`.**

Before step 1: FastAPI matches `@router.post("/{account_id}/withdraw")` (`accounts.py` line 45), turns `"1"` into `1`, reads the JSON body `{"amount": 500}` and checks it against `WithdrawIn` (line 15), making `WithdrawIn(amount=500.0)`, then builds the dependency chain.

![Intermediate: POST /accounts/1/withdraw {amount: 500} — read, two rules, write](../diagrams/doc06_flow_mid_withdraw.png)

Real trace, withdrawing 500 from Ravi's 5000:

```
  0. CLIENT sends POST /accounts/1/withdraw with JSON {'amount': 500}
  1. CALL   get_db()   [app/dependencies.py:23]
  2.     line 24  async with SessionLocal() as session:
  3.     line 25  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:28]
  6.     line 32  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:35]
 12.     line 36  return AccountService(repo)
 13.     CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN AccountService.__init__ -> None
 16. RETURN get_account_service -> <AccountService object>
 17. CALL   withdraw(account_id=1, body=WithdrawIn(amount=500.0), service=<AccountService object>)   [app/routers/accounts.py:45]
 18.     line 50  try:
 19.     line 51  account = await service.withdraw(account_id, body.amount)
 20.     CALL   AccountService.withdraw(account_id=1, amount=500.0)   [app/services/account_service.py:25]
 21.         line 31  if amount <= 0:
 22.         line 33  account = await self._repo.get(account_id)
 23.         CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 24.             line 25  row = await self._session.get(AccountModel, account_id)
 25.               SQL -> PostgreSQL: BEGIN (implicit)
 26.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 27.               SQL values: [cached since 0.008409s ago] (1,)
 28.             line 26  return self._to_domain(row) if row is not None else None
 29.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0))   [app/repositories/sqlalchemy_repo.py:18]
 30.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 31.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 32.         RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 33.         line 34  if account is None:
 34.         line 36  if amount > account.balance:
 35.         line 38  return await self._repo.update_balance(account_id, account.balance - amount)
 36.         CALL   SqlAlchemyAccountRepository.update_balance(account_id=1, new_balance=4500.0)   [app/repositories/sqlalchemy_repo.py:39]
 37.             line 40  row = await self._session.get(AccountModel, account_id)
 38.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 39.               SQL values: [cached since 0.0103s ago] (1,)
 40.             line 41  if row is None:
 41.             line 43  row.balance = new_balance
 42.             line 44  await self._session.commit()
 43.               SQL -> PostgreSQL: UPDATE accounts SET balance=$1::FLOAT WHERE accounts.id = $2::INTEGER
 44.               SQL values: [generated in 0.00018s] (4500.0, 1)
 45.               SQL -> PostgreSQL: COMMIT
 46.             line 45  await self._session.refresh(row)
 47.               SQL -> PostgreSQL: BEGIN (implicit)
 48.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 49.               SQL values: [generated in 0.00011s] (1,)
 50.             line 46  return self._to_domain(row)
 51.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=4500.0))   [app/repositories/sqlalchemy_repo.py:18]
 52.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 53.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 54.         RETURN SqlAlchemyAccountRepository.update_balance -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 55.     RETURN AccountService.withdraw -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 56.     line 54  if account is None:
 57.     line 56  return account
 58. RETURN withdraw -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 59. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 60.     line 24  async with SessionLocal() as session:
 61.       SQL -> PostgreSQL: ROLLBACK
 62. RETURN get_db -> None
  => CLIENT receives 200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 4500.0}
```

Reading it:

- **Steps 1–16** — exactly the same chain as the easy route: session → repository → `AccountService`.
- **Steps 17–20** — the router gets `account_id=1` and `body=WithdrawIn(amount=500.0)`; line 51 calls `service.withdraw(1, 500.0)`.
- **Step 21 — rule 1** (`account_service.py` line 31): is `500.0 <= 0`? No, so it carries on.
- **Steps 22–32** — line 33 asks the repository for account 1: `BEGIN`, `SELECT ... WHERE id = 1`, and back comes `Account(id=1, holder='Ravi Kumar', balance=5000.0)`.
- **Steps 33–34** — the account exists (line 34), and **rule 2** (line 36): is `500.0 > 5000.0`? No.
- **Steps 35–36** — line 38 works out the new balance, `5000.0 - 500.0 = 4500.0`, and calls `update_balance(account_id=1, new_balance=4500.0)`.
- **Steps 37–45 — the write.** Line 40 gets the row again (a second `SELECT`; piece 5 shows why), line 43 sets `row.balance = 4500.0` on the Python object only, and line 44 `commit()` is what actually sends `UPDATE accounts SET balance=$1 WHERE accounts.id = $2` with `(4500.0, 1)`, then `COMMIT` — now it's saved.
- **Steps 46–49** — line 45 `refresh(row)` reads the saved row back (`BEGIN`, `SELECT`), so the object holds exactly what's in the database.
- **Steps 50–58** — `_to_domain` → `Account(id=1, ..., balance=4500.0)`, handed back repository → service → router, which returns it.
- **Steps 59–62** — `get_db` finishes; the `ROLLBACK` only ends the read transaction that `refresh` started. The `UPDATE` was already committed at step 45, so it stays.

The same route when a rule fails — withdrawing 99999 from the 4500 left:

```
  0. CLIENT sends POST /accounts/1/withdraw with JSON {'amount': 99999}
  1. CALL   get_db()   [app/dependencies.py:23]
  2.     line 24  async with SessionLocal() as session:
  3.     line 25  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:28]
  6.     line 32  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:35]
 12.     line 36  return AccountService(repo)
 13.     CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN AccountService.__init__ -> None
 16. RETURN get_account_service -> <AccountService object>
 17. CALL   withdraw(account_id=1, body=WithdrawIn(amount=99999.0), service=<AccountService object>)   [app/routers/accounts.py:45]
 18.     line 50  try:
 19.     line 51  account = await service.withdraw(account_id, body.amount)
 20.     CALL   AccountService.withdraw(account_id=1, amount=99999.0)   [app/services/account_service.py:25]
 21.         line 31  if amount <= 0:
 22.         line 33  account = await self._repo.get(account_id)
 23.         CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 24.             line 25  row = await self._session.get(AccountModel, account_id)
 25.               SQL -> PostgreSQL: BEGIN (implicit)
 26.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 27.               SQL values: [cached since 0.008652s ago] (1,)
 28.             line 26  return self._to_domain(row) if row is not None else None
 29.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=4500.0))   [app/repositories/sqlalchemy_repo.py:18]
 30.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 31.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 32.         RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 33.         line 34  if account is None:
 34.         line 36  if amount > account.balance:
 35.         line 37  raise ValueError(f"not enough money: balance is {account.balance}, tried to withdraw {amount}")
 36.         RAISE  ValueError: not enough money: balance is 4500.0, tried to withdraw 99999.0
 37.     EXIT   AccountService.withdraw because of ValueError (it passes up to the caller)
 38.     line 52  except ValueError as exc:
 39.     line 53  raise HTTPException(status_code=400, detail=str(exc))
 40.     RAISE  HTTPException: 400: not enough money: balance is 4500.0, tried to withdraw 99999.0
 41. EXIT   withdraw because of HTTPException (it passes up to the caller)
 42. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 43.     line 24  async with SessionLocal() as session:
 44.       SQL -> PostgreSQL: ROLLBACK
 45. EXIT   get_db because of HTTPException (it passes up to the caller)
  => CLIENT receives 400 {'detail': 'not enough money: balance is 4500.0, tried to withdraw 99999.0'}
```

What's different:

- **Steps 34–36** — rule 2 is true this time (`99999.0 > 4500.0`), so line 37 raises `ValueError`. The service never reaches `update_balance`, so **no `UPDATE` is ever sent**.
- **Step 37** — `AccountService.withdraw` exits because of the error, which passes up to the router.
- **Steps 38–41** — the router's `except ValueError` (line 52) catches it and line 53 raises `HTTPException(status_code=400, ...)` instead — the router translating a broken rule into HTTP.
- **Steps 42–45** — FastAPI still finishes `get_db`: `ROLLBACK`, session closed. The client gets `400` with the rule's message.

**5. Advanced route: `POST /transfers`.**

Before step 1: FastAPI matches `@router.post("")` under the `/transfers` prefix (`transfers.py` line 22), reads `{"from_account_id": 1, "to_account_id": 2, "amount": 1000}` into `TransferIn`, and sees `Depends(get_transfer_service)`.

![Advanced: POST /transfers {1 -> 2, amount: 1000} — two reads, three rules, two updates, one commit](../diagrams/doc06_flow_adv_transfer.png)

Real trace, Ravi (4500 after the withdraw) sends 1000 to Priya (3000):

```
  0. CLIENT sends POST /transfers with JSON {'from_account_id': 1, 'to_account_id': 2, 'amount': 1000}
  1. CALL   get_db()   [app/dependencies.py:23]
  2.     line 24  async with SessionLocal() as session:
  3.     line 25  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:28]
  6.     line 32  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_transfer_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:39]
 12.     line 40  return TransferService(repo)
 13.     CALL   TransferService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/transfer_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN TransferService.__init__ -> None
 16. RETURN get_transfer_service -> <TransferService object>
 17. CALL   create_transfer(body=TransferIn(from_account_id=1, to_account_id=2, amount=1000.0), service=<TransferService object>)   [app/routers/transfers.py:22]
 18.     line 27  try:
 19.     line 28  accounts = await service.transfer(body.from_account_id, body.to_account_id, body.amount)
 20.     CALL   TransferService.transfer(from_id=1, to_id=2, amount=1000.0)   [app/services/transfer_service.py:14]
 21.         line 21  if amount <= 0:
 22.         line 23  if from_id == to_id:
 23.         line 25  sender = await self._repo.get(from_id)
 24.         CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 25.             line 25  row = await self._session.get(AccountModel, account_id)
 26.               SQL -> PostgreSQL: BEGIN (implicit)
 27.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 28.               SQL values: [cached since 0.01189s ago] (1,)
 29.             line 26  return self._to_domain(row) if row is not None else None
 30.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=4500.0))   [app/repositories/sqlalchemy_repo.py:18]
 31.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 32.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 33.         RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=4500.0)
 34.         line 26  receiver = await self._repo.get(to_id)
 35.         CALL   SqlAlchemyAccountRepository.get(account_id=2)   [app/repositories/sqlalchemy_repo.py:24]
 36.             line 25  row = await self._session.get(AccountModel, account_id)
 37.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 38.               SQL values: [cached since 0.01363s ago] (2,)
 39.             line 26  return self._to_domain(row) if row is not None else None
 40.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=2, holder='Priya Shah', balance=3000.0))   [app/repositories/sqlalchemy_repo.py:18]
 41.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 42.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=2, holder='Priya Shah', balance=3000.0)
 43.         RETURN SqlAlchemyAccountRepository.get -> Account(id=2, holder='Priya Shah', balance=3000.0)
 44.         line 27  if sender is None or receiver is None:
 45.         line 29  if amount > sender.balance:
 46.         line 31  return await self._repo.update_balances(
 47.         line 32  {from_id: sender.balance - amount, to_id: receiver.balance + amount}
 48.         line 31  return await self._repo.update_balances(
 49.         CALL   SqlAlchemyAccountRepository.update_balances(new_balances={1: 3500.0, 2: 4000.0})   [app/repositories/sqlalchemy_repo.py:48]
 50.             line 53  rows = []
 51.             line 54  for account_id, new_balance in new_balances.items():
 52.             line 55  row = await self._session.get(AccountModel, account_id)
 53.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 54.               SQL values: [cached since 0.01457s ago] (1,)
 55.             line 56  row.balance = new_balance
 56.             line 57  rows.append(row)
 57.             line 54  for account_id, new_balance in new_balances.items():
 58.             line 55  row = await self._session.get(AccountModel, account_id)
 59.               SQL -> PostgreSQL: UPDATE accounts SET balance=$1::FLOAT WHERE accounts.id = $2::INTEGER
 60.               SQL values: [generated in 0.00022s] (3500.0, 1)
 61.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 62.               SQL values: [cached since 0.01869s ago] (2,)
 63.             line 56  row.balance = new_balance
 64.             line 57  rows.append(row)
 65.             line 54  for account_id, new_balance in new_balances.items():
 66.             line 58  await self._session.commit()
 67.               SQL -> PostgreSQL: UPDATE accounts SET balance=$1::FLOAT WHERE accounts.id = $2::INTEGER
 68.               SQL values: [cached since 0.002798s ago] (4000.0, 2)
 69.               SQL -> PostgreSQL: COMMIT
 70.             line 59  return tuple(self._to_domain(row) for row in rows)
 71.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=3500.0))   [app/repositories/sqlalchemy_repo.py:18]
 72.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 73.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=3500.0)
 74.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=2, holder='Priya Shah', balance=4000.0))   [app/repositories/sqlalchemy_repo.py:18]
 75.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 76.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=2, holder='Priya Shah', balance=4000.0)
 77.         RETURN SqlAlchemyAccountRepository.update_balances -> (Account(id=1, holder='Ravi Kumar', balance=3500.0), Account(id=2, holder='Priya Shah', balance=4000.0))
 78.     RETURN TransferService.transfer -> (Account(id=1, holder='Ravi Kumar', balance=3500.0), Account(id=2, holder='Priya Shah', balance=4000.0))
 79.     line 31  if accounts is None:
 80.     line 33  sender, receiver = accounts
 81.     line 34  return TransferOut(sender=sender, receiver=receiver)
 82. RETURN create_transfer -> TransferOut(sender=AccountOut(id=1, holder='Ravi Kumar', balance=3500.0), receiver=AccountOut(id=2, holder='Priya Shah', balance=4000.0))
 83. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 84.     line 24  async with SessionLocal() as session:
 85. RETURN get_db -> None
  => CLIENT receives 200 {'sender': {'id': 1, 'holder': 'Ravi Kumar', 'balance': 3500.0}, 'receiver': {'id': 2, 'holder': 'Priya Shah', 'balance': 4000.0}}
```

Reading it:

- **Steps 1–16** — the same session and repository as before, but step 11 is `get_transfer_service`, which builds a `TransferService` around that repository. The route gets a different service through the same chain.
- **Steps 17–20** — the router calls `service.transfer(1, 2, 1000.0)` (`transfers.py` line 28).
- **Steps 21–22 — rules 1 and 2** (`transfer_service.py` lines 21 and 23): `1000.0 <= 0`? No. `1 == 2`? No.
- **Steps 23–43 — two reads.** Line 25 gets the sender (`BEGIN`, `SELECT ... id = 1` → `Account(id=1, balance=4500.0)`); line 26 gets the receiver (`SELECT ... id = 2` → `Account(id=2, balance=3000.0)`). Both happen inside the same transaction that started with that one `BEGIN`.
- **Steps 44–45 — rule 3.** Both exist (line 27); `1000.0 > 4500.0`? No (line 29).
- **Steps 46–49** — lines 31–33 work out both new balances, `4500.0 - 1000.0 = 3500.0` and `3000.0 + 1000.0 = 4000.0`, and call `update_balances(new_balances={1: 3500.0, 2: 4000.0})`.
- **Steps 50–69 — two writes, one commit.** For account 1: `SELECT`, set `balance = 3500.0`. For account 2: before its `SELECT`, SQLAlchemy first sends account 1's pending change (`UPDATE ... (3500.0, 1)`) — this is called **autoflush**: SQLAlchemy writes pending changes before it runs a new query, so the query sees them. That `UPDATE` is sent but **not committed**. Then `SELECT` account 2, set `balance = 4000.0`, and line 58 `commit()` sends the second `UPDATE ... (4000.0, 2)` and then `COMMIT`. Both `UPDATE`s sit between the one `BEGIN` (step 26) and the one `COMMIT` (step 69), so PostgreSQL saves both or neither.
- **Steps 70–78** — line 59 turns both rows into domain `Account`s and hands back the tuple `(Account(id=1, ..., balance=3500.0), Account(id=2, ..., balance=4000.0))`; the service hands the same tuple to the router.
- **Steps 79–82** — the router unpacks it (line 33) and builds `TransferOut(sender=..., receiver=...)` (line 34).
- **Steps 83–85** — `get_db` finishes. There's no `ROLLBACK` this time, because after the `COMMIT` nothing was left open.

Why does the repository `SELECT` account 1 again at step 53, when it already read it at step 27? SQLAlchemy only reuses a row it already loaded while some code still holds on to that row object. `get()` turned the row into a domain `Account` and let go of the row, so it was gone. Checked for real:

```python
# idmap_check.py
import asyncio, logging
from app.dependencies import SessionLocal
from app.models import Account as AccountModel

async def main():
    async with SessionLocal() as s:
        await s.get(AccountModel, 1)
    logging.basicConfig(format="   SQL: %(message)s")
    logging.getLogger("sqlalchemy.engine.Engine").setLevel(logging.INFO)
    async with SessionLocal() as s:
        print("1. keep the row object in a variable, then get(1) again:")
        kept = await s.get(AccountModel, 1)
        again = await s.get(AccountModel, 1)
        print("   same object:", kept is again)
    async with SessionLocal() as s:
        print("2. drop the row object, then get(1) again:")
        await s.get(AccountModel, 1)
        again = await s.get(AccountModel, 1)

asyncio.run(main())
```

What each part does:

- The first `async with` block — reads account 1 once without logging, so the connection is already open and its setup SQL doesn't appear below.
- `logging...setLevel(logging.INFO)` — from here on, every SQL statement is printed.
- Block 1 — keeps the first row in `kept`, then asks for account 1 again.
- Block 2 — doesn't keep the first row, then asks again.

Real output (the `BEGIN`/`ROLLBACK` lines and SQLAlchemy's `[cached ...]` timing lines are left out):

```
1. keep the row object in a variable, then get(1) again:
   SQL: SELECT accounts.id, accounts.holder, accounts.balance 
FROM accounts 
WHERE accounts.id = $1::INTEGER
   same object: True
2. drop the row object, then get(1) again:
   SQL: SELECT accounts.id, accounts.holder, accounts.balance 
FROM accounts 
WHERE accounts.id = $1::INTEGER
   SQL: SELECT accounts.id, accounts.holder, accounts.balance 
FROM accounts 
WHERE accounts.id = $1::INTEGER
```

Kept: one `SELECT`, and the second `get` returned the very same object. Not kept: two `SELECT`s. That's why the traces show a second `SELECT` before each write. It costs one small query; the gain is that the repository hands out plain domain `Account`s and never keeps database rows around.

The same route when a rule fails — Ravi (3500 now) tries to send 10000:

```
  0. CLIENT sends POST /transfers with JSON {'from_account_id': 1, 'to_account_id': 2, 'amount': 10000}
  1. CALL   get_db()   [app/dependencies.py:23]
  2.     line 24  async with SessionLocal() as session:
  3.     line 25  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:28]
  6.     line 32  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_transfer_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:39]
 12.     line 40  return TransferService(repo)
 13.     CALL   TransferService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/transfer_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN TransferService.__init__ -> None
 16. RETURN get_transfer_service -> <TransferService object>
 17. CALL   create_transfer(body=TransferIn(from_account_id=1, to_account_id=2, amount=10000.0), service=<TransferService object>)   [app/routers/transfers.py:22]
 18.     line 27  try:
 19.     line 28  accounts = await service.transfer(body.from_account_id, body.to_account_id, body.amount)
 20.     CALL   TransferService.transfer(from_id=1, to_id=2, amount=10000.0)   [app/services/transfer_service.py:14]
 21.         line 21  if amount <= 0:
 22.         line 23  if from_id == to_id:
 23.         line 25  sender = await self._repo.get(from_id)
 24.         CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 25.             line 25  row = await self._session.get(AccountModel, account_id)
 26.               SQL -> PostgreSQL: BEGIN (implicit)
 27.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 28.               SQL values: [cached since 0.01726s ago] (1,)
 29.             line 26  return self._to_domain(row) if row is not None else None
 30.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=3500.0))   [app/repositories/sqlalchemy_repo.py:18]
 31.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 32.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=3500.0)
 33.         RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=3500.0)
 34.         line 26  receiver = await self._repo.get(to_id)
 35.         CALL   SqlAlchemyAccountRepository.get(account_id=2)   [app/repositories/sqlalchemy_repo.py:24]
 36.             line 25  row = await self._session.get(AccountModel, account_id)
 37.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 38.               SQL values: [cached since 0.01994s ago] (2,)
 39.             line 26  return self._to_domain(row) if row is not None else None
 40.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=2, holder='Priya Shah', balance=4000.0))   [app/repositories/sqlalchemy_repo.py:18]
 41.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 42.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=2, holder='Priya Shah', balance=4000.0)
 43.         RETURN SqlAlchemyAccountRepository.get -> Account(id=2, holder='Priya Shah', balance=4000.0)
 44.         line 27  if sender is None or receiver is None:
 45.         line 29  if amount > sender.balance:
 46.         line 30  raise ValueError(f"not enough money: balance is {sender.balance}, tried to send {amount}")
 47.         RAISE  ValueError: not enough money: balance is 3500.0, tried to send 10000.0
 48.     EXIT   TransferService.transfer because of ValueError (it passes up to the caller)
 49.     line 29  except ValueError as exc:
 50.     line 30  raise HTTPException(status_code=400, detail=str(exc))
 51.     RAISE  HTTPException: 400: not enough money: balance is 3500.0, tried to send 10000.0
 52. EXIT   create_transfer because of HTTPException (it passes up to the caller)
 53. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 54.     line 24  async with SessionLocal() as session:
 55.       SQL -> PostgreSQL: ROLLBACK
 56. EXIT   get_db because of HTTPException (it passes up to the caller)
  => CLIENT receives 400 {'detail': 'not enough money: balance is 3500.0, tried to send 10000.0'}
```

What's different:

- **Steps 44–47** — rule 3 is true (`10000.0 > 3500.0`), so line 30 raises `ValueError`. `update_balances` is never called: **no `UPDATE`, no `COMMIT`**.
- **Steps 48–52** — the service exits, the router's `except ValueError` (line 29) turns it into `HTTPException(400)` (line 30).
- **Steps 53–56** — `get_db` closes the session with `ROLLBACK`; the client gets `400`.

Both balances, read straight from PostgreSQL after all five requests:

```
 id |   holder   | balance 
----+------------+---------
  1 | Ravi Kumar |    3500
  2 | Priya Shah |    4000
(2 rows)
```

Ravi: `5000 - 500 (withdraw) - 1000 (transfer) = 3500`. Priya: `3000 + 1000 = 4000`. The two failed requests (`99999` and `10000`) changed nothing.

**6. Where do the table and the database come from?** No request ever creates them. The `accounts` table was created once, by Alembic (`alembic upgrade head`, doc 05), before the app was started. `engine` and `SessionLocal` (`dependencies.py` lines 13–14) are created once, when the app starts. On every request, only a **session** is opened (`get_db`) and closed again — that's the part you see in each trace.

### Connecting back

- **The courier's scans** are the numbered steps: each `CALL` and `RETURN` is one hand-off between layers, and the value printed is what was in the parcel at that moment.
- **Easy → intermediate → advanced** builds up exactly like sections [4](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#4-how-the-router-connects-to-every-layer) and [5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends): the easy route is [section 4](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#4-how-the-router-connects-to-every-layer)'s chain plus one read; the intermediate route adds [section 5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends)'s rules and a write; the advanced route adds a second service on the same repository, and one commit for two changes, so money can't leave one account without arriving in the other.
- **The domain `Account`** ([section 2](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#2-the-four-layers-in-plain-words)) is the parcel you can watch being handed back up in every trace — and the `AccountModel` row never leaves the repository ([section 7](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#7-why-a-domain)).

---

*Continued in part 5, `06 fastapi layered architecture and repository pattern_5.md`: why split into layers ([section 11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all)), the repository interface ([section 12](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#12-the-repository-interface-and-two-real-implementations-of-it)), the wiring and how to swap the repository (sections [13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store)–[14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)), and the interview and practice questions for all of doc 06.*
