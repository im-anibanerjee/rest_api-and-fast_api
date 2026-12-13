# 10 — Testing with pytest & pydantic-settings, part 1 of 5: the new files and the folder after doc 10 (FastAPI)

This is doc 10, the last doc before the FastAPI topics give way to a full standalone project. It's also different from every doc before it: instead of adding one more feature to the Accounts API, it goes back over everything docs 04–09 actually built and puts a real `pytest` suite underneath it — plus `pydantic-settings`, which replaces every hardcoded value (`DATABASE_URL`, `SECRET_KEY`, the API key) scattered across `dependencies.py` and `security.py` with one typed, environment-driven source of truth.

Building this for real surfaced two genuine bugs in the test setup itself — not in the app, in the *testing* of the app — both caused by the same underlying thing: async SQLAlchemy, `TestClient`, and pytest each have their own opinion about event loops and shared state, and those opinions don't automatically agree with each other. Both are documented below exactly as they happened, including the first, wrong-looking fix that only made the error message change rather than go away.

This is part 1 of doc 10, which has 5 parts. This part covers what doc 10 adds, the folder after doc 10, every new or changed file in full with line numbers, and the whole suite run ([section 1](#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). **Part 2**, `10 fastapi testing with pytest and pydantic-settings_2.md`: what a test is and what pytest does ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)). **Part 3**, `10 fastapi testing with pytest and pydantic-settings_3.md`: fixtures and `conftest.py` from zero ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)). **Part 4**, `10 fastapi testing with pytest and pydantic-settings_4.md`: one test followed fixture by fixture and SQL by SQL ([section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)). **Part 5**, `10 fastapi testing with pytest and pydantic-settings_5.md`: the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10. Every diagram has a "How to read this diagram" note under it.

**Common questions about this doc, and where each one is answered:**

- Which files does doc 10 add or change, and what does the whole folder look like now (with every file in full)? → [section 1](#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)
- What is a test, what does `assert` do, and what does pytest do when you type `pytest`? → [section 2 (part 2)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)
- How do I read pytest's output — PASSED, FAILED, ERROR, `.` and `F`? → [section 2 (part 2)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)
- What is an environment variable, what is a `.env` file, and which one wins? → [section 3 (part 2)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings), [section 10 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings)
- How does `pydantic-settings` turn text like `"45"` or `"true"` into numbers and booleans, and what happens with a bad value? → [section 3 (part 2)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings), [section 11 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#11-pydantic-settings-validates-and-fails-fast-on-bad-input)
- Why does `conftest.py` set `DATABASE_URL` before importing anything, and what does `setdefault` risk? → [section 4 (part 2)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything), [section 10 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings)
- What are fixtures, `conftest.py`, `yield`, `scope` and `autouse`, and in what order do fixtures run? → [section 5 (part 3)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero), [section 12 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules)
- What is an event loop and a connection pool, and why do the tests need `NullPool`? → [section 6 (part 3)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool), [section 12 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules)
- Why empty the database before every test, and what do `TRUNCATE`, `RESTART IDENTITY` and `CASCADE` do (vs `DELETE`)? → [section 7 (part 3)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade), [section 13 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other)
- What exactly happens, fixture by fixture and SQL by SQL, when one test runs? → [section 8 (part 4)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement), [section 14 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#14-testing-the-real-protected-stateful-flows)
- Why must `app.dependency_overrides` be cleared after each test? → [section 9 (part 4)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test), [section 15 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all)
- How does the in-memory repository test work without the accounts table? → [section 15 (part 5)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all), [section 9 (part 4)](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)

---

## 1. What doc 10 adds, and where it lives: the folder after doc 10

### Simple version

Doc 10 doesn't add a new feature for the bank's customers. It adds two things for **you, the developer**:

- **One place for every setting** — the database address, the secret key, the API key. Before doc 10 these were typed straight into the code in two different files. Now they all live in one new file, `app/config.py`, and each one can be changed from outside the code ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)).
- **Automatic tests** — small Python functions that use the app the way a client would (register, log in, create an account, make a transfer) and check that the answers are right. One command, `pytest`, runs all of them in a few seconds ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)).

The files:

- **New: `app/config.py`** — the `Settings` class and the one shared `settings` object.
- **Changed: `app/dependencies.py`** — reads the database address and the API key from `settings`, and uses `NullPool` when testing ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)).
- **Changed: `app/security.py`** — reads the secret key, the algorithm and the token lifetime from `settings`.
- **New: `pytest.ini`** — three lines that tell pytest where the tests are, and let them import `app` ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)).
- **New: the `tests/` folder** — `conftest.py` (the shared setup, called fixtures — [section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)) and four test files with 10 tests.

