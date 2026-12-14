# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 1 of 14)

This is part 1 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the backend's core: the app package and `core/`**.

**All the parts of doc 3:**

- **part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11** (this part)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `backend/app/` do, in one line? → [the `backend/app/` file list](#folder-backendapp-4-files)
- What does `__init__.py` in `backend/app/` do, line by line? → [section 1](#1-backendapp__init__py-the-package-marker)
- What does `config.py` in `backend/app/` do, line by line? → [section 2](#2-backendappconfigpy-the-settings)
- What does `database.py` in `backend/app/` do, line by line? → [section 3](#3-backendappdatabasepy-the-database-connection)
- What does `main.py` in `backend/app/` do, line by line? → [section 4](#4-backendappmainpy-building-the-app)
- What does each file in `backend/app/core/` do, in one line? → [the `backend/app/core/` file list](#folder-backendappcore-7-files)
- What does `__init__.py` in `backend/app/core/` do, line by line? → [section 5](#5-backendappcore__init__py-the-package-marker)
- What does `errors.py` in `backend/app/core/` do, line by line? → [section 6](#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with)
- What does `security.py` in `backend/app/core/` do, line by line? → [section 7](#7-backendappcoresecuritypy-passwords-and-tokens)
- What does `deps.py` in `backend/app/core/` do, line by line? → [section 8](#8-backendappcoredepspy-the-dependencies-that-identify-the-caller)
- What does `middleware.py` in `backend/app/core/` do, line by line? → [section 9](#9-backendappcoremiddlewarepy-the-request-id-and-timing)
- What does `realtime.py` in `backend/app/core/` do, line by line? → [section 10](#10-backendappcorerealtimepy-who-is-listening-on-which-channel)
- What does `scheduler.py` in `backend/app/core/` do, line by line? → [section 11](#11-backendappcoreschedulerpy-the-hourly-background-job)

---

## Folder: `backend/app/` (4 files)

The application package: the settings, the database connection and the file that builds the app. Everything else lives in sub-folders, one per layer.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#1-backendapp__init__py-the-package-marker) — marks `app` as a Python package; its one line names the layers.
- [`config.py`](#2-backendappconfigpy-the-settings) — every value that changes between your laptop, the tests and a server.
- [`database.py`](#3-backendappdatabasepy-the-database-connection) — the engine, the session factory and `get_db`, which gives each request its own session.
- [`main.py`](#4-backendappmainpy-building-the-app) — creates the FastAPI app: lifespan, middleware, CORS, error handlers, 11 routers and `/health`.

## 1. `backend/app/__init__.py`: the package marker

### Simple version

This file has no code. Its mere existence tells Python "this folder is a package", so other files can write `from app.config import settings`. Its one line is a docstring, a sentence describing the package.

### Real-life example

A folder in a filing cabinet needs a label on its tab before anyone can refer to it by name. This file is the label. The sentence on it says what is inside.

### Real-world use case

Every Python project that has folders of code has these marker files. Without one, some tools (test runners, type checkers, packaging tools) do not treat the folder as a package, and imports like `from app.core.errors import NotFound` can fail depending on how the program is started.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ the shared wallet backend: a fastapi app in layers, api -> services -> repositories -> models, with domain rules underneath """
```

**What each line does:**

- Line 1 — a docstring (text in triple quotes at the top of a file). It does nothing at run time; it documents the package: the code is split into layers, and each layer may use the ones below it. The empty lines after it do not matter.

**Who uses this file:** nothing imports it; it is started or read directly (Python itself loads it the first time anything under `app` is imported).

### Connecting back

Doc 2 [section 2](02%20architecture.md#2-the-backend-in-layers-and-why) drew the layers named in this docstring. The same kind of marker file sits in every sub-folder; each one gets a section of its own below.

---

## 2. `backend/app/config.py`: the settings

### Simple version

One class, `Settings`, lists every setting the app has (database address, secret key, allowed origins, and so on) with a default for each. One object, `settings`, is created from it when the app starts. Every other file imports that object instead of hard-coding values.

### Real-life example

The thermostat panel of a house: temperature, timer, fan speed. The house works with the factory defaults, and each family can change a dial without rebuilding the walls. Here the "dials" are values like the database password, and a `.env` file or an environment variable is how you turn one.

### Real-world use case

Every deployed application separates **configuration** from **code**: the same code runs on a laptop, in tests and in production, and only the settings differ. `pydantic-settings` (used here) reads them from environment variables or a `.env` file, converts the types (`"60"` becomes the number 60) and fails at start-up, not in the middle of a request, if a value is wrong.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from pydantic_settings import BaseSettings, SettingsConfigDict
 2  
 3  
 4  class Settings(BaseSettings):
 5      """ every value that changes between laptop, tests and a server, read from the environment or .env """
 6  
 7      model_config = SettingsConfigDict(env_file=".env", extra="ignore")
 8  
 9      database_url: str = "postgresql+asyncpg://postgres:postgres@localhost/shared_wallet"
10      # only for your laptop; a real server sets SECRET_KEY to a long random value (python -c "import secrets; print(secrets.token_hex(32))")
11      secret_key: str = "dev-only-secret-key-change-me-before-deploying"
12      algorithm: str = "HS256"
13      access_token_expire_minutes: int = 60
14      # the react dev server's address; a list in the environment is written as json: ["http://a","http://b"]
15      cors_origins: list[str] = ["http://localhost:5173"]
16      testing: bool = False
17      run_scheduler: bool = True
18      scheduler_interval_seconds: int = 3600
19      max_import_bytes: int = 1_000_000
20      max_import_rows: int = 1000
21      notification_keep_days: int = 90
22  
23  
24  settings = Settings()
```

**What each line does:**

- Line 1 — imports `BaseSettings`, the pydantic class that reads values from the environment, and `SettingsConfigDict`, which configures how it reads them.
- Lines 4–5 — the `Settings` class. Inheriting from `BaseSettings` is what makes each attribute below a setting that can be overridden from outside. The docstring says why the class exists.
- Line 7 — `env_file=".env"` means "also read a file called `.env` in the folder where the program is started"; `extra="ignore"` means "if the file or the environment has other names (such as `PATH`), ignore them instead of failing".
- Line 9 — `database_url`: where PostgreSQL is. The `postgresql+asyncpg://` start means "PostgreSQL, using the asyncpg driver" (async, doc 04). It carries the user (`postgres`), password (`postgres`), host (`localhost`) and database name (`shared_wallet`). This is only the default; the real value comes from `DATABASE_URL`.
- Lines 10–11 — `secret_key`: the secret used to **sign** login tokens (JWT). Anyone who knows it could forge a token, so the default is an obvious "change me" value and the comment shows how to make a proper one for a server.
- Line 12 — `algorithm`: the signing method for the tokens, HS256 (an HMAC with SHA-256: one shared secret both signs and checks).
- Line 13 — `access_token_expire_minutes`: a token stops working after 60 minutes.
- Lines 14–15 — `cors_origins`: the web addresses allowed to call this backend from a browser: exactly the React dev server at port 5173. The comment reminds that a list set in the environment must be written as JSON.
- Line 16 — `testing`: false normally, true while pytest runs; other files check it to switch to test-friendly behaviour (fast password hashing, no pooled connections, no scheduler).
- Line 17 — `run_scheduler`: whether the hourly background job runs at all.
- Line 18 — `scheduler_interval_seconds`: how long the scheduler sleeps between passes (3600 = one hour).
- Lines 19–20 — limits for statement imports: at most 1,000,000 bytes (about 1 MB) and 1000 rows. `1_000_000` is just a number with underscores for readability.
- Line 21 — `notification_keep_days`: notifications older than 90 days are cleaned up by the scheduler.
- Line 24 — creates the one `settings` object. It is created **once, when this file is first imported**, which is why tests set their environment variables before importing anything from `app`.

**Who uses this file:** [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), [`backend/app/database.py`](03%20code%20walkthrough_1.md#3-backendappdatabasepy-the-database-connection), [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), [`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), [`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report).

### Connecting back

[Doc 10](../docs/10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10) introduced `pydantic-settings`; this is the project-sized version. `backend/.env.example` (part 9) shows the same settings in `.env` form, and the tests set `DATABASE_URL`, `TESTING` and `RUN_SCHEDULER` through the environment (part 10).

---

## 3. `backend/app/database.py`: the database connection

### Simple version

This file opens the road to PostgreSQL. It creates one **engine** (the connection pool), one **session factory** (a machine that makes sessions) and one tiny function, `get_db`, that routes use to receive a fresh session and that closes it when the request is over.

### Real-life example

A taxi company: the **engine** is the fleet of cars (kept ready, reused), the **session** is one ride for one passenger, and `get_db` is the dispatcher who sends a car when you call and takes it back when you arrive.

### Real-world use case

A web server must not open a brand-new database connection for every request (slow) or share one connection among all requests (they would trip over each other). A pool of connections plus one session per request is the standard answer in every framework.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from collections.abc import AsyncGenerator
 2  
 3  from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 4  from sqlalchemy.pool import NullPool
 5  
 6  from app.config import settings
 7  
 8  # tests open a new event loop per test, so they must not reuse pooled connections (fastapi doc 10 section 6)
 9  _engine_kwargs = {"poolclass": NullPool} if settings.testing else {}
10  engine = create_async_engine(settings.database_url, **_engine_kwargs)
11  SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
12  
13  
14  async def get_db() -> AsyncGenerator[AsyncSession, None]:
15      """ one database session per request, closed after the response """
16      async with SessionLocal() as session:
17          yield session
```

**What each line does:**

- Line 1 — `AsyncGenerator` is only used for the type of `get_db` below.
- Line 3 — the SQLAlchemy pieces: `create_async_engine` (the pool), `async_sessionmaker` (the session factory) and `AsyncSession` (the type of one session).
- Line 4 — `NullPool`: a "pool" that keeps nothing: every connection is opened when needed and closed when released. Used only by the tests.
- Line 6 — imports the `settings` object so the database address comes from `config.py`.
- Lines 8–9 — the comment explains the `if`: each test runs in its own event loop, and a pooled connection belongs to the loop that made it, so tests must not reuse pooled connections. When `settings.testing` is true the engine gets `poolclass=NullPool`; otherwise no extra argument.
- Line 10 — creates the **engine** from the database address. It does not connect yet; it connects when the first query runs.
- Line 11 — the **session factory**. `expire_on_commit=False` means objects stay readable after `commit()`. Without it, SQLAlchemy would mark every loaded object "stale" at commit, and touching `expense.id` afterwards would try a database query inside async code, which fails.
- Lines 14–15 — `get_db`, an **async generator** that FastAPI uses as a dependency (doc 03 section 5, "yield dependencies"). Its docstring says the contract: one session per request.
- Lines 16–17 — opens a session in an `async with` block and `yield`s it to the route; everything before `yield` is set-up, everything after is clean-up. When the response has been sent, execution resumes after the `yield`, the `with` block ends and the session is closed (that closing shows up as the `ROLLBACK` line at the end of the trace in doc 2).

**Who uses this file:** [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job), [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background).

### Connecting back

[Doc 04](../docs/04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md) built an async engine and session; doc 10 added the `NullPool` trick for tests. In the trace in doc 2 [section 3](02%20architecture.md#3-one-request-through-every-layer), `get_db()` is the first function to run and the last to finish.

---

## 4. `backend/app/main.py`: building the app

### Simple version

This is the file the server starts from (`uvicorn app.main:app`). It builds the one FastAPI object, bolts on the middleware and the error handlers, plugs in all 11 routers and adds a tiny `/health` endpoint. It also holds the **lifespan**: the code that runs once at start-up and once at shut-down.

### Real-life example

The manager who opens the shop in the morning: unlock the door (lifespan), put up the signs and install the security desk (middleware), assign a clerk to each counter (routers), and at night turn off the lights and lock up.

### Real-world use case

Every FastAPI project has a file that assembles the app. Keeping it as a function, `create_app()`, lets tests build their own copy; keeping start-up and shut-down in one `lifespan` function is the modern way to start background work and close resources.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import asyncio
 2  import logging
 3  from contextlib import asynccontextmanager, suppress
 4  
 5  from fastapi import FastAPI, Request
 6  from fastapi.exceptions import RequestValidationError
 7  from fastapi.middleware.cors import CORSMiddleware
 8  from fastapi.responses import JSONResponse
 9  from sqlalchemy.exc import IntegrityError
10  
11  from app.api import auth, balances, budgets, categories, expenses, history, imports, members, recurring, wallets, ws
12  from app.config import settings
13  from app.core.errors import register_error_handlers
14  from app.core.middleware import register_middleware
15  from app.core.scheduler import scheduler_loop
16  from app.database import engine
17  
18  logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
19  
20  
21  @asynccontextmanager
22  async def lifespan(app: FastAPI):
23      """ start-up: launch the scheduled job; shut-down: stop it and close database connections """
24      task = None
25      if settings.run_scheduler and not settings.testing:
26          task = asyncio.create_task(scheduler_loop(settings.scheduler_interval_seconds))
27      yield
28      if task:
29          task.cancel()
30          with suppress(asyncio.CancelledError):
31              await task
32      await engine.dispose()
33  
34  
35  async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
36      """ 422 in the same shape as every other error, with each bad field listed """
37      fields = [{"field": ".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]), "message": e["msg"]} for e in exc.errors()]
38      first = fields[0] if fields else {"field": "", "message": "Invalid request"}
39      return JSONResponse({"error": "validation_error", "detail": f"{first['field']}: {first['message']}", "fields": fields}, status_code=422)
40  
41  
42  async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
43      """ a database unique or foreign-key rule caught something the services didn't (a race between two requests) """
44      return JSONResponse({"error": "conflict", "detail": "That clashes with data saved a moment ago; reload and try again"}, status_code=409)
45  
46  
47  def create_app() -> FastAPI:
48      """ builds the app: middleware, error handlers and every router """
49      app = FastAPI(title="Shared Wallet", version="1.0.0", lifespan=lifespan)
50      register_middleware(app)
51      # added last, so it is the outermost layer and even error responses get cors headers (fastapi doc 11)
52      app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
53                         allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Request-ID"])
54      register_error_handlers(app)
55      app.add_exception_handler(RequestValidationError, validation_error_handler)
56      app.add_exception_handler(IntegrityError, integrity_error_handler)
57      for module in (auth, wallets, members, categories, expenses, balances, budgets, recurring, imports, history, ws):
58          app.include_router(module.router)
59  
60      @app.get("/health", tags=["health"])
61      async def health():
62          """ for a load balancer or a quick check that the server is up """
63          return {"status": "ok"}
64  
65      return app
66  
67  
68  app = create_app()
```

**What each line does:**

- Lines 1–3 — standard library imports: `asyncio` (for the background task), `logging`, and two helpers from `contextlib`: `asynccontextmanager` (turns a generator into a start-up/shut-down pair) and `suppress` (silences one named exception).
- Lines 5–9 — imports from FastAPI, Starlette and SQLAlchemy: the app class, the request type, the pydantic validation error, the CORS middleware, `JSONResponse`, and `IntegrityError` (what the database raises when a unique or foreign-key rule is broken).
- Line 11 — imports the 11 router modules. Importing them runs every route file, which in turn imports services, repositories and models: this one line pulls the whole application into memory (doc 4 follows this import order).
- Lines 12–16 — imports the settings, the function that registers the app's error handlers, the function that registers the middleware, the scheduler loop and the engine.
- Line 18 — sets up logging for the whole process: show messages from INFO upwards, formatted as time, level, logger name, message. The scheduler, the middleware and the import job all log through this.
- Lines 21–22 — `@asynccontextmanager` turns the function into the **lifespan**: FastAPI runs it once when the server starts and finishes it when the server stops.
- Line 23 — its docstring: start-up launches the scheduled job; shut-down stops it and closes the connections.
- Line 24 — `task = None`: remember the scheduler task, if there is one.
- Lines 25–26 — if the scheduler is enabled **and** we are not testing, start `scheduler_loop` as a background task with `asyncio.create_task`. It returns at once; the loop keeps running beside the web server.
- Line 27 — `yield`: the app runs here. Everything above is start-up; everything below is shut-down.
- Lines 28–31 — on shut-down, cancel the scheduler task and wait for the cancellation to finish; `suppress(asyncio.CancelledError)` ignores the error that cancelling raises, because here it is expected.
- Line 32 — `engine.dispose()` closes every database connection cleanly.
- Lines 35–39 — `validation_error_handler`: a handler for pydantic's `RequestValidationError` (a request whose shape is wrong). Line 37 turns each error into `{"field": ..., "message": ...}`, joining a nested location such as `shares.0.value` with dots and dropping the first part of the location (`body`, `query`...). Line 38 picks the first one for the short `detail`. Line 39 answers 422 in the same `{error, detail}` shape as every other error, plus the full `fields` list so a form can mark every bad box.
- Lines 42–44 — `integrity_error_handler`: if two requests race and the database refuses one of them (a unique or foreign-key rule), the leftover `IntegrityError` becomes a clean 409 with a friendly message instead of a 500.
- Lines 47–49 — `create_app()` builds the app: title, version and the lifespan from above.
- Line 50 — `register_middleware(app)` adds the request-id and timing middleware (defined in `core/middleware.py`).
- Lines 51–53 — adds CORS **after** the other middleware, which makes it the **outermost** layer, so even error responses get CORS headers. It allows only the configured origins, allows credentials, any method and any header, and exposes the `X-Request-ID` header so JavaScript on the page may read it.
- Line 54 — registers the handler for the app's own `AppError` family (`core/errors.py`).
- Lines 55–56 — registers the two handlers defined above.
- Lines 57–58 — a loop over the 11 modules: each module has a `router`, and `include_router` adds all its endpoints. The order only affects the `/docs` page.
- Lines 60–63 — `/health`: a route that does nothing but answer `{"status": "ok"}`, for a load balancer or a quick check. It is defined inside `create_app` with a decorator.
- Line 65 — returns the finished app.
- Line 68 — `app = create_app()`: the module-level object that `uvicorn app.main:app` looks for: `app.main` is this file, `app` is this name.

**Who uses this file:** [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions).

### Connecting back

Doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) explained the lifespan and the scheduler, and [section 7](02%20architecture.md#7-errors-security-and-the-outermost-layers) the order of the middleware. [Doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) built the exception-handler pattern used here.

---

## Folder: `backend/app/core/` (7 files)

Plumbing used by every layer: errors, passwords and tokens, the dependencies that identify the caller, the middleware around every request, the live connections and the scheduled job.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#5-backendappcore__init__py-the-package-marker) — marks `core` as a package; its one line names what lives here.
- [`errors.py`](#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) — the error classes (401, 403, 404, 409, 422) and the handler that turns them into one JSON shape.
- [`security.py`](#7-backendappcoresecuritypy-passwords-and-tokens) — hash and check passwords (bcrypt), make and read login tokens (JWT).
- [`deps.py`](#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) — the session, the current user, the wallet access (with role) and today's date, as FastAPI dependencies.
- [`middleware.py`](#9-backendappcoremiddlewarepy-the-request-id-and-timing) — gives every request an id, times it, and turns a crash into a clean 500.
- [`realtime.py`](#10-backendappcorerealtimepy-who-is-listening-on-which-channel) — `ConnectionManager` remembers which websockets listen where and sends messages to them.
- [`scheduler.py`](#11-backendappcoreschedulerpy-the-hourly-background-job) — runs the recurring-bills and cleanup jobs at start-up and then every hour.

## 5. `backend/app/core/__init__.py`: the package marker

### Simple version

Another marker file with no code. It makes `app/core/` a package so files elsewhere can import `app.core.errors`, `app.core.deps` and the rest.

### Real-life example

The tab on one drawer of the cabinet, labelled "plumbing".

### Real-world use case

Every folder you want to import from needs one of these in a regular Python package, and the docstring is a cheap place to say what the folder is for.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ plumbing every layer uses: security, errors, dependencies, middleware, live connections, the scheduled job """
```

**What each line does:**

- Line 1 — the docstring: this folder holds the plumbing that every layer uses (security, errors, dependencies, middleware, live connections and the scheduled job).

**Who uses this file:** nothing imports it; it is started or read directly (Python loads it the first time anything under `app.core` is imported).

### Connecting back

The files in `core/` are explained next, in the order they depend on each other: errors, security, deps, middleware, realtime and the scheduler.

---

## 6. `backend/app/core/errors.py`: the errors the app can answer with

### Simple version

The services do not build HTTP answers. When something is wrong they simply `raise` one of these classes (`NotFound`, `PermissionDenied`, ...). One handler, registered once in `main.py`, catches them all and turns them into the same `{"error": ..., "detail": ...}` answer with the right status code.

### Real-life example

A hospital with colour-coded forms: staff only write "red form: patient not found" and hand it over. The front desk turns each colour into the standard letter that goes out. Staff never think about letter layouts.

### Real-world use case

Raising a typed exception and handling it in one place is the usual way to give a whole API a **uniform error format**. It keeps the business code free of HTTP details and gives every client (the React app, a mobile app, a script) one shape to parse.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from fastapi import FastAPI, Request
 2  from fastapi.responses import JSONResponse
 3  
 4  
 5  class AppError(Exception):
 6      """ parent of every error the services raise; the handler below turns it into json """
 7  
 8      status_code = 400
 9      code = "error"
10  
11      def __init__(self, detail: str):
12          super().__init__(detail)
13          self.detail = detail
14  
15  
16  class NotAuthenticated(AppError):
17      """ no token, a bad token or an expired token """
18  
19      status_code = 401
20      code = "not_authenticated"
21  
22  
23  class PermissionDenied(AppError):
24      """ you are in the wallet but your role can't do this """
25  
26      status_code = 403
27      code = "permission_denied"
28  
29  
30  class NotFound(AppError):
31      """ the thing doesn't exist, or you aren't allowed to know it exists """
32  
33      status_code = 404
34      code = "not_found"
35  
36  
37  class Conflict(AppError):
38      """ the request is fine but clashes with the current state (archived, changed by someone else, balance not zero) """
39  
40      status_code = 409
41      code = "conflict"
42  
43  
44  class RuleBroken(AppError):
45      """ the values break a business rule, like a split that doesn't add up """
46  
47      status_code = 422
48      code = "rule_broken"
49  
50  
51  async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
52      """ one json shape for every app error: {"error": code, "detail": message} """
53      headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
54      return JSONResponse({"error": exc.code, "detail": exc.detail}, status_code=exc.status_code, headers=headers)
55  
56  
57  def register_error_handlers(app: FastAPI) -> None:
58      """ called once from main.py """
59      app.add_exception_handler(AppError, app_error_handler)
```

**What each line does:**

- Lines 1–2 — imports `FastAPI` (for the registering function), `Request` and `JSONResponse` (the handler's input and output).
- Lines 5–13 — `AppError`, the **parent** of every error here. It is a normal Python `Exception` with two class attributes that children override: `status_code` (the HTTP status; 400 by default) and `code` (a short word the frontend can test, "error" by default). `__init__` keeps the human message as `detail`, and also passes it to `Exception` so it prints properly in logs.
- Lines 16–20 — `NotAuthenticated`: status 401, code `not_authenticated`. Used for no token, a bad token and an expired token.
- Lines 23–27 — `PermissionDenied`: status 403, code `permission_denied`. "You are in the wallet, but your role cannot do this."
- Lines 30–34 — `NotFound`: status 404, code `not_found`. Also used when a thing exists but you are not allowed to know it exists (a wallet you are not in).
- Lines 37–41 — `Conflict`: status 409, code `conflict`. The request is fine but clashes with the current state: an archived wallet, an expense somebody else changed, a balance that is not zero.
- Lines 44–48 — `RuleBroken`: status 422, code `rule_broken`. The values break a business rule, such as a split that does not add up or a date in the future.
- Lines 51–54 — `app_error_handler`, the one handler for the whole family. Line 53 adds a `WWW-Authenticate: Bearer` header **only** for a 401 (that header is part of how HTTP says "log in with a bearer token"); line 54 answers `{"error": code, "detail": message}` with the error's own status code.
- Lines 57–59 — `register_error_handlers(app)` attaches the handler to the app. Because the handler is registered for `AppError`, it also catches every child class. Called once from `main.py`.

**Who uses this file:** [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report).

### Connecting back

[Doc 08 section 3](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) built this pattern. Doc 2 [section 7](02%20architecture.md#7-errors-security-and-the-outermost-layers) lists the real answers for every class.

---

## 7. `backend/app/core/security.py`: passwords and tokens

### Simple version

Four small functions. Two deal with **passwords**: turn one into an unreadable hash for storing, and check a typed password against a stored hash. Two deal with **tokens**: make a signed token that says "this is user 7, valid for an hour", and read one back, refusing it if it was tampered with or has expired.

### Real-life example

A hotel. The password check is the front desk comparing your ID to the booking, but the booking only holds a scrambled fingerprint of the ID, never the ID itself. The token is the key card: it says "room 7, valid until noon", and the door (any later request) checks the card, not your ID again.

### Real-world use case

Every login system stores **hashes**, never passwords, and hands out **tokens** so that the password is typed once, not sent with every request. `bcrypt` is deliberately slow (so guessing is expensive) and `JWT` is the common signed-token format.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import UTC, datetime, timedelta
 2  
 3  import bcrypt
 4  import jwt
 5  
 6  from app.config import settings
 7  from app.core.errors import NotAuthenticated
 8  
 9  
10  def hash_password(password: str) -> str:
11      """ turns a password into a bcrypt hash; the password itself is never stored """
12      # bcrypt is slow on purpose; tests use the cheapest setting so the suite stays fast
13      rounds = 4 if settings.testing else 12
14      return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds)).decode()
15  
16  
17  def verify_password(password: str, hashed: str) -> bool:
18      """ true if the typed password matches the stored hash """
19      return bcrypt.checkpw(password.encode(), hashed.encode())
20  
21  
22  def create_access_token(user_id: int) -> str:
23      """ a signed jwt holding the user id ("sub") and an expiry time ("exp") """
24      expires = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
25      return jwt.encode({"sub": str(user_id), "exp": expires}, settings.secret_key, algorithm=settings.algorithm)
26  
27  
28  def read_access_token(token: str) -> int:
29      """ checks the signature and expiry, then returns the user id inside the token """
30      try:
31          payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
32      except jwt.ExpiredSignatureError:
33          raise NotAuthenticated("Token has expired")
34      except jwt.InvalidTokenError:
35          raise NotAuthenticated("Could not validate credentials")
36      return int(payload["sub"])
```

**What each line does:**

- Line 1 — `UTC`, `datetime` and `timedelta` for working out when a token expires.
- Lines 3–4 — `bcrypt` (password hashing) and `jwt` (the PyJWT library for tokens).
- Lines 6–7 — the settings (secret, algorithm, lifetime, testing flag) and the `NotAuthenticated` error.
- Lines 10–11 — `hash_password` and its docstring: the password itself is never stored.
- Lines 12–13 — `rounds` is bcrypt's cost setting: each extra round doubles the work. 12 is a sensible real-world value (one hash took about 0.3 seconds when I timed it; it depends on the computer), and 4 takes about a thousandth of a second; tests use 4 so the 54 tests do not spend minutes hashing.
- Line 14 — `bcrypt.gensalt(rounds)` makes a random **salt** (so two people with the same password get different hashes); `hashpw` mixes the password (as bytes, hence `.encode()`) with the salt; `.decode()` turns the result back into text for the database. The hash contains the salt and the rounds inside it, which is why `verify_password` needs only the hash.
- Lines 17–19 — `verify_password`: `checkpw` hashes the typed password with the salt stored in `hashed` and compares. It returns true or false, and does not reveal the real password.
- Lines 22–25 — `create_access_token`: line 24 works out the expiry (now, in UTC, plus 60 minutes); line 25 builds the token from three things: a **payload** `{"sub": the user id as text, "exp": the expiry}`, the secret key, and the algorithm. The result is a string of three dot-separated parts that anyone can read but nobody can change without the secret.
- Lines 28–29 — `read_access_token` and its docstring: check the signature and the expiry, then return the user id.
- Lines 30–31 — `jwt.decode` verifies the signature with the same secret and rejects any token signed with a different algorithm (`algorithms=[...]` is a safety list), and also checks `exp`.
- Lines 32–33 — an expired token raises `ExpiredSignatureError`, which becomes our `NotAuthenticated("Token has expired")` (401).
- Lines 34–35 — every other problem (bad signature, malformed text) becomes `NotAuthenticated("Could not validate credentials")`. The two messages let the frontend tell "log in again" from "something is wrong".
- Line 36 — the payload's `sub` is text, so `int(...)` turns it back into the user id.

**Who uses this file:** [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password).

### Connecting back

[Doc 07](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption) explained hashing and JWT in depth. `services/auth.py` (part 5) calls these functions at sign-up and login, and `deps.py` (next) calls `read_access_token` on every protected request.

---

## 8. `backend/app/core/deps.py`: the dependencies that identify the caller

### Simple version

Before a route body runs, FastAPI runs the **dependencies** it asks for. These four answer "which database session?", "who is calling?", "which wallet, and what role do they have in it?" and "what is today's date?". A route just lists them as parameters and receives the finished objects.

### Real-life example

The security desk of an office. Before you reach a meeting room, the desk checks your badge (who are you), your appointment (are you in this meeting), and writes the time on the sign-in sheet. The meeting room never repeats these checks; it trusts the desk.

### Real-world use case

Dependency injection is how big FastAPI apps keep authentication and authorization out of every route. The routes become short, the checks cannot be forgotten (a route that does not ask for the dependency will not get the object), and tests can swap any of them.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from dataclasses import dataclass
 2  from datetime import date
 3  from typing import Annotated
 4  
 5  from fastapi import Depends
 6  from fastapi.security import OAuth2PasswordBearer
 7  from sqlalchemy import select
 8  from sqlalchemy.ext.asyncio import AsyncSession
 9  
10  from app.core.errors import NotAuthenticated, NotFound
11  from app.core.security import read_access_token
12  from app.database import get_db
13  from app.domain.roles import Role
14  from app.models import Membership, User, Wallet
15  
16  # tells fastapi (and the /docs page) that the token comes from POST /auth/token
17  # auto_error=False: a missing token gives None here, and get_current_user raises our own error, so even this 401 has our json shape
18  oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)
19  
20  DB = Annotated[AsyncSession, Depends(get_db)]
21  
22  
23  async def get_current_user(db: DB, token: Annotated[str | None, Depends(oauth2_scheme)]) -> User:
24      """ reads the bearer token and loads the user it belongs to """
25      if token is None:
26          raise NotAuthenticated("Not authenticated")
27      user = await db.get(User, read_access_token(token))
28      if user is None:
29          raise NotAuthenticated("Could not validate credentials")
30      return user
31  
32  
33  CurrentUser = Annotated[User, Depends(get_current_user)]
34  
35  
36  @dataclass
37  class WalletAccess:
38      """ everything a wallet route needs: the wallet, who is asking, and their role in it """
39  
40      wallet: Wallet
41      user: User
42      role: Role
43  
44  
45  async def load_wallet_access(db: AsyncSession, wallet_id: int, user: User) -> WalletAccess:
46      """ 404 unless the user has a membership row in this wallet """
47      role = await db.scalar(
48          select(Membership.role).where(Membership.wallet_id == wallet_id, Membership.user_id == user.id)
49      )
50      wallet = await db.get(Wallet, wallet_id) if role else None
51      if wallet is None:
52          raise NotFound("Wallet not found")
53      return WalletAccess(wallet=wallet, user=user, role=Role(role))
54  
55  
56  async def get_wallet_access(wallet_id: int, db: DB, user: CurrentUser) -> WalletAccess:
57      """ dependency for every /wallets/{wallet_id}/... route """
58      return await load_wallet_access(db, wallet_id, user)
59  
60  
61  Access = Annotated[WalletAccess, Depends(get_wallet_access)]
62  
63  
64  def get_today() -> date:
65      """ today's date as a dependency, so tests can pretend it's any day (fastapi doc 10, dependency_overrides) """
66      return date.today()
67  
68  
69  Today = Annotated[date, Depends(get_today)]
```

**What each line does:**

- Lines 1–3 — imports: `dataclass` (a class that is just data), `date`, and `Annotated` (attaches extra information to a type).
- Lines 5–8 — FastAPI's `Depends`, the OAuth2 bearer-token reader, SQLAlchemy's `select` and the async session type.
- Lines 10–14 — our own pieces: the two errors, the token reader, `get_db`, the `Role` enum and the three models used here.
- Lines 16–18 — `oauth2_scheme` knows how to pull the token out of an `Authorization: Bearer <token>` header and tells the `/docs` page where to log in (`/auth/token`). `auto_error=False` means "if there is no token, give me `None` instead of failing with FastAPI's own message", so that the missing-token case is answered with **our** 401 JSON shape too (a bug found while writing doc 2).
- Line 20 — `DB` is a reusable annotation: "an `AsyncSession` obtained from `get_db`". Routes and dependencies write `db: DB` and get a session.
- Lines 23–24 — `get_current_user`: it asks for the session and for the token (which is `None` when absent). Its docstring says what it does.
- Lines 25–26 — no token: raise `NotAuthenticated("Not authenticated")`, a 401 in our JSON shape.
- Line 27 — turns the token into a user id (`read_access_token` raises on a bad or expired token) and loads that user with `db.get(User, id)`, one primary-key SELECT.
- Lines 28–29 — a valid token for a user who no longer exists: also a 401.
- Line 30 — returns the `User` object.
- Line 33 — `CurrentUser` is the annotation routes use: "a `User`, obtained from `get_current_user`".
- Lines 36–42 — `WalletAccess`, a `dataclass` holding the three things a wallet route needs: the `wallet`, the `user` who is asking and their `role` in it. One object travels through the service layer instead of three parameters.
- Lines 45–46 — `load_wallet_access` and its docstring: 404 unless this user has a membership row in this wallet. It is separate from the dependency so that the websocket route (`api/ws.py`) can call it too.
- Lines 47–49 — one SELECT: this user's `role` in this wallet, or `None` if they have no membership row.
- Line 50 — only if there is a role, load the wallet itself; otherwise `wallet = None`.
- Lines 51–52 — no wallet (the person is not a member, **or** the wallet does not exist) gives the same answer: `NotFound("Wallet not found")`. A stranger learns nothing.
- Line 53 — builds the `WalletAccess`; `Role(role)` turns the text from the database into the `Role` enum.
- Lines 56–58 — `get_wallet_access`: the dependency used by every `/wallets/{wallet_id}/...` route. It asks for `wallet_id` (FastAPI reads it from the URL path), the session and the current user, and calls `load_wallet_access`. Because it depends on `CurrentUser`, the token check always happens first.
- Line 61 — `Access`: the annotation routes use for "the wallet access of the caller".
- Lines 64–66 — `get_today` returns the real date; it exists as a dependency so tests can **override** it and pretend it is any day (the tests pin it to 2027-01-15, which keeps date rules repeatable).
- Line 69 — `Today`: the annotation for "today's date from `get_today`".

**Who uses this file:** [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), [`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job).

### Connecting back

[Doc 03](../docs/03%20fastapi%20routers%20and%20dependency%20injection.md) taught dependencies and [doc 07](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels) the bearer token. In the trace in doc 2 [section 3](02%20architecture.md#3-one-request-through-every-layer), `get_current_user` and `get_wallet_access` are the two steps before `add_expense`.

---

## 9. `backend/app/core/middleware.py`: the request id and timing

### Simple version

A small function wraps every single request. It gives the request a short **id**, starts a stopwatch, lets the rest of the app run, then stamps the id and the time on the answer and writes one log line. If the app crashes, it catches the crash and still answers with a tidy JSON 500.

### Real-life example

The reception stamp at a post office. Every parcel gets a number and a start time when it comes in, and the same number goes on the receipt when it goes out. If a parcel explodes inside, the clerk still hands you a receipt that says "something went wrong, number 4f2a".

### Real-world use case

Request ids are how production teams find the log lines of one request among millions; timing is how they notice slow endpoints; catching crashes in one place guarantees every answer, even a failure, has the same headers and shape.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import logging
 2  import time
 3  import uuid
 4  
 5  from fastapi import FastAPI, Request
 6  from fastapi.responses import JSONResponse
 7  
 8  log = logging.getLogger("shared_wallet")
 9  
10  
11  def register_middleware(app: FastAPI) -> None:
12      """ adds the request-id and timing middleware (fastapi doc 11) """
13  
14      @app.middleware("http")
15      async def request_id_and_timing(request: Request, call_next):
16          """ gives every request an id, times it, and turns a crash into a clean 500 """
17          request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
18          start = time.perf_counter()
19          try:
20              response = await call_next(request)
21          except Exception:
22              # without this, a crash skips the lines below and the 500 has no request id (fastapi doc 11)
23              log.exception("request %s crashed: %s %s", request_id, request.method, request.url.path)
24              response = JSONResponse({"error": "server_error", "detail": "Something went wrong"}, status_code=500)
25          took_ms = (time.perf_counter() - start) * 1000
26          response.headers["X-Request-ID"] = request_id
27          response.headers["X-Process-Time"] = f"{took_ms:.1f}ms"
28          log.info("%s %s %s -> %s in %.1fms", request_id, request.method, request.url.path, response.status_code, took_ms)
29          return response
```

**What each line does:**

- Lines 1–3 — imports: `logging`, `time` (for the stopwatch) and `uuid` (for random ids).
- Lines 5–6 — `FastAPI`, `Request` and `JSONResponse`.
- Line 8 — a logger named `shared_wallet`. Every log line the app writes uses this name so it is easy to find.
- Lines 11–12 — `register_middleware(app)` and its docstring. Called once from `create_app`.
- Lines 14–15 — `@app.middleware("http")` registers the function below as middleware that wraps **every** HTTP request. `call_next` is the "rest of the app": calling it runs the dependencies, the route and everything inside.
- Line 16 — the docstring: id, timing, clean 500.
- Line 17 — the request id is the caller's own `X-Request-ID` header if it sent one, otherwise the first 8 characters of a random uuid.
- Line 18 — starts the stopwatch.
- Lines 19–20 — calls the rest of the app inside a `try` and keeps its response.
- Lines 21–24 — if anything inside crashed with an exception nobody handled, `log.exception` writes the error with its full traceback and the request id, and the middleware builds its own 500 JSON `{"error": "server_error", "detail": "Something went wrong"}`. The comment explains why: without this, the crash would skip lines 25-28 and the 500 would have no request id.
- Line 25 — how long the request took, in milliseconds.
- Lines 26–27 — puts `X-Request-ID` and `X-Process-Time` on the response. Because `main.py` also lists `X-Request-ID` in CORS's `expose_headers`, the browser's JavaScript may read it.
- Line 28 — one log line per request: id, method, path, status and time.
- Line 29 — returns the response to the next layer outwards (CORS, then the server).

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 11](../docs/11%20fastapi%20middleware%20in%20depth_1.md#2-the-short-way-appmiddlewarehttp) explains `@app.middleware("http")`. In the trace in doc 2 this function is the very first line, and `x-request-id` and `x-process-time` are the last.

---

## 10. `backend/app/core/realtime.py`: who is listening on which channel

### Simple version

When someone opens a wallet, their browser opens a websocket and this class files it under a **channel name** (`wallet:3`, or `user:7` for one person's notification bell). Later the backend says "send this message to everyone on `wallet:3`" and the manager does it.

### Real-life example

A radio station's list of listeners: "wallet 3 channel: four listeners; Ravi's private channel: two tabs". Announcing means calling every listener on that list; a listener who has hung up is struck off, and nobody else notices.

### Real-world use case

Chat apps, live dashboards, collaborative editors and notification bells all need exactly this registry of "which connection belongs to which room". With one server process it is a plain dictionary in memory, as here; with several processes it moves to a shared broker such as Redis.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import logging
 2  
 3  from fastapi import WebSocket
 4  
 5  log = logging.getLogger("shared_wallet")
 6  
 7  
 8  class ConnectionManager:
 9      """ remembers who is listening on which channel: "wallet:3" for a wallet screen, "user:7" for one person's bell """
10  
11      def __init__(self) -> None:
12          self.channels: dict[str, set[WebSocket]] = {}
13  
14      async def connect(self, channel: str, websocket: WebSocket) -> None:
15          """ accepts the socket and adds it to the channel """
16          await websocket.accept()
17          self.channels.setdefault(channel, set()).add(websocket)
18  
19      def disconnect(self, channel: str, websocket: WebSocket) -> None:
20          """ forgets the socket; drops the channel when nobody is left """
21          sockets = self.channels.get(channel, set())
22          sockets.discard(websocket)
23          if not sockets:
24              self.channels.pop(channel, None)
25  
26      async def send(self, channel: str, message: dict) -> None:
27          """ sends one json message to everyone on the channel; a dead socket is dropped, not fatal """
28          for websocket in list(self.channels.get(channel, set())):
29              try:
30                  await websocket.send_json(message)
31              except Exception:
32                  log.info("dropping a closed socket on %s", channel)
33                  self.disconnect(channel, websocket)
34  
35      async def to_wallet(self, wallet_id: int, message: dict) -> None:
36          """ everyone who has this wallet open """
37          await self.send(f"wallet:{wallet_id}", message)
38  
39      async def to_user(self, user_id: int, message: dict) -> None:
40          """ every open tab of one person """
41          await self.send(f"user:{user_id}", message)
42  
43  
44  # one manager for the whole process (fastapi doc 09 section 5)
45  manager = ConnectionManager()
```

**What each line does:**

- Line 1 — `logging` for one message.
- Line 3 — `WebSocket`, the type of one open connection.
- Line 5 — the same `shared_wallet` logger.
- Lines 8–9 — `ConnectionManager` and its docstring, which names the two channel styles.
- Lines 11–12 — `__init__`: `channels` maps a channel name to the **set** of sockets on it. A set cannot hold the same socket twice.
- Lines 14–17 — `connect`: `await websocket.accept()` completes the websocket handshake (until then the browser's connection is not open), then the socket is added to its channel; `setdefault` creates the empty set the first time a channel is used.
- Lines 19–24 — `disconnect`: removes the socket (`discard` does nothing if it is already gone), and when the channel is empty deletes the channel so the dictionary does not fill up with dead rooms.
- Lines 26–33 — `send`: loops over a **copy** of the channel's sockets (`list(...)`, because `disconnect` changes the set while we loop). It sends the message as JSON; if sending fails (the browser went away), it logs one line and disconnects that socket, then carries on with the others: one dead socket never stops a broadcast.
- Lines 35–37 — `to_wallet`: sends to channel `wallet:<id>`: everyone who has this wallet open.
- Lines 39–41 — `to_user`: sends to channel `user:<id>`: every open tab of one person.
- Lines 44–45 — `manager = ConnectionManager()`: the single instance for the whole process. Every file that wants to push a message imports this name, not the class. The comment points to the doc where that lesson came from.

**Who uses this file:** [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background).

### Connecting back

[Doc 09](../docs/09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager) built the first manager. Doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) explains why `BaseService.commit()` calls it only after the save.

---

## 11. `backend/app/core/scheduler.py`: the hourly background job

### Simple version

Two functions. `run_jobs_once` does one pass of the scheduled work: add the recurring bills that are due, then delete notifications that are too old. `scheduler_loop` calls it forever, sleeping between passes.

### Real-life example

The caretaker's rounds: every hour he walks the building, pays the bills due today and sweeps old notices off the board. If one round goes wrong he writes it in the logbook and does the next round anyway.

### Real-world use case

Nearly every product has such timers: nightly reports, expiring sessions, recurring invoices. For a small app, one loop inside the web process is enough; bigger systems use a separate worker or a job queue so the jobs survive restarts and run on many machines.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import asyncio
 2  import logging
 3  from datetime import date
 4  
 5  from app.database import SessionLocal
 6  
 7  log = logging.getLogger("shared_wallet")
 8  
 9  
10  async def run_jobs_once(today: date | None = None) -> dict:
11      """ one pass of the scheduled work: due recurring bills, then old notifications """
12      # imported here because services import core; importing at the top would make a circle
13      from app.services.history import NotificationService
14      from app.services.recurring import RecurringService
15  
16      async with SessionLocal() as db:
17          added = await RecurringService(db).run_due(today or date.today())
18      async with SessionLocal() as db:
19          removed = await NotificationService(db).cleanup()
20      log.info("scheduled jobs: %s recurring expenses added, %s old notifications removed", added, removed)
21      return {"recurring_added": added, "notifications_removed": removed}
22  
23  
24  async def scheduler_loop(interval_seconds: int) -> None:
25      """ runs the jobs at start-up and then every interval; one failure doesn't stop the loop """
26      while True:
27          try:
28              await run_jobs_once()
29          except Exception:
30              log.exception("scheduled jobs failed; trying again next time")
31          await asyncio.sleep(interval_seconds)
```

**What each line does:**

- Lines 1–3 — imports: `asyncio` (for `sleep`), `logging` and `date`.
- Line 5 — `SessionLocal`, the session factory from `database.py`: the scheduler has no request, so it makes its own sessions.
- Line 7 — the shared logger.
- Lines 10–11 — `run_jobs_once` and its docstring. The optional `today` argument lets tests (and you) run it for any date.
- Lines 12–14 — the services are imported **inside** the function, with a comment saying why: `services` already imports `core`, so importing them at the top of this file would create a circle.
- Lines 16–17 — opens one session, runs `RecurringService(db).run_due(...)` (adds every due bill as an expense) and keeps how many were added. `today or date.today()` uses the real date when none is given.
- Lines 18–19 — opens a **second** session for the cleanup, so a failure in one job does not roll back or block the other.
- Line 20 — logs what happened, e.g. "3 recurring expenses added, 12 old notifications removed".
- Line 21 — returns the same numbers as a dictionary (tests check them).
- Lines 24–25 — `scheduler_loop(interval_seconds)`: the endless loop started from `main.py`'s lifespan.
- Line 26 — `while True`: never stops by itself; the lifespan cancels it at shut-down.
- Lines 27–28 — runs one pass.
- Lines 29–30 — if the pass raises **any** exception, log it with its traceback and carry on: a bad day must not stop the loop for ever.
- Line 31 — sleeps for the interval (an hour); `await` lets the web server do other work in the meantime. The first pass happens immediately at start-up, because the sleep comes **after** it.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), [`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), [`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job).

### Connecting back

Doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) shows this in a diagram and explains the lifespan that starts it. The jobs themselves are `RecurringService.run_due` and `NotificationService.cleanup` (part 7).

---
