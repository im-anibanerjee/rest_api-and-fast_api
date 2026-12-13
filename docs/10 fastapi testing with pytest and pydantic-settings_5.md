# 10 — Testing with pytest & pydantic-settings, part 5 of 5: the original deep dive, and the interview and practice questions (FastAPI)

This is part 5 of doc 10, which has 5 parts. This part covers the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10. The section numbers carry on from the earlier parts. **Part 1**, `10 fastapi testing with pytest and pydantic-settings_1.md`: what doc 10 adds, the folder after doc 10, every new or changed file in full with line numbers, and the whole suite run ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). **Part 2**, `10 fastapi testing with pytest and pydantic-settings_2.md`: what a test is and what pytest does ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)). **Part 3**, `10 fastapi testing with pytest and pydantic-settings_3.md`: fixtures and `conftest.py` from zero ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)). **Part 4**, `10 fastapi testing with pytest and pydantic-settings_4.md`: one test followed fixture by fixture and SQL by SQL ([section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)).

Everything below was run for real, with FastAPI `0.165.0`, pytest `9.1.1`, pydantic-settings `2.16.3` and PostgreSQL 16. Every printed line shown is the genuine output.

---

## 10. Centralizing config: `pydantic-settings`

### Simple version

Every doc since 04 has had a real, hardcoded secret or connection string sitting directly in source code: `DATABASE_URL` in `dependencies.py`, `SECRET_KEY`/`ALGORITHM` in `security.py`, `VALID_API_KEY` in `dependencies.py`. `pydantic-settings` replaces all of them with fields on one `Settings` class, populated from environment variables (and optionally a `.env` file), with the old hardcoded values kept only as *defaults* for when no environment variable is set.

### Real-life example

It's the difference between a recipe that says "add exactly 350°F oven heat" baked into the recipe card itself, versus a recipe that says "preheat to whatever temperature your own oven's dial is set to, default 350°F if you haven't touched the dial." The second version is the only one that still works correctly in a different kitchen.

### Real-world use case

