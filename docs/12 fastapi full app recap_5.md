# 12 — The Full App, Recapped, part 5 of 6: who calls what, and three requests traced line by line (FastAPI)

This is part 5 of the recap, which has 6 parts. This part covers connecting the dots: who imports and calls whom ([section 22](#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](#23-trace-a-get-accounts1-line-by-line)–[25](#25-trace-c-post-transfers)). The section numbers carry on from the earlier parts. **Part 1**, `12 fastapi full app recap_1.md`: the folder and every file's job ([section 1](12%20fastapi%20full%20app%20recap_1.md#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)). **Part 2**, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)). **Part 3**, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)). **Part 4**, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)). **Part 6**, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).

---

## 22. Who imports whom, and who calls whom

### Simple version

Two different questions:

- **Who imports whom** — which file needs which other file to even load. This is fixed: it's the `import` lines at the top of each file.
- **Who calls whom** — which function runs which other function during a request. This happens at run time, and FastAPI does a lot of the calling (it calls the dependencies and the route; the route never calls `get_db` itself).

The picture below answers the first question; sections [23](#23-trace-a-get-accounts1-line-by-line)–[25](#25-trace-c-post-transfers) answer the second, with three real requests followed line by line.

### Real-life example

An office's phone list (who *can* call whom) versus one day's call log (who *did* call whom, in what order, about what).

### Real-world use case

When you change a file, the import graph tells you what else might be affected; when a request misbehaves, the call log (a trace, or logs) tells you where.

### Technical deep dive — the picture

![Who imports whom, an arrow means "this file imports from that file": main.py imports middleware.py, exceptions.py and the four routers (routers/auth.py, routers/accounts.py, routers/transfers.py, routers/ws.py); routers/auth.py imports dependencies.py, security.py and models.py; routers/accounts.py imports dependencies.py, services/account_service.py and models.py; routers/transfers.py imports dependencies.py, audit.py, exceptions.py, models.py and ws_manager.py; routers/ws.py imports ws_manager.py; dependencies.py imports config.py, models.py, security.py, services/account_service.py, repositories/sqlalchemy_repo.py and repositories/base.py; security.py imports config.py; services/account_service.py imports repositories/base.py and domain/account.py; repositories/sqlalchemy_repo.py imports models.py, repositories/base.py and domain/account.py; repositories/base.py imports domain/account.py; the bottom row is where every chain ends: config.py, models.py and domain/account.py import nothing from the app, and repositories/base.py only imports the domain](../diagrams/recap_imports.png)

**How to read this diagram:**

- **Each box is one file; each arrow means "imports from".** Follow arrows downward: `main.py` at the top imports the most, the bottom row imports the least.
- **The rows are roughly the layers:** row 1 is the app itself (`main.py` with the middleware and the exception it registers), row 2 the four routers, row 3 the FastAPI glue (`dependencies.py`) and the side helpers (`audit.py`, `ws_manager.py`), row 4 the plain-Python layers (`security.py`, the service, the PostgreSQL repository), row 5 what everything ends up depending on.
- **Arrows never point upward.** The service never imports a router; the repository never imports the service. That one-way direction is what doc 06 means by layers.
- **Find a file and follow its arrows** to see what a change to it can affect: a change to `config.py` can affect everything above it; a change to `routers/ws.py` affects only `main.py`.
- **The colours** match [section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)'s picture: blue = FastAPI and routes, amber = dependencies and security, green = service, repository and domain, purple = middleware and the WebSocket manager, red = the exception, grey = plain data and settings.

**Who calls whom at run time**, for each kind of request:

| Request | Called by FastAPI, in order | Then the route calls |
| --- | --- | --- |
| `GET /accounts/{id}` | middleware → `get_db` → `get_account_repository` → `get_account_service` → route | `service.get_account` → `repo.get` → `_to_domain` |
| `POST /accounts` | middleware → `get_db` → repository → service → `oauth2_scheme` → `get_current_user` (→ `decode_access_token`) → route | `service.create_account` → `repo.add` → `_to_domain` |
| `POST /accounts/{id}/withdraw` | middleware → `get_db` → repository → service → route | `service.withdraw` → `repo.get`, `repo.update_balance` |
| `POST /register` | middleware → `get_db` → route | `hash_password` |
| `POST /token` | middleware → form parsing → `get_db` → route | `verify_password`, `create_access_token` |
| `POST /transfers` | middleware → `verify_api_key` → `get_db` → route | `db.get` ×2, `db.commit`, `background_tasks.add_task`, `manager.broadcast_balance_update` ×2; after the response: `write_audit_log` |
| WebSocket `/ws/accounts/{id}` | (no middleware) → route | `manager.connect`, `websocket.receive_text` in a loop, `manager.disconnect` |

### Connecting back

- **The phone list** is the diagram; **one day's call log** is the table above, and the three real logs in sections [23](#23-trace-a-get-accounts1-line-by-line)–[25](#25-trace-c-post-transfers).

---

## 23. Trace A: `GET /accounts/1`, line by line

### Simple version

The simplest request with all four layers: read one account. This is the real run, recorded line by line by a tracing script ([doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced) explains how the tracer works), with every SQL statement PostgreSQL received.

### Real-life example

A parcel's tracking page: every scan, in order, with where and when.

### Real-world use case

When a bug report says "GET /accounts/1 returns the wrong thing", this is the path you'd follow in a debugger, file by file.

### Technical deep dive — proven for real

The database had the three usual accounts (Ravi Kumar 5000, Priya Shah 3000, Still Valid Val 65). Real output of `python trace_route.py GET /accounts/1` against the finished app (the script makes one warm-up request before tracing starts; its log line is left out):

```
  0. CLIENT sends GET /accounts/1
  1. CALL   RequestTimingMiddleware.dispatch(request=<Request GET /accounts/1>, call_next=<function call_next>)   [app/middleware.py:14]
  2.     line 15  request_id = str(uuid.uuid4())
  3.     line 16  start = time.perf_counter()
  4.     line 18  response = await call_next(request)
  5.     CALL   get_db()   [app/dependencies.py:36]
  6.         line 37  async with SessionLocal() as session:
  7.         line 38  yield session
  8.     YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  9.     CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:41]
 10.         line 45  return SqlAlchemyAccountRepository(db)
 11.         CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
 12.             line 16  self._session = session
 13.         RETURN SqlAlchemyAccountRepository.__init__ -> None
 14.     RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 15.     CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:48]
 16.         line 49  return AccountService(repo)
 17.         CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 18.             line 12  self._repo = repo
 19.         RETURN AccountService.__init__ -> None
 20.     RETURN get_account_service -> <AccountService object>
 21.     CALL   get_account(account_id=1, service=<AccountService object>)   [app/routers/accounts.py:33]
 22.         line 35  account = await service.get_account(account_id)
 23.         CALL   AccountService.get_account(account_id=1)   [app/services/account_service.py:14]
 24.             line 15  return await self._repo.get(account_id)
 25.             CALL   SqlAlchemyAccountRepository.get(account_id=1)   [app/repositories/sqlalchemy_repo.py:24]
 26.                 line 25  row = await self._session.get(AccountModel, account_id)
 27.                   SQL -> PostgreSQL: BEGIN (implicit)
 28.                   SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 29.                   SQL values: [cached since 0.01315s ago] (1,)
 30.                 line 26  return self._to_domain(row) if row is not None else None
 31.                 CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0))   [app/repositories/sqlalchemy_repo.py:18]
 32.                     line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 33.                 RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 34.             RETURN SqlAlchemyAccountRepository.get -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 35.         RETURN AccountService.get_account -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 36.         line 36  if account is None:
 37.         line 38  return account
 38.     RETURN get_account -> Account(id=1, holder='Ravi Kumar', balance=5000.0)
 39.     line 20  duration_ms = (time.perf_counter() - start) * 1000
 40.     line 21  response.headers["X-Request-ID"] = request_id
 41.     line 22  response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
 42.     line 23  print(
 43.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 44.     line 25  f"-> {response.status_code} ({duration_ms:.2f}ms)"
 45.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 46.     line 23  print(
[54ab73fc-0f40-4d14-abb5-043cccbc22df] GET /accounts/1 -> 200 (9.49ms)
 47.     line 27  return response
 48. RETURN RequestTimingMiddleware.dispatch -> <_StreamingResponse object>
 49. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 50.     line 37  async with SessionLocal() as session:
 51.       SQL -> PostgreSQL: ROLLBACK
 52. RETURN get_db -> None
  => CLIENT receives 200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

Reading it (file and line numbers from sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)):

- **Steps 1–4** — `middleware.py` lines 14–18: the id and the stopwatch, then `call_next` — everything until step 38 happens inside that one line.
- **Steps 5–8** — `get_db` (dependencies.py 36–38) opens a session and pauses at `yield`; the session stays open until the very end (step 49).
- **Steps 9–14** — `get_account_repository` builds `SqlAlchemyAccountRepository(db)` with that session.
- **Steps 15–20** — `get_account_service` wraps it in an `AccountService`.
- **Step 21** — FastAPI calls the route `get_account(account_id=1, service=...)` — `1` came from the path, already an `int`.
- **Steps 22–26** — route → `service.get_account(1)` → `repo.get(1)` → `session.get(AccountModel, 1)`.
- **Steps 27–29** — the SQL: `BEGIN`, then `SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1` with the value `(1,)`.
- **Steps 30–33** — the row `AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0)` becomes the domain `Account(id=1, holder='Ravi Kumar', balance=5000.0)`.
- **Steps 34–38** — it's handed back up: repository → service → route; `account is None` is false, so the route returns it.
- **Steps 39–48** — back in the middleware: duration, the two headers, the log line `[...] GET /accounts/1 -> 200 (9.49ms)`, and the response goes out. (FastAPI turned the `Account` into JSON with `AccountOut` before this.)
- **Steps 49–52** — `get_db` resumes after `yield`, the `async with` closes the session; nothing was changed, so the SQL log shows `ROLLBACK`.
- **The last line** — the client got `200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}`.

### Connecting back

- **Each scan on the tracking page** is one numbered step; the four layers of [section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app) appear in order: middleware (1–4), dependencies (5–20), route (21–22), service (23–24), repository (25–33), and back up.

---

## 24. Trace B: `POST /accounts` with a token

### Simple version

Opening an account, as a logged-in user. Compared with Trace A, two things are added: `get_current_user` checks the token and loads the user before the route runs, and the repository saves a new row with `INSERT` and `COMMIT`.

### Real-life example

The same counter visit, but this time the clerk checks your ID card before taking your form, and the records clerk files a new folder instead of reading an old one.

### Real-world use case

Every "create something as the logged-in user" endpoint in a real app follows this exact path.

### Technical deep dive — proven for real

The user `ani` was registered and logged in first, and the token was sent with the request (shown as `<token>`; the real one is the long `eyJ...` text). Real output:

```
  0. CLIENT sends POST /accounts with JSON {'holder': 'Recap Rani', 'balance': 250} and header Authorization: Bearer <token>
  1. CALL   RequestTimingMiddleware.dispatch(request=<Request POST /accounts>, call_next=<function call_next>)   [app/middleware.py:14]
  2.     line 15  request_id = str(uuid.uuid4())
  3.     line 16  start = time.perf_counter()
  4.     line 18  response = await call_next(request)
  5.     CALL   get_db()   [app/dependencies.py:36]
  6.         line 37  async with SessionLocal() as session:
  7.         line 38  yield session
  8.     YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  9.     CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:41]
 10.         line 45  return SqlAlchemyAccountRepository(db)
 11.         CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
 12.             line 16  self._session = session
 13.         RETURN SqlAlchemyAccountRepository.__init__ -> None
 14.     RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 15.     CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:48]
 16.         line 49  return AccountService(repo)
 17.         CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 18.             line 12  self._repo = repo
 19.         RETURN AccountService.__init__ -> None
 20.     RETURN get_account_service -> <AccountService object>
 21.     CALL   get_current_user(token='<token>', db=<AsyncSession object>)   [app/dependencies.py:55]
 22.         line 56  credentials_error = HTTPException(
 23.         line 57  status_code=401,
 24.         line 58  detail="Could not validate credentials",
 25.         line 59  headers={"WWW-Authenticate": "Bearer"},
 26.         line 56  credentials_error = HTTPException(
 27.         line 61  try:
 28.         line 62  payload = decode_access_token(token)
 29.         CALL   decode_access_token(token='<token>')   [app/security.py:36]
 30.             line 41  return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
 31.         RETURN decode_access_token -> {'sub': 'ani', 'exp': 1797170527}
 32.         line 72  username = payload.get("sub")
 33.         line 73  if username is None:
 34.         line 76  result = await db.execute(select(User).where(User.username == username))
 35.           SQL -> PostgreSQL: BEGIN (implicit)
 36.           SQL -> PostgreSQL: SELECT users.id, users.username, users.hashed_password  FROM users  WHERE users.username = $1::VARCHAR
 37.           SQL values: [generated in 0.00047s] ('ani',)
 38.         line 77  user = result.scalar_one_or_none()
 39.         line 78  if user is None:
 40.         line 80  return user
 41.     RETURN get_current_user -> User row(id=1, username='ani', hashed_password='$2b$12$XI2oy'...)
 42.     CALL   create_account(account_in=AccountIn(holder='Recap Rani', balance=250.0), service=<AccountService object>, current_user=User row(id=1, username='ani', hashed_password='$2b$12$XI2oy'...))   [app/routers/accounts.py:41]
 43.         line 51  return await service.create_account(account_in.holder, account_in.balance)
 44.         CALL   AccountService.create_account(holder='Recap Rani', balance=250.0)   [app/services/account_service.py:20]
 45.             line 21  if balance < 0:
 46.             line 23  return await self._repo.add(holder, balance)
 47.             CALL   SqlAlchemyAccountRepository.add(holder='Recap Rani', balance=250.0)   [app/repositories/sqlalchemy_repo.py:32]
 48.                 line 33  row = AccountModel(holder=holder, balance=balance)
 49.                 line 34  self._session.add(row)
 50.                 line 35  await self._session.commit()
 51.                   SQL -> PostgreSQL: INSERT INTO accounts (holder, balance) VALUES ($1::VARCHAR, $2::FLOAT) RETURNING accounts.id
 52.                   SQL values: [generated in 0.00026s] ('Recap Rani', 250.0)
 53.                   SQL -> PostgreSQL: COMMIT
 54.                 line 36  await self._session.refresh(row)
 55.                   SQL -> PostgreSQL: BEGIN (implicit)
 56.                   SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 57.                   SQL values: [generated in 0.00024s] (4,)
 58.                 line 37  return self._to_domain(row)
 59.                 CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=4, holder='Recap Rani', balance=250.0))   [app/repositories/sqlalchemy_repo.py:18]
 60.                     line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 61.                 RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=4, holder='Recap Rani', balance=250.0)
 62.             RETURN SqlAlchemyAccountRepository.add -> Account(id=4, holder='Recap Rani', balance=250.0)
 63.         RETURN AccountService.create_account -> Account(id=4, holder='Recap Rani', balance=250.0)
 64.     RETURN create_account -> Account(id=4, holder='Recap Rani', balance=250.0)
 65.     line 20  duration_ms = (time.perf_counter() - start) * 1000
 66.     line 21  response.headers["X-Request-ID"] = request_id
 67.     line 22  response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
 68.     line 23  print(
 69.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 70.     line 25  f"-> {response.status_code} ({duration_ms:.2f}ms)"
 71.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 72.     line 23  print(
[ea3c463f-a2b3-48f0-8d8a-add2ca336b72] POST /accounts -> 201 (27.63ms)
 73.     line 27  return response
 74. RETURN RequestTimingMiddleware.dispatch -> <_StreamingResponse object>
 75. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 76.     line 37  async with SessionLocal() as session:
 77.       SQL -> PostgreSQL: ROLLBACK
 78. RETURN get_db -> None
  => CLIENT receives 201 {'id': 4, 'holder': 'Recap Rani', 'balance': 250.0}
```

Reading it:

- **Steps 1–20** — the same as Trace A: middleware, `get_db`, repository, service.
- **Step 21** — `get_current_user(token='<token>', db=...)` — the token came from `oauth2_scheme` reading the `Authorization` header, and `db` is the **same** session as step 8 (FastAPI builds `get_db` only once per request).
- **Steps 22–31** — `decode_access_token` checks the signature and expiry and returns `{'sub': 'ani', 'exp': 1797170527}`.
- **Steps 32–41** — `SELECT ... FROM users WHERE users.username = $1` with `('ani',)` → the `User` row (only the start of its bcrypt hash is shown).
- **Step 42** — the route runs, with the validated body `AccountIn(holder='Recap Rani', balance=250.0)`.
- **Steps 44–46** — the service's rule (`balance < 0`?) passes; on to `repo.add`.
- **Steps 47–53** — `INSERT INTO accounts (holder, balance) VALUES ($1, $2) RETURNING accounts.id` with `('Recap Rani', 250.0)`, then `COMMIT`: the row is saved.
- **Steps 54–57** — `refresh`: a `SELECT` for the new id, `(4,)`.
- **Steps 58–64** — the domain `Account(id=4, holder='Recap Rani', balance=250.0)` goes back up.
- **Steps 65–78** — middleware, then `get_db` closes the session (`ROLLBACK` of an empty transaction; the `INSERT` was already committed).
- **The last line** — `201 {'id': 4, 'holder': 'Recap Rani', 'balance': 250.0}`.

### Connecting back

- **Checking your ID card first** is steps 21–41; **filing a new folder** is steps 47–53; the rest is the same path as Trace A.

---

## 25. Trace C: `POST /transfers`

### Simple version

Moving 100 from account 1 to account 4. This route skips the service and repository; it checks the API key, uses the session directly, commits once, broadcasts to watchers (nobody was watching here), and runs the audit task **after** the response has gone out.

### Real-life example

The money transfer at the counter from [section 19](12%20fastapi%20full%20app%20recap_4.md#19-approuterstransferspy-transfers), recorded second by second — including the receipt copy filed after you left.

### Real-world use case

This trace is the clearest proof of two ideas interviewers ask about: one commit for two changes (atomicity), and background tasks running after the response.

### Technical deep dive — proven for real

Real output, with `X-API-Key: topsecret123`:

```
  0. CLIENT sends POST /transfers with JSON {'from_account_id': 1, 'to_account_id': 4, 'amount': 100} and header X-API-Key: topsecret123
  1. CALL   RequestTimingMiddleware.dispatch(request=<Request POST /transfers>, call_next=<function call_next>)   [app/middleware.py:14]
  2.     line 15  request_id = str(uuid.uuid4())
  3.     line 16  start = time.perf_counter()
  4.     line 18  response = await call_next(request)
  5.     CALL   verify_api_key(x_api_key='topsecret123')   [app/dependencies.py:28]
  6.         line 29  if x_api_key is None:
  7.         line 31  if x_api_key != settings.valid_api_key:
  8.         line 33  return x_api_key
  9.     RETURN verify_api_key -> 'topsecret123'
 10.     CALL   get_db()   [app/dependencies.py:36]
 11.         line 37  async with SessionLocal() as session:
 12.         line 38  yield session
 13.     YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
 14.     CALL   TransferRequest.accounts_must_differ()   [app/routers/transfers.py:19]
 15.         line 21  if self.from_account_id == self.to_account_id:
 16.         line 23  return self
 17.     RETURN TransferRequest.accounts_must_differ -> TransferRequest(from_account_id=1, to_account_id=4, amount=100.0)
 18.     CALL   create_transfer(transfer=TransferRequest(from_account_id=1, to_account_id=4, amount=100.0), background_tasks=<BackgroundTasks: 0 task(s) queued>, db=<AsyncSession object>)   [app/routers/transfers.py:26]
 19.         line 32  from_acc = await db.get(Account, transfer.from_account_id)
 20.           SQL -> PostgreSQL: BEGIN (implicit)
 21.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 22.           SQL values: [cached since 0.02374s ago] (1,)
 23.         line 33  to_acc = await db.get(Account, transfer.to_account_id)
 24.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 25.           SQL values: [cached since 0.02699s ago] (4,)
 26.         line 34  if from_acc is None or to_acc is None:
 27.         line 37  if from_acc.balance < transfer.amount:
 28.         line 40  from_acc.balance -= transfer.amount
 29.         line 41  to_acc.balance += transfer.amount
 30.         line 42  await db.commit()
 31.           SQL -> PostgreSQL: UPDATE accounts SET balance=$1::FLOAT WHERE accounts.id = $2::INTEGER
 32.           SQL values: [generated in 0.00032s] [(4900.0, 1), (350.0, 4)]
 33.           SQL -> PostgreSQL: COMMIT
 34.         line 43  background_tasks.add_task(
 35.         line 44  write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
 36.         line 43  background_tasks.add_task(
 37.         line 49  await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
 38.         CALL   ConnectionManager.broadcast_balance_update(account_id=1, new_balance=4900.0)   [app/ws_manager.py:19]
 39.             line 20  for websocket in self._watchers.get(account_id, []):
 40.         RETURN ConnectionManager.broadcast_balance_update -> None
 41.         line 50  await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
 42.         CALL   ConnectionManager.broadcast_balance_update(account_id=4, new_balance=350.0)   [app/ws_manager.py:19]
 43.             line 20  for websocket in self._watchers.get(account_id, []):
 44.         RETURN ConnectionManager.broadcast_balance_update -> None
 45.         line 52  return {"status": "ok", "transfer": transfer.model_dump()}
 46.     RETURN create_transfer -> {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 4, 'amount': 100.0}}
 47.     line 20  duration_ms = (time.perf_counter() - start) * 1000
 48.     line 21  response.headers["X-Request-ID"] = request_id
 49.     line 22  response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
 50.     line 23  print(
 51.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 52.     line 25  f"-> {response.status_code} ({duration_ms:.2f}ms)"
 53.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 54.     line 23  print(
[527e987e-e63d-42b4-b254-b823c7fba4cf] POST /transfers -> 200 (29.06ms)
 55.     line 27  return response
 56. RETURN RequestTimingMiddleware.dispatch -> <_StreamingResponse object>
 57. CALL   write_audit_log(from_account_id=1, to_account_id=4, amount=100.0)   [app/audit.py:7]
 58.     line 11  time.sleep(1)
 59.     line 12  timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
 60.     line 13  with open(AUDIT_LOG_PATH, "a") as f:
 61.     line 14  f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")
 62.     line 13  with open(AUDIT_LOG_PATH, "a") as f:
 63. RETURN write_audit_log -> None
 64. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 65.     line 37  async with SessionLocal() as session:
 66. RETURN get_db -> None
  => CLIENT receives 200 {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 4, 'amount': 100.0}}
```

Reading it:

- **The first steps** — the middleware, then `verify_api_key` (the router-level dependency) checks the header and returns the key, then `get_db` opens the session.
- **`accounts_must_differ`** — while reading the body, Pydantic runs the `model_validator` (transfers.py lines 19–23): 1 and 4 differ, so the body is valid.
- **The two `SELECT`s** — `db.get(Account, 1)` and `db.get(Account, 4)` (transfers.py lines 32–33).
- **The balance check** — 5000 is not less than 100, so no `InsufficientFundsError`.
- **Lines 40–41** — both balances change in Python; no SQL is sent for them.
- **Line 42, the commit** — one `UPDATE accounts SET balance=$1 WHERE accounts.id = $2` with **both** rows' values, then `COMMIT`.
- **Line 43** — the audit task is only *queued*.
- **Lines 49–50** — `broadcast_balance_update(1, 4900.0)` and `(4, 350.0)`: line 20's loop finds no watchers, so nothing is sent.
- **Line 52** — the route returns the JSON.
- **The middleware finishes** — `POST /transfers -> 200`, and `RETURN RequestTimingMiddleware.dispatch`: the response is on its way to the client.
- **Only then** — `CALL write_audit_log(from_account_id=1, to_account_id=4, amount=100.0)`, with its one-second sleep and the file write. This is the background task running after the response.
- **Finally** — `get_db` closes the session.

### Connecting back

- **Both ledgers updated together** is the single `UPDATE` + `COMMIT`; **the receipt filed after you left** is `write_audit_log` appearing after the middleware returned.
- [Doc 09 section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) has the same trace with a watcher connected, where line 21 of `ws_manager.py` does send the new balance.

---

*Continued in part 6, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).*