### Real-life example

A restaurant kitchen. `config.py` is the one sheet pinned on the wall with the oven temperature, the supplier's phone number and the alarm code — instead of those being written on random recipe cards. The `tests/` folder is the food inspector's checklist: "order a dish → it arrives hot; order something that's sold out → you're told politely". The inspector can come in any time and run the whole checklist in minutes.

### Real-world use case

Every real FastAPI project has both: a settings module (often called `config.py` or `settings.py`) and a `tests/` folder with a `conftest.py`. When you join a team, `pytest` is usually the first command you run, to check that the project works on your machine before you change anything.

### Technical deep dive — proven for real

**1. The folder after doc 10.** The tree, with what's new or changed in doc 10:

```
fast_api/
    pytest.ini                       <- NEW: where the tests are, and how they import app
    alembic.ini, alembic/            <- doc 05, unchanged
    transfer_audit.log               <- created at run time by audit.py (doc 08); the transfer tests create it too
    app/
        __init__.py
        config.py                    <- NEW: Settings + the shared settings object
        main.py                      <- doc 09, unchanged
        models.py                    <- doc 07, unchanged
        dependencies.py              <- changed: settings.database_url, settings.valid_api_key, NullPool when testing
        security.py                  <- changed: settings.secret_key, settings.algorithm, settings.access_token_expire_minutes
        exceptions.py                <- doc 08, unchanged
        middleware.py                <- doc 08, unchanged
        audit.py                     <- doc 08, unchanged
        ws_manager.py                <- doc 09, unchanged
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
            transfers.py             <- doc 09, unchanged
            ws.py                    <- doc 09, unchanged
    tests/                           <- NEW folder
        conftest.py                  <- NEW: env settings + the 4 fixtures every test can use
        test_auth.py                 <- NEW: 3 tests (register, taken username, wrong password)
        test_accounts.py             <- NEW: 4 tests (create, empty list, needs login, 404)
        test_accounts_in_memory.py   <- NEW: 1 test (the doc 06 in-memory repository)
        test_transfers.py            <- NEW: 2 tests (money moves, overdraft refused)
```

A note on where these files come from: the original sections of this doc (now sections [10](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings)–[15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all)) show `config.py` in full, but only pieces of `conftest.py` and of the test files, and they mention a "fully green 10-test run" without showing it. For this expansion, every file was written out in full, matching every piece those sections show, and the whole suite was run for real. One line was added that the original pieces don't have: `app.dependency_overrides.clear()` in the `client` fixture. Without it the suite really does fail ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) shows the failure and why).

**2. Every new or changed file, in full, with line numbers.** The traces in sections [5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)–[9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) point at these line numbers.

*`app/config.py`* (new):

```
 1  from pydantic_settings import BaseSettings, SettingsConfigDict
 2
 3
 4  class Settings(BaseSettings):
 5      model_config = SettingsConfigDict(env_file=".env", extra="ignore")
 6
 7      database_url: str = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"
 8      secret_key: str = "demo-secret-key-do-not-use-in-production"
 9      algorithm: str = "HS256"
10      access_token_expire_minutes: int = 30
11      valid_api_key: str = "topsecret123"
12      testing: bool = False
13
14
15  settings = Settings()
```

What each part does:

- Line 1 — `BaseSettings` is a Pydantic model that fills itself from environment variables; `SettingsConfigDict` holds its options.
- Line 5 — `env_file=".env"`: also read a `.env` file; `extra="ignore"`: skip lines in `.env` that aren't fields here.
- Lines 7–12 — the six settings, each with a type and a default ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings) shows where the real value comes from).
- Line 15 — `settings = Settings()`: the one object everyone imports, built once, the moment this file is first imported ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)).

