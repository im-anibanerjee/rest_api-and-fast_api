# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 10 of 14)

This is part 10 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the tests: `tests/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- **part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87** (this part)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `backend/tests/` do, in one line? → [the `backend/tests/` file list](#folder-backendtests-9-files)
- What does `__init__.py` in `backend/tests/` do, line by line? → [section 79](#79-backendtests__init__py-marking-the-folder-as-a-package)
- What does `conftest.py` in `backend/tests/` do, line by line? → [section 80](#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions)
- What does `test_auth.py` in `backend/tests/` do, line by line? → [section 81](#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile)
- What does `test_wallets.py` in `backend/tests/` do, line by line? → [section 82](#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories)
- What does `test_expenses.py` in `backend/tests/` do, line by line? → [section 83](#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up)
- What does `test_budgets_and_live.py` in `backend/tests/` do, line by line? → [section 84](#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets)
- What does `test_history.py` in `backend/tests/` do, line by line? → [section 85](#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report)
- What does `test_imports.py` in `backend/tests/` do, line by line? → [section 86](#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel)
- What does `test_recurring.py` in `backend/tests/` do, line by line? → [section 87](#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job)

---

## Folder: `backend/tests/` (9 files)

The pytest suite: 54 tests in 7 files, plus the shared setup in `conftest.py`. The tests send real requests to the real app and read the real PostgreSQL test database; nothing is faked.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#79-backendtests__init__py-marking-the-folder-as-a-package) — a one-line docstring that makes `tests` an importable package.
- [`conftest.py`](#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions) — builds the test database with the real migration, empties it before each test, and gives every test a logged-in helper (`api`), a ready-made wallet (`flat`) and two small helpers (`add_expense`, `balances`).
- [`test_auth.py`](#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile) — 7 tests: the account flow, case-insensitive uniqueness, identical login failures, field rules, expired and missing tokens, and changing the profile and password.
- [`test_wallets.py`](#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories) — 11 tests: the new wallet, the wallet cards, strangers, invite rules, declining and cancelling, role changes, removing and leaving, handing over ownership, archiving and categories.
- [`test_expenses.py`](#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up) — 12 tests: the three split types, field rules, who can edit, the version clash, the edit history, soft delete, filters and pages, balances with suggestions, and settle-up rules.
- [`test_budgets_and_live.py`](#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets) — 6 tests: alerts fire once at 80% and once at 100%, a new month can alert again, the dashboard numbers, live messages, refused sockets, and viewers listening.
- [`test_history.py`](#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report) — 5 tests: pages and filters of the activity list, an append-only history, the bell's read and unread counts, the 90-day clean-up, and the monthly report.
- [`test_imports.py`](#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel) — 5 tests: good and bad rows in a CSV, the same file twice, an Excel file, file checks and permissions, and the live progress messages.
- [`test_recurring.py`](#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job) — 8 tests: owner-only creation and day rules, adding a bill once even if the job runs twice, catching up after downtime, weekly bills, a payer who left, pause and resume, editing, and budget alerts.

**How the 54 tests are laid out:**

| File | Tests | What it proves | Fixtures its tests ask for |
|---|---|---|---|
| `test_auth.py` | 7 | sign-up, login, tokens, profile | `api` |
| `test_wallets.py` | 11 | roles, invites, archiving, categories | `api` (the first test) or `api` and `flat` (the other ten) |
| `test_expenses.py` | 12 | splits, edits, deletes, filters, balances, settle-up | `api` and `flat` |
| `test_budgets_and_live.py` | 6 | budget alerts, the dashboard, websockets | `api` and `flat` |
| `test_history.py` | 5 | activity, notifications, clean-up, the report | `api` and `flat` |
| `test_imports.py` | 5 | CSV and Excel imports | `api` and `flat` |
| `test_recurring.py` | 8 | recurring bills and the scheduled job | `api` and `flat` |

Eight tests ask for `api` only and the other 46 ask for `api` and `flat`. No test asks for `client` or `database` by name; they run anyway because `api` needs `client` and `database` is marked `autouse`.

**The order in which pytest sets things up, as pytest itself prints it** (`pytest --setup-show` on one test that uses `flat` and one that uses only `api`; `S` means session scope, `F` means function scope):

```text
SETUP    S database
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_wallets.py::test_my_wallets_cards_show_role_balance_and_count (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
        SETUP    F client
        SETUP    F api (fixtures used: client)
        tests/test_auth.py::test_no_token (fixtures used: api, client, database) .
        TEARDOWN F api
        TEARDOWN F client
TEARDOWN S database
2 passed in 0.54s
```

**How to read this output:** read from the top. `database` is set up **once** (the `S` line at the far left) and torn down at the very end. For each test, the fixtures are built from the **bottom of the dependency chain upwards**: `client` first (it empties the database), then `api` (which needs `client`), then `flat` (which needs `api`). After the test they are torn down in the **reverse** order. The second test never asks for `flat`, so no wallet is created for it, and its `client` starts from another empty database.

**Real result of the whole suite, run for this doc** (`python3 -m pytest -v`; `pytest.ini` already adds `-q`, and the extra `-v` brings it back to the normal layout of one dot per test):

```text
collected 54 items

tests/test_auth.py .......                                               [ 12%]
tests/test_budgets_and_live.py ......                                    [ 24%]
tests/test_expenses.py ............                                      [ 46%]
tests/test_history.py .....                                              [ 55%]
tests/test_imports.py .....                                              [ 64%]
tests/test_recurring.py ........                                         [ 79%]
tests/test_wallets.py ...........                                        [100%]

============================= 54 passed in 18.46s ==============================
```

**How to read this output:** each dot is one passed test, grouped by file in alphabetical order, with the share of the run completed at the right. The dot counts (7, 6, 12, 5, 5, 8, 11) are the test counts in the table above, and they add up to 54. A failure would show an `F` instead of a dot, with the failing line and the two values it compared printed below.

The five slowest steps of that run were `test_activity_pages_and_filters` (1.10 s, it makes 30 expenses), `test_filters_and_pages` (0.93 s, 25 expenses), `test_dashboard` (0.40 s), `test_alerts_fire_once_at_80_and_once_at_100` (0.36 s) and the setup of `test_edit_applies_from_the_next_due_date` (0.34 s). Everything is fast because password hashing uses 4 rounds in tests (line 8 of `conftest.py`), and the app talks to a real PostgreSQL database on the same machine.



## 79. `backend/tests/__init__.py`: marking the folder as a package

### Simple version

A folder with an `__init__.py` file is a **package**: Python lets other files import from it. This one has no code, only a sentence saying what the folder is for. It exists so the test files can write `from tests.conftest import add_expense`.

### Real-life example

The label on the door of a room: it does not do any work, but it tells everyone what the room is and lets people find it by name.

### Real-world use case

Test helpers (the functions that every test file shares) live in `conftest.py`. Without this file, `from tests.conftest import ...` would fail with `ModuleNotFoundError`.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ the pytest suite: every rule in doc 1 sections 3-17, run against the shared_wallet_test database """
```

**What each line does:**

- Line 1 — the docstring: the folder holds the whole pytest suite, and every rule in doc 1 sections 3 to 17 is checked against the separate `shared_wallet_test` database.

**Who uses this file:** nothing imports it; it is started or read directly (pytest finds it by itself when it walks the `tests` folder).

### Connecting back

`pytest.ini` (part 9) sets `pythonpath = .`, which puts the `backend` folder on Python's search path, so the name `tests` can be found. This file is what makes that name an importable package.

---

## 80. `backend/tests/conftest.py`: the shared setup: the test database, the test client and the helper functions

### Simple version

`conftest.py` is a **special file name**: pytest reads it before running any test and makes everything it defines available to all tests in the folder. Here it does four jobs. It points the app at a **separate test database** (so the tests can never touch real data). It builds that database from the real Alembic migration. It empties every table before each test, so no test depends on another. And it builds a small toolkit so a test can read like a story: "register Ravi, create the wallet, add an expense, check the balances".

### Real-life example

A film set that is reset between takes. Before each take the crew clears the table, puts the same props back in the same places, and sets the clock on the wall to the same time. The actors (the tests) then perform one scene without worrying about what happened in the previous one.

### Real-world use case

Every serious backend project has a `conftest.py`. It is where the cost of a test lives: a test that needs five lines of setup gets written, and a test that needs fifty lines of setup does not. Here `flat` turns a scene that would take about 20 requests into a single word in the test's argument list.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import asyncio
  2  import os
  3  from datetime import date
  4  from types import SimpleNamespace
  5  
  6  # these must be set before anything imports app.config, because settings are read once at import (fastapi doc 10)
  7  os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:postgres@localhost/shared_wallet_test"
  8  os.environ["TESTING"] = "true"
  9  os.environ["RUN_SCHEDULER"] = "false"
 10  
 11  import pytest
 12  from alembic import command
 13  from alembic.config import Config
 14  from fastapi.testclient import TestClient
 15  from sqlalchemy import text
 16  from sqlalchemy.ext.asyncio import create_async_engine
 17  
 18  from app.config import settings
 19  from app.core.deps import get_today
 20  from app.main import app
 21  
 22  # every test runs as if today were 15 january 2027, so dates and months never depend on the real clock
 23  TODAY = date(2027, 1, 15)
 24  TABLES = ("activity, budget_alerts, budgets, expense_shares, expenses, import_jobs, invites, memberships, "
 25            "notifications, recurring_bills, settlements, categories, wallets, users")
 26  
 27  
 28  @pytest.fixture(scope="session", autouse=True)
 29  def database():
 30      """ once per run: builds the test database with the real migration, so the migration is tested too """
 31      command.upgrade(Config("alembic.ini"), "head")
 32  
 33  
 34  async def _truncate() -> None:
 35      """ empties every table and restarts ids at 1 """
 36      engine = create_async_engine(settings.database_url)
 37      async with engine.begin() as conn:
 38          await conn.execute(text(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE"))
 39      await engine.dispose()
 40  
 41  
 42  @pytest.fixture
 43  def client():
 44      """ a fresh, empty database and a test client with "today" pinned """
 45      asyncio.run(_truncate())
 46      app.dependency_overrides[get_today] = lambda: TODAY
 47      with TestClient(app) as test_client:
 48          yield test_client
 49      # without this, an override from one test leaks into the next (fastapi doc 10 section 7)
 50      app.dependency_overrides.clear()
 51  
 52  
 53  class Api:
 54      """ makes tests read like steps: api.post("ravi", "/wallets", json={...}) sends as ravi """
 55  
 56      def __init__(self, client: TestClient):
 57          self.client = client
 58          self.tokens: dict[str, str] = {}
 59          self.ids: dict[str, int] = {}
 60  
 61      def register(self, username: str, password: str = "secret123") -> int:
 62          """ registers and logs in; remembers the token and id under the username """
 63          response = self.client.post("/auth/register", json={"username": username, "display_name": username.title(),
 64                                                               "email": f"{username}@example.com", "password": password})
 65          assert response.status_code == 201, response.text
 66          self.ids[username] = response.json()["id"]
 67          token = self.client.post("/auth/token", data={"username": username, "password": password}).json()["access_token"]
 68          self.tokens[username] = token
 69          return self.ids[username]
 70  
 71      def call(self, method: str, user: str | None, url: str, **kwargs):
 72          """ one request, with the user's bearer token if a user is given """
 73          headers = {"Authorization": f"Bearer {self.tokens[user]}"} if user else {}
 74          return self.client.request(method, url, headers=headers, **kwargs)
 75  
 76      def get(self, user, url, **kw):
 77          return self.call("GET", user, url, **kw)
 78  
 79      def post(self, user, url, **kw):
 80          return self.call("POST", user, url, **kw)
 81  
 82      def put(self, user, url, **kw):
 83          return self.call("PUT", user, url, **kw)
 84  
 85      def patch(self, user, url, **kw):
 86          return self.call("PATCH", user, url, **kw)
 87  
 88      def delete(self, user, url, **kw):
 89          return self.call("DELETE", user, url, **kw)
 90  
 91  
 92  @pytest.fixture
 93  def api(client) -> Api:
 94      """ the helper above, on a fresh database """
 95      return Api(client)
 96  
 97  
 98  def join(api: Api, wallet_id: int, username: str, role: str = "member") -> None:
 99      """ the owner (ravi) invites someone and they accept """
100      invite = api.post("ravi", f"/wallets/{wallet_id}/invites", json={"username": username, "role": role})
101      assert invite.status_code == 201, invite.text
102      assert api.post(username, f"/invites/{invite.json()['id']}/accept").status_code == 204
103  
104  
105  @pytest.fixture
106  def flat(api) -> SimpleNamespace:
107      """ the doc 1 example: ravi owns "Flat 302", priya and arjun are members """
108      for name in ("ravi", "priya", "arjun"):
109          api.register(name)
110      wallet_id = api.post("ravi", "/wallets", json={"name": "Flat 302"}).json()["id"]
111      join(api, wallet_id, "priya")
112      join(api, wallet_id, "arjun")
113      categories = {c["name"]: c["id"] for c in api.get("ravi", f"/wallets/{wallet_id}/categories").json()}
114      return SimpleNamespace(id=wallet_id, url=f"/wallets/{wallet_id}", cat=categories, ids=api.ids)
115  
116  
117  def add_expense(api: Api, flat, user: str, amount: int, paid_by: str, people: list[str], split_type: str = "equal",
118                  values: list[int] | None = None, category: str = "Groceries", day: date = TODAY, description: str = "Groceries"):
119      """ posts an expense; amounts are paise, people are usernames """
120      values = values or [0] * len(people)
121      return api.post(user, f"{flat.url}/expenses", json={
122          "description": description, "amount_paise": amount, "expense_date": day.isoformat(),
123          "category_id": flat.cat[category], "paid_by_id": flat.ids[paid_by], "split_type": split_type,
124          "shares": [{"user_id": flat.ids[p], "value": v} for p, v in zip(people, values)],
125      })
126  
127  
128  def balances(api: Api, flat, user: str = "ravi") -> dict[str, int]:
129      """ username -> balance in paise """
130      names = {v: k for k, v in flat.ids.items()}
131      return {names[b["user_id"]]: b["balance_paise"] for b in api.get(user, f"{flat.url}/balances").json()["balances"]}
```

**What each line does:**

- Line 1 — `asyncio`, Python's tool for running `async` code. The tests are plain functions, but the database code is `async`, so `asyncio.run(...)` is the bridge between the two.
- Line 2 — `os`, to set environment variables.
- Line 3 — `date`, for the fixed "today".
- Line 4 — `SimpleNamespace`, a tiny object whose attributes you can set freely (`flat.id`, `flat.url`); it is used by the `flat` fixture.
- Line 6 — a comment with the most important rule in the file: the three environment variables must be set **before** `app.config` is imported, because the settings are read once, at import time.
- Line 7 — `DATABASE_URL` points at `shared_wallet_test`, a different database from the real `shared_wallet`. Tests that delete everything between tests must never be pointed at real data.
- Line 8 — `TESTING=true`. The app reads this in three places: `database.py` turns off connection pooling (`NullPool`), `security.py` hashes passwords with 4 rounds instead of 12 (a fast test run), and `main.py` does not start the scheduler.
- Line 9 — `RUN_SCHEDULER=false`, a second guard so no hourly background job starts in a test.
- Line 11 — `pytest`, for the `@pytest.fixture` decorator.
- Lines 12–13 — Alembic's `command` and `Config`, so the test run can call `alembic upgrade head` from Python.
- Line 14 — `TestClient`, FastAPI's fake browser: it sends requests straight into the app, with no network.
- Line 15 — `text`, for writing the one raw SQL statement in `_truncate`.
- Line 16 — `create_async_engine`, to open a database connection of the tests' own.
- Line 18 — the `settings` object, which now holds the test database URL because lines 7 to 9 ran first.
- Line 19 — `get_today`, the dependency that returns today's date. It is the thing line 46 replaces.
- Line 20 — the real `app` object that the tests run against; there is no test copy of the app.
- Line 22 — a comment: every test pretends today is 15 January 2027, so no date or month in any test depends on the real clock.
- Line 23 — `TODAY = date(2027, 1, 15)`. The month `2027-01`, the "future date" checks and the weekday of the weekly bill all follow from this one line.
- Lines 24–25 — `TABLES`, a text of all 14 table names. The order does not matter because the statement on line 38 uses `CASCADE`.
- Line 28 — `@pytest.fixture(scope="session", autouse=True)`: **session** scope means it runs once for the whole test run, and **autouse** means no test has to ask for it. The `--setup-show` output below shows it as `SETUP S database`.
- Lines 29–30 — the function and its docstring: it builds the test database with the real migration, so a mistake in the migration would fail the tests.
- Line 31 — `command.upgrade(Config("alembic.ini"), "head")` is the same as typing `alembic upgrade head`. Alembic's `env.py` reads `DATABASE_URL`, which is the test database here. When the database is already at the latest version this does nothing, which is why the log prints only two `INFO` lines.
- Lines 34–36 — `_truncate`, an `async` function that opens a connection of its own.
- Lines 37–38 — `engine.begin()` starts a transaction, and `TRUNCATE ... RESTART IDENTITY CASCADE` empties all 14 tables, sets every id counter back to 1 (so Ravi is always user 1) and follows the foreign keys.
- Line 39 — `engine.dispose()` closes the connection; nothing is left open between tests.
- Lines 42–43 — `@pytest.fixture` with no scope means **function** scope: it runs again for every test. This is the fixture that makes tests independent.
- Line 44 — the docstring: a fresh, empty database and a test client with "today" pinned.
- Line 45 — `asyncio.run(_truncate())` empties the database. It is the first thing that happens in every test.
- Line 46 — `app.dependency_overrides[get_today] = lambda: TODAY`: wherever a route asks for `Today` (the `get_today` dependency), FastAPI now gets 15 January 2027.
- Line 47 — `with TestClient(app) as test_client:` the `with` matters: it runs the app's startup and shutdown code and keeps one event loop alive for the whole test, which is also what `api.client.portal` uses in later files.
- Line 48 — `yield test_client` hands the client to the test and pauses here until the test is finished.
- Lines 49–50 — the comment and the clean-up: the override is removed, otherwise it would leak into the next test (doc 10 section 9).
- Lines 53–54 — the class `Api` and its docstring: it makes a test read like steps, `api.post("ravi", "/wallets", json={...})` meaning "send this as Ravi".
- Lines 56–59 — `__init__` keeps the client, a dictionary of tokens (`username -> token`) and a dictionary of ids (`username -> user id`).
- Lines 61–62 — `register`, which registers **and** logs in.
- Lines 63–64 — it posts to `/auth/register` with a display name made by `.title()` ("ravi" becomes "Ravi"), an email made from the username and a default password.
- Line 65 — `assert response.status_code == 201, response.text`: if registration fails, the assertion message shows the server's answer instead of an unhelpful bare failure.
- Line 66 — it remembers the new user's id under the username.
- Line 67 — it then logs in with `/auth/token` (as a form, `data=`, because the OAuth2 login route reads form fields, not JSON) and takes the `access_token`.
- Lines 68–69 — it remembers the token and returns the id.
- Lines 71–72 — `call`, the one place where requests are sent.
- Line 73 — if a user is given, the header `Authorization: Bearer <that user's token>` is built; with `None` there is no header, which is how the tests send "anonymous" requests.
- Line 74 — `self.client.request(method, url, headers=headers, **kwargs)` sends it; `json=`, `data=` and `files=` pass straight through.
- Lines 76–89 — `get`, `post`, `put`, `patch` and `delete`, each one line that calls `call` with the right method. They are what the tests actually use.
- Lines 92–95 — the `api` fixture: it asks for `client` (so the database is emptied first) and wraps it in an `Api`.
- Lines 98–99 — `join`, a plain helper function (not a fixture): the owner invites someone and they accept.
- Line 100 — the owner, always `ravi`, posts an invite to `/wallets/{id}/invites` with a role.
- Line 101 — it checks the invite was created (201).
- Line 102 — the invited person accepts (`/invites/{id}/accept`, answer 204, "no content"). Two lines of real requests turn two accounts into members of a wallet.
- Lines 105–106 — the `flat` fixture, which depends on `api`.
- Line 107 — its docstring: the example from doc 1, where Ravi owns "Flat 302" and Priya and Arjun are members.
- Lines 108–109 — it registers the three people; their ids are 1, 2 and 3, because the ids restart at 1.
- Line 110 — Ravi creates the wallet; its id is 1.
- Lines 111–112 — Priya and Arjun are invited and accept, as members.
- Line 113 — it reads the wallet's 8 default categories and turns the list into a dictionary `name -> id`, for example `{'Rent': 1, 'Groceries': 2, ..., 'Other': 8}`.
- Line 114 — it returns a `SimpleNamespace` with the wallet id, the url `/wallets/1`, the category ids and the user ids, so a test can write `flat.cat['Groceries']`.
- Lines 117–118 — `add_expense`, the helper behind most tests: amounts are paise, people are usernames.
- Line 119 — its docstring.
- Line 120 — if no values are given, every person gets `0` (equal splits need no values).
- Line 121 — it posts to `{wallet url}/expenses` as `user`.
- Lines 122–124 — the JSON body, built from names: the category id from `flat.cat`, the payer id from `flat.ids`, and one `{"user_id", "value"}` pair per person with `zip`.
- Line 125 — the closing of the body; the **response** is returned so the test can check the status or the data.
- Lines 128–129 — `balances`, which returns `username -> balance in paise`.
- Line 130 — it flips `flat.ids` so a user id can be turned back into a name.
- Line 131 — it reads `/wallets/{id}/balances` and builds the dictionary. After one ₹100 grocery bill paid by Ravi and split three ways this returns `{'ravi': 6666, 'arjun': -3333, 'priya': -3333}`, and the three numbers always add up to 0.

**Who uses this file:** [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), [`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), [`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), [`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), [`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories). It is also read directly (pytest reads it by itself before the first test, so even a test that imports nothing from it still gets its fixtures).

### Connecting back

[Doc 10](../docs/10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero) taught fixtures, [section 4](../docs/10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything) taught why the environment is set before the imports, and [section 9](../docs/10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) why the override is cleared. The settings it sets are read in [`backend/app/config.py`](03%20code%20walkthrough_1.md#2-backendappconfigpy-the-settings), and the migration it runs is [`backend/alembic/versions/2026_12_13_1433-eae4d3bc05ef_create_tables.py`](03%20code%20walkthrough_9.md#78-backendalembicversions2026_12_13_1433-eae4d3bc05ef_create_tablespy-the-first-migration-which-creates-all-14-tables).

---

## 81. `backend/tests/test_auth.py`: tests for sign-up, login, tokens and the profile

### Simple version

These tests act as a person using the account screens: they register, log in, try a wrong password, send an expired ticket and change their password. Each test checks both the **status code** (201, 401, 409, 422) and the **exact text** of the error the person would see.

### Real-life example

A security guard's checklist: "does a valid pass open the door", "does an expired pass fail", "does the guard give the same answer for a wrong name and a wrong pin", "can someone change their pin without knowing the old one".

### Real-world use case

Login is the part of an app that must be right. These tests pin down behaviour that is easy to break by accident, such as telling a stranger which usernames exist, or accepting a token after it has expired.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import UTC, datetime, timedelta
 2  
 3  import jwt
 4  
 5  from app.config import settings
 6  
 7  
 8  def test_register_login_and_me(api):
 9      """ an account can log in and see itself; the hash never leaves the server """
10      api.register("ravi")
11      me = api.get("ravi", "/auth/me")
12      assert me.status_code == 200
13      assert me.json() == {"id": 1, "username": "ravi", "display_name": "Ravi", "email": "ravi@example.com"}
14  
15  
16  def test_username_and_email_are_unique_ignoring_case(api):
17      """ "RAVI" is the same username as "ravi" """
18      api.register("ravi")
19      again = api.post(None, "/auth/register", json={"username": "RAVI", "display_name": "R", "email": "x@example.com", "password": "secret123"})
20      assert again.status_code == 409
21      assert again.json() == {"error": "conflict", "detail": "That username is already taken"}
22      email = api.post(None, "/auth/register", json={"username": "ravi2", "display_name": "R", "email": "RAVI@example.com", "password": "secret123"})
23      assert email.json()["detail"] == "That email is already registered"
24  
25  
26  def test_wrong_password_and_unknown_user_look_the_same(api):
27      """ the answer doesn't reveal which usernames exist """
28      api.register("ravi")
29      wrong = api.post(None, "/auth/token", data={"username": "ravi", "password": "nope-nope"})
30      unknown = api.post(None, "/auth/token", data={"username": "nobody", "password": "nope-nope"})
31      assert wrong.status_code == unknown.status_code == 401
32      assert wrong.json() == unknown.json() == {"error": "not_authenticated", "detail": "Incorrect username or password"}
33  
34  
35  def test_register_rules(api):
36      """ username letters/digits/_ 3-30, a real email, password 8+ """
37      bad = api.post(None, "/auth/register", json={"username": "a b", "display_name": "A", "email": "not-an-email", "password": "short"})
38      assert bad.status_code == 422
39      assert bad.json()["error"] == "validation_error"
40      assert {f["field"] for f in bad.json()["fields"]} == {"username", "email", "password"}
41  
42  
43  def test_expired_token_is_refused(api):
44      """ a token past its exp gets 401 "Token has expired" """
45      user_id = api.register("ravi")
46      old = jwt.encode({"sub": str(user_id), "exp": datetime.now(UTC) - timedelta(minutes=1)}, settings.secret_key, algorithm=settings.algorithm)
47      response = api.client.get("/auth/me", headers={"Authorization": f"Bearer {old}"})
48      assert response.status_code == 401
49      assert response.json()["detail"] == "Token has expired"
50      assert response.headers["WWW-Authenticate"] == "Bearer"
51  
52  
53  def test_no_token(api):
54      """ no Authorization header at all """
55      response = api.get(None, "/wallets")
56      assert response.status_code == 401
57      # the same json shape as every other error, and the header that tells a client how to log in
58      assert response.json() == {"error": "not_authenticated", "detail": "Not authenticated"}
59      assert response.headers["WWW-Authenticate"] == "Bearer"
60  
61  
62  def test_profile_and_password(api):
63      """ display name changes; the password changes only with the right old one """
64      api.register("ravi")
65      assert api.patch("ravi", "/auth/me", json={"display_name": "Ravi K"}).json()["display_name"] == "Ravi K"
66      wrong = api.post("ravi", "/auth/me/password", json={"old_password": "nope-nope", "new_password": "newsecret1"})
67      assert wrong.status_code == 422
68      assert wrong.json()["detail"] == "The old password is incorrect"
69      assert api.post("ravi", "/auth/me/password", json={"old_password": "secret123", "new_password": "newsecret1"}).status_code == 204
70      assert api.post(None, "/auth/token", data={"username": "ravi", "password": "newsecret1"}).status_code == 200
```

**What each line does:**

- Line 1 — the date tools for building a token that has already expired.
- Line 3 — `jwt` (the PyJWT library), to build a token by hand in one test.
- Line 5 — the app's `settings`, for the real signing key.
- Line 8 — the first test. A test is just a function whose name starts with `test_`; its argument `api` is the fixture, which pytest supplies.
- Line 9 — the docstring says what is being proven: an account can log in and see itself, and the password hash never leaves the server.
- Line 10 — `api.register("ravi")` registers and logs in; Ravi is user 1.
- Line 11 — `GET /auth/me` as Ravi.
- Line 12 — the status must be 200.
- Line 13 — the whole body must be **exactly** `{"id": 1, "username": "ravi", "display_name": "Ravi", "email": "ravi@example.com"}`. Because it is compared with `==`, an extra field such as `hashed_password` would fail the test; that is how "the hash never leaves the server" is checked.
- Lines 16–18 — the second test: register Ravi, then register `RAVI` with a different email.
- Line 19 — user `None` means no token (registering needs none); the username is the same as Ravi's apart from the capitals.
- Lines 20–21 — it must be refused with 409 and exactly `{"error": "conflict", "detail": "That username is already taken"}`.
- Line 22 — now a new username `ravi2` but the email `RAVI@example.com`, the same address as Ravi's apart from capitals.
- Line 23 — the message must say `That email is already registered`. Together, lines 19 to 23 prove usernames and emails are compared ignoring case.
- Lines 26–28 — the third test: Ravi exists; one login uses his name and a wrong password, the other an unknown name.
- Lines 29–30 — both go to `/auth/token` as form data (`data=`).
- Line 31 — both statuses must be 401, and the chained comparison `a == b == 401` checks the three at once.
- Line 32 — both bodies must be **identical**: `Incorrect username or password`. If the unknown name got a different message, an attacker could find out which usernames exist. The app also hashes a dummy password for unknown names, so the two answers take the same time (measured in [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password): 0.271 s against 0.272 s).
- Lines 35–37 — the fourth test: a username with a space, an email without an `@` and a password of 5 letters, all invalid at once.
- Lines 38–39 — the status 422 and `"error": "validation_error"`.
- Line 40 — `{f["field"] for f in bad.json()["fields"]}` collects the names of the broken fields into a **set**, and the test requires exactly `{"username", "email", "password"}`: every problem is reported, none is invented (`display_name` was fine and is not listed).
- Lines 43–45 — the fifth test: register Ravi and keep his id.
- Line 46 — it builds a token by hand with PyJWT: `sub` is his id, `exp` is one minute **in the past**, signed with the real `settings.secret_key` and `settings.algorithm`. Because the signature is genuine, the only thing wrong with the token is its age.
- Line 47 — `api.client.get(...)` is used instead of `api.get(...)` because this token is not in `api.tokens`; the header is written by hand.
- Lines 48–49 — status 401 and the message `Token has expired`.
- Line 50 — the header `WWW-Authenticate: Bearer` must be present: it tells a client how to log in.
- Lines 53–55 — the sixth test: `api.get(None, "/wallets")` sends a request with no `Authorization` header at all.
- Line 56 — the status must be 401.
- Lines 57–58 — the comment and the check: the same JSON shape `{"error": "not_authenticated", "detail": "Not authenticated"}` as every other error.
- Line 59 — the `WWW-Authenticate` header again.
- Lines 62–64 — the seventh test: register Ravi.
- Line 65 — `PATCH /auth/me` changes his display name; the response must show `Ravi K`.
- Lines 66–68 — a password change with the **wrong** old password: status 422 and the message `The old password is incorrect`.
- Line 69 — with the right old password the change returns 204 (no content).
- Line 70 — logging in with the **new** password must now return 200, which proves the new hash was really saved.

**Who uses this file:** nothing imports it; it is started or read directly (`pytest` collects every function whose name starts with `test_`; the one fixture these tests use is `api` (so `client` and `database` run as well)).

### Connecting back

[Doc 1 section 5](01%20app%20overview.md#5-signing-up-and-logging-in) is the screen, and the rules under test are in [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) and [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller). [Doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md) built the error shapes that these tests compare. Doc 5 lists the fixtures each of these tests uses.

---

## 82. `backend/tests/test_wallets.py`: tests for wallets, invites, roles, archiving and categories

### Simple version

These tests check **who is allowed to do what** in a wallet. They try every door as the wrong person (a stranger, a member, a viewer) and as the right person (the owner), and they check both the answer code and the exact message. They are the proof that the backend, not the screen, enforces the rules.

### Real-life example

A building's visitor rules, tested by sending different people to the same doors: a resident, a guest with a day pass, and someone off the street. Each one is turned away, or let in, with the sentence the security desk would say.

### Real-world use case

Permission bugs are the dangerous bugs: they let someone read or change what is not theirs. Writing each rule as a test means a future change cannot quietly open a door.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from tests.conftest import add_expense, join
  2  
  3  
  4  def test_new_wallet_has_owner_and_default_categories(api):
  5      """ the creator is the owner; eight categories are ready """
  6      api.register("ravi")
  7      wallet = api.post("ravi", "/wallets", json={"name": "Goa trip", "description": "March"})
  8      assert wallet.status_code == 201
  9      assert wallet.json()["my_role"] == "owner"
 10      names = [c["name"] for c in api.get("ravi", "/wallets/1/categories").json()]
 11      assert names == ["Rent", "Groceries", "Electricity", "Internet", "Eating out", "Travel", "Shopping", "Other"]
 12  
 13  
 14  def test_my_wallets_cards_show_role_balance_and_count(api, flat):
 15      """ each card: role, my balance there, how many people """
 16      add_expense(api, flat, "ravi", 30000, "ravi", ["ravi", "priya", "arjun"])
 17      card = api.get("priya", "/wallets").json()[0]
 18      assert (card["name"], card["my_role"], card["my_balance_paise"], card["member_count"]) == ("Flat 302", "member", -10000, 3)
 19  
 20  
 21  def test_strangers_get_404_not_403(api, flat):
 22      """ someone outside the wallet can't even learn it exists """
 23      api.register("stranger")
 24      for url in (flat.url, f"{flat.url}/expenses", f"{flat.url}/balances", f"{flat.url}/activity"):
 25          response = api.get("stranger", url)
 26          assert response.status_code == 404
 27          assert response.json() == {"error": "not_found", "detail": "Wallet not found"}
 28  
 29  
 30  def test_invite_rules(api, flat):
 31      """ username must exist, not be in the wallet, and have no pending invite; only the owner invites """
 32      api.register("meera")
 33      assert api.post("ravi", f"{flat.url}/invites", json={"username": "ghost", "role": "member"}).status_code == 404
 34      assert api.post("ravi", f"{flat.url}/invites", json={"username": "priya", "role": "member"}).json()["detail"] == "Priya is already in this wallet"
 35      assert api.post("priya", f"{flat.url}/invites", json={"username": "meera", "role": "member"}).status_code == 403
 36      first = api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "viewer"})
 37      assert first.status_code == 201
 38      assert api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "viewer"}).json()["detail"] == "Meera already has a pending invite"
 39      assert [i["username"] for i in api.get("arjun", f"{flat.url}/invites").json()] == ["meera"]
 40      mine = api.get("meera", "/invites").json()
 41      assert (mine[0]["wallet_name"], mine[0]["invited_by_name"], mine[0]["role"]) == ("Flat 302", "Ravi", "viewer")
 42  
 43  
 44  def test_decline_and_cancel(api, flat):
 45      """ declining closes the invite; the owner can cancel one """
 46      api.register("meera")
 47      api.register("kabir")
 48      meera = api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "member"}).json()["id"]
 49      kabir = api.post("ravi", f"{flat.url}/invites", json={"username": "kabir", "role": "member"}).json()["id"]
 50      assert api.post("meera", f"/invites/{meera}/decline").status_code == 204
 51      assert api.delete("ravi", f"{flat.url}/invites/{kabir}").status_code == 204
 52      assert api.post("kabir", f"/invites/{kabir}/accept").status_code == 404
 53      assert api.get("meera", flat.url).status_code == 404
 54      assert api.get("ravi", f"{flat.url}/invites").json() == []
 55  
 56  
 57  def test_member_becomes_viewer_only_at_zero_balance(api, flat):
 58      """ viewers can't owe, so a member with a balance can't become one """
 59      add_expense(api, flat, "ravi", 30000, "ravi", ["ravi", "priya", "arjun"])
 60      refused = api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
 61      assert refused.status_code == 409
 62      assert refused.json()["detail"] == "Settle up first: Priya's balance is -₹100.00"
 63      api.post("priya", f"{flat.url}/settlements", json={"from_user_id": flat.ids["priya"], "to_user_id": flat.ids["ravi"],
 64                                                        "amount_paise": 10000, "settled_on": "2027-01-15"})
 65      changed = api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
 66      assert changed.json()["role"] == "viewer"
 67      assert add_expense(api, flat, "priya", 500, "priya", ["priya"]).status_code == 403
 68  
 69  
 70  def test_viewer_gets_403_and_cant_be_in_a_split(api, flat):
 71      """ the backend checks roles even if the screen hides the button """
 72      api.register("meera")
 73      join(api, flat.id, "meera", "viewer")
 74      flat.ids["meera"] = api.ids["meera"]
 75      blocked = add_expense(api, flat, "meera", 500, "ravi", ["ravi"])
 76      assert blocked.status_code == 403
 77      assert blocked.json() == {"error": "permission_denied", "detail": "Viewers can't add expenses"}
 78      in_split = add_expense(api, flat, "ravi", 500, "ravi", ["ravi", "meera"])
 79      assert in_split.status_code == 422
 80      assert in_split.json()["detail"] == "Meera can't be in a split: only owners and members can"
 81      assert api.get("meera", f"{flat.url}/balances").status_code == 200
 82  
 83  
 84  def test_remove_and_leave_need_zero_balance(api, flat):
 85      """ "settle up first"; the owner can neither be removed nor leave """
 86      add_expense(api, flat, "ravi", 20000, "ravi", ["ravi", "arjun"])
 87      assert api.delete("ravi", f"{flat.url}/members/{flat.ids['arjun']}").status_code == 409
 88      assert api.post("arjun", f"{flat.url}/leave").status_code == 409
 89      assert api.post("ravi", f"{flat.url}/leave").json()["detail"] == "Hand over ownership before leaving"
 90      assert api.delete("ravi", f"{flat.url}/members/{flat.ids['ravi']}").status_code == 422
 91      assert api.delete("priya", f"{flat.url}/members/{flat.ids['arjun']}").status_code == 403
 92      assert api.delete("ravi", f"{flat.url}/members/{flat.ids['priya']}").status_code == 204
 93      assert api.get("priya", flat.url).status_code == 404
 94  
 95  
 96  def test_hand_over_ownership(api, flat):
 97      """ only to a member; the old owner becomes a member and can then leave """
 98      api.register("meera")
 99      join(api, flat.id, "meera", "viewer")
100      assert api.post("ravi", f"{flat.url}/transfer-ownership", json={"user_id": api.ids["meera"]}).status_code == 422
101      assert api.post("ravi", f"{flat.url}/transfer-ownership", json={"user_id": flat.ids["priya"]}).status_code == 204
102      roles = {m["username"]: m["role"] for m in api.get("ravi", f"{flat.url}/members").json()}
103      assert roles == {"priya": "owner", "ravi": "member", "arjun": "member", "meera": "viewer"}
104      assert api.post("ravi", f"{flat.url}/leave").status_code == 204
105  
106  
107  def test_archived_wallet_is_read_only(api, flat):
108      """ every change is refused until the owner reopens it """
109      assert api.put("priya", f"{flat.url}/archive", json={"archived": True}).status_code == 403
110      assert api.put("ravi", f"{flat.url}/archive", json={"archived": True}).json()["archived"] is True
111      refused = add_expense(api, flat, "ravi", 500, "ravi", ["ravi"])
112      assert refused.status_code == 409
113      assert refused.json()["detail"] == "This wallet is archived"
114      assert api.get("priya", f"{flat.url}/dashboard").status_code == 200
115      api.put("ravi", f"{flat.url}/archive", json={"archived": False})
116      assert add_expense(api, flat, "ravi", 500, "ravi", ["ravi"]).status_code == 201
117  
118  
119  def test_categories(api, flat):
120      """ owner adds (unique, ignoring case), renames and hides; a hidden one can't be picked for new expenses """
121      assert api.post("priya", f"{flat.url}/categories", json={"name": "Gas"}).status_code == 403
122      gas = api.post("ravi", f"{flat.url}/categories", json={"name": "Gas"})
123      assert gas.status_code == 201
124      assert api.post("ravi", f"{flat.url}/categories", json={"name": "gas"}).status_code == 409
125      old = add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Travel").json()
126      hidden = api.patch("ravi", f"{flat.url}/categories/{flat.cat['Travel']}", json={"hidden": True})
127      assert hidden.json() == {"id": flat.cat["Travel"], "name": "Travel", "hidden": True}
128      assert add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Travel").json()["detail"] == "The Travel category is hidden"
129      assert api.get("ravi", f"{flat.url}/expenses/{old['id']}").json()["category_name"] == "Travel"
```

**What each line does:**

- Line 1 — the two helpers from `conftest.py`: `add_expense` (to create balances) and `join` (to add a person to the wallet).
- Lines 4–5 — the first test. It uses only `api`, so there is **no** `flat`; it builds its own wallet.
- Line 6 — it registers Ravi, user 1.
- Line 7 — it creates the wallet "Goa trip" with a description; the wallet's id is 1.
- Line 8 — the status is 201 (created).
- Line 9 — the response says `my_role` is `owner`: the creator is the owner.
- Line 10 — it reads `/wallets/1/categories`, the list of the wallet's categories, and keeps the names.
- Line 11 — the names must be exactly the 8 defaults in this order: Rent, Groceries, Electricity, Internet, Eating out, Travel, Shopping, Other.
- Lines 14–15 — the "My wallets" screen test: it uses `flat` (Ravi, Priya and Arjun in "Flat 302").
- Line 16 — Ravi pays ₹300 (30,000 paise) for the three of them.
- Line 17 — Priya asks for her own list of wallets and takes the first card.
- Line 18 — the card must say: name "Flat 302", role `member`, balance `-10000` paise (she owes ₹100) and `member_count` 3.
- Lines 21–23 — the strangers test: a new user `stranger` is registered; they are not in the wallet.
- Line 24 — four addresses: the wallet itself, its expenses, its balances and its activity.
- Lines 25–26 — the stranger asks for each and must always get **404**, not 403. A 403 would say "this wallet exists but you may not look"; a 404 says nothing at all.
- Line 27 — the body must be exactly `{"error": "not_found", "detail": "Wallet not found"}`, the same text a really missing wallet gets.
- Lines 30–32 — the invite rules test: Meera has an account but is not in the wallet.
- Line 33 — inviting `ghost`, who does not exist, gives 404.
- Line 34 — inviting Priya, who is already in, gives the message `Priya is already in this wallet`.
- Line 35 — Priya (a member) inviting someone gives 403: only the owner invites.
- Lines 36–37 — Ravi invites Meera as a `viewer`; the status is 201.
- Line 38 — inviting her **again** gives `Meera already has a pending invite`.
- Line 39 — Arjun, a plain member, can read the wallet's pending invites and sees `["meera"]`.
- Lines 40–41 — Meera's own list of invites (`/invites`) shows the wallet name `Flat 302`, who invited her (`Ravi`) and the role `viewer`.
- Lines 44–47 — the decline and cancel test: two new users, Meera and Kabir.
- Lines 48–49 — Ravi invites both and keeps the invite ids from the answers.
- Line 50 — Meera **declines** hers: 204.
- Line 51 — Ravi **cancels** Kabir's: 204.
- Line 52 — Kabir then tries to accept the cancelled invite: 404.
- Line 53 — Meera, who declined, still cannot see the wallet: 404.
- Line 54 — the wallet's list of pending invites is now empty.
- Lines 57–59 — the role test: Ravi pays ₹300 for the three of them, so Priya owes ₹100.
- Lines 60–62 — Ravi tries to turn Priya into a viewer. The answer is 409 and the message `Settle up first: Priya's balance is -₹100.00`. A viewer cannot owe money (viewers are not in splits), so a role change with a balance would break the books.
- Lines 63–64 — Priya records a payment of ₹100 to Ravi (`/settlements`, with the date `2027-01-15`), which brings her to zero.
- Lines 65–66 — the same role change now works: the new role is `viewer`.
- Line 67 — and as a viewer, Priya trying to add an expense gets 403.
- Lines 70–71 — the viewer test.
- Lines 72–73 — Meera is registered and joins as a `viewer`.
- Line 74 — the helper `add_expense` looks people up in `flat.ids`, so Meera's id is added there by hand.
- Lines 75–77 — Meera tries to add an expense: 403 and exactly `{"error": "permission_denied", "detail": "Viewers can't add expenses"}`. The screen hides the button, but this proves the **server** says no even if someone sends the request by hand.
- Lines 78–80 — Ravi tries to put Meera **in a split**: 422 and the message `Meera can't be in a split: only owners and members can`.
- Line 81 — a viewer may still **read**: the balances page returns 200.
- Lines 84–86 — the remove-and-leave test: Ravi pays ₹200 for himself and Arjun, so Arjun owes ₹100.
- Line 87 — Ravi tries to remove Arjun: 409, because Arjun's balance is not zero.
- Line 88 — Arjun tries to leave: 409 for the same reason.
- Line 89 — Ravi (the owner) tries to leave: the message `Hand over ownership before leaving`.
- Line 90 — removing the owner is refused with 422.
- Line 91 — Priya, a member, trying to remove Arjun gets 403: only the owner removes people.
- Line 92 — Ravi removes Priya, whose balance is zero because she was not in the split: 204.
- Line 93 — and Priya can no longer see the wallet: 404.
- Lines 96–99 — the ownership test: Meera joins as a viewer.
- Line 100 — handing ownership to Meera is refused with 422: only a member can become the owner.
- Line 101 — handing it to Priya works: 204.
- Lines 102–103 — the member list now shows Priya as `owner`, Ravi as `member`, Arjun as `member` and Meera as `viewer`.
- Line 104 — Ravi, now an ordinary member with a zero balance, can leave: 204.
- Lines 107–109 — the archive test: Priya, a member, tries to archive the wallet and is refused with 403 (line 109).
- Line 110 — Ravi archives it: the answer says `archived` is true.
- Lines 111–113 — Ravi then tries to add an expense: 409 and `This wallet is archived`.
- Line 114 — reading still works: the dashboard returns 200.
- Line 115 — Ravi reopens the wallet.
- Line 116 — and an expense is accepted again: 201.
- Lines 119–121 — the categories test: a member (Priya) adding a category gets 403.
- Lines 122–123 — Ravi adds `Gas`: 201.
- Line 124 — adding `gas` is refused with 409: the names are unique **ignoring case**.
- Line 125 — Ravi adds a Travel expense and keeps the answer in `old`.
- Lines 126–127 — Ravi hides Travel; the answer is exactly `{"id": ..., "name": "Travel", "hidden": True}`.
- Line 128 — adding another Travel expense now gives the message `The Travel category is hidden`.
- Line 129 — the old expense still shows its category name, `Travel`: hiding a category does not rewrite history.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 11 functions; ten of them use the `flat` fixture (so `api`, `client` and `database` too) and the first uses only `api`).

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) and [section 6](01%20app%20overview.md#6-wallets-and-invites) describe the rules, and [section 17](01%20app%20overview.md#17-rules-for-tricky-situations) the tricky cases. The code under test is [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites) and [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

---

## 83. `backend/tests/test_expenses.py`: tests for splitting, editing, deleting, searching expenses and settling up

### Simple version

These tests are the **heart of the project**: they check that money is split to the paisa, that balances always add up to zero, and that suggested payments really clear every debt. Each test sends real requests and then checks the exact numbers.

### Real-life example

A group of friends checking the bill after a trip. The test asks: does each person's share add up to the total, who is owed what, and if everyone makes the suggested payments, does everybody end at zero?

### Real-world use case

Money code must be tested with exact numbers, not "looks about right". These tests use the same example as doc 1 (₹100 split three ways), so a reader can follow the arithmetic by hand.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from datetime import date
  2  
  3  from tests.conftest import TODAY, add_expense, balances
  4  
  5  EVERYONE = ["ravi", "priya", "arjun"]
  6  
  7  
  8  def shares(response) -> dict[str, int]:
  9      """ name -> share in paise, from an expense response """
 10      return {s["name"].lower(): s["share_paise"] for s in response.json()["shares"]}
 11  
 12  
 13  def test_equal_split_leftover_goes_to_payer(api, flat):
 14      """ ₹100 / 3 paid by Ravi: Ravi ₹33.34, the others ₹33.33 (doc 1 section 8) """
 15      response = add_expense(api, flat, "ravi", 10000, "ravi", EVERYONE)
 16      assert response.status_code == 201
 17      assert shares(response) == {"ravi": 3334, "priya": 3333, "arjun": 3333}
 18  
 19  
 20  def test_leftover_goes_to_first_person_when_payer_not_in_split(api, flat):
 21      """ Ravi pays for Priya and Arjun only """
 22      assert shares(add_expense(api, flat, "ravi", 10001, "ravi", ["priya", "arjun"])) == {"priya": 5001, "arjun": 5000}
 23  
 24  
 25  def test_exact_split_must_add_up(api, flat):
 26      """ exact amounts must equal the total to the paisa """
 27      wrong = add_expense(api, flat, "ravi", 90000, "ravi", ["ravi", "priya"], "exact", [50000, 30000])
 28      assert wrong.status_code == 422
 29      assert wrong.json() == {"error": "rule_broken", "detail": "Exact shares add up to ₹800.00, but the amount is ₹900.00"}
 30      right = add_expense(api, flat, "ravi", 90000, "ravi", ["ravi", "priya"], "exact", [60000, 30000])
 31      assert shares(right) == {"ravi": 60000, "priya": 30000}
 32  
 33  
 34  def test_percent_split(api, flat):
 35      """ percentages are basis points (1% = 100) and must add up to 100% """
 36      assert add_expense(api, flat, "ravi", 100000, "ravi", EVERYONE, "percent", [2000, 4000, 3000]).json()["detail"] == "Percentages must add up to 100"
 37      right = add_expense(api, flat, "priya", 100000, "ravi", EVERYONE, "percent", [2000, 4000, 4000])
 38      assert shares(right) == {"ravi": 20000, "priya": 40000, "arjun": 40000}
 39  
 40  
 41  def test_field_rules(api, flat):
 42      """ no future dates, amount above zero and at most ₹10,00,000 """
 43      assert add_expense(api, flat, "ravi", 100, "ravi", ["ravi"], day=date(2027, 1, 16)).json()["detail"] == "The date can't be in the future"
 44      assert add_expense(api, flat, "ravi", 0, "ravi", ["ravi"]).status_code == 422
 45      assert add_expense(api, flat, "ravi", 10_00_000 * 100 + 1, "ravi", ["ravi"]).status_code == 422
 46      assert add_expense(api, flat, "ravi", 10_00_000 * 100, "ravi", ["ravi"]).status_code == 201
 47  
 48  
 49  def edit(api, flat, user, expense, **changes):
 50      """ PUT the expense back with some fields changed """
 51      body = {k: expense[k] for k in ("description", "amount_paise", "expense_date", "category_id", "paid_by_id", "split_type", "version")}
 52      body["shares"] = [{"user_id": s["user_id"], "value": s["value"]} for s in expense["shares"]]
 53      body.update(changes)
 54      return api.put(user, f"{flat.url}/expenses/{expense['id']}", json=body)
 55  
 56  
 57  def test_who_can_edit(api, flat):
 58      """ members edit only what they added; the owner edits anything """
 59      priyas = add_expense(api, flat, "priya", 6000, "priya", EVERYONE).json()
 60      refused = edit(api, flat, "arjun", priyas, amount_paise=9000)
 61      assert refused.status_code == 403
 62      assert refused.json()["detail"] == "You can only edit expenses you added"
 63      assert edit(api, flat, "priya", priyas, amount_paise=9000).status_code == 200
 64      latest = api.get("ravi", f"{flat.url}/expenses/{priyas['id']}").json()
 65      assert edit(api, flat, "ravi", latest, description="Veg").json()["description"] == "Veg"
 66  
 67  
 68  def test_two_people_saving_the_same_version(api, flat):
 69      """ the second save with the old version number is refused """
 70      expense = add_expense(api, flat, "ravi", 6000, "ravi", EVERYONE).json()
 71      assert edit(api, flat, "ravi", expense, amount_paise=9000).json()["version"] == 2
 72      clash = edit(api, flat, "ravi", expense, amount_paise=12000)
 73      assert clash.status_code == 409
 74      assert clash.json()["detail"] == "This expense was changed by someone else, reload it"
 75  
 76  
 77  def test_edit_history_has_old_and_new_values(api, flat):
 78      """ the activity line for an edit lists what changed """
 79      expense = add_expense(api, flat, "ravi", 90000, "ravi", EVERYONE).json()
 80      edit(api, flat, "ravi", expense, amount_paise=95000)
 81      entry = api.get("arjun", f"{flat.url}/activity").json()["items"][0]
 82      assert entry["action"] == "expense.edited"
 83      assert entry["changes"] == {
 84          "amount": ["₹900.00", "₹950.00"],
 85          "split": ["equal: Ravi ₹300.00, Priya ₹300.00, Arjun ₹300.00", "equal: Ravi ₹316.68, Priya ₹316.66, Arjun ₹316.66"],
 86      }
 87  
 88  
 89  def test_delete_is_soft(api, flat):
 90      """ a deleted expense stops counting but stays findable and in the history """
 91      expense = add_expense(api, flat, "ravi", 30000, "ravi", EVERYONE).json()
 92      assert balances(api, flat)["ravi"] == 20000
 93      assert api.delete("arjun", f"{flat.url}/expenses/{expense['id']}").status_code == 403
 94      assert api.delete("ravi", f"{flat.url}/expenses/{expense['id']}").status_code == 204
 95      assert balances(api, flat) == {"ravi": 0, "priya": 0, "arjun": 0}
 96      assert api.get("ravi", f"{flat.url}/expenses").json()["total"] == 0
 97      assert api.get("ravi", f"{flat.url}/expenses?include_deleted=true").json()["items"][0]["deleted"] is True
 98      assert api.delete("ravi", f"{flat.url}/expenses/{expense['id']}").status_code == 404
 99      assert api.get("ravi", f"{flat.url}/activity").json()["items"][0]["action"] == "expense.deleted"
100  
101  
102  def test_filters_and_pages(api, flat):
103      """ 20 per page, newest first, and every filter """
104      for n in range(1, 26):
105          add_expense(api, flat, "ravi", n * 100, "ravi" if n % 2 else "priya", EVERYONE, day=date(2027, 1, 1 + n % 15),
106                      description=f"Item {n}", category="Groceries" if n <= 20 else "Rent")
107      page1 = api.get("ravi", f"{flat.url}/expenses").json()
108      page2 = api.get("ravi", f"{flat.url}/expenses?page=2").json()
109      assert (page1["total"], len(page1["items"]), len(page2["items"])) == (25, 20, 5)
110      dates = [e["expense_date"] for e in page1["items"] + page2["items"]]
111      assert dates == sorted(dates, reverse=True)
112      def count(query):
113          return api.get("ravi", f"{flat.url}/expenses?{query}").json()["total"]
114      assert count(f"category_id={flat.cat['Rent']}") == 5
115      assert count(f"paid_by_id={flat.ids['priya']}") == 12
116      assert count("amount_min=1000&amount_max=1500") == 6
117      assert count("q=item 2") == 7
118      assert count("date_from=2027-01-10&date_to=2027-01-12") == 5
119  
120  
121  def test_balances_add_up_to_zero_and_suggestions_clear_them(api, flat):
122      """ doc 1 section 9's example (arjun plays ani): ₹3,000 electricity paid by ravi, ₹1,200 groceries paid by priya """
123      add_expense(api, flat, "ravi", 300000, "ravi", EVERYONE, category="Electricity", description="Electricity")
124      add_expense(api, flat, "priya", 120000, "priya", EVERYONE)
125      before = balances(api, flat)
126      assert before == {"arjun": -140000, "ravi": 160000, "priya": -20000}
127      assert sum(before.values()) == 0
128      suggestions = api.get("ravi", f"{flat.url}/balances").json()["suggestions"]
129      assert [(s["from_name"], s["to_name"], s["amount_paise"]) for s in suggestions] == [("Arjun", "Ravi", 140000), ("Priya", "Ravi", 20000)]
130      for s in suggestions:
131          assert api.post("ravi", f"{flat.url}/settlements", json={"from_user_id": s["from_user_id"], "to_user_id": s["to_user_id"],
132                                                                  "amount_paise": s["amount_paise"], "settled_on": TODAY.isoformat()}).status_code == 201
133      assert balances(api, flat) == {"ravi": 0, "priya": 0, "arjun": 0}
134  
135  
136  def test_settle_up_rules(api, flat):
137      """ members only record payments they're in; the owner records any; two different people """
138      body = {"from_user_id": flat.ids["arjun"], "to_user_id": flat.ids["ravi"], "amount_paise": 500, "settled_on": "2027-01-15"}
139      assert api.post("priya", f"{flat.url}/settlements", json=body).json()["detail"] == "You can only record payments you're part of"
140      same = {**body, "to_user_id": flat.ids["arjun"]}
141      assert api.post("arjun", f"{flat.url}/settlements", json=same).json()["detail"] == "A payment needs two different people"
142      made = api.post("arjun", f"{flat.url}/settlements", json=body).json()
143      assert (made["from_name"], made["to_name"]) == ("Arjun", "Ravi")
144      assert api.delete("priya", f"{flat.url}/settlements/{made['id']}").status_code == 403
145      assert api.delete("ravi", f"{flat.url}/settlements/{made['id']}").status_code == 204
146      assert balances(api, flat)["arjun"] == 0
```

**What each line does:**

- Line 1 — `date`, to build specific dates.
- Line 3 — `TODAY` (15 January 2027), and the two helpers `add_expense` and `balances`.
- Line 5 — `EVERYONE`, the list of all three usernames, used as the "split between" list.
- Lines 8–10 — `shares`, a helper: it turns an expense response into `name -> share in paise`, lowercasing the names so they match the usernames.
- Lines 13–15 — the first split test: ₹100 (10,000 paise) paid by Ravi, split equally between all three.
- Line 16 — the status is 201.
- Line 17 — the shares must be exactly Ravi 3334, Priya 3333 and Arjun 3333. 10,000 divided by 3 leaves 1 paisa over, and **the leftover goes to the payer**. The total is 10,000.
- Lines 20–21 — a second case: Ravi pays 10,001 paise for **Priya and Arjun only**.
- Line 22 — Ravi is not in the split, so the one leftover paisa goes to the **first person in the list**: Priya 5001 and Arjun 5000.
- Lines 25–27 — the exact split test: ₹900 shared as ₹500 (Ravi) and ₹300 (Priya), which only adds up to ₹800.
- Lines 28–29 — the status is 422 and the message is exactly `Exact shares add up to ₹800.00, but the amount is ₹900.00`.
- Lines 30–31 — with ₹600 and ₹300 the total is right, and the shares come back as given.
- Lines 34–36 — the percent split test. Percentages are stored as **basis points** (1% = 100), so 2000 is 20%. 2000 + 4000 + 3000 is only 90%, and the message is `Percentages must add up to 100`.
- Lines 37–38 — with 20%, 40% and 40% of ₹1,000 (100,000 paise) the shares are 20,000, 40,000 and 40,000. Priya adds this expense but Ravi is the payer: a member may record a bill that someone else paid.
- Lines 41–42 — the field-rules test.
- Line 43 — an expense dated 16 January 2027 (one day after `TODAY`) is refused with `The date can't be in the future`.
- Line 44 — an amount of 0 gives 422.
- Line 45 — an amount of 100,000,001 paise (one paisa over ₹10,00,000) gives 422.
- Line 46 — an amount of exactly 100,000,000 paise (₹10,00,000) is accepted: 201. The boundary is tested on both sides.
- Lines 49–50 — `edit`, a helper: it sends the **whole** expense back with some fields changed.
- Lines 51–52 — it copies the seven fields the route needs (including `version`) and rebuilds the shares as `{user_id, value}` pairs from the shares the server returned.
- Lines 53–54 — `body.update(changes)` applies the change (for example `amount_paise=9000`), and the helper sends a `PUT`.
- Lines 57–59 — the who-can-edit test: Priya adds an expense of ₹60 (6,000 paise).
- Lines 60–62 — Arjun tries to edit it: 403 and `You can only edit expenses you added`.
- Line 63 — Priya edits her own expense: 200.
- Lines 64–65 — Ravi, the owner, reloads the expense (so he has the new `version`) and edits the description to `Veg`: owners may edit anything.
- Lines 68–70 — the version-clash test: Ravi adds an expense; the answer is version 1.
- Line 71 — the first edit works and returns `version` 2.
- Lines 72–74 — a second edit that still carries the **old** version 1 (`expense`, not the new copy) is refused: 409 and `This expense was changed by someone else, reload it`. This is **optimistic locking**: two people saving the same old copy cannot overwrite each other silently.
- Lines 77–79 — the edit-history test: Ravi adds ₹900 split three ways.
- Line 80 — Ravi edits the amount to ₹950.
- Lines 81–82 — Arjun reads the activity list; the newest entry is the action `expense.edited`.
- Lines 83–86 — its `changes` must be exactly `amount: ["₹900.00", "₹950.00"]` and `split: [old text, new text]`, where the split changes from ₹300.00 each to Ravi ₹316.68, Priya ₹316.66 and Arjun ₹316.66. 95,000 divided by 3 leaves 2 paise over, and the payer takes them.
- Lines 89–91 — the soft-delete test: Ravi adds ₹300 split three ways.
- Line 92 — his balance is 20,000 paise (he is owed ₹200).
- Line 93 — Arjun, a member who did not add it, tries to delete it: 403.
- Line 94 — Ravi deletes it: 204.
- Line 95 — all balances return to zero: a deleted expense **stops counting**.
- Line 96 — the normal list now has `total` 0.
- Line 97 — with `include_deleted=true` the expense is still found, marked `deleted: True`: it is hidden, not erased.
- Line 98 — deleting it a second time gives 404.
- Line 99 — the newest activity entry is `expense.deleted`, so the history keeps the record.
- Lines 102–103 — the filters test: 20 per page, newest first.
- Lines 104–106 — a loop of 25 expenses numbered 1 to 25. The amount is `n * 100` paise, odd numbers are paid by Ravi and even ones by Priya, the day is `1 + n % 15` of January, the description is `Item n`, and the first 20 are Groceries while the last 5 are Rent.
- Lines 107–108 — page 1 and page 2 of the list.
- Line 109 — the total is 25 and the pages hold 20 and 5.
- Lines 110–111 — all 25 dates, page 1 then page 2, must already be in descending order (`sorted(..., reverse=True)` gives the same list).
- Lines 112–113 — `count`, a small helper: it asks for the list with a query string and returns the `total`.
- Line 114 — `category_id` of Rent gives 5 (items 21 to 25).
- Line 115 — `paid_by_id` of Priya gives 12 (the even numbers 2 to 24).
- Line 116 — amounts from 1,000 to 1,500 paise give 6 (items 10 to 15).
- Line 117 — the text search `item 2` (any capitals) gives 7: Item 2 and Items 20 to 25.
- Line 118 — the dates 10 to 12 January give 5 (items 9, 10, 11, 24 and 25).
- Lines 121–122 — the balances test: the example from doc 1, where Arjun plays the part of "Ani".
- Lines 123–124 — Ravi pays ₹3,000 for electricity and Priya pays ₹1,200 for groceries, each split three ways.
- Lines 125–127 — the balances must be exactly `{"arjun": -140000, "ravi": 160000, "priya": -20000}` and they must **add up to 0**. Ravi paid 300,000 and owes 140,000, Priya paid 120,000 and owes 140,000, and Arjun owes 140,000.
- Lines 128–129 — the suggested payments are Arjun to Ravi 140,000 and Priya to Ravi 20,000: two payments instead of a web of small ones.
- Lines 130–132 — the test makes each suggested payment as a settlement (the owner may record any), and each must return 201.
- Line 133 — after the two payments every balance is 0: the suggestions really clear every debt.
- Lines 136–138 — the settle-up rules test: a payment of ₹5 from Arjun to Ravi.
- Line 139 — Priya trying to record a payment she is not part of gets `You can only record payments you're part of`.
- Lines 140–141 — a payment from Arjun to Arjun gives `A payment needs two different people`.
- Lines 142–143 — Arjun records the real payment; the answer names `Arjun` and `Ravi`.
- Line 144 — Priya trying to delete that payment gets 403.
- Line 145 — Ravi, the owner, deletes it: 204.
- Line 146 — Arjun's balance is back to 0.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 12 functions; all use the `flat` fixture; `shares` and `edit` are plain helpers, not tests, because their names do not start with `test_`).

### Connecting back

[Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) and [section 9](01%20app%20overview.md#9-balances-and-settling-up) describe the screens. The rules under test are in [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) and [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments).

---

## 84. `backend/tests/test_budgets_and_live.py`: tests for budget alerts, the dashboard and the live websockets

### Simple version

Two things in one file. First, **budgets**: when spending in a category passes 80% and then 100% of its limit, everyone gets one notification for each level, and never a repeat. Second, **live updates**: after an expense is saved, people who have the wallet open hear about it at once over a websocket, without refreshing.

### Real-life example

A petrol gauge with two warning lights. The first light comes on when the tank is 80% empty, the second when it is completely empty, and each lights up once, not every time you drive. The second half of the file is the dashboard announcing "someone just filled the tank" to everyone in the car.

### Real-world use case

Alerts and live updates are the "feel" of the app. They are also the features that break quietly, because nothing crashes when an alert is sent twice or a socket gets nothing; only a test that waits for the exact message notices.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  import pytest
 4  from starlette.websockets import WebSocketDisconnect
 5  
 6  from tests.conftest import add_expense, join
 7  
 8  EVERYONE = ["ravi", "priya", "arjun"]
 9  
10  
11  def alerts(api, user: str) -> list[str]:
12      """ the user's budget-alert notification messages, oldest first """
13      items = api.get(user, "/notifications").json()["items"]
14      return [n["message"] for n in reversed(items) if n["kind"] == "budget_alert"]
15  
16  
17  def test_alerts_fire_once_at_80_and_once_at_100(api, flat):
18      """ ₹1,000 limit: ₹850 crosses 80%, ₹1,050 crosses 100%, more spending sends nothing new """
19      assert api.put("priya", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000}).status_code == 403
20      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000})
21      add_expense(api, flat, "ravi", 50000, "ravi", EVERYONE)
22      assert alerts(api, "priya") == []
23      add_expense(api, flat, "priya", 35000, "priya", EVERYONE)
24      add_expense(api, flat, "arjun", 1000, "arjun", EVERYONE)
25      add_expense(api, flat, "arjun", 19000, "arjun", EVERYONE)
26      add_expense(api, flat, "arjun", 5000, "arjun", EVERYONE)
27      assert alerts(api, "priya") == [
28          "Groceries has passed 80% of its 2027-01 budget: ₹850.00 of ₹1,000.00",
29          "Groceries has reached its 2027-01 budget: ₹1,050.00 of ₹1,000.00",
30      ]
31      status = api.get("arjun", f"{flat.url}/budgets").json()
32      assert status == {"month": "2027-01", "items": [{"category_id": flat.cat["Groceries"], "category_name": "Groceries",
33                                                       "limit_paise": 100000, "spent_paise": 110000, "percent": 110}]}
34  
35  
36  def test_a_new_month_can_alert_again(api, flat):
37      """ the once-only rule is per category per month """
38      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Rent']}", json={"limit_paise": 1000})
39      add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Rent", day=date(2026, 12, 5))
40      add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Rent", day=date(2027, 1, 5))
41      assert [m.split(" budget")[0] for m in alerts(api, "ravi")] == [
42          "Rent has passed 80% of its 2026-12", "Rent has reached its 2026-12",
43          "Rent has passed 80% of its 2027-01", "Rent has reached its 2027-01",
44      ]
45  
46  
47  def test_dashboard(api, flat):
48      """ my balance, this month's budget bars, the five newest expenses """
49      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000})
50      for n in range(7):
51          add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE, description=f"Item {n}")
52      board = api.get("priya", f"{flat.url}/dashboard").json()
53      assert (board["month"], board["my_balance_paise"], board["budgets"][0]["percent"]) == ("2027-01", -7000, 21)
54      assert [e["description"] for e in board["latest_expenses"]] == ["Item 6", "Item 5", "Item 4", "Item 3", "Item 2"]
55  
56  
57  def test_live_messages_reach_people_with_the_wallet_open(api, flat):
58      """ after the commit, everyone on the wallet's socket hears about the expense and the alert """
59      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 10000})
60      with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['priya']}") as wallet_socket, \
61           api.client.websocket_connect(f"/ws/me?token={api.tokens['priya']}") as bell:
62          expense = add_expense(api, flat, "ravi", 9000, "ravi", EVERYONE).json()
63          assert wallet_socket.receive_json() == {"type": "expense_added", "expense_id": expense["id"]}
64          assert wallet_socket.receive_json() == {"type": "budget_alert", "category": "Groceries", "percent": 90, "level": 80}
65          assert bell.receive_json()["kind"] == "expense_added"
66          assert bell.receive_json()["kind"] == "budget_alert"
67  
68  
69  def test_sockets_need_a_good_token_and_membership(api, flat):
70      """ a bad token or a stranger is turned away with code 1008 """
71      api.register("stranger")
72      for url in (f"/ws/wallets/{flat.id}?token=garbage", f"/ws/wallets/{flat.id}?token={api.tokens['stranger']}", "/ws/me"):
73          with pytest.raises(WebSocketDisconnect) as refused:
74              with api.client.websocket_connect(url):
75                  pass
76          assert refused.value.code == 1008
77  
78  
79  def test_viewers_can_listen(api, flat):
80      """ viewers can't change anything, but they see changes live """
81      api.register("meera")
82      join(api, flat.id, "meera", "viewer")
83      with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['meera']}") as socket:
84          api.post("ravi", f"{flat.url}/categories", json={"name": "Gas"})
85          assert socket.receive_json() == {"type": "categories_changed"}
```

**What each line does:**

- Line 1 — `date`, for expenses on particular days.
- Line 3 — `pytest`, for `pytest.raises` in the socket test.
- Line 4 — `WebSocketDisconnect`, the error that `TestClient` raises when the server closes a websocket.
- Line 6 — `add_expense` and `join` from `conftest.py`.
- Line 8 — `EVERYONE`, the three usernames.
- Lines 11–12 — `alerts`, a helper that returns one user's budget-alert messages.
- Line 13 — it asks for the user's notifications (`/notifications`, newest first).
- Line 14 — it keeps only the `budget_alert` ones and uses `reversed` to return them **oldest first**, which is the order a person would read them.
- Lines 17–18 — the first test, in the wording of the doc: a ₹1,000 limit, ₹850 crosses 80%, ₹1,050 crosses 100%, and more spending sends nothing new.
- Line 19 — Priya (a member) trying to set a budget gets 403.
- Line 20 — Ravi sets the Groceries budget to 100,000 paise (₹1,000).
- Line 21 — Ravi adds ₹500 (50% of the limit).
- Line 22 — Priya has **no** alerts yet.
- Line 23 — Priya adds ₹350; the total is ₹850 (85%), so the 80% alert is sent.
- Lines 24–26 — Arjun adds ₹10, ₹190 and ₹50: the totals become ₹860, ₹1,050 (the 100% alert) and ₹1,100.
- Lines 27–30 — Priya's alerts must be exactly two: `Groceries has passed 80% of its 2027-01 budget: ₹850.00 of ₹1,000.00` and `Groceries has reached its 2027-01 budget: ₹1,050.00 of ₹1,000.00`. The ₹860 expense (still above 80%) and the ₹1,100 expense (still above 100%) sent **nothing**: that is the "once only" rule. It is kept in the database by the unique key on `budget_alerts` (wallet, category, month, level).
- Lines 31–33 — the budget status page, read by Arjun, must be exactly the month `2027-01` and one item with limit 100,000, spent 110,000 and percent 110. The percent can pass 100.
- Lines 36–38 — the new-month test: Ravi sets a Rent budget of only 1,000 paise (₹10).
- Line 39 — he adds a ₹10 Rent expense dated 5 December 2026.
- Line 40 — and another dated 5 January 2027.
- Lines 41–44 — his alerts must be four, in order: for `2026-12` the 80% and the 100% alert, then for `2027-01` the 80% and the 100% alert. One expense that jumps straight from 0% to 100% crosses **both** lines, so both alerts are sent. `m.split(" budget")[0]` cuts each message before the amounts so the test compares only the part that names the month. The rule is per category **per month**, so the second month alerts again.
- Lines 47–48 — the dashboard test.
- Line 49 — Ravi sets the Groceries budget to ₹1,000.
- Lines 50–51 — Ravi adds seven expenses of ₹30, named `Item 0` to `Item 6`, split three ways.
- Line 52 — Priya reads the dashboard.
- Line 53 — the month is `2027-01`, her balance is -7,000 paise (she owes ₹10 for each of the seven expenses), and the Groceries bar is at 21%: 21,000 of 100,000.
- Line 54 — the "latest expenses" must be the five newest, newest first: Item 6 down to Item 2.
- Lines 57–58 — the live-messages test: after the commit, everyone on the wallet's socket hears about the expense and the alert.
- Line 59 — Ravi sets a Groceries budget of ₹100.
- Lines 60–61 — Priya opens two websockets: the **wallet** socket (`/ws/wallets/1?token=...`) and her **own** socket (`/ws/me`, the bell). The token is in the query string because a browser cannot add a header to a websocket. `with` closes both when the test ends.
- Line 62 — Ravi adds ₹90 (90% of the limit). The expense is saved, and **then** the messages go out.
- Line 63 — the first message on the wallet socket must be exactly `{"type": "expense_added", "expense_id": ...}`.
- Line 64 — the second must be `{"type": "budget_alert", "category": "Groceries", "percent": 90, "level": 80}`.
- Lines 65–66 — Priya's bell hears two notifications, with the kinds `expense_added` and `budget_alert`. `receive_json()` waits for the next message, so the order is checked as well.
- Lines 69–71 — the refused-sockets test: a stranger is registered.
- Line 72 — three bad ways to connect: a garbage token, a valid token of someone **not in the wallet**, and the `/ws/me` socket with **no** token at all.
- Lines 73–75 — `pytest.raises(WebSocketDisconnect)` demands that connecting fails. The `pass` is enough because the server closes the connection at once.
- Line 76 — the close code must be 1008 ("policy violation"), the same for all three.
- Lines 79–83 — the viewers test: Meera joins as a `viewer` and opens the wallet socket.
- Line 84 — Ravi adds a category named `Gas`.
- Line 85 — Meera's socket must receive exactly `{"type": "categories_changed"}`: viewers cannot change anything, but they see changes live.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 6 functions; all use `flat`; `alerts` is a plain helper).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) and [section 11](01%20app%20overview.md#11-live-updates) describe the two features, and doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) explains why messages are sent only **after** the commit. The code under test is [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) and [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel).

---

## 85. `backend/tests/test_history.py`: tests for the activity history, notifications, the clean-up job and the monthly report

### Simple version

These tests check the app's **memory**: the activity list (who did what, newest first), the notification bell (how many unread, mark one or all as read), the job that deletes old notifications, and the monthly report that adds everything up.

### Real-life example

A shop's logbook and its end-of-month summary. The logbook can only be added to, never rubbed out; the bell is the note on the door that says "3 new messages"; the clean-up is the cleaner who throws away notes older than three months; the report is the accountant's page.

### Real-world use case

Audit trails and reports are where trust lives. An activity list that can be edited, or a report that counts December in January, is worse than none, so each rule gets a test with exact numbers.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import asyncio
 2  from datetime import date
 3  
 4  from sqlalchemy import text
 5  from sqlalchemy.ext.asyncio import create_async_engine
 6  
 7  from app.config import settings
 8  from app.core.scheduler import run_jobs_once
 9  from tests.conftest import add_expense
10  
11  EVERYONE = ["ravi", "priya", "arjun"]
12  
13  
14  def test_activity_pages_and_filters(api, flat):
15      """ newest first, 30 per page, filter by person or kind of change """
16      for n in range(30):
17          add_expense(api, flat, "priya" if n % 3 == 0 else "ravi", 100, "ravi", ["ravi"], description=f"Item {n}")
18      first = api.get("arjun", f"{flat.url}/activity").json()
19      assert (first["total"], len(first["items"]), first["page_size"]) == (35, 30, 30)
20      assert first["items"][0]["summary"] == 'Ravi added "Item 29" ₹1.00, paid by Ravi'
21      last = api.get("arjun", f"{flat.url}/activity?page=2").json()["items"]
22      assert [e["action"] for e in last] == ["invite.accepted", "invite.sent", "invite.accepted", "invite.sent", "wallet.created"]
23      assert api.get("arjun", f"{flat.url}/activity?actor_id={flat.ids['priya']}").json()["total"] == 11
24      assert api.get("arjun", f"{flat.url}/activity?action=invite").json()["total"] == 4
25  
26  
27  def test_activity_cannot_be_changed(api, flat):
28      """ append-only: there is no route to edit or delete a history line """
29      assert api.put("ravi", f"{flat.url}/activity", json={}).status_code == 405
30      assert api.delete("ravi", f"{flat.url}/activity").status_code == 405
31  
32  
33  def test_notifications_read_and_unread(api, flat):
34      """ the bell's count, one read, all read; someone else's notification is 404 """
35      add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
36      add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
37      bell = api.get("priya", "/notifications").json()
38      # her invite plus the two expenses
39      assert [n["kind"] for n in bell["items"]] == ["expense_added", "expense_added", "invite"]
40      assert (bell["unread"], bell["items"][0]["link"]) == (3, f"{flat.url}/expenses/2")
41      assert api.post("arjun", f"/notifications/{bell['items'][0]['id']}/read").status_code == 404
42      api.post("priya", f"/notifications/{bell['items'][0]['id']}/read")
43      assert api.get("priya", "/notifications").json()["unread"] == 2
44      api.post("priya", "/notifications/read-all")
45      assert api.get("priya", "/notifications").json()["unread"] == 0
46  
47  
48  async def _age_notifications(days: int) -> None:
49      """ makes every notification look this many days old """
50      engine = create_async_engine(settings.database_url)
51      async with engine.begin() as conn:
52          await conn.execute(text(f"UPDATE notifications SET created_at = now() - interval '{days} days'"))
53      await engine.dispose()
54  
55  
56  def test_old_notifications_are_cleaned_up(api, flat):
57      """ the scheduled job deletes notifications older than 90 days (2 invites, 2 joins, 2 expenses = 6) """
58      add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
59      asyncio.run(_age_notifications(89))
60      assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 0
61      asyncio.run(_age_notifications(91))
62      assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 6
63      assert api.get("priya", "/notifications").json() == {"items": [], "unread": 0}
64  
65  
66  def test_monthly_report(api, flat):
67      """ totals by category with budget use, and by person: paid, share, difference """
68      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 200000})
69      add_expense(api, flat, "ravi", 300000, "ravi", EVERYONE, category="Electricity", description="Electricity")
70      add_expense(api, flat, "priya", 120000, "priya", EVERYONE)
71      add_expense(api, flat, "priya", 99999, "priya", ["priya"], day=date(2026, 12, 31), description="December")
72      report = api.get("arjun", f"{flat.url}/reports/monthly?month=2027-01").json()
73      assert (report["total_paise"], report["expense_count"]) == (420000, 2)
74      assert [(c["name"], c["spent_paise"], c["limit_paise"], c["percent"]) for c in report["by_category"]] == [
75          ("Electricity", 300000, None, None), ("Groceries", 120000, 200000, 60)]
76      assert [(p["name"], p["paid_paise"], p["share_paise"], p["difference_paise"]) for p in report["by_person"]] == [
77          ("Arjun", 0, 140000, -140000), ("Priya", 120000, 140000, -20000), ("Ravi", 300000, 140000, 160000)]
78      assert api.get("arjun", f"{flat.url}/reports/monthly?month=2027-13").json()["detail"] == "Month must look like 2027-01"
```

