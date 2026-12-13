# 10 — Testing with pytest & pydantic-settings, part 4 of 5: one test end to end, and dependency_overrides (FastAPI)

This is part 4 of doc 10, which has 5 parts. This part covers one test followed fixture by fixture and SQL by SQL ([section 8](#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](#9-dependency_overrides-must-be-undone-after-each-test)). The section numbers carry on from the earlier parts. **Part 1**, `10 fastapi testing with pytest and pydantic-settings_1.md`: what doc 10 adds, the folder after doc 10, every new or changed file in full with line numbers, and the whole suite run ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). **Part 2**, `10 fastapi testing with pytest and pydantic-settings_2.md`: what a test is and what pytest does ([section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)). **Part 3**, `10 fastapi testing with pytest and pydantic-settings_3.md`: fixtures and `conftest.py` from zero ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)). **Part 5**, `10 fastapi testing with pytest and pydantic-settings_5.md`: the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10.

Everything below was run for real, with FastAPI `0.165.0`, pytest `9.1.1`, pydantic-settings `2.16.3` and PostgreSQL 16. Every printed line shown is the genuine output.

---

## 8. One test from start to finish: every fixture, request and SQL statement

### Simple version

This section follows **one** test, `test_transfer_rejects_insufficient_funds`, from the moment pytest picks it up to the moment it says "passed": which fixture runs, which request goes to which route, which SQL reaches PostgreSQL, with which values, and which `assert` checks what. It puts sections [2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it)–[7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade) together in one real run.

### Real-life example

Following one parcel through a delivery company's tracking page: "picked up → sorted at hub → out for delivery → delivered", with the time and place of every scan. Here the "scans" are fixture setups, HTTP requests and SQL statements.

### Real-world use case

When a test fails at work and the reason isn't obvious, this is what you do: run just that one test (`pytest path::test_name`), with `-s` so its prints are shown, and turn on SQL logging, to see exactly what happened in which order. It's the test-suite version of the line-by-line traces in [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced).

### Technical deep dive — proven for real

**1. The test** (`tests/test_transfers.py`, lines 1–3 and 17–25; full file in [section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)):

```python
# tests/test_transfers.py
def _create_account(client, auth_headers, holder, balance):
    r = client.post("/accounts", json={"holder": holder, "balance": balance}, headers=auth_headers)
    return r.json()["id"]


def test_transfer_rejects_insufficient_funds(client, auth_headers):
    from_id = _create_account(client, auth_headers, "Poor Account", 10)
    to_id = _create_account(client, auth_headers, "Rich Account", 0)

    r = client.post("/transfers", json={"from_account_id": from_id, "to_account_id": to_id, "amount": 500},
                     headers={"X-API-Key": "topsecret123"})
    assert r.status_code == 422
    assert r.json()["error"] == "insufficient_funds"
    assert client.get(f"/accounts/{from_id}").json()["balance"] == 10
```

**2. A small helper to make everything visible.** This is a pytest *plugin*: a file that hooks into pytest itself. It's only for this demo, loaded with `-p demos.sql_log_plugin`; it isn't part of the app or the suite:

```python
# demos/sql_log_plugin.py
'''
pytest plugin for this demo only
prints every sql statement and every fixture/test step, in order
'''
import logging

import pytest


class _Printer(logging.Handler):
    def emit(self, record):
        msg = record.getMessage()
        if msg.startswith("["):
            params = msg.split("]", 1)[1].strip()
            if params not in ("()", "{}") and "pg_catalog" not in params:
                print(f"         values: {params}")
            return
        if msg.lower().startswith(("select pg_", "select current", "show ")) or "pg_catalog" in msg:
            return
        print(f"   SQL:  {' '.join(msg.split())}")


def pytest_configure(config):
    log = logging.getLogger("sqlalchemy.engine.Engine")
    log.setLevel(logging.INFO)
    log.addHandler(_Printer())
    log.propagate = False


@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    print(f"\n>> fixture {fixturedef.argname}: setup starts")
    yield
    print(f">> fixture {fixturedef.argname}: setup done")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    print(f"\n>> the test function {item.name} starts")
    yield
    print(f">> the test function {item.name} ended: every assert passed")
```

What each part does:

- `_Printer` — a logging handler: SQLAlchemy logs every SQL statement to the logger `sqlalchemy.engine.Engine`; this prints each statement as `SQL:`, and its values as `values:`, and skips PostgreSQL's own internal catalog queries.
- `pytest_configure` — runs once when pytest starts; switches that logger on and attaches `_Printer`.
- `pytest_fixture_setup` — runs around every fixture setup; prints when it starts and ends.
- `pytest_runtest_call` — runs around the test function itself.
- The `[...] POST /register -> 201 (...)` lines in the output are not from this plugin: they're printed by doc 08's `RequestTimingMiddleware`, one per request.

**3. The real run:** `pytest tests/test_transfers.py::test_transfer_rejects_insufficient_funds -s -q -p demos.sql_log_plugin`

```

>> fixture _create_schema: setup starts
   SQL:  BEGIN (implicit)
   SQL:  COMMIT
>> fixture _create_schema: setup done

>> fixture _clean_db: setup starts
   SQL:  BEGIN (implicit)
   SQL:  TRUNCATE accounts, users RESTART IDENTITY CASCADE
   SQL:  COMMIT
>> fixture _clean_db: setup done

>> fixture client: setup starts
>> fixture client: setup done

>> fixture auth_headers: setup starts
   SQL:  BEGIN (implicit)
   SQL:  SELECT users.id, users.username, users.hashed_password FROM users WHERE users.username = $1::VARCHAR
         values: ('fixtureuser',)
   SQL:  INSERT INTO users (username, hashed_password) VALUES ($1::VARCHAR, $2::VARCHAR) RETURNING users.id
         values: ('fixtureuser', '$2b$12$jrMYjl64ftgXpb571ULQCekHB9.BxX/13fChwf4ltfJZ6lBrT2se2')
   SQL:  COMMIT
   SQL:  BEGIN (implicit)
   SQL:  SELECT users.id, users.username, users.hashed_password FROM users WHERE users.id = $1::INTEGER
         values: (1,)
[f4b183f8-94ba-4f92-8751-e033da12d8c6] POST /register -> 201 (320.99ms)
   SQL:  ROLLBACK
   SQL:  BEGIN (implicit)
   SQL:  SELECT users.id, users.username, users.hashed_password FROM users WHERE users.username = $1::VARCHAR
         values: ('fixtureuser',)
[24348e7a-6f58-4caa-840f-7b9d3b871897] POST /token -> 200 (286.41ms)
   SQL:  ROLLBACK
>> fixture auth_headers: setup done

>> the test function test_transfer_rejects_insufficient_funds starts
   SQL:  BEGIN (implicit)
   SQL:  SELECT users.id, users.username, users.hashed_password FROM users WHERE users.username = $1::VARCHAR
         values: ('fixtureuser',)
   SQL:  INSERT INTO accounts (holder, balance) VALUES ($1::VARCHAR, $2::FLOAT) RETURNING accounts.id
         values: ('Poor Account', 10.0)
   SQL:  COMMIT
   SQL:  BEGIN (implicit)
   SQL:  SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1::INTEGER
         values: (1,)
[b912050d-0e72-4358-a990-4dbff5d9bb64] POST /accounts -> 201 (35.96ms)
   SQL:  ROLLBACK
   SQL:  BEGIN (implicit)
   SQL:  SELECT users.id, users.username, users.hashed_password FROM users WHERE users.username = $1::VARCHAR
         values: ('fixtureuser',)
   SQL:  INSERT INTO accounts (holder, balance) VALUES ($1::VARCHAR, $2::FLOAT) RETURNING accounts.id
         values: ('Rich Account', 0.0)
   SQL:  COMMIT
   SQL:  BEGIN (implicit)
   SQL:  SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1::INTEGER
         values: (2,)
[b05f51a5-b4a5-43cc-bd51-22e32e487a20] POST /accounts -> 201 (29.86ms)
   SQL:  ROLLBACK
   SQL:  BEGIN (implicit)
   SQL:  SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1::INTEGER
         values: (1,)
   SQL:  SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1::INTEGER
         values: (2,)
   SQL:  ROLLBACK
[6f045467-43b6-4e91-98be-fc3b561ef061] POST /transfers -> 422 (20.39ms)
   SQL:  BEGIN (implicit)
   SQL:  SELECT accounts.id, accounts.holder, accounts.balance FROM accounts WHERE accounts.id = $1::INTEGER
         values: (1,)
[ab4eaef8-4fff-4ee1-9d74-d4556efbeeaa] GET /accounts/1 -> 200 (11.47ms)
   SQL:  ROLLBACK
>> the test function test_transfer_rejects_insufficient_funds ended: every assert passed
.
1 passed in 0.78s
```

**4. Reading it, step by step.**

- **`_create_schema`** (conftest lines 19–25) — `BEGIN` and `COMMIT` with no `CREATE TABLE` in between: `create_all` first checked the catalog (those queries are hidden here), saw both tables already exist, and created nothing. Run once more on a freshly created, empty `fastapi_demo_test` (`dropdb` + `createdb`), the same fixture printed the two tables being made:

    ```
       SQL:  CREATE TABLE accounts ( id SERIAL NOT NULL, holder VARCHAR(50) NOT NULL, balance FLOAT NOT NULL, PRIMARY KEY (id) )
       SQL:  CREATE TABLE users ( id SERIAL NOT NULL, username VARCHAR(50) NOT NULL, hashed_password VARCHAR(100) NOT NULL, PRIMARY KEY (id), UNIQUE (username) )
       SQL:  COMMIT
    >> fixture _create_schema: setup done
    ```

- **`_clean_db`** (lines 28–34) — `TRUNCATE accounts, users RESTART IDENTITY CASCADE`, then `COMMIT`. The database is now empty, with ids reset ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)).
- **`client`** (lines 37–41) — no SQL: it only starts the app inside a `TestClient`.
- **`auth_headers`** (lines 44–49), first request, `POST /register`:
    - `SELECT ... FROM users WHERE users.username = $1` with `('fixtureuser',)` — doc 07's "is this username taken?" check.
    - `INSERT INTO users ...` with `('fixtureuser', '$2b$12$...')` — the second value is the bcrypt hash, never the password itself (doc 07).
    - `COMMIT`, then a `SELECT ... WHERE users.id = $1` with `(1,)` — `db.refresh(user)` reloading the new row; its id is **1** because of `RESTART IDENTITY`.
    - The middleware line: `POST /register -> 201`, about 300 ms — almost all of it is bcrypt hashing, which is slow on purpose.
    - `ROLLBACK` — the session closing at the end of the request (doc 04: a session that ends without a commit rolls back; nothing was left to roll back).
