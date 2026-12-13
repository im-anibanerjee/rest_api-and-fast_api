# 12 — The Full App, Recapped, part 3 of 6: security, dependencies, exceptions, middleware, background task and WebSocket manager (FastAPI)

This is part 3 of the recap, which has 6 parts. This part covers the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](#11-appsecuritypy-passwords-and-tokens)–[16](#16-appws_managerpy-the-websocket-connection-manager)). The section numbers carry on from the earlier parts. **Part 1**, `12 fastapi full app recap_1.md`: the folder and every file's job ([section 1](12%20fastapi%20full%20app%20recap_1.md#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)). **Part 2**, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)). **Part 4**, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)). **Part 5**, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)). **Part 6**, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).

---

## 11. `app/security.py`: passwords and tokens

### Simple version

Four small functions, no FastAPI:

- `hash_password` — turns a password into a one-way scramble (bcrypt) that's safe to store.
- `verify_password` — checks a typed password against a stored scramble.
- `create_access_token` — makes a JWT: a signed note saying "this is user X, valid until time T".
- `decode_access_token` — checks a JWT's signature and expiry, and reads what's inside.

### Real-life example

A cloakroom. Your coat (password) is never handed around; the attendant keeps a fingerprint of it (hash) to check it's really yours. When you've proven who you are, you get a stamped ticket (token) with an end time. Every counter in the building can check the stamp without calling the cloakroom.

### Real-world use case

Every login system does exactly these four things, whatever the framework. Interviewers ask "why hash and not encrypt" and "what's inside a JWT" constantly.

### Technical deep dive — the code, line by line

```
 1  import datetime
 2
 3  import bcrypt
 4  import jwt
 5
 6  from app.config import settings
 7
 8
 9  def hash_password(plain_password: str) -> str:
10      '''
11      turns a password into a bcrypt hash, a one-way scramble with a random salt
12      '''
13      hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
14      return hashed.decode("utf-8")
15
16
17  def verify_password(plain_password: str, hashed_password: str) -> bool:
18      '''
19      hashes the typed password the same way and compares
20      '''
21      return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
22
23
24  def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None) -> str:
25      '''
26      builds a jwt: header + payload (data plus an expiry) + signature
27      '''
28      to_encode = data.copy()
29      expire = datetime.datetime.now(datetime.timezone.utc) + (
30          expires_delta or datetime.timedelta(minutes=settings.access_token_expire_minutes)
31      )
32      to_encode["exp"] = expire
33      return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
34
35
36  def decode_access_token(token: str) -> dict:
37      '''
38      checks the signature and the expiry, then gives back the payload
39      raises a pyjwt error if either check fails
40      '''
41      return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
```

What each line does:

- Lines 1–4 — `datetime` for the expiry, `bcrypt` for passwords, `jwt` (PyJWT) for tokens.
- Line 6 — the shared `settings` ([section 4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)).
- Lines 9–14 — `hash_password`: `bcrypt.gensalt()` makes a random salt, `hashpw` scrambles password + salt; the result is text like `$2b$12$...` ([section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token), step 41 shows a real one's start). Slow on purpose (about 0.3 s), to make guessing expensive.
- Lines 17–21 — `verify_password`: `checkpw` hashes the typed password with the salt stored inside the hash, and compares.
- Lines 24–33 — `create_access_token`: copy the data (`{"sub": "ani"}`), add `exp` = now + `expires_delta` or `settings.access_token_expire_minutes`, sign it with `settings.secret_key` using `settings.algorithm` (HS256). The result is `header.payload.signature`.
- Lines 36–41 — `decode_access_token`: check the signature and `exp`; return the payload (`{'sub': 'ani', 'exp': 1797170527}` in [section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token), step 31) or raise a PyJWT error (`ExpiredSignatureError`, `InvalidSignatureError`, `DecodeError`).

**Who uses this file:** `routers/auth.py` (hash, verify, create) and `dependencies.py` (`decode_access_token` in `get_current_user`).

**Read more:** [doc 07 section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption) (hashing, not encryption), [doc 07 section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature) (inside a JWT, with a hand-made signature), [doc 07 section 8](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is) (the login flow), [doc 07 section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) (a bad or expired token).

### Connecting back

- **The fingerprint of your coat** is the bcrypt hash in the `users` table; **the stamped ticket with an end time** is the JWT with `exp`; **any counter checking the stamp** is `decode_access_token`, which needs only the secret key, no database.

---

## 12. `app/dependencies.py`: everything a route asks for with `Depends`

### Simple version

This is the app's toolbox. Routes don't build things themselves; they list what they need as parameters with `Depends(...)`, and FastAPI calls the matching function here first:

- `get_db` — a database session for this one request, closed afterwards.
- `get_account_repository` → `get_account_service` — the repository and the service, built on that session.
- `verify_api_key` — checks the `X-API-Key` header (for `/transfers`).
- `get_current_user` — reads the bearer token, checks it, and loads the user (for creating accounts).
- `Pagination` — reads `skip` and `limit` from the query string.

It also creates the database `engine` once, at import.

### Real-life example

The prep station in a restaurant kitchen. A cook (route) calls out "I need a clean pan, chopped onions and the customer's order ticket"; the prep station hands them over ready. Some items need other items first: the onions need a knife, the service needs a repository, which needs a session.

### Real-world use case

Dependency injection is FastAPI's core feature: shared setup, security checks and database sessions in real apps are all written as dependencies. It's also what makes testing easy, because any of them can be swapped with `app.dependency_overrides`.

### Technical deep dive — the code, line by line

```
 1  from collections.abc import AsyncGenerator
 2
 3  import jwt
 4  from fastapi import Depends, Header, HTTPException, Query
 5  from fastapi.security import OAuth2PasswordBearer
 6  from sqlalchemy import select
 7  from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 8  from sqlalchemy.pool import NullPool
 9
10  from app.config import settings
11  from app.models import User
12  from app.repositories.base import AccountRepository
13  from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
14  from app.security import decode_access_token
15  from app.services.account_service import AccountService
16
17  _engine_kwargs = {"poolclass": NullPool} if settings.testing else {}
18  engine = create_async_engine(settings.database_url, **_engine_kwargs)
19  SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
20
21
22  class Pagination:
23      def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
24          self.skip = skip
25          self.limit = limit
26
27
28  def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
29      if x_api_key is None:
30          raise HTTPException(status_code=401, detail="X-API-Key header is required")
31      if x_api_key != settings.valid_api_key:
32          raise HTTPException(status_code=401, detail="Invalid API key")
33      return x_api_key
34
35
36  async def get_db() -> AsyncGenerator[AsyncSession, None]:
37      async with SessionLocal() as session:
38          yield session
39
40
41  def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
42      '''
43      the one place that picks the real database
44      '''
45      return SqlAlchemyAccountRepository(db)
46
47
48  def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
49      return AccountService(repo)
50
51
52  oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")
53
54
55  async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
56      credentials_error = HTTPException(
57          status_code=401,
58          detail="Could not validate credentials",
59          headers={"WWW-Authenticate": "Bearer"},
60      )
61      try:
62          payload = decode_access_token(token)
63      except jwt.ExpiredSignatureError:
64          raise HTTPException(
65              status_code=401,
66              detail="Token has expired",
67              headers={"WWW-Authenticate": "Bearer"},
68          )
69      except jwt.InvalidTokenError:
70          raise credentials_error
71
72      username = payload.get("sub")
73      if username is None:
74          raise credentials_error
75
76      result = await db.execute(select(User).where(User.username == username))
77      user = result.scalar_one_or_none()
78      if user is None:
79          raise credentials_error
80      return user
```

What each line does:

- Lines 1–15 — imports. From the app: `settings`, the `User` table, the repository contract and the PostgreSQL repository, `decode_access_token`, and the service.
- Line 17 — `{"poolclass": NullPool}` when `settings.testing` is true, otherwise `{}` ([doc 10 section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool) explains why tests need `NullPool`).
- Line 18 — `engine` — the connection setup for `settings.database_url`; created once, at import. It doesn't connect yet; connections are opened when first needed.
- Line 19 — `SessionLocal` — a factory: each call makes a new `AsyncSession`. `expire_on_commit=False` keeps objects readable after `commit`.
- Lines 22–25 — `Pagination` — a class used as a dependency: FastAPI reads `skip` (default 0) and `limit` (default 10, at most 100) from the query string and passes a `Pagination` object.
- Lines 28–33 — `verify_api_key` — `Header(default=None)` reads the `X-API-Key` header (the parameter `x_api_key` maps to it). Missing → `401 "X-API-Key header is required"`; wrong → `401 "Invalid API key"`; right → the key.
- Lines 36–38 — `get_db` — a yield dependency: opens a session (line 37), gives it to the request (line 38), and after the response the `async with` closes it (a `ROLLBACK` in the SQL log if nothing was committed — [section 23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line), step 51).
- Lines 41–45 — `get_account_repository(db=Depends(get_db))` — the **one line** that chooses PostgreSQL. Overriding this function swaps the storage for the whole app ([doc 06 section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store), [doc 10 section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all)).
- Lines 48–49 — `get_account_service(repo=Depends(get_account_repository))` — wraps the repository in the service.
- Line 52 — `oauth2_scheme` — reads `Authorization: Bearer <token>` and returns the token text; with no header it stops the request with `401 "Not authenticated"`. `tokenUrl="/token"` tells Swagger where the login is.
- Lines 55–80 — `get_current_user(token=Depends(oauth2_scheme), db=Depends(get_db))`:
    - lines 56–60 — prepares the general `401 "Could not validate credentials"` error;
    - lines 61–70 — `decode_access_token(token)`; an expired token gets its own `401 "Token has expired"`; any other bad token (wrong signature, garbage) gets the general one;
    - lines 72–74 — reads the username from `sub`;
    - lines 76–80 — loads that user from the `users` table (`SELECT ... WHERE users.username = $1`, [section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token), steps 34–37); no such user → the general 401; otherwise returns the `User` row.

**How the chain is built for one request** (real order from [section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token)'s trace, for `POST /accounts`): `get_db` → `get_account_repository(db)` → `get_account_service(repo)` → `get_current_user(token, db)` with the **same** `db` session (FastAPI makes each dependency only once per request) → the route.

**Who uses this file:** every router. It uses `config.py`, `models.py`, both repository files, `security.py` and the service.

**Read more:** doc 03 sections [3](03%20fastapi%20routers%20and%20dependency%20injection.md#3-function-dependencies-that-read-the-path--get_account_or_404)–[8](03%20fastapi%20routers%20and%20dependency%20injection.md#8-a-quick-note-on-dependency-caching-within-one-request) (function, class and yield dependencies, router-level dependencies, overriding, caching), [doc 04 section 2](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#2-the-extended-demo-app) (`engine`, `SessionLocal`, `get_db`), [doc 06 section 4](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#4-how-the-router-connects-to-every-layer) (how the router connects to every layer), [doc 06 section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store) (the one line that picks the database), [doc 07 section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) (`get_current_user`), [doc 10 section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool) (`NullPool`).

### Connecting back

- **The cook calling out what they need** is a route's parameter list; **the prep station** is this file; **onions needing a knife first** is `get_account_service` needing `get_account_repository`, which needs `get_db`.

---

## 13. `app/exceptions.py`: `InsufficientFundsError`

### Simple version

A custom error for one business situation: "this account doesn't have enough money for this transfer". It carries three facts (which account, how much was asked, how much is there). It knows nothing about HTTP; a handler in `main.py` turns it into a `422` JSON answer.

### Real-life example

A standard "insufficient funds" slip a cashier fills in. The cashier doesn't decide what the customer is told; the slip goes to customer service (the handler), which writes the reply.

### Real-world use case

Raising specific exceptions from the business code and converting them in one handler keeps error responses consistent across every route that can raise them.

### Technical deep dive — the code, line by line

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

What each line does:

- Line 1 — a normal Python exception class, inheriting from `Exception`.
- Lines 7–10 — keep the three facts on the object, so the handler can read them (`exc.account_id`, ...).
- Lines 11–13 — `super().__init__(...)` sets the normal error message (what a traceback shows). The JSON answer doesn't use it; the handler builds its own body ([doc 08 section 4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json)).

**Who uses this file:** `routers/transfers.py` raises it (line 38); `main.py` imports it to register the handler.

**Read more:** [doc 08 section 2](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi) (framework-agnostic), [doc 08 section 3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) (how the handler is registered and how a raise becomes a response), [doc 08 section 4](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#4-why-super__init__-and-why-its-message-isnt-in-the-json) (`super().__init__`), [doc 08 section 6](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account) (the overdraft bug it fixed).

### Connecting back

- **The slip** is the exception with its three facts; **customer service writing the reply** is `insufficient_funds_handler` in `main.py` ([section 21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)).

---

## 14. `app/middleware.py`: `RequestTimingMiddleware`

### Simple version

Code that runs around **every** HTTP request, whatever the route: it gives the request an id, starts a stopwatch, lets the request go through the whole app (`call_next`), then adds two headers to the answer (`X-Request-ID`, `X-Process-Time-Ms`) and prints one log line.

### Real-life example

The security guard who writes down the time everyone enters and leaves, and gives each visitor a numbered badge. The guard doesn't care which office you visit.

### Real-world use case

Request ids, timing, logging and CORS are all middleware in real apps, because they apply to every request.

### Technical deep dive — the code, line by line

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

What each line does:

- Line 4 — `BaseHTTPMiddleware` — the class style of middleware from Starlette ([doc 11 section 3](11%20fastapi%20middleware%20in%20depth_1.md#3-the-class-way-basehttpmiddleware-with-its-own-settings)).
- Line 14 — `dispatch(request, call_next)` — called for every HTTP request.
- Line 15 — a random id like `ea3c463f-a2b3-48f0-8d8a-add2ca336b72`.
- Line 16 — the start time.
- Line 18 — `await call_next(request)` — everything else happens inside this line: route matching, dependencies, the route, the exception handler. What comes back is the response.
- Lines 20–22 — the duration, and the two headers.
- Lines 23–26 — the log line, e.g. `[ea3c463f-...] POST /accounts -> 201 (27.63ms)` ([section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token)).
- Line 27 — the answer goes out.

Two limits: if a route crashes with an exception nobody handles, line 18 raises and lines 20–27 never run ([doc 11 section 6](11%20fastapi%20middleware%20in%20depth_1.md#6-what-middleware-sees-when-something-goes-wrong) shows it and the fix); and WebSockets don't pass through it at all ([doc 11 section 9](11%20fastapi%20middleware%20in%20depth_2.md#9-pure-asgi-middleware-whats-underneath)).

**Who uses this file:** `main.py` line 9 `app.add_middleware(RequestTimingMiddleware)`.

**Read more:** [doc 08 section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some) (the original), [doc 08 section 5](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things) (middleware vs background task vs scheduled job), doc 11 (middleware in depth).

### Connecting back

- **The guard writing the time in and out** is lines 16 and 20; **the numbered badge** is `X-Request-ID`; **not caring which office** is that no route mentions it.

---

## 15. `app/audit.py`: the background audit task

### Simple version

One function that writes a line to `transfer_audit.log` for each transfer. It waits one second on purpose (pretending to be a slow outside service). The transfer route doesn't call it directly; it hands it to FastAPI as a **background task**, which runs it after the answer has already been sent, so the customer never waits for it.

### Real-life example

After the cashier hands you your receipt, they file a copy in the back. You don't stand there while they file it.

### Real-world use case

Emails, notifications and audit writes are typical background work. For heavy or must-not-be-lost work, real apps use a job queue (Celery, RQ, ...) instead.

### Technical deep dive — the code, line by line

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

What each line does:

- Line 4 — the file name, written in the folder the app runs from.
- Line 7 — a normal `def` (not `async`); FastAPI runs it in a worker thread, so `time.sleep` doesn't block other requests.
- Line 11 — the deliberate one-second delay.
- Lines 12–14 — append one line: time, from, to, amount.

**Who uses this file:** `routers/transfers.py` line 43 `background_tasks.add_task(write_audit_log, ...)`. [Section 25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)'s trace shows it running *after* the middleware has already finished the response (steps 57–63).

**Read more:** [doc 08 section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone) (background tasks, and the `TestClient` timing trap), [doc 08 section 5](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#5-middleware-background-tasks-and-scheduled-jobs-three-different-things) (vs middleware and scheduled jobs).

### Connecting back

- **Filing the receipt copy after you've left the counter** is the audit line written after `RETURN RequestTimingMiddleware.dispatch` in [section 25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers).

---

## 16. `app/ws_manager.py`: the WebSocket connection manager

### Simple version

Remembers who is watching which account. It keeps a dict: account id → list of open WebSocket connections. Three jobs: `connect` (accept a new watcher and add it), `disconnect` (remove one), `broadcast_balance_update` (send a new balance to everyone watching one account). There is exactly **one** `manager`, shared by the WebSocket route and the transfer route.

### Real-life example

A WhatsApp group per account. `connect` adds you to a group, `disconnect` removes you, and a broadcast posts one message to one group.

### Real-world use case

Chat rooms, live dashboards and notifications all use this "who is listening to what" pattern. Across several server processes it needs something shared like Redis ([doc 09 section 12](09%20fastapi%20websockets_4.md#12-a-connection-manager-whos-watching-which-account)'s note, and the doc 09 practice answers).

### Technical deep dive — the code, line by line

```
 1  from fastapi import WebSocket
 2
 3
 4  class ConnectionManager:
 5      def __init__(self):
 6          self._watchers: dict[int, list[WebSocket]] = {}
 7
 8      async def connect(self, account_id: int, websocket: WebSocket) -> None:
 9          await websocket.accept()
10          self._watchers.setdefault(account_id, []).append(websocket)
11
12      def disconnect(self, account_id: int, websocket: WebSocket) -> None:
13          watchers = self._watchers.get(account_id, [])
14          if websocket in watchers:
15              watchers.remove(websocket)
16          if not watchers and account_id in self._watchers:
17              del self._watchers[account_id]
18
19      async def broadcast_balance_update(self, account_id: int, new_balance: float) -> None:
20          for websocket in self._watchers.get(account_id, []):
21              await websocket.send_json({"account_id": account_id, "balance": new_balance})
22
23
24  manager = ConnectionManager()
```

What each line does:

- Line 6 — `self._watchers` — e.g. `{3: [phone, laptop], 1: [teller]}` ([doc 09 section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)).
- Lines 8–10 — `connect`: `accept()` finishes the WebSocket handshake (sends `101`), then adds the connection to that account's list (`setdefault` makes the list if it's the first watcher).
- Lines 12–17 — `disconnect`: removes one connection, and the account's key once its list is empty.
- Lines 19–21 — `broadcast_balance_update`: for every connection watching that account, `send_json({"account_id": ..., "balance": ...})`. No watchers → the loop does nothing ([section 25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers), steps 37–44).
- Line 24 — `manager = ConnectionManager()` — the one shared object, created at import.

**Who uses this file:** `routers/ws.py` (connect, disconnect) and `routers/transfers.py` (broadcast).

**Read more:** [doc 09 section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager) (watchers and the manager), [doc 09 section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson) (why one shared manager), [doc 09 section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) (commit first, then broadcast).

### Connecting back

- **One WhatsApp group per account** is one key in `_watchers`; **posting to the group** is `broadcast_balance_update`; **there being one WhatsApp, not one per route** is the single `manager` on line 24.

---

*Continued in part 4, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)).*