**What each line does:**

- Line 1 — `asyncio`, to run an `async` helper from a plain test.
- Line 2 — `date`.
- Line 4 — `text`, for one raw SQL statement.
- Line 5 — `create_async_engine`, to open a connection of the test's own.
- Line 7 — `settings`, for the test database URL.
- Line 8 — `run_jobs_once`, the function that the hourly scheduler runs; the tests call it directly instead of waiting an hour.
- Line 9 — the helper `add_expense`.
- Line 11 — `EVERYONE`.
- Lines 14–16 — the first test: 30 expenses are created in a loop.
- Line 17 — for each `n` from 0 to 29, Priya adds it when `n % 3 == 0` (10 times) and Ravi otherwise; each is ₹1 paid by Ravi for Ravi alone, named `Item n`.
- Lines 18–19 — Arjun reads the activity list. There must be 35 entries in total (the 30 expenses and 5 earlier ones: the wallet being created, two invites sent and two accepted), 30 on the first page, and `page_size` 30.
- Line 20 — the newest entry is the summary `Ravi added "Item 29" ₹1.00, paid by Ravi`.
- Lines 21–22 — page 2 holds the **5 oldest** entries, and their actions, newest first, are `invite.accepted`, `invite.sent`, `invite.accepted`, `invite.sent`, `wallet.created`.
- Line 23 — filtering by `actor_id` of Priya gives 11: her 10 expenses and her acceptance of the invite.
- Line 24 — `action=invite` gives 4: the filter matches the **start** of the action code, so it finds `invite.sent` (twice) and `invite.accepted` (twice).
- Lines 27–28 — the append-only test: there is no route to edit or delete a history line.
- Lines 29–30 — `PUT` and `DELETE` on `/activity` both give **405** (method not allowed): the address exists, but only for reading. There is simply no code that could change a line.
- Lines 33–34 — the notifications test.
- Lines 35–36 — Ravi adds two expenses.
- Line 37 — Priya reads her bell.
- Lines 38–39 — the comment says why there are three entries: her invite plus the two expenses. Newest first, the kinds are `expense_added`, `expense_added`, `invite`.
- Line 40 — `unread` is 3, and the newest entry's link is `/wallets/1/expenses/2` (the second expense).
- Line 41 — Arjun trying to mark **Priya's** notification as read gets 404: someone else's notification does not exist for him.
- Lines 42–43 — Priya marks it read; her unread count drops to 2.
- Lines 44–45 — `read-all` brings it to 0.
- Lines 48–49 — `_age_notifications`, an `async` helper: it makes every notification look this many days old.
- Lines 50–53 — it opens a connection, runs `UPDATE notifications SET created_at = now() - interval 'N days'` and closes. The number comes from the test's own code, so there is no outside input in the SQL.
- Lines 56–57 — the clean-up test: the comment counts 6 notifications: two invites, two "joined" notices and two for the one expense.
- Line 58 — Ravi adds one expense.
- Line 59 — every notification is aged to **89** days.
- Line 60 — `api.client.portal.call(run_jobs_once, date(2027, 1, 15))` runs the scheduled job inside the app's own event loop. It removes **0** notifications, because they are younger than 90 days. The key is `notifications_removed` in the result.
- Lines 61–62 — aged to **91** days, the same job removes all 6.
- Line 63 — Priya's bell is now exactly `{"items": [], "unread": 0}`.
- Lines 66–67 — the report test.
- Line 68 — Ravi sets a Groceries budget of ₹2,000.
- Lines 69–71 — three expenses: ₹3,000 electricity paid by Ravi, ₹1,200 groceries paid by Priya (both split three ways), and ₹999.99 paid by Priya for herself on **31 December 2026**.
- Line 72 — Arjun asks for the report of `2027-01`.
- Line 73 — the total must be 420,000 paise and the count 2: the December expense is **not** counted.
- Lines 74–75 — by category, sorted by amount: Electricity 300,000 with no limit and no percent, then Groceries 120,000 of 200,000, which is 60%.
- Lines 76–77 — by person, in name order: Arjun paid 0, his share is 140,000, the difference -140,000; Priya paid 120,000, share 140,000, difference -20,000; Ravi paid 300,000, share 140,000, difference 160,000.
- Line 78 — a bad month `2027-13` gives the message `Month must look like 2027-01`.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 5 functions (`_age_notifications` is a helper: its name starts with an underscore, not `test_`); all use `flat`).