- **`auth_headers`**, second request, `POST /token` — one `SELECT` for `fixtureuser`, bcrypt checks the password, `200`. The fixture builds `{"Authorization": "Bearer ..."}`.
- **The test function** (line 18), `_create_account(... "Poor Account", 10)` → `POST /accounts`:
    - `SELECT ... FROM users WHERE username = ('fixtureuser',)` — doc 07's `get_current_user`, decoding the token and loading the user.
    - `INSERT INTO accounts (holder, balance) VALUES ('Poor Account', 10.0)` — the repository's `add` (doc 06), then `COMMIT`.
    - `SELECT ... WHERE accounts.id = (1,)` — the new account read back; `201`; `from_id` = **1**.
- **Line 19**, `"Rich Account", 0` — the same steps; `to_id` = **2**.
- **Line 21**, `POST /transfers` with `amount: 500`:
    - two `SELECT`s, for account `1` and account `2` — doc 09's transfer route reading both accounts with `db.get`;
    - no `UPDATE` and no `COMMIT`: account 1 has 10, less than 500, so the route raised doc 08's `InsufficientFundsError`;
    - `ROLLBACK` — the session closing;
    - the middleware line: `POST /transfers -> 422` — doc 08's exception handler turned the exception into the 422 response.
- **Line 23** — `assert r.status_code == 422`: true.
- **Line 24** — `assert r.json()["error"] == "insufficient_funds"`: true.
- **Line 25** — `client.get("/accounts/1")`: one `SELECT` with `(1,)`, `200`, and `assert ... ["balance"] == 10`: true. The money didn't move.
- `>> ... ended: every assert passed`, then `.` and `1 passed`.