*`app/dependencies.py`* (changed: lines 8, 10, 17, 18 and 31):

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

What each part does:

- Line 8 — imports `NullPool`, the "keep no connections" pool ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)).
- Line 10 — imports the shared `settings` object.
- Line 17 — `{"poolclass": NullPool}` when `settings.testing` is true, otherwise an empty dict.
- Line 18 — the engine now gets its address from `settings.database_url` (it was the literal `DATABASE_URL = "..."` before doc 10).
- Line 31 — the API key is compared with `settings.valid_api_key` (it was the literal `VALID_API_KEY = "topsecret123"` before).
- Everything else is the same as doc 09.

*`app/security.py`* (changed: lines 6, 30, 33 and 41):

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

What each part does:

- Line 6 — imports `settings`; the three literals `SECRET_KEY`, `ALGORITHM` and `ACCESS_TOKEN_EXPIRE_MINUTES` that used to be at the top of this file are gone.
- Line 30 — the token lifetime comes from `settings.access_token_expire_minutes`.
- Lines 33 and 41 — signing and checking a token use `settings.secret_key` and `settings.algorithm`.

*`pytest.ini`* (new):

```
 1  [pytest]
 2  pythonpath = .
 3  testpaths = tests
```

What each part does:

- Line 1 — `[pytest]`: this file holds pytest's settings. pytest finds it in the folder you run it from.
- Line 2 — `pythonpath = .`: adds the `fast_api` folder to the places Python looks for imports, so `from app.main import app` works inside the tests ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it) shows the error without it).
- Line 3 — `testpaths = tests`: when you type just `pytest`, look in `tests/`.

*`tests/conftest.py`* (new):

```
 1  import os
 2
 3  os.environ.setdefault(
 4      "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo_test"
 5  )
 6  os.environ.setdefault("TESTING", "true")
 7
 8  import asyncio
 9
10  import pytest
11  from fastapi.testclient import TestClient
12  from sqlalchemy import text
13
14  from app.dependencies import engine
15  from app.main import app
16  from app.models import Base
17
18
19  @pytest.fixture(scope="session", autouse=True)
20  def _create_schema():
21      async def _create():
22          async with engine.begin() as conn:
23              await conn.run_sync(Base.metadata.create_all)
24      asyncio.run(_create())
25      yield
26
27
28  @pytest.fixture(autouse=True)
29  def _clean_db():
30      async def _truncate():
31          async with engine.begin() as conn:
32              await conn.execute(text("TRUNCATE accounts, users RESTART IDENTITY CASCADE"))
33      asyncio.run(_truncate())
34      yield
35
36
37  @pytest.fixture
38  def client():
39      with TestClient(app) as c:
40          yield c
41      app.dependency_overrides.clear()
42
43
44  @pytest.fixture
45  def auth_headers(client):
46      client.post("/register", json={"username": "fixtureuser", "password": "fixturepassword1"})
47      r = client.post("/token", data={"username": "fixtureuser", "password": "fixturepassword1"})
48      token = r.json()["access_token"]
49      return {"Authorization": f"Bearer {token}"}
```

What each part does:

- Lines 3–6 — set `DATABASE_URL` to the test database and `TESTING` to `true`, **before** anything from `app` is imported ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything) explains why the order matters, and what `setdefault` means).
- Lines 8–16 — imports. `engine` is the database engine from `dependencies.py`; `app` is the FastAPI app; `Base` holds the table definitions.
- Lines 19–25 — `_create_schema`: creates the tables once for the whole run ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)).
- Lines 28–34 — `_clean_db`: empties both tables before every test ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)).
- Lines 37–41 — `client`: a fresh `TestClient` for each test; line 41 removes any `dependency_overrides` afterwards ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)).
- Lines 44–49 — `auth_headers`: registers and logs in a user, and gives the test a ready `Authorization` header ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)).

*`tests/test_auth.py`* (new):