### Connecting back

[Doc 1 section 14](01%20app%20overview.md#14-activity-history), [section 15](01%20app%20overview.md#15-notifications) and [section 16](01%20app%20overview.md#16-reports-and-search) describe the screens. The code under test is [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report) and [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job).

---

## 86. `backend/tests/test_imports.py`: tests for importing a bank statement from CSV and Excel

### Simple version

Importing a statement is a **background job**: the upload returns at once with the job in the state `pending`, and the rows are processed afterwards. These tests upload a deliberately messy CSV and check, row by row, what was added and what was skipped, and why.

### Real-life example

Handing a stack of receipts to an assistant. You walk away with a slip that says "received", and later the assistant returns with a note: "I filed 3, and set 5 aside: this one has no description, this one has a date that does not exist...".

### Real-world use case

Real files are never clean. The test file contains every kind of dirty row on purpose (empty text, a month 13, a negative amount, a duplicate, a future date, an unknown category), so a change to the importer cannot break one of them unnoticed.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import io
 2  from datetime import datetime
 3  
 4  import openpyxl
 5  
 6  STATEMENT = b"""date,description,amount,category
 7  2027-01-02,Milk,60,Groceries
 8  03/01/2027,Electricity bill,"1,500.50",electricity
 9  2027-01-04,,100,
10  2027-13-01,Bad date,100,
11  2027-01-05,Refund,-50,
12  2027-01-02,Milk,60,Groceries
13  2027-01-06,Snacks,80,Snacks
14  2027-02-01,Next month,10,
15  """
16  
17  
18  def upload(api, flat, user, name, content):
19      """ posts a file to the import endpoint as multipart form data """
20      return api.post(user, f"{flat.url}/imports", files={"file": (name, content)})
21  
22  
23  def test_csv_import_adds_good_rows_and_explains_the_rest(api, flat):
24      """ 8 rows: 3 added, 5 skipped with reasons; each added row is paid by the uploader and split equally """
25      started = upload(api, flat, "priya", "january.csv", STATEMENT)
26      assert (started.status_code, started.json()["status"]) == (202, "pending")
27      job = api.get("priya", f"{flat.url}/imports").json()[0]
28      assert (job["status"], job["total_rows"], job["added"], job["skipped"]) == ("done", 8, 3, 5)
29      assert job["problems"] == [
30          {"row": 4, "reason": "empty description"},
31          {"row": 5, "reason": "unreadable date"},
32          {"row": 6, "reason": "amount is not a positive number"},
33          {"row": 7, "reason": "duplicate"},
34          {"row": 9, "reason": "date is in the future"},
35      ]
36      expenses = {e["description"]: e for e in api.get("ravi", f"{flat.url}/expenses").json()["items"]}
37      assert {d: (e["amount_paise"], e["category_name"], e["paid_by_name"]) for d, e in expenses.items()} == {
38          "Milk": (6000, "Groceries", "Priya"), "Electricity bill": (150050, "Electricity", "Priya"), "Snacks": (8000, "Other", "Priya"),
39      }
40      # ₹1,500.50 / 3 leaves 2 paise over; they go to the payer, priya (doc 1 section 8)
41      assert {s["name"]: s["share_paise"] for s in expenses["Electricity bill"]["shares"]} == {"Ravi": 50016, "Priya": 50018, "Arjun": 50016}
42      note = api.get("priya", "/notifications").json()["items"][0]
43      assert note["message"] == "Priya imported january.csv: 3 added, 5 skipped"
44  
45  
46  def test_the_same_file_twice_adds_nothing(api, flat):
47      """ every good row is now a duplicate """
48      upload(api, flat, "priya", "january.csv", STATEMENT)
49      upload(api, flat, "ravi", "january.csv", STATEMENT)
50      second = api.get("ravi", f"{flat.url}/imports").json()[0]
51      assert (second["added"], second["skipped"]) == (0, 8)
52      assert api.get("ravi", f"{flat.url}/expenses").json()["total"] == 3
53  
54  
55  def test_excel_import(api, flat):
56      """ real excel dates and numbers work too """
57      book = openpyxl.Workbook()
58      sheet = book.active
59      sheet.append(["Date", "Description", "Amount"])
60      sheet.append([datetime(2027, 1, 10), "Train tickets", 1234.5])
61      sheet.append([datetime(2027, 1, 11), "Taxi", 300])
62      data = io.BytesIO()
63      book.save(data)
64      upload(api, flat, "arjun", "jan.xlsx", data.getvalue())
65      job = api.get("arjun", f"{flat.url}/imports").json()[0]
66      assert (job["status"], job["added"]) == ("done", 2)
67      amounts = sorted(e["amount_paise"] for e in api.get("arjun", f"{flat.url}/expenses").json()["items"])
68      assert amounts == [30000, 123450]
69  
70  
71  def test_file_checks(api, flat):
72      """ type, size and columns; viewers can't import """
73      assert upload(api, flat, "ravi", "january.pdf", b"x").json()["detail"] == "Only .csv and .xlsx files can be imported"
74      assert upload(api, flat, "ravi", "big.csv", b"x" * 1_000_001).json()["detail"] == "The file is larger than 1 MB"
75      upload(api, flat, "ravi", "short.csv", b"date,amount\n2027-01-02,60\n")
76      job = api.get("ravi", f"{flat.url}/imports").json()[0]
77      assert (job["status"], job["problems"]) == ("failed", [{"row": 0, "reason": "missing columns: description"}])
78      api.patch("ravi", f"{flat.url}/members/{flat.ids['arjun']}", json={"role": "viewer"})
79      assert upload(api, flat, "arjun", "january.csv", STATEMENT).status_code == 403
80  
81  
82  def test_progress_is_sent_live(api, flat):
83      """ the uploader's screen hears progress and the finish """
84      with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['ravi']}") as socket:
85          upload(api, flat, "priya", "january.csv", STATEMENT)
86          messages = [socket.receive_json() for _ in range(2)]
87      assert messages == [{"type": "import_progress", "import_id": 1, "row": 8, "total": 8},
88                          {"type": "import_finished", "import_id": 1, "status": "done", "added": 3}]
```

**What each line does:**

- Line 1 — `io`, to hold an Excel file in memory.
- Line 2 — `datetime`, for real date cells in the Excel test.
- Line 4 — `openpyxl`, the library that reads and writes `.xlsx` files (it is also what the importer uses).
- Lines 6–15 — `STATEMENT`, the messy CSV, as **bytes** (the `b` before the quotes). Row numbers below count the header as row 1.
- Lines 18–20 — `upload`, a helper: it posts a file to `/wallets/1/imports` as multipart form data, `files={"file": (name, content)}`, which is how a browser sends a file.
- Lines 23–24 — the first test: the 8 data rows give 3 added and 5 skipped, each added row paid by the uploader and split equally.
- Lines 25–26 — Priya uploads `january.csv`. The answer is **202** (accepted) and the job's status is `pending`: the work has not been done yet when the answer is sent.
- Lines 27–28 — the test then reads the list of jobs. The job is now `done`, with `total_rows` 8, `added` 3 and `skipped` 5. (`TestClient` finishes the background task before it hands control back.)
- Lines 29–35 — the problems must be exactly five, each with its row number: row 4 `empty description`, row 5 `unreadable date` (a month 13), row 6 `amount is not a positive number` (-50), row 7 `duplicate` (the same Milk row again), and row 9 `date is in the future` (1 February 2027, after `TODAY`).
- Lines 36–39 — the three expenses that exist now: Milk ₹60 in Groceries, `Electricity bill` ₹1,500.50 in Electricity (the file says `electricity` in small letters, so category names are matched ignoring case), and Snacks ₹80 in **Other** (the file names a category that does not exist, so the expense goes to Other). All three are paid by Priya, the uploader. The date `03/01/2027` was read as day/month, 3 January: read as 1 March it would be in the future and the row would have been skipped.
- Lines 40–41 — the comment explains the shares of the bill: 150,050 paise divided by 3 leaves 2 paise, and they go to the payer, Priya: Ravi 50,016, Priya 50,018, Arjun 50,016.
- Lines 42–43 — Priya's newest notification is `Priya imported january.csv: 3 added, 5 skipped`.
- Lines 46–47 — the second test: the same file uploaded twice.
- Lines 48–49 — Priya uploads it, then Ravi uploads it.
- Lines 50–51 — Ravi's job added 0 and skipped 8: the three good rows are now duplicates (the same date, amount and description, whoever uploads) and the other five are still bad.
- Line 52 — the wallet still holds only 3 expenses.
- Lines 55–56 — the Excel test.
- Lines 57–58 — it builds a workbook in memory.
- Line 59 — the header row: Date, Description, Amount (there is no category column, and that is allowed).
- Lines 60–61 — two rows, with a real `datetime` and a number: ₹1,234.50 for train tickets and ₹300 for a taxi.
- Lines 62–63 — it saves the workbook into a `BytesIO`, a file that lives in memory.
- Line 64 — Arjun uploads it as `jan.xlsx`.
- Lines 65–66 — the job is `done` with 2 added.
- Lines 67–68 — the amounts, sorted, are exactly `[30000, 123450]`: the float `1234.5` became 123,450 paise without a rounding error.
- Lines 71–72 — the file-checks test.
- Line 73 — a `.pdf` gets `Only .csv and .xlsx files can be imported`.
- Line 74 — a file of 1,000,001 bytes gets `The file is larger than 1 MB`. The limit is 1,000,000 bytes, so one byte over is refused.
- Line 75 — a CSV with only the columns date and amount is uploaded.
- Lines 76–77 — its job is `failed`, with one problem: row 0 (the header) `missing columns: description`.
- Line 78 — Ravi turns Arjun into a viewer (his balance is zero).
- Line 79 — Arjun, now a viewer, uploading a file gets 403.
- Lines 82–83 — the live-progress test: "the uploader's screen hears progress and the finish".
- Line 84 — Ravi opens the wallet socket.
- Line 85 — Priya uploads the statement.
- Line 86 — Ravi's socket receives exactly 2 messages.
- Lines 87–88 — they must be `{"type": "import_progress", "import_id": 1, "row": 8, "total": 8}` and then `{"type": "import_finished", "import_id": 1, "status": "done", "added": 3}`. Progress is sent every 10 rows and after the last, so a file of 8 rows sends one. The finish is sent after the commit, so the progress always arrives first.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 5 functions; all use `flat`; `STATEMENT` and `upload` are shared by the tests).

### Connecting back

[Doc 1 section 13](01%20app%20overview.md#13-importing-a-bank-statement) describes the screen, and [doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md) built background tasks. The code under test is [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) and [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background).

---

## 87. `backend/tests/test_recurring.py`: tests for recurring bills and the scheduled job

### Simple version

A recurring bill, such as the rent, is added by a **scheduled job** that runs by itself every hour. The tests cannot wait an hour, so they call the same job directly with a **pretend date** and check what appears. The main promise is that a due bill is added **exactly once**, no matter how often the job runs.

### Real-life example

A diary entry that says "pay the rent on the 1st". The tests are a clerk who is told "it is now the 31st: anything due?" (no), "now it is the 1st: anything due?" (yes, one), and asks again the same day (nothing, it is already written down).

### Real-world use case

Anything that runs by itself, without a person pressing a button, must be safe to run twice, to run late, and to run on a computer that was switched off for a month. The tests below prove each of those one by one.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from datetime import date
  2  
  3  from app.core.deps import get_today
  4  from app.core.scheduler import run_jobs_once
  5  from tests.conftest import add_expense
  6  
  7  EVERYONE = ["ravi", "priya", "arjun"]
  8  
  9  
 10  def bill(api, flat, user="ravi", frequency="monthly", day=1, paid_by="ravi", people=EVERYONE, **extra):
 11      """ posts a recurring rent bill of ₹30,000 """
 12      return api.post(user, f"{flat.url}/recurring", json={
 13          "description": "Rent", "amount_paise": 3000000, "category_id": flat.cat["Rent"], "paid_by_id": flat.ids[paid_by],
 14          "split_type": "equal", "shares": [{"user_id": flat.ids[p]} for p in people], "frequency": frequency, "day": day, **extra,
 15      })
 16  
 17  
 18  def run(api, day: date) -> int:
 19      """ runs the scheduled job as if it were that day, inside the test client's event loop """
 20      return api.client.portal.call(run_jobs_once, day)["recurring_added"]
 21  
 22  
 23  def rent_dates(api, flat) -> list[str]:
 24      """ the dates of every rent expense, oldest first """
 25      items = api.get("ravi", f"{flat.url}/expenses?category_id={flat.cat['Rent']}").json()["items"]
 26      return sorted(e["expense_date"] for e in items)
 27  
 28  
 29  def test_only_the_owner_adds_bills_and_day_rules(api, flat):
 30      """ owner only; monthly day 1-28, weekly 0-6; no start date in the past """
 31      assert bill(api, flat, user="priya").status_code == 403
 32      assert bill(api, flat, day=29).status_code == 422
 33      assert bill(api, flat, frequency="weekly", day=7).status_code == 422
 34      assert bill(api, flat, start_date="2027-01-01").json()["detail"] == "The start date can't be in the past"
 35      created = bill(api, flat)
 36      assert (created.status_code, created.json()["next_due_date"], created.json()["status"]) == (201, "2027-02-01", "active")
 37  
 38  
 39  def test_added_once_on_the_due_date_even_if_the_job_runs_twice(api, flat):
 40      """ "never twice": the second run that day finds nothing due """
 41      bill(api, flat)
 42      assert run(api, date(2027, 1, 31)) == 0
 43      assert run(api, date(2027, 2, 1)) == 1
 44      assert run(api, date(2027, 2, 1)) == 0
 45      assert rent_dates(api, flat) == ["2027-02-01"]
 46      entry = api.get("ravi", f"{flat.url}/activity").json()["items"][0]
 47      assert (entry["actor_name"], entry["summary"]) == ("Shared Wallet", 'Recurring bill added "Rent" ₹30,000.00, paid by Ravi')
 48  
 49  
 50  def test_catch_up_after_the_server_was_off(api, flat):
 51      """ three missed months are added at the next run """
 52      bill(api, flat)
 53      assert run(api, date(2027, 4, 10)) == 3
 54      assert rent_dates(api, flat) == ["2027-02-01", "2027-03-01", "2027-04-01"]
 55      assert api.get("ravi", f"{flat.url}/recurring").json()[0]["next_due_date"] == "2027-05-01"
 56  
 57  
 58  def test_weekly_bill(api, flat):
 59      """ 15 jan 2027 is a friday (day 4), so it's due today and then every 7 days """
 60      created = bill(api, flat, frequency="weekly", day=4).json()
 61      assert created["next_due_date"] == "2027-01-15"
 62      assert run(api, date(2027, 1, 29)) == 3
 63  
 64  
 65  def test_payer_no_longer_a_member_pauses_the_bill(api, flat):
 66      """ the bill is paused and the owner is told; it can't resume until fixed """
 67      created = bill(api, flat, paid_by="priya").json()
 68      api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
 69      assert run(api, date(2027, 2, 1)) == 0
 70      bills = api.get("ravi", f"{flat.url}/recurring").json()
 71      assert bills[0]["status"] == "paused"
 72      note = api.get("ravi", "/notifications").json()["items"][0]
 73      assert (note["kind"], note["message"]) == ("recurring_paused", 'The recurring bill "Rent" was paused: Priya is no longer a member')
 74      resume = api.patch("ravi", f"{flat.url}/recurring/{created['id']}/status", json={"status": "active"})
 75      assert resume.json()["detail"] == "Priya can't pay: only owners and members can"
 76  
 77  
 78  def test_pause_resume_and_stop(api, flat):
 79      """ resuming skips the dates missed while paused; a stopped bill can't change """
 80      created = bill(api, flat).json()
 81      url = f"{flat.url}/recurring/{created['id']}"
 82      api.patch("ravi", f"{url}/status", json={"status": "paused"})
 83      assert run(api, date(2027, 2, 1)) == 0
 84      # pretend the owner resumes it on 10 march; the conftest client fixture clears this override afterwards
 85      api.client.app.dependency_overrides[get_today] = lambda: date(2027, 3, 10)
 86      resumed = api.patch("ravi", f"{url}/status", json={"status": "active"}).json()
 87      assert (resumed["status"], resumed["next_due_date"]) == ("active", "2027-04-01")
 88      api.patch("ravi", f"{url}/status", json={"status": "stopped"})
 89      assert api.patch("ravi", f"{url}/status", json={"status": "active"}).json()["detail"] == "A stopped bill can't be changed"
 90  
 91  
 92  def test_edit_applies_from_the_next_due_date(api, flat):
 93      """ already-added expenses keep the old amount """
 94      created = bill(api, flat).json()
 95      run(api, date(2027, 2, 1))
 96      body = {"description": "Rent", "amount_paise": 3300000, "category_id": flat.cat["Rent"], "paid_by_id": flat.ids["ravi"],
 97              "split_type": "equal", "shares": [{"user_id": flat.ids[p]} for p in EVERYONE], "frequency": "monthly", "day": 1}
 98      edited = api.put("ravi", f"{flat.url}/recurring/{created['id']}", json=body)
 99      assert edited.status_code == 200
100      run(api, date(2027, 3, 1))
101      amounts = [e["amount_paise"] for e in api.get("ravi", f"{flat.url}/expenses").json()["items"]]
102      assert amounts == [3300000, 3000000]
103      assert api.get("ravi", f"{flat.url}/activity?action=recurring.edited").json()["items"][0]["changes"] == {"amount": ["₹30,000.00", "₹33,000.00"]}
104  
105  
106  def test_recurring_expenses_count_towards_budgets(api, flat):
107      """ a bill can trigger a budget alert like any expense """
108      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Rent']}", json={"limit_paise": 3000000})
109      bill(api, flat)
110      add_expense(api, flat, "ravi", 100, "ravi", ["ravi"], category="Rent")
111      run(api, date(2027, 2, 1))
112      items = api.get("arjun", "/notifications").json()["items"]
113      messages = [n["message"] for n in reversed(items) if n["kind"] == "budget_alert"]
114      assert messages == ["Rent has passed 80% of its 2027-02 budget: ₹30,000.00 of ₹30,000.00",
115                          "Rent has reached its 2027-02 budget: ₹30,000.00 of ₹30,000.00"]
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — `get_today`, the dependency that one test replaces by hand.
- Line 4 — `run_jobs_once`, the scheduler's job.
- Line 5 — the helper `add_expense`.
- Line 7 — `EVERYONE`.
- Lines 10–11 — `bill`, a helper that posts a recurring **rent** bill. Its defaults are the owner Ravi, monthly, day 1, paid by Ravi and split between everyone; extra fields (like `start_date`) can be added.
- Lines 12–15 — the JSON: ₹30,000 (3,000,000 paise), the Rent category, the payer, an equal split between the given people, the frequency and the day.
- Lines 18–19 — `run`, a helper that runs the job as if it were a given day.
- Line 20 — `api.client.portal.call(run_jobs_once, day)` runs the async job inside the test client's event loop, and returns the number of recurring expenses it added.
- Lines 23–24 — `rent_dates`, a helper that returns the dates of every Rent expense.
- Lines 25–26 — it reads the Rent expenses and returns their dates, oldest first.
- Lines 29–30 — the first test: only the owner adds bills, and the day rules.
- Line 31 — Priya (a member) gets 403.
- Line 32 — a monthly bill on day 29 gets 422: the monthly day must be 1 to 28, so every month has it.
- Line 33 — a weekly bill on day 7 gets 422: the weekly day is 0 (Monday) to 6 (Sunday).
- Line 34 — a start date of 1 January 2027, before `TODAY`, gives `The start date can't be in the past`.
- Lines 35–36 — a normal bill gives 201, the next due date `2027-02-01` (day 1 has already passed this month) and the status `active`.
- Lines 39–41 — the "never twice" test.
- Line 42 — the job on 31 January adds **0**: nothing is due yet.
- Line 43 — on 1 February it adds **1**.
- Line 44 — run again on 1 February, it adds **0**: the bill's next date has moved on.
- Line 45 — the Rent expenses are exactly `["2027-02-01"]`.
- Lines 46–47 — the newest activity line is made by the actor `Shared Wallet` (the app itself, since no person did it) with the summary `Recurring bill added "Rent" ₹30,000.00, paid by Ravi`.
- Lines 50–52 — the catch-up test: the server was off for months.
- Line 53 — a single run on 10 April adds **3** expenses.
- Line 54 — they are dated 1 February, 1 March and 1 April.
- Line 55 — the bill's next due date is now `2027-05-01`.
- Lines 58–60 — the weekly test: Friday is day 4 (Monday is 0), and 15 January 2027 is a Friday. A weekly bill with day 4 has its next due date `2027-01-15`, today.
- Line 61 — that date is checked.
- Line 62 — running the job on 29 January adds **3** expenses: 15, 22 and 29 January.
- Lines 65–67 — the leaver test: a bill paid by Priya.
- Line 68 — Ravi changes Priya to a viewer (her balance is zero, so this is allowed).
- Line 69 — the job on 1 February adds **0**.
- Lines 70–71 — the bill's status is `paused`.
- Lines 72–73 — Ravi's newest notification has the kind `recurring_paused` and the message `The recurring bill "Rent" was paused: Priya is no longer a member`.
- Lines 74–75 — trying to resume gives `Priya can't pay: only owners and members can`: it cannot be resumed until the payer is fixed.
- Lines 78–81 — the pause test: a bill and its address `.../recurring/{id}`.
- Lines 82–83 — Ravi pauses it; the job on 1 February adds 0.
- Lines 84–85 — the comment explains the trick: the test replaces the `get_today` override with 10 March, so the owner "resumes it on 10 March". The `client` fixture clears this override after the test.
- Lines 86–87 — after resuming, the status is `active` and the next due date is `2027-04-01`: the dates missed **while paused** (1 February and 1 March) are skipped, not added late.
- Lines 88–89 — Ravi stops the bill; resuming it gives `A stopped bill can't be changed`.
- Lines 92–94 — the edit test: a bill.
- Line 95 — the job adds the February rent at ₹30,000.
- Lines 96–97 — the new body is the same bill at ₹33,000 (3,300,000 paise).
- Lines 98–99 — Ravi edits it with `PUT`; the answer is 200.
- Line 100 — the job adds the March rent.
- Lines 101–102 — the Rent expenses, newest first, are `[3300000, 3000000]`: February **keeps its old amount**, only the next one is new.
- Line 103 — the activity entry for `recurring.edited` has the changes `{"amount": ["₹30,000.00", "₹33,000.00"]}`.
- Lines 106–108 — the budget test: a Rent budget of exactly ₹30,000.
- Line 109 — a bill.
- Line 110 — a ₹1 Rent expense on 15 January (another month; it does not count towards February).
- Line 111 — the job adds the February rent.
- Lines 112–113 — Arjun's budget alerts, oldest first.
- Lines 114–115 — they must be exactly the 80% and the 100% alert for `2027-02`, each saying `₹30,000.00 of ₹30,000.00`. A bill added by the scheduler counts towards a budget like any other expense, and one jump from 0 to 100% sends both alerts.

**Who uses this file:** nothing imports it; it is started or read directly (pytest collects the 8 functions; all use `flat`; `bill`, `run` and `rent_dates` are helpers).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the screen, and doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) the scheduler. The code under test is [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) and [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job).

---