### Connecting back

- **The parcel's tracking page** is the output in piece 3: every scan (fixture, request, SQL statement) in order, with its values.
- The fixture order is [section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)'s `--setup-show` and diagram; the `TRUNCATE` is [section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade); the 422 is doc 08's handler, now checked automatically, as [section 14](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#14-testing-the-real-protected-stateful-flows) explains.

---

## 9. `dependency_overrides` must be undone after each test

### Simple version

Doc 06 showed `app.dependency_overrides`: a dict on the app that says "when a route needs dependency X, give it Y instead". The in-memory test ([section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all)) uses it to swap the PostgreSQL repository for a Python dict.

The catch: `dependency_overrides` belongs to the **`app` object**, and there is only one `app`, shared by every test in the run. pytest builds a fresh `client` for each test, but the `app` inside it is always the same object. So an override set in one test **stays there** for every test that runs after it — unless something removes it.

That's exactly what happened when the suite was put together in full for this expansion: the in-memory test ran, its override stayed, and the two transfer tests that ran later failed. The fix is one line in the `client` fixture's teardown: `app.dependency_overrides.clear()`, so every test starts with no overrides.

### Real-life example

A shared office printer. One person switches it to "print on yellow paper" for their own job and walks away without switching it back. The next person prints a contract, and it comes out yellow — not because of anything they did. The fix is a rule: the printer resets to normal after every job.

### Real-world use case

This is one of the most common ways tests "leak" into each other in FastAPI projects. The usual fixes are the one used here (clear the overrides in a fixture's teardown, so it happens even if the test fails halfway), or a fixture that sets the override, `yield`s, and removes it. Interview question 10 at the end of this doc asks about exactly this.

### Technical deep dive — proven for real

**1. The failure, as it really happened.** The full suite with the `client` fixture as [section 12](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules) shows it (no `clear()` line):

```
$ pytest -v
tests/test_accounts.py::test_create_account PASSED                       [ 10%]
tests/test_accounts.py::test_list_accounts_starts_empty PASSED           [ 20%]
tests/test_accounts.py::test_create_account_requires_login PASSED        [ 30%]
tests/test_accounts.py::test_get_missing_account_is_404 PASSED           [ 40%]
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository PASSED [ 50%]
tests/test_auth.py::test_register_then_login_returns_a_token PASSED      [ 60%]
tests/test_auth.py::test_register_rejects_a_taken_username PASSED        [ 70%]
tests/test_auth.py::test_login_with_wrong_password_is_401 PASSED         [ 80%]
tests/test_transfers.py::test_transfer_moves_money FAILED                [ 90%]
tests/test_transfers.py::test_transfer_rejects_insufficient_funds FAILED [100%]

E       assert 404 == 200
E        +  where 404 = <Response [404 Not Found]>.status_code
E       assert 404 == 422
E        +  where 404 = <Response [404 Not Found]>.status_code

FAILED tests/test_transfers.py::test_transfer_moves_money - assert 404 == 200
FAILED tests/test_transfers.py::test_transfer_rejects_insufficient_funds - as...
========================= 2 failed, 8 passed in 4.57s ==========================
```

The two transfer tests failed with `404` instead of `200` / `422`. Nothing is wrong with the transfer route.

**2. It depends on the order.** The same tests, run in two different orders:

```
$ pytest tests/test_transfers.py tests/test_accounts_in_memory.py -v
tests/test_transfers.py::test_transfer_moves_money PASSED                [ 33%]
tests/test_transfers.py::test_transfer_rejects_insufficient_funds PASSED [ 66%]
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository PASSED [100%]
============================== 3 passed in 3.19s ===============================

$ pytest tests/test_accounts_in_memory.py tests/test_transfers.py -v
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository PASSED [ 33%]
tests/test_transfers.py::test_transfer_moves_money FAILED                [ 66%]
tests/test_transfers.py::test_transfer_rejects_insufficient_funds FAILED [100%]
========================= 2 failed, 1 passed in 2.09s ==========================
```

Transfer tests first: everything passes. In-memory test first: both transfer tests fail. A test whose result depends on which tests ran before it is the clearest sign of a leak.

**3. What was left behind.** A small probe test, run right after the in-memory test, that only prints what's in `app.dependency_overrides`:

```python
# demos/probe_overrides.py (copied into tests/ for this one run, then removed)
'''
pytest run order: the in-memory test, then this probe
the probe only prints what is left in app.dependency_overrides
'''
from app.main import app


def test_probe(client):
    print("\nleft in app.dependency_overrides:", {k.__name__: v for k, v in app.dependency_overrides.items()})
```

Real output:

```
left in app.dependency_overrides: {'get_account_repository': <function test_create_and_list_accounts_with_fake_repository.<locals>.<lambda> at 0x7f8b1732b9c0>}
2 passed in 0.73s
```

The in-memory test's `lambda` (the function `lambda: shared_repo` from `test_accounts_in_memory.py` line 8) was still registered for `get_account_repository`.

**4. Why that makes the transfer tests get 404.** Follow `test_transfer_moves_money` with the leftover override:

- `_create_account(...)` → `POST /accounts` → the route asks for `get_account_service` → which asks for `get_account_repository` → **overridden**, so it gets the leftover in-memory dict. The two accounts are saved **in that dict**, not in PostgreSQL. The answer is still `201`, with ids 1 and 2.
- `POST /transfers` → doc 09's transfer route doesn't use the repository at all; it uses `get_db` and reads PostgreSQL directly (`db.get(Account, 1)`). PostgreSQL's `accounts` table is empty (cleaned by `_clean_db`, and nothing was written to it) → `None` → `404 "One or both accounts not found"`.

![app.dependency_overrides lives on the app, not on the test, so an override left behind changes the next test; test 1, the in-memory test, sets app.dependency_overrides[get_account_repository] = lambda: shared_repo and never removes it; the arrow goes to the app object, which is one and shared, where dependency_overrides = {get_account_repository: <lambda>} is still there; the next arrow goes to test 2, test_transfer_moves_money, where POST /accounts is saved in the left-over dict (shared_repo) while POST /transfers reads Postgres through get_db and gets 404; below, the fix in tests/conftest.py's client fixture: with TestClient(app) as c: yield c, then app.dependency_overrides.clear() after every test; real runs: alone or first, the transfer tests pass; right after the in-memory test both fail with 404, until the clear() line is added](../diagrams/doc10_override_leak.png)

**How to read this diagram:**

- **The top row is three things, left to right in time:** the test that sets the override (purple), the shared `app` object (amber, in the middle), and the next test (red).
- **The arrows mean "leaves something in" and "is read by".** The purple test writes into the amber box; the amber box still holds it ("<- still here") when the red test runs.
- **The red box shows the two different paths inside test 2:** `POST /accounts` goes through the overridden repository (into the dict), `POST /transfers` goes to PostgreSQL. They no longer see the same data, so the transfer can't find the accounts.
- **The green box at the bottom is the fix**, in the real code of the `client` fixture: one line after `yield`, which runs after every test.
- **The italic line** is the summary of the real runs in pieces 1–2 and 5.

**5. The fix, and the proof.** `tests/conftest.py` lines 37–41 (full file in [section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)):

```python
# tests/conftest.py (lines 37-41)
@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

What each part does:

- `with TestClient(app) as c:` / `yield c` — unchanged from [section 12](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#12-a-real-pytest-suite-needs-its-own-database--and-its-own-event-loop-rules): the test gets the client.
- `app.dependency_overrides.clear()` — after the test (after `yield`) and after the app's shutdown (after the `with` block), empty the dict. `clear()` is the normal dict method that removes every key.
- It runs in teardown, so it runs even if the test fails at an `assert` before its end.

The bad order from piece 2, run again with the fix:

```
$ pytest tests/test_accounts_in_memory.py tests/test_transfers.py -v
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository PASSED [ 33%]
tests/test_transfers.py::test_transfer_moves_money PASSED                [ 66%]
tests/test_transfers.py::test_transfer_rejects_insufficient_funds PASSED [100%]
============================== 3 passed in 3.14s ===============================
```

And the full suite gives `10 passed` ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)).

### Connecting back

- **The printer left on yellow paper** is the leftover `lambda` in piece 3; **the next person's contract coming out yellow** is the transfer tests' `404`; **resetting the printer after every job** is `app.dependency_overrides.clear()` in the `client` fixture's teardown.
- [Doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) is where `dependency_overrides` was first shown; [section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all) here is the original in-memory test.

---

*Continued in part 5, `10 fastapi testing with pytest and pydantic-settings_5.md`: the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10.*