```
 1  def test_register_then_login_returns_a_token(client):
 2      r = client.post("/register", json={"username": "asha", "password": "ashapassword1"})
 3      assert r.status_code == 201
 4      assert r.json() == {"id": 1, "username": "asha"}
 5
 6      r = client.post("/token", data={"username": "asha", "password": "ashapassword1"})
 7      assert r.status_code == 200
 8      assert r.json()["token_type"] == "bearer"
 9
10
11  def test_register_rejects_a_taken_username(client):
12      client.post("/register", json={"username": "asha", "password": "ashapassword1"})
13      r = client.post("/register", json={"username": "asha", "password": "another1"})
14      assert r.status_code == 400
15      assert r.json() == {"detail": "Username already taken"}
16
17
18  def test_login_with_wrong_password_is_401(client):
19      client.post("/register", json={"username": "asha", "password": "ashapassword1"})
20      r = client.post("/token", data={"username": "asha", "password": "wrongpassword"})
21      assert r.status_code == 401
22      assert r.json() == {"detail": "Incorrect username or password"}
```

What each part does:

- Lines 1–8 — register `asha`, check the answer is `201` with `{"id": 1, "username": "asha"}`, then log in and check a bearer token comes back. `id` is always `1` because `_clean_db` restarts the numbering before every test ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)).
- Lines 11–15 — registering the same username twice gets `400 "Username already taken"`.
- Lines 18–22 — a wrong password gets `401 "Incorrect username or password"`.

*`tests/test_accounts.py`* (new):

```
 1  def test_create_account(client, auth_headers):
 2      r = client.post("/accounts", json={"holder": "Test Account", "balance": 100}, headers=auth_headers)
 3      assert r.status_code == 201
 4      assert r.json() == {"id": 1, "holder": "Test Account", "balance": 100.0}
 5
 6
 7  def test_list_accounts_starts_empty(client):
 8      r = client.get("/accounts")
 9      assert r.json() == []
10
11
12  def test_create_account_requires_login(client):
13      r = client.post("/accounts", json={"holder": "No Token", "balance": 100})
14      assert r.status_code == 401
15      assert r.json() == {"detail": "Not authenticated"}
16
17
18  def test_get_missing_account_is_404(client):
19      r = client.get("/accounts/999")
20      assert r.status_code == 404
21      assert r.json() == {"detail": "Account 999 not found"}
```

What each part does:

- Lines 1–4 — a logged-in user (`auth_headers`) creates an account and gets it back with `id` 1.
- Lines 7–9 — with nothing created, the list is empty (this is the test that caught the leak in [section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other)).
- Lines 12–15 — no `Authorization` header → `401 "Not authenticated"` (doc 07's `OAuth2PasswordBearer` sends that).
- Lines 18–21 — an account that doesn't exist → `404`.

*`tests/test_accounts_in_memory.py`* (new) — exactly the test shown in [section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all):

```
 1  from app.dependencies import get_account_repository
 2  from app.main import app
 3  from app.repositories.in_memory import InMemoryAccountRepository
 4
 5
 6  def test_create_and_list_accounts_with_fake_repository(client):
 7      shared_repo = InMemoryAccountRepository()
 8      app.dependency_overrides[get_account_repository] = lambda: shared_repo
 9
10      client.post("/register", json={"username": "fakerepo", "password": "fakerepopass1"})
11      token = client.post("/token", data={"username": "fakerepo", "password": "fakerepopass1"}).json()["access_token"]
12      headers = {"Authorization": f"Bearer {token}"}
13
14      r = client.post("/accounts", json={"holder": "In-Memory Test", "balance": 42}, headers=headers)
15      assert r.status_code == 201
16
17      r = client.get("/accounts")
18      assert r.json() == [{"id": 1, "holder": "In-Memory Test", "balance": 42.0}]
```

What each part does:

- Lines 1–3 — imports the dependency to replace, the app, and the in-memory repository from doc 06.
- Line 7 — one in-memory repository for the whole test.
- Line 8 — "whenever a route needs `get_account_repository`, give it `shared_repo` instead" ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) shows why this must be undone afterwards).
- Lines 10–18 — register, log in, create an account, list accounts: the account lives only in the Python dict.

