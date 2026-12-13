# 10 — Testing with pytest & pydantic-settings, part 2 of 5: what a test is, settings from zero, and import order (FastAPI)

This is part 2 of doc 10, which has 5 parts. This part covers what a test is and what pytest does ([section 2](#2-what-a-test-is-and-what-pytest-does-when-you-run-it)), environment variables, `.env` and `pydantic-settings` from zero ([section 3](#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings)), and why the environment is set before importing ([section 4](#4-why-conftestpy-sets-the-environment-before-it-imports-anything)). The section numbers carry on from the earlier parts. **Part 1**, `10 fastapi testing with pytest and pydantic-settings_1.md`: what doc 10 adds, the folder after doc 10, every new or changed file in full with line numbers, and the whole suite run ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). **Part 3**, `10 fastapi testing with pytest and pydantic-settings_3.md`: fixtures and `conftest.py` from zero ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)). **Part 4**, `10 fastapi testing with pytest and pydantic-settings_4.md`: one test followed fixture by fixture and SQL by SQL ([section 8](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#8-one-test-from-start-to-finish-every-fixture-request-and-sql-statement)), and why `dependency_overrides` must be cleared ([section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test)). **Part 5**, `10 fastapi testing with pytest and pydantic-settings_5.md`: the doc's original sections, now numbered 10–15, and the interview and practice questions for the whole of doc 10.

Everything below was run for real, with FastAPI `0.165.0`, pytest `9.1.1`, pydantic-settings `2.16.3` and PostgreSQL 16. Every printed line shown is the genuine output.

---

## 2. What a test is, and what pytest does when you run it

### Simple version

**A test is a small function that uses your code and checks the answer.** Until now, every doc checked the app by hand: start the server, send a request with curl or Swagger, read the answer, decide if it's right. A test writes that down as code, so the computer can repeat the check any time, in a second, without you.

The checking is done with one Python word: **`assert`**. `assert something` means "this must be true". If it is true, nothing happens and the function carries on. If it is false, Python raises an `AssertionError` and the test **fails**.

**pytest** is the tool that runs tests. You type `pytest`, and it:

1. finds the test files — files whose names start with `test_`;
2. finds the test functions inside them — functions whose names start with `test_`;
3. runs each one, and prints **PASSED** if it finished without an error, or **FAILED** if an `assert` was false (it also shows the two values that didn't match).

You never call a test function yourself. You write it; pytest finds it and calls it.

### Real-life example

A checklist for a new car before it leaves the factory: "turn the key → engine starts", "press the brake → car stops", "press the horn → it beeps". Each line is one test. The inspector (pytest) goes down the list, tries each one, and ticks it or marks it red. If a worker changes something in the engine next week, the same checklist is run again, so nobody has to remember what to check.

### Real-world use case

At work, tests run automatically every time someone pushes code (this is called CI, continuous integration). If a change breaks something — say, someone edits the transfer route and overdrafts become possible again — the overdraft test goes red before the change is merged, and the bug never reaches customers. In interviews, "how would you test this?" is one of the most common follow-up questions.

### Technical deep dive — proven for real

**1. The smallest possible tests.** No app, no database — just a function and two tests, one of which fails on purpose:

```python
# demos/test_first_steps.py
'''
the smallest possible tests: plain functions, plain assert
one passes, one fails on purpose
'''


def add(a, b):
    return a + b


def test_add_works():
    assert add(2, 3) == 5


def test_add_fails_on_purpose():
    result = add(2, 2)
    assert result == 5
```

What each part does:

- `def add(a, b)` — the "code being tested". In the real suite, this is the whole FastAPI app.
- `def test_add_works():` — a test: its name starts with `test_`, it takes no arguments, and it returns nothing.
- `assert add(2, 3) == 5` — "`add(2, 3)` must equal 5". It does, so nothing happens.
- `assert result == 5` — `result` is 4, so this is false, and the test fails here.

Real output:

```
$ pytest demos/test_first_steps.py -v
============================= test session starts ==============================
collecting ... collected 2 items

demos/test_first_steps.py::test_add_works PASSED                         [ 50%]
demos/test_first_steps.py::test_add_fails_on_purpose FAILED              [100%]

=================================== FAILURES ===================================
__________________________ test_add_fails_on_purpose ___________________________

    def test_add_fails_on_purpose():
        result = add(2, 2)
>       assert result == 5
E       assert 4 == 5

demos/test_first_steps.py:17: AssertionError
=========================== short test summary info ============================
FAILED demos/test_first_steps.py::test_add_fails_on_purpose - assert 4 == 5
========================= 1 failed, 1 passed in 0.02s ==========================
```

Reading it:

- `collected 2 items` — pytest found the two `test_` functions.
- `test_add_works PASSED` — every `assert` in it was true.
- `test_add_fails_on_purpose FAILED` — then, under `FAILURES`, pytest prints the test's code, puts `>` on the line that failed, and under it `E       assert 4 == 5`: the real value (`4`, what `result` held) and the value it was compared with (`5`). Plain Python would only say `AssertionError`; pytest rewrites `assert` so it can show you both sides.
- The last line counts everything: `1 failed, 1 passed`.

The short form, `-q` (quiet), prints one character per test instead — `.` for passed, `F` for failed:

```
$ pytest demos/test_first_steps.py -q
.F                                                                       [100%]
=================================== FAILURES ===================================
```

![What happens when you type pytest in the fast_api folder: 1. read pytest.ini (pythonpath = . and testpaths = tests); 2. load tests/conftest.py, which sets DATABASE_URL and TESTING, imports app, and registers 4 fixtures; 3. collect: files named test_*.py, functions named test_*, giving 10 tests; 4. run each test: build its fixtures, call the function, tear the fixtures down; for each test pytest prints one result: PASSED (.) when every assert was true, FAILED (F) when an assert was false and pytest shows both values, or ERROR (E) when it broke before or after the test, in a fixture](../diagrams/doc10_how_pytest_runs.png)

**How to read this diagram:**

- **The top row is what pytest does, left to right, in order.** Each box is one step; the arrows say "then".
- **Box 1 (blue)** — the first thing pytest reads is `pytest.ini`. The two lines inside are the real file's settings.
- **Box 2 (purple)** — then it loads `tests/conftest.py` on its own (nobody imports it). That's where the environment is set and the fixtures are defined (sections [4](#4-why-conftestpy-sets-the-environment-before-it-imports-anything) and [5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)).
- **Box 3 (amber)** — collecting: it looks through the files and picks out the tests by their names. In this app that gives 10.
- **Box 4 (green)** — for each test, one at a time: build what the test asked for (its fixtures), call the function, clean up.
- **The bottom row is the three possible results** for one test, with the letter `-q` prints for each. FAILED means an `assert` was false *inside* the test. ERROR means something went wrong *around* the test, in a fixture — [section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool) shows a real run where all four tests ended in ERROR because of the database connection, not because of any `assert`.

**2. How pytest picks out the tests.** `--collect-only` lists what it would run, without running anything:

```
$ pytest --collect-only -q
tests/test_accounts.py::test_create_account
tests/test_accounts.py::test_list_accounts_starts_empty
tests/test_accounts.py::test_create_account_requires_login
tests/test_accounts.py::test_get_missing_account_is_404
tests/test_accounts_in_memory.py::test_create_and_list_accounts_with_fake_repository
tests/test_auth.py::test_register_then_login_returns_a_token
tests/test_auth.py::test_register_rejects_a_taken_username
tests/test_auth.py::test_login_with_wrong_password_is_401
tests/test_transfers.py::test_transfer_moves_money
tests/test_transfers.py::test_transfer_rejects_insufficient_funds

10 tests collected in 0.01s
```

Each line is `file::function`. `_create_account` in `test_transfers.py` isn't listed: its name doesn't start with `test_`, so it's a helper, not a test.

**3. Why `pytest.ini` has `pythonpath = .`** Every test imports the app (`from app.main import app`). Python only finds `app` if the `fast_api` folder is in its list of import places. Run for real with `pytest.ini` removed:

```
$ pytest -v
ImportError while loading conftest 'fast_api/tests/conftest.py'.
tests/conftest.py:14: in <module>
    from app.dependencies import engine
E   ModuleNotFoundError: No module named 'app'
```

pytest couldn't even load `conftest.py`, because line 14 (`from app.dependencies import engine`) failed. With `pythonpath = .` back in `pytest.ini`, the same command collects and runs all 10 tests ([section 1](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md#1-what-doc-10-adds-and-where-it-lives-the-folder-after-doc-10)). (`python -m pytest` also works without it, because `python -m` adds the current folder to the import places itself — but plain `pytest` doesn't.)

### Connecting back

- **The car checklist** is the `tests/` folder; **one line of the checklist** is one `test_` function; **"engine starts", ticked** is an `assert` that's true, and **marked red** is `FAILED` with `assert 4 == 5` under it.
- **The inspector going down the list** is boxes 3 and 4 of the diagram: collect, then run each one.

---

## 3. Settings from zero: environment variables, the `.env` file, and `pydantic-settings`

### Simple version

**The problem.** Before doc 10, the database address, the secret key and the API key were typed straight into the code (`DATABASE_URL = "..."` in `dependencies.py`, `SECRET_KEY = "..."` in `security.py`). To use a different database — for example a separate one just for tests — you had to edit the code. And the secret key was sitting in the code for anyone who can read it.

**An environment variable** is a named piece of text that a program receives from outside, from whatever started it (your terminal, a server, a test runner). Every program gets a set of them. In Python you read them with `os.environ`, which works like a dict: `os.environ["DATABASE_URL"]`. The code stays the same; only the value given to it changes.

**A `.env` file** is a plain text file in the project folder, one `NAME=value` per line. It's a convenient place to keep your own machine's values, so you don't have to type them every time. (It usually isn't committed to git, because it can hold real passwords.)

**`pydantic-settings`** does the reading for you. You write a class with one field per setting, each with a type and a default. When you create it, `Settings()`, it fills each field by looking in three places, in this order, and the first one that has a value wins:

1. an environment variable with the same name in capitals (`valid_api_key` ← `VALID_API_KEY`);
2. a line in the `.env` file;
3. the default written in the class.

Then it converts the text to the field's type (`"45"` → `45`, `"true"` → `True`), and if it can't, it stops with an error.

### Real-life example

A TV remote with factory settings. The volume starts at the factory default (the default in the class). You can save your favourite volume in the TV's settings menu (the `.env` file), and that replaces the factory value. But whoever is holding the remote right now can press the button (the environment variable) and that wins over both. And if someone tries to set the volume to "loud-ish", the TV refuses: it only accepts a number.

### Real-world use case

The same app code runs in several places, each with different values: your laptop (a local database, a dummy key), the test run (the test database, `TESTING=true`), and production (the real database, a long random secret key, set by the server or the deployment tool as environment variables). The code never changes between them. This is so standard that it has a name: it's one rule of the "twelve-factor app" guidelines — keep config in the environment, not in the code.

### Technical deep dive — proven for real

**1. What an environment variable is, using only the terminal.** `GREETING` is just a made-up name:

```bash
# demos/env_basics.sh
# what an environment variable is, using the shell only
echo '$ echo "GREETING is: [$GREETING]"'
echo "GREETING is: [$GREETING]"
echo '$ GREETING=hello python3 -c "import os; print(os.environ.get(\"GREETING\"))"'
GREETING=hello python3 -c "import os; print(os.environ.get('GREETING'))"
echo '$ python3 -c "import os; print(os.environ.get(\"GREETING\"))"     # the next command: gone again'
python3 -c "import os; print(os.environ.get('GREETING'))"
echo '$ export GREETING=hi'
export GREETING=hi
echo '$ python3 -c "import os; print(os.environ.get(\"GREETING\"))"     # export keeps it for every later command in this terminal'
python3 -c "import os; print(os.environ.get('GREETING'))"
```

Real output:

```
$ echo "GREETING is: [$GREETING]"
GREETING is: []
$ GREETING=hello python3 -c "import os; print(os.environ.get(\"GREETING\"))"
hello
$ python3 -c "import os; print(os.environ.get(\"GREETING\"))"     # the next command: gone again
None
$ export GREETING=hi
$ python3 -c "import os; print(os.environ.get(\"GREETING\"))"     # export keeps it for every later command in this terminal
hi
```

What it shows:

- At first, `GREETING` doesn't exist: empty.
- `GREETING=hello python3 ...` — writing `NAME=value` in front of a command gives that one command the variable. Python read it: `hello`.
- The very next command doesn't have it: `None` (`os.environ.get` returns `None` for a missing name).
- `export GREETING=hi` — keeps it for every later command in this terminal window: `hi`.

(These are the Linux/macOS shell forms, which is what was run here. In Windows PowerShell, the equivalent of `export` is `$env:GREETING = "hi"`; that form wasn't run for this doc.)

**2. Where each setting's value comes from, step by step.** This script builds `Settings()` four times, changing only where the values come from. It runs from an empty folder, so no other `.env` file gets in the way:

```python
# demos/where_values_come_from.py
'''
builds Settings() four times, changing only where the values come from
run from an empty folder so no stray .env file is picked up
'''
import os
from pathlib import Path

from app.config import Settings

for name in ("VALID_API_KEY", "TESTING", "ACCESS_TOKEN_EXPIRE_MINUTES"):
    os.environ.pop(name, None)
Path(".env").unlink(missing_ok=True)


def show(step):
    s = Settings()
    print(f"{step}")
    print(f"   valid_api_key={s.valid_api_key!r}  testing={s.testing!r}  access_token_expire_minutes={s.access_token_expire_minutes!r}")


show("1. nothing set anywhere -> the defaults written in config.py")

Path(".env").write_text("VALID_API_KEY=from-dot-env\nTESTING=yes\nSOMETHING_UNKNOWN=x\n")
show("2. a .env file with VALID_API_KEY=from-dot-env, TESTING=yes, SOMETHING_UNKNOWN=x")

os.environ["VALID_API_KEY"] = "from-environment"
show("3. .env file still there, plus the environment variable VALID_API_KEY=from-environment")

os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "45"
show("4. plus ACCESS_TOKEN_EXPIRE_MINUTES=45 (text) in the environment")

print("5. what the environment variables really are, inside Python:")
print(f"   os.environ['ACCESS_TOKEN_EXPIRE_MINUTES'] = {os.environ['ACCESS_TOKEN_EXPIRE_MINUTES']!r}  (type {type(os.environ['ACCESS_TOKEN_EXPIRE_MINUTES']).__name__})")
Path(".env").unlink()
```

What each part does:

- The `for` loop and `unlink` at the top — start clean: none of these environment variables set, no `.env` file.
- `show(step)` — builds a new `Settings()` and prints three of its fields.
- Step 2 writes a `.env` file with three lines; step 3 adds an environment variable; step 4 adds another one.
- Step 5 prints what `os.environ` itself holds, to show its type.

Real output:

```
1. nothing set anywhere -> the defaults written in config.py
   valid_api_key='topsecret123'  testing=False  access_token_expire_minutes=30
2. a .env file with VALID_API_KEY=from-dot-env, TESTING=yes, SOMETHING_UNKNOWN=x
   valid_api_key='from-dot-env'  testing=True  access_token_expire_minutes=30
3. .env file still there, plus the environment variable VALID_API_KEY=from-environment
   valid_api_key='from-environment'  testing=True  access_token_expire_minutes=30
4. plus ACCESS_TOKEN_EXPIRE_MINUTES=45 (text) in the environment
   valid_api_key='from-environment'  testing=True  access_token_expire_minutes=45
5. what the environment variables really are, inside Python:
   os.environ['ACCESS_TOKEN_EXPIRE_MINUTES'] = '45'  (type str)
```

What it shows:

- **Step 1** — nothing set anywhere: every field is the default from `config.py` lines 7–12.
- **Step 2** — the `.env` file changed `valid_api_key` and `testing`. `TESTING=yes` became the Python value `True`. `SOMETHING_UNKNOWN=x` was silently skipped, because of `extra="ignore"` (config.py line 5).
- **Step 3** — the environment variable `VALID_API_KEY=from-environment` beat the `.env` file's value. `testing` still came from `.env`, because no environment variable said otherwise: each field is decided on its own.
- **Step 4** — `"45"` arrived as text and became the integer `45`.
- **Step 5** — proof that environment variables really are always text: `'45'`, type `str`. Converting it is pydantic's job.

![Where settings.valid_api_key gets its value, the first source that has it wins: 1st, an environment variable (VALID_API_KEY=from-environment); 2nd, the .env file (VALID_API_KEY=from-dot-env); 3rd, the default in config.py (valid_api_key: str = "topsecret123"); all three arrows go into Settings(), which checks the sources in that order and converts the text to the field's type, and its result is the one settings object used by dependencies.py and security.py; in the real run the default was topsecret123, the .env file gave from-dot-env, and the environment variable beat both with from-environment; a value of the wrong type, like TESTING=maybe or ACCESS_TOKEN_EXPIRE_MINUTES=notanumber, stops the app at import with a ValidationError](../diagrams/doc10_where_settings_come_from.png)

**How to read this diagram:**

- **The three boxes on the left are the three places a value can come from**, ranked top to bottom: 1st, 2nd, 3rd. The text inside each is the real value used in the run above.
- **Follow the arrows into the purple `Settings()` box.** It asks the sources in rank order and takes the first answer it finds — so the green (top) one wins if it exists, otherwise the amber one, otherwise the grey default.
- **The arrow out of `Settings()`** goes to the one `settings` object, which is what `dependencies.py` and `security.py` actually read.
- **The two lines at the bottom** are the two real results: the italic black line is the run above (default → `.env` → environment), and the red line is what happens when a value can't be converted (piece 4 below).

**3. The same app code, with a different API key, and no code change.** A transfer sent twice, once with each key, against the docs 06–09 database:

```python
# demos/api_key_override.py
'''
the same code, run twice: once with no VALID_API_KEY, once with VALID_API_KEY=newsecret456
'''
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

body = {"from_account_id": 1, "to_account_id": 2, "amount": 1}
with TestClient(app) as client:
    print("settings.valid_api_key =", repr(settings.valid_api_key))
    for key in ("topsecret123", "newsecret456"):
        r = client.post("/transfers", json=body, headers={"X-API-Key": key})
        print(f"   X-API-Key: {key} -> {r.status_code} {r.json()}")
```

Real output (`DATABASE_URL` pointed at `fastapi_layers` for both runs):

```
$ python -m demos.api_key_override
settings.valid_api_key = 'topsecret123'
   X-API-Key: topsecret123 -> 200 {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 2, 'amount': 1.0}}
   X-API-Key: newsecret456 -> 401 {'detail': 'Invalid API key'}

$ VALID_API_KEY=newsecret456 python -m demos.api_key_override
settings.valid_api_key = 'newsecret456'
   X-API-Key: topsecret123 -> 401 {'detail': 'Invalid API key'}
   X-API-Key: newsecret456 -> 200 {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 2, 'amount': 1.0}}
```

The first run used the default key, so `topsecret123` worked and `newsecret456` got `401`. The second run had `VALID_API_KEY=newsecret456` in front of the command, and the answers swapped. `verify_api_key` (dependencies.py line 31) didn't change; only the value in `settings.valid_api_key` did.

**4. A wrong value stops the app before it starts.** The type on each field is a rule. Two wrong values, run for real:

```
$ ACCESS_TOKEN_EXPIRE_MINUTES=notanumber python -c "import app.main"
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
access_token_expire_minutes
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='notanumber', input_type=str]
    For further information visit https://errors.pydantic.dev/2.13/v/int_parsing

$ TESTING=maybe python -c "import app.main"
pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
testing
  Input should be a valid boolean, unable to interpret input [type=bool_parsing, input_value='maybe', input_type=str]
    For further information visit https://errors.pydantic.dev/2.13/v/bool_parsing
```

And where exactly it stopped — the chain of imports from the traceback of the first one:

```
  File "<string>", line 1, in <module>
    import app.main
  File "fast_api/app/main.py", line 6, in <module>
    from app.routers import accounts, auth, transfers, ws
  File "fast_api/app/routers/accounts.py", line 4, in <module>
    from app.dependencies import Pagination, get_account_service, get_current_user
  File "fast_api/app/dependencies.py", line 10, in <module>
    from app.config import settings
  File "fast_api/app/config.py", line 15, in <module>
    settings = Settings()
```

Read it top to bottom: importing `app.main` imports the routers (main.py line 6), which import `dependencies.py` (accounts.py line 4), which imports `settings` (dependencies.py line 10), which runs `settings = Settings()` (config.py line 15) — and that's where the `ValidationError` happened. The app never got as far as creating `app = FastAPI()`. For `bool` fields, these texts were accepted for real:

```
TESTING=true   -> True
TESTING=True   -> True
TESTING=1      -> True
TESTING=yes    -> True
TESTING=on     -> True
TESTING=false  -> False
TESTING=0      -> False
TESTING=no     -> False
TESTING=off    -> False
```

### Connecting back

- **The factory default** is the `= ...` on each line of `config.py`; **the saved favourite** is the `.env` file (step 2); **whoever holds the remote** is the environment variable (step 3), which beat both; **"loud-ish" refused** is `TESTING=maybe` failing in piece 4.
- **Same code in different places** is piece 3: the same script, two different keys, chosen from outside.
- [Section 10](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings) is the original explanation of `config.py`, and [section 11](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#11-pydantic-settings-validates-and-fails-fast-on-bad-input) the original fail-fast proof.

---

## 4. Why `conftest.py` sets the environment before it imports anything

### Simple version

`config.py` ends with `settings = Settings()`. That line runs **once**, at the moment `app.config` is first imported. That's when the environment variables are read. After that, `settings` is just an object with fixed values: changing an environment variable later does nothing to it, because nobody reads the environment again.

The same goes for the engine: `dependencies.py` line 18 builds `engine` from `settings.database_url` once, when `dependencies.py` is imported.

So if the tests want the test database, `DATABASE_URL` must already be set **before** the first `import app...` line runs. That's why `tests/conftest.py` starts with `os.environ.setdefault(...)` on lines 3–6, and only then imports `app` (lines 14–16). It's the one file where the order of lines at the top really matters.

### Real-life example

Printing a boarding pass. The airline prints your seat number when you check in. If you change seats in the app *after* the pass is printed, the paper still shows the old seat. To get the new seat on the pass, you have to change it *before* printing. `settings = Settings()` is the printing moment; the environment variable is the seat you chose.

### Real-world use case

This exact mistake is common in real test suites: someone sets `DATABASE_URL` inside a test or a fixture, but the app was already imported at the top of the file, so the tests quietly keep using the old database. The usual fixes are the one used here (set the environment at the very top of `conftest.py`), or a `.env.test` file, or a function that builds settings when called instead of at import.

### Technical deep dive — proven for real

**1. Too late, and in time.** Two small scripts, identical except for the order of two steps:

```python
# demos/too_late.py
'''
sets DATABASE_URL after app is imported: too late
settings was already built at import time
'''
import os

os.environ.pop("DATABASE_URL", None)

from app.config import settings
from app.dependencies import engine

os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo_test"

print("os.environ['DATABASE_URL'] now says:", os.environ["DATABASE_URL"].rsplit("/", 1)[1])
print("settings.database_url still says:   ", settings.database_url.rsplit("/", 1)[1])
print("engine points at database:          ", engine.url.database)
```

```python
# demos/in_time.py
'''
sets DATABASE_URL before anything from app is imported: in time
this is the order tests/conftest.py uses
'''
import os

os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo_test"

from app.config import settings
from app.dependencies import engine

print("settings.database_url says:", settings.database_url.rsplit("/", 1)[1])
print("engine points at database: ", engine.url.database)
```

What each part does:

- `os.environ.pop("DATABASE_URL", None)` — makes sure no `DATABASE_URL` is set at the start (`pop` with a default doesn't fail if it's missing).
- `from app.config import settings` — the import that runs `Settings()`.
- `engine.url.database` — the database name the engine will really connect to.

Real output (run with `python -m demos.too_late` from the `fast_api` folder — `-m` is what lets a script inside `demos/` import `app`):

```
$ python -m demos.too_late
os.environ['DATABASE_URL'] now says: fastapi_demo_test
settings.database_url still says:    fastapi_demo
engine points at database:           fastapi_demo

$ python -m demos.in_time
settings.database_url says: fastapi_demo_test
engine points at database:  fastapi_demo_test
```

What it shows:

- **Too late** — the environment variable says `fastapi_demo_test`, but `settings` and the engine say `fastapi_demo`: they were built before the variable was set, and they don't look again.
- **In time** — the variable was set first, so `Settings()` found it, and the engine points at the test database.

![settings = Settings() runs once, at import, so DATABASE_URL must be set before that moment or it's ignored; the TOO LATE row (demos/too_late.py) goes: import app.config, where Settings() reads the environment and finds no DATABASE_URL yet; then settings.database_url = .../fastapi_demo, the default; then os.environ['DATABASE_URL'] = .../fastapi_demo_test, which nobody reads again; result: engine -> fastapi_demo; the IN TIME row (demos/in_time.py, and tests/conftest.py lines 3-6) goes: os.environ['DATABASE_URL'] = .../fastapi_demo_test; then import app.config, where Settings() reads the environment and finds DATABASE_URL; then settings.database_url = .../fastapi_demo_test; result: engine -> fastapi_demo_test; time runs left to right](../diagrams/doc10_import_order.png)

**How to read this diagram:**

- **Two rows, two scripts.** Each row is one script from top to bottom of the file, drawn **left to right** (the grey arrow at the bottom is time).
- **The blue box is the important moment in both rows:** `import app.config`, when `Settings()` reads the environment. Look at what has happened *before* it in each row.
- **Top row (red, too late):** nothing was set before the blue box, so the next box shows the default `fastapi_demo`. The red box on the right sets the variable afterwards — but no box after it reads it. The result on the far right: the engine uses `fastapi_demo`.
- **Bottom row (green, in time):** the variable is set in the first box, before the blue box, so `Settings()` finds it. Result: `fastapi_demo_test`. This row is what `conftest.py` lines 3–6 do.

**2. `setdefault` means "only if it isn't already set" — and why that matters.** `os.environ.setdefault("DATABASE_URL", "...test...")` sets the value only when `DATABASE_URL` doesn't exist yet. That's handy (you can point the tests at another test database from outside), but it also means: if your terminal already has `DATABASE_URL` set to a real database, the tests use **that one** — and `_clean_db` empties it before every test. Run for real against a throwaway database called `pretend_real`, filled with the usual three accounts:

```
$ psql -d pretend_real -c "SELECT * FROM accounts"
 id |     holder      | balance 
----+-----------------+---------
  1 | Ravi Kumar      |    5000
  2 | Priya Shah      |    3000
  3 | Still Valid Val |      65
(3 rows)

$ export DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/pretend_real
$ pytest tests/test_accounts.py::test_list_accounts_starts_empty -q
1 passed in 0.09s
$ psql -d pretend_real -c "SELECT * FROM accounts"
 id | holder | balance 
----+--------+---------
(0 rows)
```

One test ran, it passed — and the three accounts were gone, because `_clean_db` ran `TRUNCATE accounts, users` on whatever database `DATABASE_URL` pointed at. So: before running `pytest`, make sure `DATABASE_URL` isn't set to a database you care about in that terminal (`echo $DATABASE_URL` should print nothing, or a test database). Using `os.environ["DATABASE_URL"] = ...` instead of `setdefault` would always force the test database, at the cost of not being able to choose another one from outside.

### Connecting back

- **The boarding pass printed at check-in** is `settings = Settings()` running at import; **changing your seat after printing** is the too-late script; **choosing the seat before printing** is `conftest.py` lines 3–6.
- [Section 10](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings)'s "Connecting back" says the same thing in one paragraph; this section shows it happening.

---

*Continued in part 3, `10 fastapi testing with pytest and pydantic-settings_3.md`: fixtures and `conftest.py` from zero ([section 5](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#5-fixtures-and-conftestpy-from-zero)), event loops, the connection pool and `NullPool` ([section 6](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#6-event-loops-the-connection-pool-and-why-tests-use-nullpool)), and cleaning the database with `TRUNCATE` ([section 7](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_3.md#7-a-clean-database-for-every-test-delete-vs-truncate-restart-identity-and-cascade)).*
