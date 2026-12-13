# 08 — Middleware, Exception Handlers & Background Tasks, part 1 of 2: the new files, "framework-agnostic", and how exception handlers work (FastAPI)

This is doc 8, and it covers three separate FastAPI features that don't depend on each other but tend to show up together in a real app: **middleware** (code that runs around every request, not just certain routes), **exception handlers** (a clean way to turn a raised exception into an HTTP response without that exception knowing anything about HTTP), and **background tasks** (work scheduled to happen after a response is already on its way back to the client).

This doc also finds and fixes a real, pre-existing gap in `transfers.py`: nothing in docs 04–07 ever checked whether an account actually had enough balance to cover a transfer. That's a genuine bug this app has had since doc 04, caught here by actually trying to overdraw an account and watching it succeed.

This is part 1 of doc 08, which has two parts. **Part 1** (this file) explains the ideas first: what doc 08 adds and the folder after it ([section 1](#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08)), what "framework-agnostic" means ([section 2](#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi)), and how an exception handler is registered and turns an exception into a response ([section 3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response)). **Part 2**, `08 fastapi middleware exception handlers and background tasks_2.md`, covers `super().__init__` and the exception's message ([section 4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)), middleware vs background tasks vs scheduled jobs ([section 5](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things)), then the transfer bug ([section 6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account)), exception handlers ([section 7](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#7-exception-handlers-a-business-rule-that-doesnt-need-to-know-about-http)), middleware ([section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some)), background tasks ([section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone)), and the interview and practice questions.

**Common questions about this doc, and where each one is answered:**

- Which files does doc 08 add or change, and what does the whole app folder look like now? → [section 1](#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08)
- What does "framework-agnostic" mean, and why doesn't `InsufficientFundsError` import FastAPI? → [section 2](#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi)
- How is an exception handler registered, and how does a raised exception become an HTTP response? Does the constructor call the handler? → [section 3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response), [section 7 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#7-exception-handlers-a-business-rule-that-doesnt-need-to-know-about-http)
- Why does `InsufficientFundsError` call `super().__init__(...)`, and why isn't its message in the JSON response or printed anywhere? → [section 4 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)
- Is a background task (like the audit log) a kind of middleware? → [section 5 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things), [section 9 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone)
- If the app runs a job on a schedule — say, fetching the USD→INR rate from a website every hour — is that middleware, or something else? → [section 5 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things)
- What was the transfer bug, and how did a custom exception fix it? → [section 6 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account), [section 7 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#7-exception-handlers-a-business-rule-that-doesnt-need-to-know-about-http)
- What is middleware, and how is it different from a dependency? → [section 8 (part 2)](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some)

---

## 1. What doc 08 adds, and where it lives: the folder after doc 08

### Simple version

Doc 08 adds **three new files** to the app from doc 07, and changes **three existing ones**:

- **New: `app/exceptions.py`** — `InsufficientFundsError`, this app's own error for "not enough money" (sections [2](#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi)–[4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)).
- **New: `app/middleware.py`** — `RequestTimingMiddleware`, which times every request and adds a request id ([section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some)).
- **New: `app/audit.py`** — `write_audit_log`, the slow job that runs after a transfer's response has gone out ([section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone)).
- **Changed: `app/main.py`** — switches the middleware on, and registers the exception handler.
- **Changed: `app/routers/transfers.py`** — checks the balance, raises `InsufficientFundsError`, and queues the audit job.
- **Changed: `app/dependencies.py`** — nothing new for doc 08 itself; it's shown here in full because `transfers.py` uses its `verify_api_key` (from doc 04), which the doc 07 listing left out.

### Real-life example

It's the same office building from doc 07, with three more fittings: a rule book for one kind of problem ("not enough money", `exceptions.py`) plus a help desk that knows how to answer it (the handler in `main.py`); a stopwatch at the front door that times every visitor (`middleware.py`); and an outbox where paperwork is dropped after the customer has already left (`audit.py`).

### Real-world use case

Real projects keep the same split: an `exceptions.py` (or `errors.py`) for the app's own error types, a `middleware.py` for things that wrap every request, and separate modules for side jobs like auditing or emails. Their handlers and middleware are switched on in one place, `main.py`, so you can see at a glance what wraps the whole app.

### Technical deep dive — proven for real

**1. The folder after doc 08.** Listed for real with `find app -name "*.py" | sort` on the demo copy of the app used for every run in this doc:

```
app/__init__.py
app/audit.py
app/dependencies.py
app/domain/__init__.py
app/domain/account.py
app/exceptions.py
app/main.py
app/middleware.py
app/models.py
app/repositories/__init__.py
app/repositories/base.py
app/repositories/in_memory.py
app/repositories/sqlalchemy_repo.py
app/routers/__init__.py
app/routers/accounts.py
app/routers/auth.py
app/routers/transfers.py
app/security.py
app/services/__init__.py
app/services/account_service.py
```

The same thing as a tree, with what's new in doc 08:

```
fast_api/
    alembic.ini, alembic/           <- doc 05, unchanged
    transfer_audit.log              <- created at run time by audit.py (section 9), not code
    app/
        __init__.py
        main.py                      <- changed: add_middleware + the exception handler
        models.py                    <- doc 07, unchanged (Account, User)
        dependencies.py              <- doc 07, unchanged (get_db, verify_api_key, get_current_user, ...)
        security.py                  <- doc 07, unchanged
        exceptions.py                <- NEW: InsufficientFundsError
        middleware.py                <- NEW: RequestTimingMiddleware
        audit.py                     <- NEW: write_audit_log (the background task)
        domain/
            __init__.py
            account.py               <- doc 06, unchanged
        repositories/
            __init__.py
            base.py                  <- doc 06, unchanged
            sqlalchemy_repo.py       <- doc 06, unchanged
            in_memory.py             <- doc 06, unchanged
        services/
            __init__.py
            account_service.py       <- doc 06, unchanged
        routers/
            __init__.py
            accounts.py              <- doc 07, unchanged
            auth.py                  <- doc 07, unchanged
            transfers.py             <- changed: balance check, InsufficientFundsError, background task
```

**2. Every new or changed file, in full, with line numbers.** The traces in sections [3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) and [4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json) point at these line numbers.

*`app/exceptions.py`* (new):

```
 1  class InsufficientFundsError(Exception):
 2      """Framework-agnostic on purpose - this could just as easily be raised
 3      from deep inside a service object (doc 06) that has never imported
 4      FastAPI at all. A registered exception handler (see app/main.py) is the
 5      one place that knows how to turn it into an actual HTTP response."""
 6
 7      def __init__(self, account_id: int, requested: float, available: float):
 8          self.account_id = account_id
 9          self.requested = requested
10          self.available = available
11          super().__init__(
12              f"Account {account_id} has {available}, cannot cover a transfer of {requested}"
13          )
```

What each part does:

- Line 1 `class InsufficientFundsError(Exception):` — a new kind of error, built on Python's own `Exception`. No `import` at all in this file.
- Lines 2–5 — the docstring sections [2](#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi) and [3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) explain.
- Lines 7–10 — the constructor keeps the three facts on the object: which account, how much was asked for, how much was there.
- Lines 11–13 — `super().__init__(...)` gives the error its readable message ([section 4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)).

*`app/middleware.py`* (new):

```
 1  import time
 2  import uuid
 3
 4  from starlette.middleware.base import BaseHTTPMiddleware
 5
 6
 7  class RequestTimingMiddleware(BaseHTTPMiddleware):
 8      """Runs around every single request this app handles, regardless of
 9      which router or route matched. Unlike a dependency (which only runs for
10      routes that declare it), middleware always runs - it's the right tool
11      for something that applies uniformly, like timing or a request id,
12      rather than something only certain routes need."""
13
14      async def dispatch(self, request, call_next):
15          request_id = str(uuid.uuid4())
16          start = time.perf_counter()
17
18          response = await call_next(request)
19
20          duration_ms = (time.perf_counter() - start) * 1000
21          response.headers["X-Request-ID"] = request_id
22          response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
23          print(
24              f"[{request_id}] {request.method} {request.url.path} "
25              f"-> {response.status_code} ({duration_ms:.2f}ms)"
26          )
27          return response
```

What each part does:

- Line 4 — `BaseHTTPMiddleware` comes from Starlette, the toolkit FastAPI is built on ([section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some)).
- Lines 14–27 `dispatch` — runs around every request: start a stopwatch (lines 15–16), let the app handle the request (line 18), then add two headers and print one log line (lines 20–27).

*`app/audit.py`* (new):

```
 1  import datetime
 2  import time
 3
 4  AUDIT_LOG_PATH = "transfer_audit.log"
 5
 6
 7  def write_audit_log(from_account_id: int, to_account_id: int, amount: float) -> None:
 8      """Simulates a slow audit sink (a real one might call an external
 9      logging service over the network) with a deliberate delay, so the
10      background-task proof has something real to time against."""
11      time.sleep(1)
12      timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
13      with open(AUDIT_LOG_PATH, "a") as f:
14          f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")
```

What each part does:

- Line 4 — the log file's name; it's written next to where the server was started.
- Lines 7–14 `write_audit_log` — waits 1 second on purpose (line 11), then appends one line to the file (lines 12–14). [Section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone) runs it as a background task.

*`app/main.py`* (changed):

```
 1  from fastapi import FastAPI, Request
 2  from fastapi.responses import JSONResponse
 3
 4  from app.exceptions import InsufficientFundsError
 5  from app.middleware import RequestTimingMiddleware
 6  from app.routers import accounts, auth, transfers
 7
 8  app = FastAPI()
 9  app.add_middleware(RequestTimingMiddleware)
10  app.include_router(auth.router)
11  app.include_router(accounts.router)
12  app.include_router(transfers.router)
13
14
15  @app.exception_handler(InsufficientFundsError)
16  async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
17      # This is the one place InsufficientFundsError ever gets turned into an
18      # actual HTTP response - wherever in the app it gets raised from, it
19      # always lands here, since FastAPI matches handlers by exception type,
20      # not by which route raised it.
21      return JSONResponse(
22          status_code=422,
23          content={
24              "error": "insufficient_funds",
25              "account_id": exc.account_id,
26              "requested": exc.requested,
27              "available": exc.available,
28          },
29      )
```

What each part does:

- Lines 1–2 — `Request` and `JSONResponse` are needed by the handler.
- Lines 4–6 — this app's exception, middleware and the three router files.
- Line 9 `app.add_middleware(RequestTimingMiddleware)` — switches the middleware on for every request.
- Lines 15–29 — the exception handler: line 15 registers it, lines 16–29 are the function ([section 3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response)).

*`app/routers/transfers.py`* (changed: lines 1, 5, 7, 28 and 36–44 are new):

```
 1  from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
 2  from pydantic import BaseModel, Field, model_validator
 3  from sqlalchemy.ext.asyncio import AsyncSession
 4
 5  from app.audit import write_audit_log
 6  from app.dependencies import get_db, verify_api_key
 7  from app.exceptions import InsufficientFundsError
 8  from app.models import Account
 9
10  router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])
11
12
13  class TransferRequest(BaseModel):
14      from_account_id: int
15      to_account_id: int
16      amount: float = Field(gt=0)
17
18      @model_validator(mode="after")
19      def accounts_must_differ(self):
20          if self.from_account_id == self.to_account_id:
21              raise ValueError("from_account_id and to_account_id must be different")
22          return self
23
24
25  @router.post("")
26  async def create_transfer(
27      transfer: TransferRequest,
28      background_tasks: BackgroundTasks,
29      db: AsyncSession = Depends(get_db),
30  ):
31      from_acc = await db.get(Account, transfer.from_account_id)
32      to_acc = await db.get(Account, transfer.to_account_id)
33      if from_acc is None or to_acc is None:
34          raise HTTPException(status_code=404, detail="One or both accounts not found")
35
36      if from_acc.balance < transfer.amount:
37          raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
38
39      from_acc.balance -= transfer.amount
40      to_acc.balance += transfer.amount
41      await db.commit()
42      background_tasks.add_task(
43          write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
44      )
45      return {"status": "ok", "transfer": transfer.model_dump()}
```

What each part does:

- Line 1 — `BackgroundTasks` joins the FastAPI imports. Lines 5 and 7 — imports `write_audit_log` and `InsufficientFundsError`.
- Line 10 — every route in this file needs the `X-API-Key` header (doc 04's `verify_api_key`).
- Lines 13–22 — `TransferRequest`, the JSON body, unchanged from doc 04.
- Lines 36–37 — the new rule: not enough money → raise `InsufficientFundsError`.
- Lines 42–44 — queue `write_audit_log` to run after the response.

*`app/dependencies.py`* (unchanged from doc 07 apart from showing `verify_api_key`, lines 20 and 29–34):

```
 1  from collections.abc import AsyncGenerator
 2
 3  import jwt
 4  from fastapi import Depends, Header, HTTPException, Query
 5  from fastapi.security import OAuth2PasswordBearer
 6  from sqlalchemy import select
 7  from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 8
 9  from app.models import User
10  from app.repositories.base import AccountRepository
11  from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
12  from app.security import decode_access_token
13  from app.services.account_service import AccountService
14
15  DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
16
17  engine = create_async_engine(DATABASE_URL)
18  SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
19
20  VALID_API_KEY = "topsecret123"
21
22
23  class Pagination:
24      def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
25          self.skip = skip
26          self.limit = limit
27
28
29  def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
30      if x_api_key is None:
31          raise HTTPException(status_code=401, detail="X-API-Key header is required")
32      if x_api_key != VALID_API_KEY:
33          raise HTTPException(status_code=401, detail="Invalid API key")
34      return x_api_key
35
36
37  async def get_db() -> AsyncGenerator[AsyncSession, None]:
38      async with SessionLocal() as session:
39          yield session
40
41
42  def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
43      '''
44      the one place that picks the real database
45      '''
46      return SqlAlchemyAccountRepository(db)
47
48
49  def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
50      return AccountService(repo)
51
52
53  oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")
54
55
56  async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
57      credentials_error = HTTPException(
58          status_code=401,
59          detail="Could not validate credentials",
60          headers={"WWW-Authenticate": "Bearer"},
61      )
62      try:
63          payload = decode_access_token(token)
64      except jwt.ExpiredSignatureError:
65          raise HTTPException(
66              status_code=401,
67              detail="Token has expired",
68              headers={"WWW-Authenticate": "Bearer"},
69          )
70      except jwt.InvalidTokenError:
71          raise credentials_error
72
73      username = payload.get("sub")
74      if username is None:
75          raise credentials_error
76
77      result = await db.execute(select(User).where(User.username == username))
78      user = result.scalar_one_or_none()
79      if user is None:
80          raise credentials_error
81      return user
```

What each part does:

- Line 20 and lines 29–34 `verify_api_key` — doc 04's API-key check: no header → `401 "X-API-Key header is required"`; wrong key → `401 "Invalid API key"`; right key → the request carries on.
- Everything else — as explained in docs 06 and 07.

### Connecting back

- **The rule book and the help desk** are `exceptions.py` and the handler on lines 15–29 of `main.py`; **the stopwatch** is `middleware.py`; **the outbox** is `audit.py`.
- Every new file is switched on from `main.py` (the middleware and the handler) or from `transfers.py` (the exception and the background task).

---

## 2. "Framework-agnostic": what it means, and why `InsufficientFundsError` doesn't import FastAPI

### Simple version

**A framework** is a big ready-made toolkit your code lives inside — FastAPI is a web framework. **Agnostic** means "doesn't know and doesn't care". So **framework-agnostic code is code that doesn't know which framework (if any) is running it.** It doesn't import FastAPI, doesn't talk about HTTP, status codes or JSON responses — it's plain Python.

`InsufficientFundsError` is like that on purpose. It only says *what went wrong*: "account 3 has 50, and someone asked for 1000". It doesn't say *how to tell a web browser about it* (status `422`, a JSON body). That second part lives in exactly one place: the exception handler in `main.py`.

The docstring, sentence by sentence:

- **"Framework-agnostic on purpose"** — this class deliberately imports nothing from FastAPI.
- **"this could just as easily be raised from deep inside a service object (doc 06) that has never imported FastAPI at all"** — a doc 06 service, a nightly script or a command-line tool can raise it too, because raising it doesn't need FastAPI.
- **"A registered exception handler (see app/main.py) is the one place that knows how to turn it into an actual HTTP response"** — the web part is done once, in `main.py`, not in the exception and not in every route.

If the rule raised `HTTPException(422, ...)` instead, every place that checks the rule would have to import FastAPI and speak HTTP — even a nightly script that has no web request at all.

### Real-life example

A doctor writes "patient has a fever of 102°F" on a chart. That note is *agnostic*: it doesn't say "send an SMS" or "call the family" or "page the nurse". Different departments decide what to do with it — the ward pages the nurse, the billing office adds a charge, the family desk calls home. The note stays the same everywhere; only the reaction differs. `InsufficientFundsError` is the note; the exception handler is the web department's reaction.

### Real-world use case

At work, the same business rule is often used by an API route, a scheduled job and a data-migration script. If the error is framework-agnostic, all three can raise and catch the same error; only the web app turns it into an HTTP response. It also makes testing easy: the rule can be tested with plain Python, no web server. And if the team ever moves from FastAPI to another framework, these error classes don't change at all — only the handler does.

### Technical deep dive — proven for real

**1. Using `InsufficientFundsError` with and without a web app.** This script checks that importing `app/exceptions.py` doesn't load FastAPI at all, uses the error in a plain "nightly job" function, and shows what `HTTPException` looks like outside a web request:

```python
# agnostic_demo.py
import subprocess
import sys

from fastapi import HTTPException

from app.exceptions import InsufficientFundsError

print("=== 1. what does app/exceptions.py need to be imported? ===")
check = "import sys, app.exceptions; print('fastapi loaded:', 'fastapi' in sys.modules, '| starlette loaded:', 'starlette' in sys.modules)"
print("  ", subprocess.run([sys.executable, "-c", check], capture_output=True, text=True).stdout.strip())


def nightly_bill_payment(account_id, balance, bill):
    '''
    a plain python job: no web server, no request, no http
    '''
    if balance < bill:
        raise InsufficientFundsError(account_id, bill, balance)
    return balance - bill


print("=== 2. the same exception in a plain script, no web app involved ===")
try:
    nightly_bill_payment(3, 50.0, 1000.0)
except InsufficientFundsError as exc:
    print("   caught:", exc)
    print("   details:", exc.account_id, exc.requested, exc.available)

print("=== 3. if the rule had raised HTTPException instead ===")
try:
    raise HTTPException(status_code=422, detail="insufficient funds")
except HTTPException as exc:
    print("   caught:", repr(exc), "| status_code:", exc.status_code)
```

What each part does:

- `subprocess.run([sys.executable, "-c", check], ...)` — starts a brand-new Python that imports *only* `app.exceptions`, then reports whether FastAPI or Starlette got loaded along the way. A fresh Python is used so nothing already loaded by this script can mix in.
- `nightly_bill_payment(...)` — a plain Python job, no web server and no request, that raises the same error the transfer route raises.
- `except InsufficientFundsError as exc` — catches it like any Python error; `exc` gives back the message and the three saved facts.
- The last block — raises `HTTPException` outside any web request, to see what it carries.

Real output:

```
=== 1. what does app/exceptions.py need to be imported? ===
   fastapi loaded: False | starlette loaded: False
=== 2. the same exception in a plain script, no web app involved ===
   caught: Account 3 has 50.0, cannot cover a transfer of 1000.0
   details: 3 1000.0 50.0
=== 3. if the rule had raised HTTPException instead ===
   caught: HTTPException(status_code=422, detail='insufficient funds') | status_code: 422
```

What it shows:

- **Step 1** — importing `app/exceptions.py` loaded neither FastAPI nor Starlette. That's what "framework-agnostic" means, measured.
- **Step 2** — a job with no web app at all raised and caught it, and read its message and its three facts.
- **Step 3** — `HTTPException` only makes sense on the web: it's made of a `status_code` and a `detail` for a browser. A nightly job has no browser to send a `422` to.

### Connecting back

- **The doctor's note** is `InsufficientFundsError`: step 2 used it with no web app, the transfer route ([section 6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account)) uses the very same class.
- **The web department's reaction** is the handler in `main.py`; [section 3](#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) shows how it's registered and how it turns the error into a response.

---

## 3. How the exception handler is registered, and how it turns the exception into an HTTP response

### Simple version

**Registering** means "writing it down in FastAPI's table". FastAPI keeps a small table, `app.exception_handlers`, with one row per kind of error: *"when this kind of error escapes a route, call this function"*. The line

```python
@app.exception_handler(InsufficientFundsError)
```

above `insufficient_funds_handler` in `main.py` adds one row: *"`InsufficientFundsError` → `insufficient_funds_handler`"*. It happens once, when the app starts (when Python reads `main.py`), not on every request.

**What happens when the transfer route finds there isn't enough money**, step by step:

1. **Build.** `InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)` creates an error *object*. Python runs its `__init__`, which stores `account_id=3`, `requested=1000.0`, `available=50.0` on it, and its message.
2. **Raise.** `raise` throws that object. The route stops on that line: the lines below it (subtracting the money, `commit`, the background task, `return`) never run.
3. **Catch.** The error travels up, out of the route. FastAPI's error-catching layer (built into FastAPI, sitting around your routes) catches it and asks the table: "is there a row for `InsufficientFundsError`?" Yes.
4. **Handle.** FastAPI calls `insufficient_funds_handler(request, exc)`, passing the request being handled and **the very same error object from step 1** as `exc`.
5. **Respond.** The handler reads `exc.account_id`, `exc.requested`, `exc.available` and returns a `JSONResponse` with status `422`. That response goes back to the client, exactly as if the route had returned it.

**Your understanding, checked.** You wrote that `raise InsufficientFundsError(...)` calls the constructor, the constructor then calls `insufficient_funds_handler`, and `exc` comes from the constructor's values. **Two parts are right, one part needs fixing:**

- **Right:** `InsufficientFundsError(...)` calls the constructor (`__init__`), which stores the values.
- **Right:** `exc` in the handler holds those values — `exc.account_id` is the `3` the constructor saved. More exactly, `exc` *is* the object the constructor built (piece 2 proves it's the same object, not a copy).
- **Needs fixing:** the constructor does **not** call the handler. The constructor only builds the object and finishes. Then `raise` throws it, the route stops, and **FastAPI** (step 3) catches it, looks up the table, and calls the handler. Nothing in `exceptions.py` or `transfers.py` mentions the handler — the only link between them is the table row that `@app.exception_handler(InsufficientFundsError)` created at start-up.

### Real-life example

A big shop has a list at the manager's desk: "Customer says *price is wrong* → send to the pricing desk. Customer says *item broken* → send to returns." A cashier who hits a problem doesn't walk the customer to a desk; they just say "price is wrong!" (raise) and stop serving. The floor manager (FastAPI) hears it, looks at the list (the table), and sends the customer, with the cashier's note (the same `exc` object), to the pricing desk (the handler), which gives the customer the official answer (the `JSONResponse`). The list was written once, when the shop opened (registration).

### Real-world use case

Real apps register a handful of these: one for "not found" errors, one for "not allowed", one for "rule broken", sometimes one catch-all for any unexpected `Exception` that logs it and returns a tidy `500`. Every route and service just raises the right error; the JSON shape of every error is decided in one file, so the API's errors look the same everywhere.

### Technical deep dive — proven for real

![raise InsufficientFundsError(...) to a 422 JSON response, who does what: 1. BUILD — transfers.py line 37 calls InsufficientFundsError(3, 1000.0, 50.0), and __init__ saves account_id, requested, available and the message; 2. RAISE — raise throws that object and the route stops right there: no UPDATE, no commit, no return value; 3. CATCH — FastAPI's exception layer (Starlette's ExceptionMiddleware) catches it and looks up its type in the table app.exception_handlers, filled at start-up, where HTTPException maps to FastAPI's own http_exception_handler, RequestValidationError to request_validation_exception_handler, and InsufficientFundsError to insufficient_funds_handler because of @app.exception_handler; 4. HANDLE — FastAPI calls insufficient_funds_handler(request, exc) with exc being the same object from step 1; 5. RESPOND — the handler returns JSONResponse(422, {...}) built from exc's fields, which goes back to the client; the route never calls the handler, and the constructor never calls it either: FastAPI does, after the exception has left the route](../diagrams/doc08_exception_to_response.png)

**1. The table, and proof that `exc` is the same object.** This script prints FastAPI's table of exception handlers, then wraps the constructor and the handler with prints to compare the object the route built with the object the handler received:

```python
# registration_demo.py
from fastapi.testclient import TestClient

from app.exceptions import InsufficientFundsError
from app.main import app

print("=== 1. FastAPI's table of exception handlers: exception type -> function ===")
for exc_type, handler in app.exception_handlers.items():
    print(f"   {exc_type.__name__:34} -> {handler.__module__}.{handler.__name__}")

print("=== 2. is the object the handler receives the one the route raised? ===")
raised = []
real_init = InsufficientFundsError.__init__


def spy_init(self, account_id, requested, available):
    '''
    remembers the exception object the moment it is built
    '''
    real_init(self, account_id, requested, available)
    raised.append(self)
    print("   route built the exception, object id:", id(self))


InsufficientFundsError.__init__ = spy_init
real_handler = app.exception_handlers[InsufficientFundsError]


async def spy_handler(request, exc):
    '''
    looks at what fastapi passed in, then lets the real handler do its job
    '''
    print("   handler received an exception, object id:", id(exc), "| the same object?", exc is raised[-1])
    print("   handler received request:", request.method, request.url.path)
    return await real_handler(request, exc)


app.exception_handlers[InsufficientFundsError] = spy_handler

with TestClient(app) as client:
    r = client.post("/transfers", json={"from_account_id": 3, "to_account_id": 1, "amount": 1000},
                    headers={"X-API-Key": "topsecret123"})
    print("   client got:", r.status_code, r.json())
```

What each part does:

- `app.exception_handlers` — FastAPI's table: a Python dict from exception type to handler function. Importing `app.main` already ran the `@app.exception_handler(...)` line, so the row is there.
- `spy_init` — replaces `InsufficientFundsError.__init__` for this run only: does the real work, then remembers the object and prints its `id` (a number Python gives every object; two names with the same `id` are the same object).
- `spy_handler` — replaces the table's row for this run only: prints what it was given, then calls the real handler.
- `exc is raised[-1]` — `is` checks "the very same object", not "equal values".
- The `client.post(...)` — the overdraft transfer from [section 6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account).

Real output:

```
=== 1. FastAPI's table of exception handlers: exception type -> function ===
   HTTPException                      -> fastapi.exception_handlers.http_exception_handler
   RequestValidationError             -> fastapi.exception_handlers.request_validation_exception_handler
   WebSocketRequestValidationError    -> fastapi.exception_handlers.websocket_request_validation_exception_handler
   InsufficientFundsError             -> app.main.insufficient_funds_handler
=== 2. is the object the handler receives the one the route raised? ===
   route built the exception, object id: 140560744617296
   handler received an exception, object id: 140560744617296 | the same object? True
   handler received request: POST /transfers
[1f6d87f7-35fb-4b2a-a59a-bd851a535c15] POST /transfers -> 422 (53.92ms)
   client got: 422 {'error': 'insufficient_funds', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
```

What it shows:

- The table has three rows FastAPI adds by itself (that's how `HTTPException` and validation errors become `{"detail": ...}` responses) plus **our row**: `InsufficientFundsError -> app.main.insufficient_funds_handler`.
- The route built one object, and the handler received **the same object** (same `id`, `is` → `True`), along with the request (`POST /transfers`). The constructor didn't call the handler; FastAPI did, later.
- The middleware line `[...] POST /transfers -> 422` shows the middleware saw a normal `422` response — by the time the response reached it, the handler had already turned the error into one.

`@app.exception_handler(InsufficientFundsError)` is a shortcut; the plain-function way to write the same registration is `app.add_exception_handler(InsufficientFundsError, insufficient_funds_handler)`. Both add the same row to the same table.

**2. The whole overdraft request, line by line.** The tracing script from [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced), sending the overdraft transfer (`from 3 to 1, amount 1000`, account 3 holding 50) to the real app. Line numbers are from [section 1](#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08):

```
  0. CLIENT sends POST /transfers with JSON {'from_account_id': 3, 'to_account_id': 1, 'amount': 1000} and header X-API-Key: topsecret123
  1. CALL   RequestTimingMiddleware.dispatch(request=<Request POST /transfers>, call_next=<function call_next>)   [app/middleware.py:14]
  2.     line 15  request_id = str(uuid.uuid4())
  3.     line 16  start = time.perf_counter()
  4.     line 18  response = await call_next(request)
  5.     CALL   verify_api_key(x_api_key='topsecret123')   [app/dependencies.py:29]
  6.         line 30  if x_api_key is None:
  7.         line 32  if x_api_key != VALID_API_KEY:
  8.         line 34  return x_api_key
  9.     RETURN verify_api_key -> 'topsecret123'
 10.     CALL   get_db()   [app/dependencies.py:37]
 11.         line 38  async with SessionLocal() as session:
 12.         line 39  yield session
 13.     YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
 14.     CALL   TransferRequest.accounts_must_differ()   [app/routers/transfers.py:18]
 15.         line 20  if self.from_account_id == self.to_account_id:
 16.         line 22  return self
 17.     RETURN TransferRequest.accounts_must_differ -> TransferRequest(from_account_id=3, to_account_id=1, amount=1000.0)
 18.     CALL   create_transfer(transfer=TransferRequest(from_account_id=3, to_account_id=1, amount=1000.0), background_tasks=<BackgroundTasks: 0 task(s) queued>, db=<AsyncSession object>)   [app/routers/transfers.py:25]
 19.         line 31  from_acc = await db.get(Account, transfer.from_account_id)
 20.           SQL -> PostgreSQL: BEGIN (implicit)
 21.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 22.           SQL values: [cached since 0.01872s ago] (3,)
 23.         line 32  to_acc = await db.get(Account, transfer.to_account_id)
 24.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 25.           SQL values: [cached since 0.02217s ago] (1,)
 26.         line 33  if from_acc is None or to_acc is None:
 27.         line 36  if from_acc.balance < transfer.amount:
 28.         line 37  raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
 29.         CALL   InsufficientFundsError.__init__(account_id=3, requested=1000.0, available=50.0)   [app/exceptions.py:7]
 30.             line 8   self.account_id = account_id
 31.             line 9   self.requested = requested
 32.             line 10  self.available = available
 33.             line 11  super().__init__(
 34.             line 12  f"Account {account_id} has {available}, cannot cover a transfer of {requested}"
 35.             line 11  super().__init__(
 36.         RETURN InsufficientFundsError.__init__ -> None
 37.         RAISE  InsufficientFundsError: Account 3 has 50.0, cannot cover a transfer of 1000.0
 38.     EXIT   create_transfer because of InsufficientFundsError (it passes up to the caller)
 39.     RESUME get_db   (the route is done, FastAPI finishes the dependency)
 40.         line 38  async with SessionLocal() as session:
 41.           SQL -> PostgreSQL: ROLLBACK
 42.     EXIT   get_db because of InsufficientFundsError (it passes up to the caller)
 43.     CALL   insufficient_funds_handler(request=<Request POST /transfers>, exc=InsufficientFundsError('Account 3 has 50.0, cannot cover a transfer of 1000.0'))   [app/main.py:15]
 44.         line 21  return JSONResponse(
 45.         line 22  status_code=422,
 46.         line 24  "error": "insufficient_funds",
 47.         line 25  "account_id": exc.account_id,
 48.         line 26  "requested": exc.requested,
 49.         line 27  "available": exc.available,
 50.         line 23  content={
 51.         line 21  return JSONResponse(
 52.     RETURN insufficient_funds_handler -> JSONResponse(status_code=422, body={"error":"insufficient_funds","account_id":3,"requested":1000.0,"available":50.0})
 53.     line 20  duration_ms = (time.perf_counter() - start) * 1000
 54.     line 21  response.headers["X-Request-ID"] = request_id
 55.     line 22  response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
 56.     line 23  print(
 57.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 58.     line 25  f"-> {response.status_code} ({duration_ms:.2f}ms)"
 59.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 60.     line 23  print(
[6cc20180-458d-432b-9c2d-3c8e23c10145] POST /transfers -> 422 (17.34ms)
 61.     line 27  return response
 62. RETURN RequestTimingMiddleware.dispatch -> <_StreamingResponse object>
  => CLIENT receives 422 {'error': 'insufficient_funds', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
```

Reading it:

- **Steps 1–4 — middleware, before.** `RequestTimingMiddleware.dispatch` (`middleware.py` line 14) runs first, starts the stopwatch, and at line 18 hands the request to the rest of the app with `call_next`. Everything from step 5 to step 52 happens *inside* that one line.
- **Steps 5–9** — `verify_api_key` checks `X-API-Key: topsecret123`: correct.
- **Steps 10–17** — `get_db` opens a session; Pydantic builds `TransferRequest` and runs its `accounts_must_differ` check (3 ≠ 1).
- **Steps 18–27 — the route.** `create_transfer` reads both accounts (`SELECT ... id = 3`, `SELECT ... id = 1`), and line 36 finds `50.0 < 1000.0`.
- **Steps 28–36 — build.** Line 37 calls `InsufficientFundsError.__init__(account_id=3, requested=1000.0, available=50.0)`: lines 8–10 store the three facts, lines 11–12 pass the message to `super().__init__`. It returns `None` — a constructor only fills in the new object.
- **Step 37 — raise.** The error is thrown, with its message.
- **Steps 38–42 — the route and `get_db` are left.** `create_transfer` exits *because of* the error (no `return`, no commit, lines 39–45 never run). `get_db` is finished too: `ROLLBACK`, nothing saved.
- **Steps 43–52 — handle.** FastAPI calls `insufficient_funds_handler(request=<Request POST /transfers>, exc=InsufficientFundsError('Account 3 has 50.0, cannot cover a transfer of 1000.0'))`. Lines 21–27 build the `JSONResponse` from `exc.account_id`, `exc.requested`, `exc.available`, and it returns `JSONResponse(status_code=422, body={...})`.
- **Steps 53–62 — middleware, after.** Back in `dispatch` after line 18: it adds the two headers, prints its log line (`... -> 422 ...`), and returns the response.

### Connecting back

- **The manager's list** is `app.exception_handlers` (piece 1); **writing the list when the shop opened** is the `@app.exception_handler(...)` line running at start-up.
- **The cashier shouting and stopping** is steps 28–42 in piece 2; **the floor manager sending the customer, with the note, to the pricing desk** is step 43, where FastAPI calls the handler with the same `exc`.

---

*Continued in part 2, `08 fastapi middleware exception handlers and background tasks_2.md`: `super().__init__` and the exception's message ([section 4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)), middleware vs background tasks vs scheduled jobs ([section 5](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things)), and the original sections [6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account)–[9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone).*