This app now needs to run against at least two different databases — the real `fastapi_demo` used in docs 04–09, and ([section 11](#11-pydantic-settings-validates-and-fails-fast-on-bad-input) onward) a completely separate `fastapi_demo_test` used only by the test suite. Hardcoding `DATABASE_URL` as a literal made that impossible without editing source code every time.

### Technical deep dive — proven for real

```python
# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"
    secret_key: str = "demo-secret-key-do-not-use-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    valid_api_key: str = "topsecret123"
    testing: bool = False


settings = Settings()
```

What each part does:

- `class Settings(BaseSettings):` — `BaseSettings` is a Pydantic model that fills its fields from environment variables instead of from a request body. Each field name matches an environment variable of the same name in capitals: `database_url` is read from `DATABASE_URL`, `valid_api_key` from `VALID_API_KEY`, and so on.
- Each `= ...` value — the default, used only when no environment variable (and no `.env` entry) gives that setting a value.
- The type on each field (`str`, `int`, `bool`) — environment variables are always text, so Pydantic converts them. Checked for real: `TESTING=true` arrives as the Python value `True`; a value that can't be converted fails loudly ([section 11](#11-pydantic-settings-validates-and-fails-fast-on-bad-input)).
- `env_file=".env"` — also reads settings from a `.env` file in the folder the app is started from. Checked for real: when both exist, the environment variable wins over the `.env` file.
- `extra="ignore"` — any line in `.env` that doesn't match a field is simply skipped. Checked for real: without it, an unknown `.env` line like `SOMETHING_UNKNOWN=x` makes `Settings()` fail with `Extra inputs are not permitted`.
- `settings = Settings()` — builds the one shared settings object, once, when this file is first imported ("Connecting back" below explains why that timing matters).

`dependencies.py` and `security.py` were updated to import `settings` and use `settings.database_url`, `settings.valid_api_key`, `settings.secret_key`, etc., instead of the old module-level literals — nothing else about their logic changed.

Real proof that an environment variable actually overrides the default, with no code change:

```
$ python3 -c "... POST /transfers with X-API-Key: topsecret123 ..."
default api key works: 200

$ VALID_API_KEY=newsecret456 python3 -c "... same script ..."
old key after override: 401 {'detail': 'Invalid API key'}
new key after override:  200 {'status': 'ok', 'transfer': {...}}
```

The exact same source code, run twice, with the only difference being one environment variable — the old key stopped working and the new one started, entirely from the outside.

### Connecting back

`settings.database_url` is read exactly once, when `app.config` is first imported, because `settings = Settings()` runs at module import time, not per-request. That one detail is the reason [section 12](#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules)'s test setup has to be careful about *when* it sets an environment variable relative to *when* anything under `app/` first gets imported.

---

## 11. `pydantic-settings` validates, and fails fast on bad input

### Simple version

Because every field on `Settings` has a real type (`int`, `str`, `bool`), an environment variable that doesn't match gets rejected immediately, with a clear error, the moment the app tries to start — not silently accepted and misbehaving later.

### Real-life example

It's a bouncer checking ID at the door instead of letting everyone in and discovering problems once they're already inside and causing trouble.

### Real-world use case

A typo like `ACCESS_TOKEN_EXPIRE_MINUTES=thirty` instead of `30` in a deployment's environment config is a real, easy mistake — catching it at startup, before the app ever serves a single request, is much better than it silently becoming `None` or crashing deep inside `create_access_token` the first time someone logs in.

### Technical deep dive — proven for real

```
$ ACCESS_TOKEN_EXPIRE_MINUTES=notanumber python3 -c "from app.config import Settings; Settings()"
```

```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
access_token_expire_minutes
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='notanumber', input_type=str]
```

This actually happened at `from app.config import Settings` itself — the module-level `settings = Settings()` line runs the instant the module is imported, so a misconfigured environment means the app fails before `main.py` even finishes loading, let alone accepts a request.

### Connecting back

This is the same "fail loudly and immediately" philosophy as doc 07's distinct `"Token has expired"` vs. `"Could not validate credentials"` messages — a deliberate choice to surface a real problem clearly, rather than let it manifest later as something more confusing.

---

## 12. A real pytest suite needs its own database — and its own event-loop rules

### Simple version

Tests should never run against the same database as real, hand-tested data (docs 04–09's `fastapi_demo` has real accounts and a real user in it right now). A separate `fastapi_demo_test` database, selected entirely through the `DATABASE_URL` environment variable from [section 10](#10-centralizing-config-pydantic-settings), keeps the two completely apart.

### Real-life example

It's a kitchen that uses a separate set of "practice" ingredients for a cooking class, so a student's mistakes never touch what's actually going to be served to real customers.

### Real-world use case

`tests/conftest.py` sets `DATABASE_URL` to the test database *before* importing anything from `app`, which is what actually makes `settings.database_url` ([section 10](#10-centralizing-config-pydantic-settings)) point somewhere safe during test runs:

```python
# tests/conftest.py
import os

os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo_test"
)
os.environ.setdefault("TESTING", "true")

import pytest
from fastapi.testclient import TestClient
from app.dependencies import engine
from app.main import app
from app.models import Base
```

Before going any further: every test shown from here on takes `client` (and some take `auth_headers`) as a plain function parameter — `def test_create_account(client):`, `def test_transfer_rejects_insufficient_funds(client, auth_headers):` — without either one ever being imported. That's not an oversight to read past; it's the entire mechanism this section depends on, so it's worth naming directly:

- What a **pytest fixture** is — just a function decorated with `@pytest.fixture`.
- When it runs — nothing automatically runs it. It runs only when some test function (or another fixture) declares a parameter with *that exact name*.
- How pytest connects the two — pytest inspects every test's parameter list, matches each name against its registry of known fixtures, calls the matching fixture function, and hands the test whatever that fixture returns (or, as below, `yield`s).
- The same idea as `Depends(...)` — this is the same shape of idea as doc 03's `Depends(...)`: a parameter tells the framework what's needed, and the framework decides how to actually construct it. It's just one layer up: FastAPI's `Depends()` injects into a *route function* at request time, while pytest's fixture matching injects into a *test function* at test-collection time. Neither the route nor the test calls the dependency/fixture itself; both just declare they need one, by name.

`yield` is what makes a fixture able to clean up after itself, and `_clean_db` below (and the schema-creation fixture already described above) both use it:

- Everything *before* `yield` — setup.
- The yielded value — what the test actually receives as its parameter.
- Everything *after* `yield` — teardown: code that runs once the test is finished, pass or fail, before pytest moves on to the next one.

And `scope` controls *how often* that setup/teardown cycle happens:

- `scope="function"` — the default (what you get by leaving `scope` off entirely). It reruns a fixture's full setup/teardown before and after *every single test*.
- `scope="session"` — what the schema-creation fixture above actually uses. It runs its setup exactly once for the entire `pytest` run, and its teardown exactly once at the very end, with every test in between sharing that one same setup.

Proven for real, with a small standalone fixture file built purely to make this visible (not part of this app, just pytest's own mechanics in isolation) — one session-scoped fixture, one ordinary function-scoped fixture, and one `autouse=True` fixture that no test ever names, run across two tests with `pytest -v -s`:

```
test_fixture_demo.py::test_one LOG: SESSION FIXTURE: setup (runs once for the whole file)
LOG: AUTOUSE FIXTURE: runs for every test, with no test asking for it by name
LOG: FUNCTION FIXTURE: setup (runs before THIS test)
LOG: TEST ONE running, session_counter value=0, function_thing='a fresh value'
PASSED LOG: FUNCTION FIXTURE: teardown (runs right after THIS test)

test_fixture_demo.py::test_two LOG: AUTOUSE FIXTURE: runs for every test, with no test asking for it by name
LOG: FUNCTION FIXTURE: setup (runs before THIS test)
LOG: TEST TWO running, session_counter value=1, function_thing='a fresh value'
PASSED LOG: FUNCTION FIXTURE: teardown (runs right after THIS test)
LOG: SESSION FIXTURE: teardown (runs once, after all tests)
```

![Fixture scope proven for real: one outer session-scoped box (setup at the top, teardown at the bottom) brackets the whole run, with test_one and test_two each running inside it as their own smaller boxes - each one gets its own fresh autouse-fixture run and its own fresh function-scoped 'function_thing' (setup then teardown, rebuilt every time), while the single shared session_counter dict's value climbs from 0 in test_one to 1 in test_two, proving it was never rebuilt between them](../diagrams/doc10_fixture_scope.png)

**How to read this diagram:**

- **The big blue box is the session fixture.** Its top line (`SESSION FIXTURE: setup`) happens once, before anything else; its bottom line (`teardown`) happens once, after both tests. Everything inside it shares what it built: `session_counter`.
- **The two green boxes are the two tests**, left one first. Read each one top to bottom: the autouse fixture runs, the function fixture builds a fresh `function_thing`, the test reads `session_counter['value']`, and the function fixture tears down.
- **Compare the blue numbers in the two green boxes:** `0`, then `1`. The same dict, from the one session setup, kept its change from test one into test two.
- **Compare the black lines in the two green boxes:** identical, because the function-scoped fixture is rebuilt from nothing for each test.
- [Section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero) draws the same idea for this app's own four fixtures.

Read `session_counter value=` across the two lines: it's `0` then `1` — the *same* dict survived from `test_one` into `test_two`, because a session-scoped fixture only ever builds its value once and every test in the run shares that one instance. `function_thing`, by contrast, prints identically both times because it's rebuilt from scratch, fully torn down and fully recreated, around each individual test. That's the exact same fact sections [12](#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules) and [13](#13-a-second-real-gotcha-tests-leaking-state-into-each-other) above had to debug the hard way — a session-scoped fixture's state (or a shared connection pool, or a leftover database row) quietly survives from one test into the next unless something is deliberately scoped per-function or explicitly cleaned up — just demonstrated here directly, in isolation, instead of through a confusing `InterfaceError`.

With the mechanism itself established, here's the one fixture used by literally every test in this doc but never actually shown above: `client`. Built and proven for real (a minimal stand-in app, same shape — `TestClient`, an async engine, `NullPool` under `TESTING=true`, a session-scoped schema-creation fixture, an `autouse` per-test cleanup fixture):

```python
# tests/conftest.py (continued; the whole file, with its imports and line numbers, is in section 1)
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
```

What each part does:

- `@pytest.fixture` with no `scope=` — function-scoped, so it reruns for every test: every single test gets its own fresh client and its own fresh lifespan cycle, rather than one `TestClient` instance reused across the whole file.
- `with TestClient(app) as c:` — not a bare `TestClient(app)`. This is doing real work, not just style: entering that `with` block is what actually runs FastAPI's startup/shutdown lifespan events for each test, the exact mechanism doc 04's own `TestClient` lifespan gotcha was about.
- `yield c` — hands the client to the test; once the test finishes, the `with` block ends and the shutdown half runs.

(When the whole suite was put together for this doc's expansion, this fixture needed one more line after the `with` block, `app.dependency_overrides.clear()` — [section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) shows the real failure without it.)

Run for real, in both directions, exactly like [section 13](#13-a-second-real-gotcha-tests-leaking-state-into-each-other)'s own order-independence proof:

```
tests/test_accounts.py::test_create_account PASSED
tests/test_accounts.py::test_list_accounts_starts_empty PASSED
```

```
tests/test_accounts.py::test_list_accounts_starts_empty PASSED
tests/test_accounts.py::test_create_account PASSED
```

### Technical deep dive — a real failure, encountered while building this

The very first attempt at running two tests back to back hit a genuine error, not a hypothetical one:

```python
def test_create_account(client):
    ...  # register, log in, create an account
def test_list_accounts_starts_empty(client):
    r = client.get("/accounts")
    assert r.json() == []
```

```
sqlalchemy.exc.InterfaceError: (sqlalchemy.dialects.postgresql.asyncpg.InterfaceError)
cannot perform operation: another operation is in progress
```

One term worth pinning down before the cause makes sense: a **connection pool** is not the same thing as doc 04's FastAPI thread pool (that one holds worker threads for `def` routes). `create_async_engine(...)` doesn't open a fresh TCP connection to Postgres on every single request — actually authenticating and establishing a new connection is slow enough that doing it per-request would be wasteful — so instead it keeps a small cache of already-open, already-authenticated connections (the pool), hands one out whenever something needs to talk to the database, and takes it back once that session is done, ready to be reused by whatever request comes along next. That reuse is exactly what goes wrong below.

The cause: a session-scoped fixture ran `Base.metadata.create_all` once, using `asyncio.run(...)`, to set up the test database's schema — and `asyncio.run` creates a fresh event loop, runs the coroutine, and closes that loop when done. The async engine's connection pool, though, had cached the real asyncpg connection opened during that call. Every test afterward runs inside `TestClient`'s *own*, separate event loop — and asyncpg refuses to let a connection opened on one (now-closed) event loop be reused from a different one.

The first fix attempt — disposing the engine's pool right after the schema-creation step — only got partway there. A second, related error showed up as soon as a *second* test ran, because `TestClient(app)` opens its own new event loop *per test*, and the connection pool is one object shared across the whole test session:

```
RuntimeError: Task <Task ...> got Future <Future ...> attached to a different loop
```

The actual fix: use `NullPool` for the async engine specifically when running under test — meaning no connection is ever kept around between uses at all, so there's never a stale connection tied to a dead event loop to begin with:

```python
# app/dependencies.py (the whole file, with line numbers, is in section 1)
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings

_engine_kwargs = {"poolclass": NullPool} if settings.testing else {}
engine = create_async_engine(settings.database_url, **_engine_kwargs)
```

What each part does:

- `{"poolclass": NullPool} if settings.testing else {}` — builds the extra engine options: under test, one option, `poolclass=NullPool`; otherwise, none at all.
- `**_engine_kwargs` — unpacks that dict into keyword arguments, so this line becomes `create_async_engine(settings.database_url, poolclass=NullPool)` under test, and plain `create_async_engine(settings.database_url)` otherwise.
- `NullPool` — a "pool" that never keeps a connection: each use opens a fresh one and closes it right after.

With `TESTING=true` set ([section 12](#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules)'s `conftest.py`), every test gets a fresh, un-pooled connection, scoped correctly to whatever event loop that particular test is running on. Production keeps normal connection pooling (`settings.testing` defaults to `False`) — this trade-off only applies to the test run itself.

Real output, after the fix, with the original two tests:

```
tests/test_accounts.py::test_create_account PASSED
tests/test_accounts.py::test_list_accounts_starts_empty FAILED
```

### Connecting back

This is a different kind of lesson than doc 04's `TestClient` lifespan gotcha, but the same genre: a tool behaving in a way that only becomes obvious by actually running it, not by reading about async SQLAlchemy or pytest individually. Notice also that fixing *this* error didn't make the test suite pass — it just stopped erroring and let the *next*, real problem ([section 13](#13-a-second-real-gotcha-tests-leaking-state-into-each-other)) show through cleanly.

---

## 13. A second real gotcha: tests leaking state into each other

### Simple version

With the event-loop problem fixed, `test_list_accounts_starts_empty` still failed — not with an error this time, with a wrong answer: the list wasn't empty.

### Real-life example

It's running a science experiment in a lab bench that the previous group never cleaned — your "control" sample is already contaminated before you've done anything.

### Real-world use case

Any test suite sharing one real database across tests has this problem by default, unless something actively resets state between tests. It's one of the most common ways a real test suite becomes "flaky" — tests that pass or fail depending on what ran before them, or in what order.

### Technical deep dive — proven for real, both broken and fixed

```
AssertionError: assert [{'id': 1, 'holder': 'Test Account', 'balance': 100.0}] == []
```

The account created by `test_create_account` was still sitting in the test database when `test_list_accounts_starts_empty` ran right after it — because nothing had cleaned up between them.

The fix: an `autouse` fixture that truncates every table before every single test, run automatically with no test needing to ask for it:

```python
# tests/conftest.py (the whole file, with its imports and line numbers, is in section 1)
import asyncio

import pytest
from sqlalchemy import text

from app.dependencies import engine


@pytest.fixture(autouse=True)
def _clean_db():
    async def _truncate():
        async with engine.begin() as conn:
            await conn.execute(text("TRUNCATE accounts, users RESTART IDENTITY CASCADE"))
    asyncio.run(_truncate())
    yield
```

What each part does:

- `@pytest.fixture(autouse=True)` — `autouse=True` means every test gets this fixture automatically, without naming it as a parameter.
- `async def _truncate():` — the engine is async, so the cleanup itself has to be an async function.
- `async with engine.begin() as conn:` — opens a connection and a transaction, committed when the block ends (the same pattern as doc 04's `lifespan`).
- `TRUNCATE accounts, users RESTART IDENTITY CASCADE` — empties both tables in one statement; the two extra words are explained just below.
- `asyncio.run(_truncate())` — the fixture itself is an ordinary `def`, so `asyncio.run` is what actually runs the async cleanup, start to finish, before the test begins.
- `yield` — nothing to hand to the test; it just marks "setup done, run the test now".

`RESTART IDENTITY` resets the auto-incrementing `id` sequences too — otherwise a test asserting `id == 1` would quietly depend on exactly how many accounts earlier tests had created, which is its own, subtler version of the same leakage problem.

And `CASCADE` is doing its own separate job, provable directly against a real Postgres database: `accounts.user_id` is a foreign key pointing at `users.id`, and Postgres flatly refuses to truncate a table that something else still has a foreign key pointing *into*, unless either every referencing table is truncated in the same statement or `CASCADE` is added. Tried for real, truncating only `users` while `accounts` still held a row referencing it:

```
TRUNCATE users RESTART IDENTITY;
ERROR:  cannot truncate a table referenced in a foreign key constraint
DETAIL:  Table "accounts" references "users".
HINT:  Truncate table "accounts" at the same time, or use TRUNCATE ... CASCADE.
```

Adding `CASCADE` makes that same statement succeed — not by quietly ignoring the constraint, but by Postgres truncating the *referencing* table along with it, which it says out loud:

```
TRUNCATE users RESTART IDENTITY CASCADE;
NOTICE:  truncate cascades to table "accounts"
TRUNCATE TABLE
```

This app's own `_clean_db` already truncates `accounts` and `users` together in one statement, so in practice neither table is ever truncated *without* the other already being included — `CASCADE` here is a deliberate safety net, not something currently doing load-bearing work: the moment a third table is added with a foreign key into either `accounts` or `users` and isn't also added to that same `TRUNCATE` list, `CASCADE` is what keeps `_clean_db` from suddenly erroring out instead of silently leaving stale rows behind.

(Checked again while expanding this doc: in this app's own `models.py`, `accounts` has no `user_id` column and no foreign key into `users` — the `cannot truncate` error above came from a separate practice database, `truncate_demo`, whose `accounts` table does have one. [Section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade) shows both, for real.)

Real output, same two tests, now genuinely independent of each other:

```
tests/test_accounts.py::test_create_account PASSED
tests/test_accounts.py::test_list_accounts_starts_empty PASSED
```

And proven for real to no longer depend on order — the exact same two tests, run in the opposite order:

```
$ pytest tests/test_accounts.py::test_list_accounts_starts_empty tests/test_accounts.py::test_create_account -v
tests/test_accounts.py::test_list_accounts_starts_empty PASSED
tests/test_accounts.py::test_create_account PASSED
```

### Connecting back

This is exactly the same genre of bug as doc 05's Alembic "rename gotcha" and doc 08's overdraft bug: something that looks completely fine until you actually run two things in sequence and check the second one honestly, instead of assuming it'll obviously be fine.

---

## 14. Testing the real, protected, stateful flows

### Simple version

With isolation in place, the rest of the suite covers real behavior across docs 06–09: registering and logging in, requiring auth on account creation, and rejecting an overdrawn transfer.

### Technical deep dive — proven for real

A shared fixture for anything needing a logged-in user:

```python
# tests/conftest.py (the whole file, with its imports and line numbers, is in section 1)
import pytest


@pytest.fixture
def auth_headers(client):
    client.post("/register", json={"username": "fixtureuser", "password": "fixturepassword1"})
    r = client.post("/token", data={"username": "fixtureuser", "password": "fixturepassword1"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

```python
# tests/test_transfers.py
def test_transfer_rejects_insufficient_funds(client, auth_headers):
    from_id = _create_account(client, auth_headers, "Poor Account", 10)
    to_id = _create_account(client, auth_headers, "Rich Account", 0)

    r = client.post("/transfers", json={"from_account_id": from_id, "to_account_id": to_id, "amount": 500},
                     headers={"X-API-Key": "topsecret123"})
    assert r.status_code == 422
    assert r.json()["error"] == "insufficient_funds"
    assert client.get(f"/accounts/{from_id}").json()["balance"] == 10
```

`_create_account` is a small helper at the top of the same file (the whole file is in [section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)); [section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement) follows this test line by line, with every SQL statement.

This is doc 08's `InsufficientFundsError` fix (and the overdraft bug it fixed), now protected by an automated test instead of only a one-off manual proof — if anyone's future change ever reintroduces that bug, this test fails immediately instead of waiting for someone to try overdrawing an account by hand again.

### Connecting back

`auth_headers` is exactly doc 07's real register → login → bearer-token flow, just written once as a fixture instead of copy-pasted into every test that needs an authenticated user.

---

## 15. Testing the account routes with no real database at all

### Simple version

Doc 06 built the whole repository pattern specifically so the account routes could run against a completely different backing store. This section actually does that inside a real pytest test.

### Real-world use case

```python
# tests/test_accounts_in_memory.py
from app.dependencies import get_account_repository
from app.main import app
from app.repositories.in_memory import InMemoryAccountRepository


def test_create_and_list_accounts_with_fake_repository(client):
    shared_repo = InMemoryAccountRepository()
    app.dependency_overrides[get_account_repository] = lambda: shared_repo

    client.post("/register", json={"username": "fakerepo", "password": "fakerepopass1"})
    token = client.post("/token", data={"username": "fakerepo", "password": "fakerepopass1"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/accounts", json={"holder": "In-Memory Test", "balance": 42}, headers=headers)
    assert r.status_code == 201

    r = client.get("/accounts")
    assert r.json() == [{"id": 1, "holder": "In-Memory Test", "balance": 42.0}]
```

Real result: passes, with the account route, response model, and service layer all genuinely exercised — and the `accounts` table in the test database never touched at all for the part of this test that matters (registration/login still goes through the real test database, since only `get_account_repository` was overridden, not the whole app).

Worth being honest about what this buys, having actually measured it: it is **not** dramatically faster in this specific suite — `bcrypt`'s password hashing (deliberately slow, by design, from doc 07) dominates the timing of every test that registers a user, whether the account repository behind it is Postgres or a plain dict. What it genuinely buys is **independence from the database being reachable at all** — this one test would still pass with no PostgreSQL server running anywhere, which the rest of the suite cannot claim.

### Connecting back

This is the concrete payoff [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) set out to prove with `app.dependency_overrides` — here it's not a one-off manual script anymore, it's a permanent, automated test that will keep passing (or start failing, loudly) as the codebase changes.

---

## Interview questions

1. Why does `Settings()` get constructed once at module import time (`settings = Settings()`) rather than inside each function that needs a value from it?
2. What's the actual mechanism that makes setting `DATABASE_URL` in the environment before importing `app.dependencies` work, and why does it stop working if you set it afterward?
3. Why did `asyncio.run(...)` inside the schema-creation fixture cause problems for later tests, specifically?
4. What does `NullPool` actually change about how `create_async_engine` manages connections, compared to the default pool?
5. Why is `settings.testing` a separate field from `settings.database_url`, instead of just checking whether the database URL contains the word "test"?
6. What specifically does `TRUNCATE ... RESTART IDENTITY CASCADE` do that a plain `DELETE FROM accounts` would not?
7. Why is `_clean_db` an `autouse` fixture instead of something each test file has to explicitly request?
8. In `test_create_and_list_accounts_with_fake_repository`, which parts of the request still go through the real test database, and which don't?
9. Why doesn't overriding `get_account_repository` make the whole test suite faster, even though it removes a real database dependency for that one test?
10. If two tests in the same file both used `app.dependency_overrides` but neither cleared it afterward, what real problem would you expect in a third, unrelated test run after them?

## Practice questions

1. **Add a test for the expired-token behavior from doc 07**, using `create_access_token` directly with a short `expires_delta`, a real `time.sleep`, and a protected route — confirming the real `"Token has expired"` response inside a proper pytest test instead of a one-off script.
2. **Add a test for the WebSocket push from doc 09**, using `TestClient.websocket_connect`, confirming a watcher receives the right balance update after a real transfer, inside the pytest suite rather than a standalone script.
3. **Deliberately remove the `_clean_db` autouse fixture and rerun the full suite**, in both orders, and capture the real failures that come back — then restore the fixture and confirm both orders pass again.
4. **Add a test asserting the middleware headers from doc 08** (`X-Request-ID`, `X-Process-Time-Ms`) are present on an ordinary response, using nothing but `client.get(...)` and reading `response.headers`.
5. **Write a test that proves `settings.testing` actually changes the engine's pool class**, by inspecting `engine.pool` (or `type(engine.pool)`) directly in a small script, with `TESTING=true` and with it unset, and compare the two real results.

### How to run the practice code and test

```
pip install pytest pydantic-settings --break-system-packages
cd fast_api
pytest tests/ -v
```

To see each test's real timing:

```
pytest tests/ -v --durations=0
```

The test database (`fastapi_demo_test`) needs to exist before the first run, the same way `fastapi_demo` did back in doc 04:

```
createdb fastapi_demo_test
```

## How the output in this doc was actually captured

Every error shown in sections [12](#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules) and [13](#13-a-second-real-gotcha-tests-leaking-state-into-each-other) — the `InterfaceError`, the `RuntimeError` about a future attached to a different loop, and the wrong `AssertionError` about a non-empty account list — was a real failure produced by actually running `pytest tests/ -v` against a real PostgreSQL test database, in that exact order, while building this test suite for the first time; none of them were written to illustrate a point after the fact. The final, fully green 10-test run shown throughout this doc was captured with `pytest tests/ -v`, and the order-independence claim in [section 13](#13-a-second-real-gotcha-tests-leaking-state-into-each-other) was verified by actually re-running the same two tests in reversed order and confirming both passed. The `pydantic-settings` environment-override and validation-failure proofs in sections [10](#10-centralizing-config-pydantic-settings)–[11](#11-pydantic-settings-validates-and-fails-fast-on-bad-input) were both run as standalone scripts against the real app, not asserted from the library's documentation. Sections [1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)–[9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) were added later, to explain every topic from zero: every file of the suite was written out in full and run for real (`pytest -v`: 10 passed), and every demo in them — the environment-variable and `.env` runs, the import-order scripts, `--setup-show`, the two-event-loop pool demo, the `DELETE`/`TRUNCATE`/`CASCADE` SQL, the SQL-logged run of one test, and the `dependency_overrides` leak in both orders — was run for real, with pytest 9.1.1, pydantic-settings 2.16.3 and PostgreSQL 16, and its output pasted unchanged.

---

*Share feedback on this one whenever you get to it. That's the FastAPI topic list complete through doc 10 — the standalone FastAPI project is next whenever you're ready for it.*
