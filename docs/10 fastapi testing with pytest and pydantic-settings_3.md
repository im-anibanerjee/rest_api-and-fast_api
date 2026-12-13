# 10 — Testing with pytest & pydantic-settings, part 3 of 5: fixtures, event loops, and a clean database (FastAPI)

This is part 3 of doc 10, which has 5 parts. This part covers fixtures and `conftest.py` from zero ([section 5](#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)). The section numbers carry on from the earlier parts. **Part 1**, `10 fastapi testing with pytest and pydantic-settings_1.md`: what doc 10 adds, the folder after doc 10, every new or changed file in full with line numbers, and the whole suite run ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). **Part 2**, `10 fastapi testing with pytest and pydantic-settings_2.md`: what a test is and what pytest does ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)). **Part 4**, `10 fastapi testing with pytest and pydantic-settings_4.md`: one test followed fixture by fixture and SQL by SQL ([section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)). **Part 5**, `10 fastapi testing with pytest and pydantic-settings_5.md`: the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10.

Everything below was run for real, with FastAPI `0.165.0`, pytest `9.1.1`, pydantic-settings `2.16.3` and PostgreSQL 16. Every printed line shown is the genuine output.

---

## 5. Fixtures and `conftest.py`, from zero

### Simple version

Most tests need the same things prepared before they start: a client to send requests with, an empty database, a logged-in user. Writing that preparation inside every test would mean copying the same lines ten times.

**A fixture** is a function that prepares one of those things. You mark it with `@pytest.fixture`. A test asks for it simply by having a **parameter with the same name**: `def test_create_account(client, auth_headers):` asks for the `client` fixture and the `auth_headers` fixture. pytest sees those names, runs the matching fixtures first, and passes in what they give back. The test never imports them or calls them.

**`conftest.py`** is a file with a special name. pytest loads it on its own, before the tests, and every fixture in it can be used by every test in that folder, with no import. That's why `client` appears in every test file but is never imported.

Three more words:

- **`yield`** — a fixture can stop in the middle with `yield value`. The code before `yield` is the **setup**, `value` is what the test receives, and the code after `yield` is the **teardown**: it runs when the test has finished, whether it passed or failed.
- **`scope`** — how often a fixture is rebuilt. The default, `"function"`, means fresh for every test. `scope="session"` means once for the whole `pytest` run, shared by all tests.
- **`autouse=True`** — the fixture runs for every test even though no test asks for it by name. Used for things every test needs but none needs to *use*, like emptying the database.

And fixtures can ask for other fixtures, the same way: `def auth_headers(client):` gets the same `client` the test gets.

### Real-life example

A hotel room being prepared for a guest. The guest (the test) only says what they want on the booking form: "a room, with breakfast" (the parameter names). The hotel staff (pytest) prepares it: the cleaner empties the room first (`_clean_db`, done for every guest without being asked — autouse), then the room is unlocked (`client`), then the welcome pack is put on the bed (`auth_headers`, which needs an unlocked room first). After the guest leaves, the staff undo it in reverse order: take the pack, lock the room. The building's water supply (`_create_schema`) is switched on once when the hotel opens, not per guest — that's session scope.

### Real-world use case

Every real pytest suite is built from fixtures in `conftest.py`: a test client, a test database session, a logged-in user, an admin user, fake external services. When a new test needs a logged-in user, it adds `auth_headers` to its parameters — one word — instead of six lines of setup. In interviews, "what is a fixture, what is scope, what does `yield` do in a fixture" is a classic pytest question.

### Technical deep dive — proven for real

**1. The four fixtures in this app's `conftest.py`** (full file with line numbers in [section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)):

| Fixture | Lines | Scope | Autouse | What the test receives | Setup (before `yield`) | Teardown (after `yield`) |
| --- | --- | --- | --- | --- | --- | --- |
| `_create_schema` | 19–25 | session | yes | nothing | creates the tables (once) | nothing |
| `_clean_db` | 28–34 | function | yes | nothing | `TRUNCATE accounts, users ...` | nothing |
| `client` | 37–41 | function | no | a `TestClient` | `with TestClient(app) as c:` (runs the app's startup) | the `with` block ends (the app's shutdown), then `dependency_overrides.clear()` |
| `auth_headers` | 44–49 | function | no | `{"Authorization": "Bearer ..."}` | registers `fixtureuser`, logs in | nothing (it uses `return`, not `yield`) |

The two that start with `_` are named that way because no test is meant to ask for them by name: `autouse=True` runs them anyway.

**2. Watching pytest build them.** `--setup-show` makes pytest print every fixture setup and teardown around the test. One test, the overdraft test from `test_transfers.py`:

```
$ pytest tests/test_transfers.py::test_transfer_rejects_insufficient_funds --setup-show

tests/test_transfers.py 
SETUP    S _create_schema
        SETUP    F _clean_db
        SETUP    F client
        SETUP    F auth_headers (fixtures used: client)
        tests/test_transfers.py::test_transfer_rejects_insufficient_funds (fixtures used: _clean_db, _create_schema, auth_headers, client) .
        TEARDOWN F auth_headers
        TEARDOWN F client
        TEARDOWN F _clean_db
TEARDOWN S _create_schema

============================== 1 passed in 0.81s ===============================
```

Reading it:

- `SETUP    S _create_schema` — `S` = session scope. Built first, because it's the widest.
- `SETUP    F _clean_db` — `F` = function scope. Autouse, so it's there even though the test didn't ask for it.
- `SETUP    F client`, then `SETUP    F auth_headers (fixtures used: client)` — `auth_headers` needs `client`, so `client` is built first and handed to it.
- The test line lists every fixture it got: `(fixtures used: _clean_db, _create_schema, auth_headers, client)`, and the `.` = passed.
- Then `TEARDOWN` in **exactly the reverse order**: `auth_headers`, `client`, `_clean_db`, and `_create_schema` last of all.

![The fixtures around test_transfer_rejects_insufficient_funds, from pytest --setup-show, drawn as boxes inside boxes: the outermost grey box is _create_schema (scope session, autouse, once for the whole run); inside it the amber box _clean_db (scope function, autouse, TRUNCATE before every test); inside that the blue box client (scope function, with TestClient(app) as c: yield c); inside that the purple box auth_headers(client) (register + /token -> Bearer header); and in the middle the green box where the test function runs: 2 accounts created, transfer 500 from 10, 422, balance still 10; setup goes from the outside in (S _create_schema, F _clean_db, F client, F auth_headers) and teardown comes back out in reverse](../diagrams/doc10_fixture_chain.png)

**How to read this diagram:**

- **Boxes inside boxes.** Each coloured box is one fixture; the green box in the middle is the test itself. A box *contains* everything that happens while it's set up.
- **Setup = walking in from the outside.** The outermost box (grey, `_create_schema`) is set up first, then amber `_clean_db`, then blue `client`, then purple `auth_headers`, and only then does the test run in the middle. This is the order of the `SETUP` lines above.
- **Teardown = walking back out.** When the test is done, the boxes close from the inside out: purple first, grey last. This is the order of the `TEARDOWN` lines.
- **The words in each box's top line** tell you its scope. The grey box says "once for the whole run": with 10 tests, the grey box would be drawn once around all 10, while the other three boxes would be drawn again, fresh, around every single test.
- **The purple box sitting inside the blue one** is "`auth_headers` uses `client`": it can only be built once `client` exists.

**3. How `auth_headers` builds a logged-in user.** Lines 44–49 of `conftest.py`:

```python
# tests/conftest.py (lines 44-49)
@pytest.fixture
def auth_headers(client):
    client.post("/register", json={"username": "fixtureuser", "password": "fixturepassword1"})
    r = client.post("/token", data={"username": "fixtureuser", "password": "fixturepassword1"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

What each part does:

- `def auth_headers(client):` — asks for the `client` fixture, the same object the test will get.
- `client.post("/register", json=...)` — doc 07's register route; `json=` sends a JSON body.
- `client.post("/token", data=...)` — doc 07's login route; `data=` sends a form, because `/token` reads `OAuth2PasswordRequestForm` (a form, not JSON).
- `r.json()["access_token"]` — the token from the answer.
- `return {"Authorization": f"Bearer {token}"}` — the header [doc 07 section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels) showed; a test passes it as `headers=auth_headers`. Because `_clean_db` empties the `users` table before every test, registering `fixtureuser` again in the next test never clashes.

### Connecting back

- **The booking form** is the test's parameter list; **the staff preparing the room** is the `SETUP` lines; **undoing it in reverse** is the `TEARDOWN` lines; **the water switched on once when the hotel opens** is `_create_schema` with `S` (session).
- **The cleaner who comes without being asked** is `autouse=True` on `_clean_db`.
- [Section 12](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules) has the original explanation of fixtures, scope and `yield`, with a small standalone proof (`session_counter` going 0 → 1).

---

## 6. Event loops, the connection pool, and why tests use `NullPool`

### Simple version

Three ideas, each one small:

- **An event loop** (doc 04) is the "manager" that runs async code: it keeps a list of waiting tasks and switches between them. `asyncio.run(...)` creates a brand-new event loop, runs one coroutine on it, and **closes that loop** when it's done. Every `TestClient` also runs the app on an event loop of its own.
- **A database connection opened by async code belongs to the event loop that opened it.** asyncpg (the driver) refuses to use it from a different loop.
- **A connection pool** keeps already-open connections around after use, so the next request doesn't have to open a new one (opening one is slow: network, login). That's a good idea in a running server, which has one event loop for its whole life.

Put them together in a test run: `_clean_db` runs `asyncio.run(...)` (loop A) and the pool keeps its connection. Then the test's `TestClient` runs the app on loop B, and the pool hands it that same kept connection — which belongs to loop A. Error. And this happens before every test.

**`NullPool`** is a pool that keeps nothing: every use opens a fresh connection, and it's closed straight after. So a connection never outlives its event loop, and the problem can't happen. It's a bit slower, which doesn't matter for tests. That's why `dependencies.py` line 17 uses `NullPool` only when `settings.testing` is true.

### Real-life example

Rental bikes with a lock that only works in one city. A bike rented in city A is returned to the rack (the pool). The next day someone in city B takes the bike off the same rack — but its lock only opens in city A, so they can't ride it. NullPool is "no rack": every rider gets a new bike in their own city and returns it to be scrapped. Wasteful, but it always works.

### Real-world use case

This is a well-known problem with async SQLAlchemy in tests. Real projects solve it in one of two ways: `NullPool` in tests (this app), or making everything share one event loop (for example with the `pytest-asyncio` or `anyio` plugins and async test functions). In production, the default pool is kept, because a running server has one event loop and reusing connections makes it faster.

### Technical deep dive — proven for real

**1. The problem in miniature: one engine, two `asyncio.run` calls.** No pytest, no app — just the engine and two event loops, first with the normal pool, then with `NullPool`:

```python
# demos/loop_pool_demo.py
'''
one engine, two separate asyncio.run calls = two separate event loops
first with the normal pool, then with nullpool
'''
import asyncio
import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool

URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo_test"


async def which_connection(engine, label):
    async with engine.connect() as conn:
        pid = (await conn.execute(text("SELECT pg_backend_pid()"))).scalar()
    kept = engine.pool.checkedin() if hasattr(engine.pool, "checkedin") else 0
    print(f"  {label}: ran on postgres connection pid {pid}; connections kept in the pool afterwards: {kept}")


for name, kwargs in (("normal pool", {}), ("NullPool", {"poolclass": NullPool})):
    engine = create_async_engine(URL, **kwargs)
    print(f"{name} ({type(engine.pool).__name__}):")
    for n in (1, 2):
        try:
            asyncio.run(which_connection(engine, f"asyncio.run #{n} (event loop #{n})"))
        except Exception as exc:
            msg = str(exc).splitlines()[0]
            if "attached to a different loop" in msg:
                msg = "Task ... got Future ... attached to a different loop"
            print(f"  asyncio.run #{n} (event loop #{n}): {type(exc).__name__}: {msg}")
    print()
```

What each part does:

- `which_connection(engine, label)` — borrows a connection, asks PostgreSQL `SELECT pg_backend_pid()` (the id of the PostgreSQL process serving this connection: a different id means a different connection), and prints how many connections the pool kept afterwards.
- The `for` loop — once with `{}` (the normal pool), once with `{"poolclass": NullPool}`.
- `asyncio.run(...)` twice — event loop #1, then a brand-new event loop #2, with the **same** engine.

Real output:

```
normal pool (AsyncAdaptedQueuePool):
  asyncio.run #1 (event loop #1): ran on postgres connection pid 1320; connections kept in the pool afterwards: 1
  asyncio.run #2 (event loop #2): RuntimeError: Task ... got Future ... attached to a different loop

NullPool (NullPool):
  asyncio.run #1 (event loop #1): ran on postgres connection pid 1323; connections kept in the pool afterwards: 0
  asyncio.run #2 (event loop #2): ran on postgres connection pid 1326; connections kept in the pool afterwards: 0
```

What it shows:

- **Normal pool:** run #1 worked on connection `1320`, and the pool **kept 1** connection. Run #2 got that kept connection back — and failed: `attached to a different loop`. The connection still belonged to event loop #1, which no longer exists.
- **NullPool:** run #1 used connection `1323` and kept **0**. Run #2 opened a **new** connection, `1326`, on its own loop, and worked.

![Two asyncio.run calls are two event loops, and a pooled connection can't move between them; left column, the normal pool (AsyncAdaptedQueuePool): event loop #1 opens connection pid 1320 and runs the query; loop #1 ends and the connection is KEPT in the pool; event loop #2 gets that same connection from the pool; it still belongs to loop #1, so RuntimeError ...attached to a different loop; right column, NullPool (TESTING=true): event loop #1 opens connection pid 1323 and runs the query; loop #1 ends and the connection is CLOSED, the pool keeps 0; event loop #2 opens a NEW connection pid 1326; it belongs to loop #2, so it works; in the test suite, _clean_db's asyncio.run is one loop and every TestClient is another loop, the same situation many times over](../diagrams/doc10_event_loops_pool.png)

**How to read this diagram:**

- **Two columns, the same four steps in each, top to bottom in time order.** Left (red border) = the normal pool. Right (green border) = `NullPool`.
- **Compare the second box of each column** — that's the whole difference. Left: the connection is *kept* (amber, a warning). Right: it's *closed* (green).
- **Then the third box:** on the left, loop #2 gets the *same* connection back from the pool; on the right, it opens a *new* one (a new pid number).
- **The last box and the bold line at the bottom** of each column are the results from the real output above.
- **The italic line at the very bottom** links it to the tests: `_clean_db`'s `asyncio.run` (conftest line 33) is like loop #1, and each test's `TestClient` is like loop #2.

**2. The same thing, in the real suite.** `TESTING=false` in front of `pytest` beats conftest's `setdefault("TESTING", "true")` ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)), so the engine gets the normal pool:

```
$ TESTING=false pytest tests/test_accounts.py -q   (normal connection pool)
ERROR tests/test_accounts.py::test_create_account - RuntimeError: Task <Task ...
ERROR tests/test_accounts.py::test_list_accounts_starts_empty - sqlalchemy.ex...
ERROR tests/test_accounts.py::test_create_account_requires_login - sqlalchemy...
ERROR tests/test_accounts.py::test_get_missing_account_is_404 - sqlalchemy.ex...
4 errors in 1.16s

the first error, in full:
RuntimeError: Task <Task pending name='Task-5' coro=<_clean_db.<locals>._truncate() running at fast_api/tests/conftest.py:32> cb=[_run_until_complete_cb() at /usr/local/lib/python3.13/asyncio/base_events.py:181]> got Future <Future pending cb=[BaseProtocol._on_waiter_completed()]> attached to a different loop

the other three:
sqlalchemy.exc.InterfaceError: (sqlalchemy.dialects.postgresql.asyncpg.InterfaceError) cannot perform operation: another operation is in progress
```

All four tests ended in **ERROR**, not FAILED: the problem happened in the `_clean_db` fixture (conftest line 32, the `TRUNCATE`), before the test functions even started. The first one is the "different loop" error from piece 1. The other three are the `InterfaceError` from [section 12](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules), `another operation is in progress`: the error itself says the connection they were handed was still marked as busy with an earlier operation — the one that failed in the first test. With `TESTING=true` (the conftest default), the same command gives 4 passed.

### Connecting back

- **The bike kept on the rack** is the normal pool keeping connection `1320`; **the lock that only works in city A** is `attached to a different loop`; **a new bike for every rider** is `NullPool` opening `1323`, then `1326`.
- [Section 12](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules) has the original story of these two errors, in the order they were hit while first building the suite.

---

## 7. A clean database for every test: `DELETE` vs `TRUNCATE`, `RESTART IDENTITY` and `CASCADE`

### Simple version

All ten tests share one test database. If one test creates an account and nothing removes it, the next test starts with that account already there — and a test like "the list starts empty" fails for a reason that has nothing to do with the code it checks. Tests must not depend on each other, or on the order they run in.

So `_clean_db` (conftest lines 28–34) empties the tables **before every test**, automatically. It uses one SQL statement:

```sql
TRUNCATE accounts, users RESTART IDENTITY CASCADE
```

- **`TRUNCATE accounts, users`** — remove every row from both tables, in one go.
- **`RESTART IDENTITY`** — also reset the counters that hand out ids, so the next new row gets `id = 1` again. Without this, a test asserting `"id": 1` would only pass if it happened to run first.
- **`CASCADE`** — if some *other* table has a foreign key pointing into one of these tables, empty that table too, instead of refusing.

Why not `DELETE FROM accounts`? `DELETE` removes the rows too, but it **doesn't reset the id counter**. Piece 1 below shows the difference.

### Real-life example

A whiteboard in a classroom used by a different teacher every hour. `_clean_db` is wiping the board at the start of every class, so no lesson starts with the last teacher's notes. `RESTART IDENTITY` is also resetting the "page number" in the corner back to 1. `CASCADE` is: if a sticky note on the wall says "see the board, item 3", it gets thrown away along with the board — otherwise the note would point at something that no longer exists.

### Real-world use case

Every test suite that uses a real database needs some way to reset it between tests. The common choices are: `TRUNCATE` before each test (this app — simple and fast for a few tables), wrapping each test in a transaction and rolling it back at the end (fast, but harder to set up with `TestClient` and async code), or creating a brand-new database for each test run. "Flaky tests" — tests that pass or fail depending on what ran before them — are very often caused by missing cleanup.

### Technical deep dive — proven for real

**1. `DELETE` vs `TRUNCATE ... RESTART IDENTITY`, and `CASCADE`.** Run against the test database with `psql -d fastapi_demo_test -f demos/delete_vs_truncate.sql`:

```sql
-- demos/delete_vs_truncate.sql
-- run against the test database: psql -d fastapi_demo_test -f demos/delete_vs_truncate.sql
\echo '--- 1. two accounts, then DELETE FROM accounts, then one more account'
TRUNCATE accounts, users RESTART IDENTITY CASCADE;
INSERT INTO accounts (holder, balance) VALUES ('A', 10), ('B', 20);
DELETE FROM accounts;
INSERT INTO accounts (holder, balance) VALUES ('C', 30) RETURNING id, holder;
\echo '--- 2. the same, but TRUNCATE ... RESTART IDENTITY instead of DELETE'
TRUNCATE accounts, users RESTART IDENTITY CASCADE;
INSERT INTO accounts (holder, balance) VALUES ('A', 10), ('B', 20);
TRUNCATE accounts RESTART IDENTITY;
INSERT INTO accounts (holder, balance) VALUES ('C', 30) RETURNING id, holder;
\echo '--- 3. this app''s tables: does anything point INTO users?'
SELECT conrelid::regclass AS table_with_foreign_key, confrelid::regclass AS points_at
FROM pg_constraint WHERE contype = 'f' AND confrelid IN ('users'::regclass, 'accounts'::regclass);
TRUNCATE users RESTART IDENTITY;
\echo '--- 4. add a table that DOES point into accounts (demo only), and try again'
CREATE TABLE account_notes (id serial PRIMARY KEY, account_id int REFERENCES accounts(id), note text);
INSERT INTO account_notes (account_id, note) VALUES (1, 'demo');
TRUNCATE accounts RESTART IDENTITY;
TRUNCATE accounts RESTART IDENTITY CASCADE;
SELECT count(*) AS notes_left FROM account_notes;
DROP TABLE account_notes;
```

What each part does:

- Part 1 — add accounts A and B (ids 1 and 2), `DELETE` them all, add C. `RETURNING id, holder` makes PostgreSQL show the new row's id.
- Part 2 — the same, but `TRUNCATE ... RESTART IDENTITY` instead of `DELETE`.
- Part 3 — asks PostgreSQL's own catalog (`pg_constraint`, its list of constraints; `contype = 'f'` means foreign key) whether any table points into `users` or `accounts`, then truncates `users` on its own.
- Part 4 — creates a small extra table, `account_notes`, that **does** point into `accounts`, then tries to truncate `accounts` without and with `CASCADE`. The table is dropped at the end; it's not part of the app.

Real output:

```
--- 1. two accounts, then DELETE FROM accounts, then one more account
TRUNCATE TABLE
INSERT 0 2
DELETE 2
 id | holder 
----+--------
  3 | C
(1 row)

INSERT 0 1
--- 2. the same, but TRUNCATE ... RESTART IDENTITY instead of DELETE
TRUNCATE TABLE
INSERT 0 2
TRUNCATE TABLE
 id | holder 
----+--------
  1 | C
(1 row)

INSERT 0 1
--- 3. this app's tables: does anything point INTO users?
 table_with_foreign_key | points_at 
------------------------+-----------
(0 rows)

TRUNCATE TABLE
--- 4. add a table that DOES point into accounts (demo only), and try again
CREATE TABLE
INSERT 0 1
ERROR:  cannot truncate a table referenced in a foreign key constraint
DETAIL:  Table "account_notes" references "accounts".
HINT:  Truncate table "account_notes" at the same time, or use TRUNCATE ... CASCADE.
NOTICE:  truncate cascades to table "account_notes"
TRUNCATE TABLE
 notes_left 
------------
          0
(1 row)

DROP TABLE
```

What it shows:

- **Part 1:** after `DELETE`, the new account C got **id 3**: the counter carried on from where it was.
- **Part 2:** after `TRUNCATE ... RESTART IDENTITY`, account C got **id 1**.
- **Part 3:** no table in this app has a foreign key into `users` or `accounts` (0 rows), so `TRUNCATE users` on its own worked — no `CASCADE` needed.
- **Part 4:** once a table *does* point into `accounts`, PostgreSQL refuses a plain `TRUNCATE accounts` (`cannot truncate a table referenced in a foreign key constraint`). With `CASCADE` it works, and says so: `truncate cascades to table "account_notes"` — and `notes_left` is 0.

**A correction to [section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other).** [Section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other) (the original text) says `accounts.user_id` is a foreign key pointing at `users.id` in this app. Part 3 shows that isn't so: this app's `Account` model (in `app/models.py`) has only `id`, `holder` and `balance`, and no foreign keys exist between the two tables. The `cannot truncate` error shown in [section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other) is real, but it came from a separate practice database (`truncate_demo`) whose `accounts` table does have a `user_id` column — that database still exists on the machine used for these docs, and its `accounts` table has the constraint `accounts_user_id_fkey`. [Section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other)'s main point still holds: in this app `CASCADE` is a safety net for the future, and Part 4 above shows it doing real work as soon as a table points into `accounts`.

**2. Why the tests depend on this.** These lines in the test files only pass because `_clean_db` runs before them:

- `test_auth.py` line 4 — `assert r.json() == {"id": 1, "username": "asha"}`: needs `users` empty and its counter reset.
- `test_accounts.py` line 4 — `"id": 1`: the same, for `accounts`.
- `test_accounts.py` line 9 — `assert r.json() == []`: needs `accounts` empty.
- `conftest.py` line 46 — `auth_headers` registers `fixtureuser` in every test that uses it. Without cleaning, the second registration would get `400 "Username already taken"`; the fixture doesn't check that answer, and the login on line 47 would still work (same user, same password), so this one would get away with it — but the `id` checks above would not.

### Connecting back

- **Wiping the board before each class** is `_clean_db` running before every test (it's `F`, function scope, and autouse — [section 5](#5-fixtures-and-conftestpy-from-zero)); **resetting the page number** is `RESTART IDENTITY` (id 1 instead of id 3 in Parts 1–2); **throwing away the sticky note that points at the board** is `CASCADE` in Part 4.
- [Section 13](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#13-a-second-real-gotcha-tests-leaking-state-into-each-other) is the original story of the leak this fixes: `assert [{'id': 1, ...}] == []`.

---

*Continued in part 4, `10 fastapi testing with pytest and pydantic-settings_4.md`: one test followed fixture by fixture and SQL by SQL ([section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)).*
