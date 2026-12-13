# 12 — The Full App, Recapped, part 4 of 6: the routes and main.py (FastAPI)

This is part 4 of the recap, which has 6 parts. This part covers the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](#17-approutersauthpy-register-and-token)–[21](#21-appmainpy-building-the-app)). The section numbers carry on from the earlier parts. **Part 1**, `12 fastapi full app recap_1.md`: the folder and every file's job ([section 1](12%20fastapi%20full%20app%20recap_1.md#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)). **Part 2**, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)). **Part 3**, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)). **Part 5**, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)). **Part 6**, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).

---

## 17. `app/routers/auth.py`: `/register` and `/token`

### Simple version

Two routes. `POST /register` creates a user with a hashed password. `POST /token` is the login: it checks the username and password and, if they're right, hands back a JWT. That token is what the client sends later as `Authorization: Bearer <token>`.

### Real-life example

Signing up at a gym (register: your name and a PIN go on file, the PIN scrambled) and showing your PIN at the desk to get a day pass (token) that the other doors accept.

### Real-world use case

The OAuth2 "password flow" with a JWT is the most common login setup for a backend used by its own frontend or mobile app.

### Technical deep dive — the code, line by line

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from fastapi.security import OAuth2PasswordRequestForm
 3  from pydantic import BaseModel
 4  from sqlalchemy import select
 5  from sqlalchemy.ext.asyncio import AsyncSession
 6
 7  from app.dependencies import get_db
 8  from app.models import User
 9  from app.security import create_access_token, hash_password, verify_password
10
11  router = APIRouter(tags=["auth"])
12
13
14  class RegisterIn(BaseModel):
15      username: str
16      password: str
17
18
19  class Token(BaseModel):
20      access_token: str
21      token_type: str = "bearer"
22
23
24  @router.post("/register", status_code=201)
25  async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
26      existing = await db.execute(select(User).where(User.username == body.username))
27      if existing.scalar_one_or_none() is not None:
28          raise HTTPException(status_code=400, detail="Username already taken")
29
30      user = User(username=body.username, hashed_password=hash_password(body.password))
31      db.add(user)
32      await db.commit()
33      await db.refresh(user)
34      return {"id": user.id, "username": user.username}
35
36
37  @router.post("/token", response_model=Token)
38  async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
39      result = await db.execute(select(User).where(User.username == form_data.username))
40      user = result.scalar_one_or_none()
41
42      if user is None or not verify_password(form_data.password, user.hashed_password):
43          # Deliberately the same error for "no such user" and "wrong
44          # password" - telling an attacker which one it was is a free hint
45          # about which usernames are real.
46          raise HTTPException(status_code=401, detail="Incorrect username or password")
47
48      access_token = create_access_token(data={"sub": user.username})
49      return Token(access_token=access_token)
```

What each line does:

- Lines 1–9 — `OAuth2PasswordRequestForm` reads the login form; from the app: `get_db`, the `User` table, and the three security functions.
- Line 11 — `router = APIRouter(tags=["auth"])` — no prefix: the paths are exactly `/register` and `/token`.
- Lines 14–16 — `RegisterIn` — the JSON body: `username`, `password`.
- Lines 19–21 — `Token` — the login answer: `access_token` and `token_type` (always `"bearer"`). Not the same thing as the `/token` route ([doc 07 section 4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token)).
- Lines 24–34 — `register`:
    - line 26 — `SELECT ... WHERE users.username = $1` — is the name taken?
    - line 28 — taken → `400 "Username already taken"`;
    - line 30 — a `User` row with `hash_password(body.password)`;
    - lines 31–33 — `add`, `commit` (`INSERT ... RETURNING users.id`), `refresh` (reload, now with its id);
    - line 34 — `{"id": 1, "username": "ani"}`, with status `201` (line 24).
- Lines 37–49 — `login`:
    - line 38 — `OAuth2PasswordRequestForm = Depends()` reads `username` and `password` from a **form** (not JSON), which is what the OAuth2 standard says;
    - lines 39–40 — load the user;
    - line 42 — no user, or `verify_password` fails → line 46, the same `401` for both (doesn't tell an attacker which names exist);
    - line 48 — `create_access_token({"sub": user.username})`;
    - line 49 — `Token(access_token=...)`, turned into `{"access_token": "eyJ...", "token_type": "bearer"}`.

**Who uses this file:** `main.py` line 10. Tests use both routes through the `auth_headers` fixture ([section 26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)).

**Read more:** [doc 07 section 3](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#3-where-everything-lives-the-files-and-folders-of-the-login-app) (the files of the login app), [doc 07 section 4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token) (`/token` vs `Token`, traced), [doc 07 section 8](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is) (the password flow), [doc 07 section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption) (hashing).

### Connecting back

- **Putting your scrambled PIN on file** is `register` with `hash_password`; **showing the PIN for a day pass** is `login` returning the JWT; **the other doors accepting the pass** is `get_current_user` ([section 12](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)).

---

## 18. `app/routers/accounts.py`: the account routes

### Simple version

Four routes for accounts, each only doing HTTP work: read what came in, call the service, turn the answer into a response or an HTTP error. Listing and reading are open; creating needs a logged-in user; withdrawing applies the service's rules and turns a broken rule into `400`.

### Real-life example

The bank counter. The clerk reads your form, passes it to the back office, and tells you the result in plain words: "here you go", "no such account", "you can't take out that much".

### Real-world use case

Thin routes are the norm in layered codebases: the route maps HTTP to the service and back, and nothing else, so business logic can be reused and tested without HTTP.

### Technical deep dive — the code, line by line

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from pydantic import BaseModel, ConfigDict, Field
 3
 4  from app.dependencies import Pagination, get_account_service, get_current_user
 5  from app.models import User
 6  from app.services.account_service import AccountService
 7
 8  router = APIRouter(prefix="/accounts", tags=["accounts"])
 9
10
11  class AccountIn(BaseModel):
12      holder: str = Field(min_length=2, max_length=50)
13      balance: float = Field(ge=0)
14
15
16  class WithdrawIn(BaseModel):
17      amount: float
18
19
20  class AccountOut(BaseModel):
21      model_config = ConfigDict(from_attributes=True)
22
23      id: int
24      holder: str
25      balance: float
26
27
28  @router.get("", response_model=list[AccountOut])
29  async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
30      return await service.list_accounts(pagination.skip, pagination.limit)
31
32
33  @router.get("/{account_id}", response_model=AccountOut)
34  async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
35      account = await service.get_account(account_id)
36      if account is None:
37          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
38      return account
39
40
41  @router.post("", status_code=201, response_model=AccountOut)
42  async def create_account(
43      account_in: AccountIn,
44      service: AccountService = Depends(get_account_service),
45      current_user: User = Depends(get_current_user),
46  ):
47      '''
48      only a logged-in user can create an account
49      get_current_user runs first and stops the request with a 401 if the token is bad
50      '''
51      return await service.create_account(account_in.holder, account_in.balance)
52
53
54  @router.post("/{account_id}/withdraw", response_model=AccountOut)
55  async def withdraw(account_id: int, body: WithdrawIn, service: AccountService = Depends(get_account_service)):
56      '''
57      http only: read the body, call the service, turn its answer into http
58      '''
59      try:
60          account = await service.withdraw(account_id, body.amount)
61      except ValueError as exc:
62          raise HTTPException(status_code=400, detail=str(exc))
63      if account is None:
64          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
65      return account
```

What each line does:

- Lines 1–6 — `Pagination`, `get_account_service` and `get_current_user` from `dependencies.py`; `User` only as a type.
- Line 8 — prefix `/accounts`: every path below starts with it.
- Lines 11–13 — `AccountIn` — the body for creating: `holder` 2–50 characters, `balance` ≥ 0. A bad body is refused with `422` before the route runs (doc 02).
- Lines 16–17 — `WithdrawIn` — the body for withdrawing.
- Lines 20–25 — `AccountOut` — what goes out. `from_attributes=True` lets it read the domain `Account`'s attributes.
- Lines 28–30 — `GET /accounts` — `Pagination` (skip, limit) and the service → a list of accounts.
- Lines 33–38 — `GET /accounts/{account_id}` — `account_id` comes from the path, converted to `int`; the service returns an `Account` or `None` → `404 "Account N not found"`. [Section 23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line) traces this route.
- Lines 41–51 — `POST /accounts` — status `201`; `current_user=Depends(get_current_user)` is the protection: no valid token → `401`, and the route never runs. The route doesn't use `current_user` itself. [Section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token) traces it.
- Lines 54–65 — `POST /accounts/{account_id}/withdraw` — `ValueError` from the service → `400` with the rule's message; `None` → `404`. [Doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced) traces it.

**Who uses this file:** `main.py` line 11. The tests in [section 27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files).

**Read more:** [doc 03 section 1](03%20fastapi%20routers%20and%20dependency%20injection.md#1-why-split-into-routers-at-all) (routers), [doc 03 section 4](03%20fastapi%20routers%20and%20dependency%20injection.md#4-classes-as-dependencies--pagination) (`Pagination`), [doc 02 section 6](02%20fastapi%20pydantic%20validation.md#6-controlling-what-goes-out-response_model) (`response_model`), [doc 06 section 4](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#4-how-the-router-connects-to-every-layer) (how the router connects to every layer), [doc 07 section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) (the protected route).

### Connecting back

- **The clerk telling you the result in plain words** is the `HTTPException`s on lines 37, 62 and 64 and the `response_model` on each route.

---

## 19. `app/routers/transfers.py`: `/transfers`

### Simple version

One route that moves money from one account to another. It needs the API key. It checks both accounts exist, refuses an overdraft with `InsufficientFundsError`, saves both balances in **one** commit, schedules the audit line for later, pushes the new balances to anyone watching, and answers.

Unlike the account routes, it talks to the database directly through `get_db`, not through the service and repository (the app grew this way over docs 03, 04, 08 and 09; doc 06's practice and its [section 10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules) show what a `TransferService` would look like).

### Real-life example

A money transfer at the counter: the clerk checks your staff card (API key), looks up both accounts, refuses if there isn't enough, updates both ledgers together, files the receipt copy later (audit), and the live balance screens update (watchers).

### Real-world use case

Moving money is the classic example of why one transaction matters: both balances change, or neither does.

### Technical deep dive — the code, line by line

```
 1  from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
 2  from pydantic import BaseModel, Field, model_validator
 3  from sqlalchemy.ext.asyncio import AsyncSession
 4
 5  from app.audit import write_audit_log
 6  from app.dependencies import get_db, verify_api_key
 7  from app.exceptions import InsufficientFundsError
 8  from app.models import Account
 9  from app.ws_manager import manager
10
11  router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])
12
13
14  class TransferRequest(BaseModel):
15      from_account_id: int
16      to_account_id: int
17      amount: float = Field(gt=0)
18
19      @model_validator(mode="after")
20      def accounts_must_differ(self):
21          if self.from_account_id == self.to_account_id:
22              raise ValueError("from_account_id and to_account_id must be different")
23          return self
24
25
26  @router.post("")
27  async def create_transfer(
28      transfer: TransferRequest,
29      background_tasks: BackgroundTasks,
30      db: AsyncSession = Depends(get_db),
31  ):
32      from_acc = await db.get(Account, transfer.from_account_id)
33      to_acc = await db.get(Account, transfer.to_account_id)
34      if from_acc is None or to_acc is None:
35          raise HTTPException(status_code=404, detail="One or both accounts not found")
36
37      if from_acc.balance < transfer.amount:
38          raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
39
40      from_acc.balance -= transfer.amount
41      to_acc.balance += transfer.amount
42      await db.commit()
43      background_tasks.add_task(
44          write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
45      )
46
47      # Cheap, no I/O to an external system - awaited directly, not deferred,
48      # because watchers should see the new balance as part of this same request.
49      await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
50      await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
51
52      return {"status": "ok", "transfer": transfer.model_dump()}
```

What each line does:

- Lines 1–9 — `BackgroundTasks`; from the app: `write_audit_log`, `get_db`, `verify_api_key`, `InsufficientFundsError`, the `Account` table and the shared `manager`.
- Line 11 — `dependencies=[Depends(verify_api_key)]` on the router: every route here needs `X-API-Key`, without any route mentioning it.
- Lines 14–23 — `TransferRequest` — `amount` must be more than 0 (`gt=0`), and the two ids must differ (`model_validator`, checked after all fields are read) — otherwise `422`.
- Lines 27–31 — the route takes the body, a `BackgroundTasks` object (FastAPI gives one to every request that asks), and a session.
- Lines 32–35 — load both rows (`SELECT ... WHERE accounts.id = $1`, twice); either missing → `404`.
- Lines 37–38 — not enough money → raise `InsufficientFundsError`; `main.py`'s handler turns it into `422` ([section 21](#21-appmainpy-building-the-app)).
- Lines 40–41 — change both balances **in Python only** — no SQL yet.
- Line 42 — `await db.commit()` — one `UPDATE` for both rows, then `COMMIT` ([section 25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers), steps 30–33). From here, the transfer is saved.
- Lines 43–45 — schedule `write_audit_log`; it runs after the response ([section 15](12%20fastapi%20full%20app%20recap_3.md#15-appauditpy-the-background-audit-task)).
- Lines 49–50 — push both new balances; only after the commit, so nobody is told about a transfer that wasn't saved ([doc 09 section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).
- Line 52 — `{"status": "ok", "transfer": {...}}`.

**Who uses this file:** `main.py` line 12. Tests: `test_transfers.py` ([section 27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)).

**Read more:** [doc 03 section 6](03%20fastapi%20routers%20and%20dependency%20injection.md#6-dependencies-at-the-router-level-vs-per-route) (router-level dependencies), [doc 08 section 6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account) (the overdraft bug), [doc 08 section 3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) (raise → handler → response, traced), [doc 08 section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone) (background tasks), [doc 09 section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) (commit, then broadcast).

### Connecting back

- **Checking the staff card** is line 11; **updating both ledgers together** is line 42's one commit; **filing the receipt later** is lines 43–45; **the live screens updating** is lines 49–50.

---

## 20. `app/routers/ws.py`: the WebSocket route

### Simple version

A page opens `ws://.../ws/accounts/3` to start watching account 3. This route accepts the connection, adds it to the manager, and then just waits for the client to send something or leave. When the client leaves, it removes the connection. The route function stays running for the whole time the connection is open.

### Real-life example

A night guard's shift: sign in (connect), wait at the desk (the loop), sign out when the building closes (disconnect). The shift *is* the time the building is open.

### Real-world use case

Live balances, chat, notifications. In real apps the loop usually also handles messages from the client (doc 09's practice questions add "ping"/"pong" and switching accounts).

### Technical deep dive — the code, line by line

```
 1  from fastapi import APIRouter, WebSocket, WebSocketDisconnect
 2
 3  from app.ws_manager import manager
 4
 5  router = APIRouter(tags=["websockets"])
 6
 7
 8  @router.websocket("/ws/accounts/{account_id}")
 9  async def watch_account_balance(websocket: WebSocket, account_id: int):
10      await manager.connect(account_id, websocket)
11      try:
12          while True:
13              await websocket.receive_text()
14      except WebSocketDisconnect:
15          manager.disconnect(account_id, websocket)
```

What each line does:

- Line 1 — `WebSocket` (one open connection) and `WebSocketDisconnect` (raised when the client leaves).
- Line 3 — the one shared `manager` ([section 16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)).
- Line 5 — no prefix; the path is written in full on line 8.
- Line 8 — `@router.websocket(...)` — a WebSocket route instead of `get`/`post`.
- Line 10 — `manager.connect` — sends the `101 Switching Protocols` and registers the watcher.
- Lines 11–13 — wait for messages forever; this route ignores what arrives.
- Lines 14–15 — the client closed → `receive_text` raised `WebSocketDisconnect` → remove the watcher; then the function ends.

Pushes to this client never go through this loop: they're sent by the transfer route through the manager.

**Who uses this file:** `main.py` line 13. Clients open it with `new WebSocket(...)` in a browser, `websockets.connect(...)` in Python, or `client.websocket_connect(...)` in tests.

**Read more:** [doc 09 section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames) (the handshake and frames on the wire), [doc 09 section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection) (the loop, traced), [doc 09 section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all) (who calls the route), [doc 09 section 9](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror) (`WebSocketDisconnect`).

### Connecting back

- **The guard's shift** is the whole run of `watch_account_balance`; **signing in** is line 10; **waiting at the desk** is lines 12–13; **signing out** is line 15.

---

## 21. `app/main.py`: building the app

### Simple version

The file `uvicorn` starts. It creates the FastAPI `app`, adds the timing middleware, plugs in the four routers, and registers the one exception handler that turns `InsufficientFundsError` into a `422` JSON answer.

### Real-life example

The building's reception plan: which security guard stands at the door, which departments are on which floor, and who handles complaints.

### Real-world use case

Real `main.py` files are usually this short: create the app, add middleware, include routers, register handlers (and often a `lifespan` for startup and shutdown work).

### Technical deep dive — the code, line by line

```
 1  from fastapi import FastAPI, Request
 2  from fastapi.responses import JSONResponse
 3
 4  from app.exceptions import InsufficientFundsError
 5  from app.middleware import RequestTimingMiddleware
 6  from app.routers import accounts, auth, transfers, ws
 7
 8  app = FastAPI()
 9  app.add_middleware(RequestTimingMiddleware)
10  app.include_router(auth.router)
11  app.include_router(accounts.router)
12  app.include_router(transfers.router)
13  app.include_router(ws.router)
14
15
16  @app.exception_handler(InsufficientFundsError)
17  async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
18      # This is the one place InsufficientFundsError ever gets turned into an
19      # actual HTTP response - wherever in the app it gets raised from, it
20      # always lands here, since FastAPI matches handlers by exception type,
21      # not by which route raised it.
22      return JSONResponse(
23          status_code=422,
24          content={
25              "error": "insufficient_funds",
26              "account_id": exc.account_id,
27              "requested": exc.requested,
28              "available": exc.available,
29          },
30      )
```

What each line does:

- Lines 1–6 — `FastAPI`, `Request` and `JSONResponse`; from the app: the exception, the middleware, and the four router modules.
- Line 8 — `app = FastAPI()` — the object `uvicorn app.main:app` looks for.
- Line 9 — the middleware wraps everything added below it.
- Lines 10–13 — `include_router` copies each router's routes into the app (with their prefixes and router-level dependencies).
- Lines 16–30 — `@app.exception_handler(InsufficientFundsError)` registers the function below in the app's handler table. Whenever that exception escapes any route, FastAPI calls it with the request and the exception, and sends its `JSONResponse`: status `422`, body `{"error": "insufficient_funds", "account_id": ..., "requested": ..., "available": ...}`.

No `lifespan` and no `create_all` here: in the finished app the tables are created and changed by Alembic ([doc 05 section 6](05%20fastapi%20alembic%20migrations_2.md#6-what-changed-in-appmainpy) shows `create_all` being removed from `main.py`).

**Who uses this file:** `uvicorn` (and `TestClient(app)` in the tests). It imports the routers, which import everything else ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)).

**Read more:** [doc 03 section 1](03%20fastapi%20routers%20and%20dependency%20injection.md#1-why-split-into-routers-at-all) (`include_router`), [doc 08 section 3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) (how the handler is registered), [doc 08 section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some) (`add_middleware`), [doc 05 section 6](05%20fastapi%20alembic%20migrations_2.md#6-what-changed-in-appmainpy) (why `create_all` left `main.py`).

### Connecting back

- **The guard at the door** is line 9; **the departments on each floor** are lines 10–13; **who handles complaints** is the handler on lines 16–30.

---

*Continued in part 5, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)).*
