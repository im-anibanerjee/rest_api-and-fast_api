# 12 — The Full App, Recapped, part 6 of 6: tests, Alembic, and where every concept is explained (FastAPI)

This is part 6 of the recap, which has 6 parts. This part covers the tests (sections [26](#26-pytestini-and-testsconftestpy-the-test-setup)–[27](#27-the-four-test-files)), Alembic ([section 28](#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](#29-quick-reference-every-concept-and-where-its-explained)). The section numbers carry on from the earlier parts. **Part 1**, `12 fastapi full app recap_1.md`: the folder and every file's job ([section 1](12%20fastapi%20full%20app%20recap_1.md#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)). **Part 2**, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)). **Part 3**, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)). **Part 4**, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)). **Part 5**, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)).

---

## 26. `pytest.ini` and `tests/conftest.py`: the test setup

### Simple version

`pytest.ini` tells pytest where the tests are and lets them import `app`. `conftest.py` prepares the test run: it points the app at a separate test database **before** importing it, and defines four fixtures — small setup functions any test can ask for by name: create the tables once, empty them before every test, a fresh `TestClient`, and a logged-in user's header.

### Real-life example

The kitchen's prep before a cooking class: use the practice ingredients (test database), clean the benches before each student (`_clean_db`), give each student a fresh set of tools (`client`), and a ready-made order ticket for anyone who needs one (`auth_headers`).

### Real-world use case

Almost every pytest suite for a web app has a `conftest.py` like this one: test-database settings, a client fixture, a clean-up fixture, and a few "logged-in user" helpers.

### Technical deep dive — the code, line by line

```
 1  [pytest]
 2  pythonpath = .
 3  testpaths = tests
```

- Line 2 — `pythonpath = .` — without it, plain `pytest` can't import `app` ([doc 10 section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it) shows the error).
- Line 3 — `testpaths = tests` — typing just `pytest` looks in `tests/`.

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

What each line does:

- Lines 3–6 — test database and `TESTING=true`, set before any `import app...` (`setdefault`: only if not already set — [doc 10 section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything) shows why that can empty a real database).
- Lines 14–16 — importing `app.dependencies` now builds `engine` for `fastapi_demo_test` with `NullPool`.
- Lines 19–25 — `_create_schema`: session scope, autouse — `create_all` once for the whole run.
- Lines 28–34 — `_clean_db`: function scope, autouse — `TRUNCATE accounts, users RESTART IDENTITY CASCADE` before every test.
- Lines 37–41 — `client`: `with TestClient(app) as c: yield c` (runs the app's startup and shutdown), then `app.dependency_overrides.clear()` ([doc 10 section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)).
- Lines 44–49 — `auth_headers(client)`: register + `/token` → `{"Authorization": "Bearer ..."}`.

**Read more:** [doc 10 section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero) (fixtures from zero, with `--setup-show`), [doc 10 section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool) (`NullPool`), [doc 10 section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade) (`TRUNCATE`), [doc 10 section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement) (one test followed fixture by fixture with every SQL statement).

### Connecting back

- **Practice ingredients** = lines 3–6; **cleaning the benches** = `_clean_db`; **fresh tools** = `client`; **the ready-made ticket** = `auth_headers`.

---

## 27. The four test files

### Simple version

Ten tests, each a small function that uses the app like a client and checks the answer with `assert`:

- `test_auth.py` — register then log in; a taken username; a wrong password.
- `test_accounts.py` — create an account (logged in); the list starts empty; creating without a token is refused; an unknown id is 404.
- `test_accounts_in_memory.py` — the account routes with the in-memory repository swapped in, no `accounts` table used.
- `test_transfers.py` — money really moves; an overdraft is refused with `422` and nothing changes.

### Real-life example

The inspector's checklist from doc 10: "order a dish → it arrives"; "order something sold out → you're told politely". Run the whole list in seconds after every change.

### Real-world use case

These are exactly the kinds of tests every API needs: the happy path, the protection (401), the not-found (404), the business rule (422), and one test that swaps a dependency.

### Technical deep dive — the code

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

How they connect to the app:

| Test | Goes through | Proves |
| --- | --- | --- |
| `test_register_then_login_returns_a_token` | `auth.py` `register`, `login`; `security.py` | a user can sign up and get a bearer token |
| `test_register_rejects_a_taken_username` | `auth.py` line 28 | `400 "Username already taken"` |
| `test_login_with_wrong_password_is_401` | `auth.py` line 46 | one `401` for any bad login |
| `test_create_account` | `auth_headers` → `get_current_user` → service → repository | a logged-in user can open an account, id 1 |
| `test_list_accounts_starts_empty` | `GET /accounts` | `_clean_db` really empties the table |
| `test_create_account_requires_login` | `oauth2_scheme` | `401 "Not authenticated"` without a token |
| `test_get_missing_account_is_404` | `accounts.py` line 37 | `404 "Account 999 not found"` |
| `test_create_and_list_accounts_with_fake_repository` | `dependency_overrides[get_account_repository]` | the routes work with the in-memory repository |
| `test_transfer_moves_money` | `transfers.py` lines 32–52 | 100 → 70 and 0 → 30 |
| `test_transfer_rejects_insufficient_funds` | `transfers.py` line 38 → `main.py` handler | `422 insufficient_funds`, balance unchanged |

Real result of the whole suite: `10 passed` ([doc 10 section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10) shows the full `pytest -v` output).

**Read more:** [doc 10 section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it) (what a test is), [doc 10 section 14](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#14-testing-the-real-protected-stateful-flows) (testing the protected, stateful flows), [doc 10 section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all) (the in-memory test), and the practice answers in `practice/10 fastapi testing with pytest and pydantic-settings.py` (3 more tests: an expired token, a WebSocket push, the middleware headers).

### Connecting back

- **Each line of the inspector's checklist** is one row of the table; **running the list after every change** is `pytest -v`.

---

## 28. Where Alembic fits

### Simple version

The app's code never creates or changes tables. Alembic does, with migration files: each one says how to change the database's shape one step forward (`upgrade`) and back (`downgrade`). You run `alembic upgrade head` before starting the app. The tests are the exception: `conftest.py` uses `create_all` on the test database, because it's thrown away anyway.

### Real-life example

Renovation plans for the house, one numbered plan per change, each with "how to do it" and "how to undo it", applied in order.

### Real-world use case

Every team with a real database keeps its schema changes as migration files in git and runs them as a deploy step.

### Technical deep dive — what's in `alembic/`

- `alembic.ini` — settings; `prepend_sys_path = .` is what lets `env.py` import `app`.
- `alembic/env.py` — generated by `alembic init -t async alembic`, with two edits that connect it to this app:

    ```python
    from app.models import Base
    from app.dependencies import DATABASE_URL
    target_metadata = Base.metadata
    config.set_main_option("sqlalchemy.url", DATABASE_URL)
    ```

    `target_metadata` is how autogenerate compares the models with the real database. One thing to know: doc 10 moved the database address into `config.py`, so `dependencies.py` no longer has a `DATABASE_URL` name. With the finished app, the second import above would need to become `from app.config import settings` and the last line `config.set_main_option("sqlalchemy.url", settings.database_url)`; doc 05 was written before doc 10, and doc 10 doesn't show that change.
- `alembic/versions/*.py` — the migration files, one per change, chained by revision ids.

**Read more:** [doc 05 section 1](05%20fastapi%20alembic%20migrations_1.md#1-the-problem-create_all-doesnt-solve) (what `create_all` can't do), [doc 05 section 2](05%20fastapi%20alembic%20migrations_1.md#2-setting-alembic-up-against-this-app) (setting it up, step by step), [doc 05 section 4](05%20fastapi%20alembic%20migrations_2.md#4-a-real-schema-change-adding-a-column-with-existing-data-already-in-the-table) (adding a column with data already in the table), [doc 05 section 5](05%20fastapi%20alembic%20migrations_2.md#5-the-real-gotcha-autogenerate-doesnt-understand-rename-and-it-can-go-two-different-ways) (the rename gotcha), and the doc 05 practice answers (five more real migrations).

### Connecting back

- **The numbered renovation plans** are `alembic/versions/`; **applying them in order** is `alembic upgrade head`.

---

## 29. Quick reference: every concept, and where it's explained

| Concept | Where in this app | Full explanation |
| --- | --- | --- |
| HTTP methods, status codes, headers | every route | [doc 01 section 3](01%20fastapi%20http%20fundamentals.md#3-http-methods-and-what-they-mean), [doc 01 section 4](01%20fastapi%20http%20fundamentals.md#4-status-codes-what-they-actually-tell-the-caller), [doc 01 section 5](01%20fastapi%20http%20fundamentals.md#5-headers-metadata-about-the-requestresponse-not-the-content-itself) |
| Swagger UI | `/docs` | [`01 swagger ui walkthrough.md`, section 2](01%20swagger%20ui%20walkthrough.md#2-anatomy-of-the-page-piece-by-piece) |
| Request and response models, validation | `AccountIn`, `AccountOut`, `TransferRequest` | [doc 02 section 5](02%20fastapi%20pydantic%20validation.md#5-field_validator-vs-model_validator--one-field-vs-the-whole-picture), [doc 02 section 6](02%20fastapi%20pydantic%20validation.md#6-controlling-what-goes-out-response_model) |
| Routers, `include_router`, prefixes, tags | `routers/*.py`, `main.py` | [doc 03 section 1](03%20fastapi%20routers%20and%20dependency%20injection.md#1-why-split-into-routers-at-all) |
| Dependencies: function, class, yield, router-level, overrides | `dependencies.py` | [doc 03 section 3](03%20fastapi%20routers%20and%20dependency%20injection.md#3-function-dependencies-that-read-the-path--get_account_or_404), [doc 03 section 4](03%20fastapi%20routers%20and%20dependency%20injection.md#4-classes-as-dependencies--pagination), [doc 03 section 5](03%20fastapi%20routers%20and%20dependency%20injection.md#5-yield-dependencies--setup-and-guaranteed-teardown), [doc 03 section 6](03%20fastapi%20routers%20and%20dependency%20injection.md#6-dependencies-at-the-router-level-vs-per-route), [doc 03 section 7](03%20fastapi%20routers%20and%20dependency%20injection.md#7-overriding-dependencies-for-testing) |
| `async def`, the event loop, blocking calls | every route | [doc 04 section 1](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#1-what-async-def-is-actually-for--and-the-one-way-it-goes-badly-wrong) |
| Async SQLAlchemy: engine, session, commit, refresh | `dependencies.py`, `sqlalchemy_repo.py` | [doc 04 section 2](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#2-the-extended-demo-app) |
| Migrations | `alembic/` | [doc 05 section 2](05%20fastapi%20alembic%20migrations_1.md#2-setting-alembic-up-against-this-app), [doc 05 section 3](05%20fastapi%20alembic%20migrations_2.md#3-generating-and-applying-the-first-real-migration), [doc 05 section 5](05%20fastapi%20alembic%20migrations_2.md#5-the-real-gotcha-autogenerate-doesnt-understand-rename-and-it-can-go-two-different-ways) |
| Layers: router, service, repository, domain | `routers/`, `services/`, `repositories/`, `domain/` | [doc 06 section 2](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#2-the-four-layers-in-plain-words), [doc 06 section 4](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#4-how-the-router-connects-to-every-layer), [doc 06 section 9](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_3.md#9-the-whole-application-file-by-file-run-end-to-end) |
| Swapping the repository | `get_account_repository` | [doc 06 section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store), [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) |
| Password hashing | `security.py` | [doc 07 section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption) |
| JWT, `/token`, `Authorization: Bearer` | `security.py`, `auth.py`, `get_current_user` | [doc 07 section 4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token), [doc 07 section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature), [doc 07 section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels), [doc 07 section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) |
| Custom exceptions and handlers | `exceptions.py`, `main.py` | [doc 08 section 3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response), [doc 08 section 7](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#7-exception-handlers-a-business-rule-that-doesnt-need-to-know-about-http) |
| Middleware | `middleware.py` | [doc 08 section 8](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#8-middleware-code-that-runs-around-every-request-not-just-some), [doc 11 section 1](11%20fastapi%20middleware%20in%20depth_1.md#1-what-middleware-actually-is), [doc 11 section 4](11%20fastapi%20middleware%20in%20depth_1.md#4-more-than-one-middleware-the-order-they-run-in) |
| Background tasks | `audit.py`, `transfers.py` | [doc 08 section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone) |
| WebSockets, the manager, commit-then-broadcast | `ws_manager.py`, `ws.py`, `transfers.py` | [doc 09 section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames), [doc 09 section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager), [doc 09 section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) |
| Settings from the environment | `config.py` | [doc 10 section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings), [doc 10 section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything) |
| pytest, fixtures, a test database | `tests/` | [doc 10 section 2](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#2-what-a-test-is-and-what-pytest-does-when-you-run-it), [doc 10 section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero), [doc 10 section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade) |
| CORS (for a React frontend) | not in this app yet | [doc 11 section 7](11%20fastapi%20middleware%20in%20depth_2.md#7-built-in-middleware-cors-the-one-your-react-frontend-needs) |

### Connecting back

- This table is the index of the whole series: find the concept, see where it lives in the app (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)), and jump to the doc that explains it from zero.