*`tests/test_transfers.py`* (new):

```
 1  def _create_account(client, auth_headers, holder, balance):
 2      r = client.post("/accounts", json={"holder": holder, "balance": balance}, headers=auth_headers)
 3      return r.json()["id"]
 4
 5
 6  def test_transfer_moves_money(client, auth_headers):
 7      from_id = _create_account(client, auth_headers, "Sender", 100)
 8      to_id = _create_account(client, auth_headers, "Receiver", 0)
 9
10      r = client.post("/transfers", json={"from_account_id": from_id, "to_account_id": to_id, "amount": 30},
11                       headers={"X-API-Key": "topsecret123"})
12      assert r.status_code == 200
13      assert client.get(f"/accounts/{from_id}").json()["balance"] == 70
14      assert client.get(f"/accounts/{to_id}").json()["balance"] == 30
15
16
17  def test_transfer_rejects_insufficient_funds(client, auth_headers):
18      from_id = _create_account(client, auth_headers, "Poor Account", 10)
19      to_id = _create_account(client, auth_headers, "Rich Account", 0)
20
21      r = client.post("/transfers", json={"from_account_id": from_id, "to_account_id": to_id, "amount": 500},
22                       headers={"X-API-Key": "topsecret123"})
23      assert r.status_code == 422
24      assert r.json()["error"] == "insufficient_funds"
25      assert client.get(f"/accounts/{from_id}").json()["balance"] == 10
```

What each part does:

- Lines 1–3 — `_create_account`: a helper (not a test — its name doesn't start with `test_`) that creates an account and returns its `id`.
- Lines 6–14 — a transfer of 30 from 100 to 0: both balances checked afterwards (70 and 30).
- Lines 17–25 — a transfer of 500 from 10: refused with doc 08's `422 insufficient_funds`, and the balance is still 10.

**3. The whole suite, run for real.**

```
$ pytest -v
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python3.13
rootdir: fast_api
configfile: pytest.ini
plugins: platformdirs-4.13.5, anyio-4.15.1
collecting ... collected 10 items

tests/test_accounts.py::test_create_account PASSED                       [ 10%]
tests/test_accounts.py::test_list_accounts_starts_empty PASSED           [ 20%]
tests/test_accounts.py::test_create_account_requires_login PASSED        [ 30%]
tests/test_accounts.py::test_get_missing_account_is_404 PASSED           [ 40%]
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository PASSED [ 50%]
tests/test_auth.py::test_register_then_login_returns_a_token PASSED      [ 60%]
tests/test_auth.py::test_register_rejects_a_taken_username PASSED        [ 70%]
tests/test_auth.py::test_login_with_wrong_password_is_401 PASSED         [ 80%]
tests/test_transfers.py::test_transfer_moves_money PASSED                [ 90%]
tests/test_transfers.py::test_transfer_rejects_insufficient_funds PASSED [100%]

============================== 10 passed in 5.52s ==============================
```

What it shows:

- `rootdir: fast_api` and `configfile: pytest.ini` — pytest found the project folder and read `pytest.ini`.
- `collected 10 items` — the 10 test functions in the 4 files.
- One line per test, `PASSED`, and at the end `10 passed`.

A note on the default database: `config.py` line 7 (as written in [section 10](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings)) defaults to `fastapi_demo`, the doc 04 database, while docs 06–09 ran against `fastapi_layers`. The tests never use that default (conftest line 3 points them at `fastapi_demo_test`). To run the app itself against the docs 06–09 data, set `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers` in the environment or in `.env` ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings) shows both).

### Connecting back

- **The sheet on the kitchen wall** is `app/config.py` and its one `settings` object; `dependencies.py` and `security.py` now read from it instead of having their own copies.
- **The inspector's checklist** is the `tests/` folder, and **running the checklist** is `pytest -v` above: 10 checks, about 5 seconds.

---

*Continued in part 2, `10 fastapi testing with pytest and pydantic-settings_2.md`: what a test is and what pytest does ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)).*
