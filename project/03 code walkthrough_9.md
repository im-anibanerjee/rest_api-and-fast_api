# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 9 of 14)

This is part 9 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the project root, the backend's settings files and the database migration**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- **part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78** (this part)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `shared_wallet/` do, in one line? → [the `shared_wallet/` file list](#folder-shared_wallet-2-files)
- What does `.gitignore` in `shared_wallet/` do, line by line? → [section 70](#70-gitignore-the-files-git-must-never-save)
- What does `README.md` in `shared_wallet/` do, line by line? → [section 71](#71-readmemd-the-projects-front-page-and-the-run-instructions)
- What does each file in `backend/` do, in one line? → [the `backend/` file list](#folder-backend-4-files)
- What does `requirements.txt` in `backend/` do, line by line? → [section 72](#72-backendrequirementstxt-the-libraries-the-backend-needs-with-exact-versions)
- What does `.env.example` in `backend/` do, line by line? → [section 73](#73-backendenvexample-a-safe-sample-of-the-settings-file)
- What does `pytest.ini` in `backend/` do, line by line? → [section 74](#74-backendpytestini-pytests-settings)
- What does `alembic.ini` in `backend/` do, line by line? → [section 75](#75-backendalembicini-alembics-settings)
- What does each file in `backend/alembic/` do, in one line? → [the `backend/alembic/` file list](#folder-backendalembic-3-files)
- What does `env.py` in `backend/alembic/` do, line by line? → [section 76](#76-backendalembicenvpy-the-script-alembic-runs-to-connect-and-migrate)
- What does `script.py.mako` in `backend/alembic/` do, line by line? → [section 77](#77-backendalembicscriptpymako-the-template-for-new-migration-files)
- What does `2026_12_13_1433-eae4d3bc05ef_create_tables.py` in `backend/alembic/` do, line by line? → [section 78](#78-backendalembicversions2026_12_13_1433-eae4d3bc05ef_create_tablespy-the-first-migration-which-creates-all-14-tables)

---

## Folder: `shared_wallet/` (2 files)

The project's root: the list of files git must ignore and the front page with the run instructions.

**The files in this folder, in the order they are explained:**

- [`.gitignore`](#70-gitignore-the-files-git-must-never-save) — the list of machine-made and secret files that stay out of git.
- [`README.md`](#71-readmemd-the-projects-front-page-and-the-run-instructions) — what Shared Wallet is, and the exact steps to run it and its tests on Windows.

## 70. `.gitignore`: the files git must never save

### Simple version

Git saves your files so you can go back in time and share them. Some files must **not** be saved: files the computer makes by itself (they can be made again) and files that hold secrets. This file is the "do not save these" list.

### Real-life example

The packing list for a trip with a line at the bottom: "do not pack: the suitcase's own packaging, and the house keys".

### Real-world use case

Every real project has one. Keeping `.env` out of git is a basic security rule: a password or secret key pushed to GitHub must be treated as leaked.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  # files a computer makes by itself; they never belong in git
2  __pycache__/
3  .venv/
4  .pytest_cache/
5  .env
6  node_modules/
7  dist/
```

**What each line does:**

- Line 1 — a comment (lines starting with `#`): files a computer makes by itself never belong in git.
- Line 2 — `__pycache__/`: the folders where Python keeps its compiled copies of your code.
- Line 3 — `.venv/`: the virtual environment, a private folder of installed libraries; it can be rebuilt from `requirements.txt`.
- Line 4 — `.pytest_cache/`: pytest's own notes about the last run.
- Line 5 — `.env`: your **real** settings, including the database password and the secret key. Never saved.
- Line 6 — `node_modules/`: the thousands of library files `npm install` downloads; they can be re-downloaded from `package.json`.
- Line 7 — `dist/`: the production build the frontend makes (`npm run build`).

**Who uses this file:** nothing imports it; it is started or read directly (git reads it by itself whenever you run `git add` or `git status`).

### Connecting back

This is why the `.env.example` file (a safe copy with only placeholders) is saved and your real `.env` is not. `README.md` (next) tells you to copy the example into `.env`.

---

## 71. `README.md`: the project's front page and the run instructions

### Simple version

The first thing anyone (including you, a year from now) reads. It says what the project is, which folders there are, and gives the commands, in order, to get it running on a Windows computer: make two databases, start the backend, start the frontend, run the tests.

### Real-life example

The instruction card taped inside the lid of a board game: what the game is, what is in the box, and how to set it up.

### Real-world use case

A README is also what an interviewer or a teammate opens first on GitHub. A project whose steps work exactly as written looks professional, because most do not.

### Technical deep dive

**The code** (the whole file, with line numbers):

````text
 1  # Shared Wallet
 2  
 3  A shared expense and budget tracker: people share wallets, add expenses, split them, see who owes whom,
 4  set monthly budgets with live alerts, add recurring bills, and import bank statements.
 5  What the app does is explained in `../01 app overview.md`.
 6  
 7  - `backend/` — FastAPI + PostgreSQL + Alembic + pytest (Python 3.13)
 8  - `frontend/` — React + TypeScript, built with Vite (Node 22)
 9  
10  ## Run it on Windows
11  
12  You need PostgreSQL (16 or newer), Python 3.13 and Node.js 22.
13  
14  ### 1. The databases
15  
16  Create two databases: one for the app, one only for the tests (the tests empty it before every test).
17  
18  ```powershell
19  psql -U postgres -c "CREATE DATABASE shared_wallet"
20  psql -U postgres -c "CREATE DATABASE shared_wallet_test"
21  ```
22  
23  ### 2. The backend (first terminal)
24  
25  ```powershell
26  cd backend
27  python -m venv .venv
28  .venv\Scripts\activate
29  pip install -r requirements.txt
30  copy .env.example .env        # then edit .env: your postgres password and a long SECRET_KEY
31  alembic upgrade head          # creates the 14 tables
32  uvicorn app.main:app --reload # http://localhost:8000, API docs at http://localhost:8000/docs
33  ```
34  
35  ### 3. The frontend (second terminal)
36  
37  ```powershell
38  cd frontend
39  npm install
40  npm run dev                   # http://localhost:5173
41  ```
42  
43  Open http://localhost:5173, register two or three accounts (use a private browser window for each extra person),
44  create a wallet and invite the others.
45  
46  ## Tests
47  
48  ```powershell
49  cd backend
50  .venv\Scripts\activate
51  pytest                        # 54 tests against shared_wallet_test
52  ```
53  
54  The tests read `postgres:postgres@localhost`; if your postgres password is different, change `DATABASE_URL`
55  at the top of `backend/tests/conftest.py`.
56  
57  ```powershell
58  cd frontend
59  npm run typecheck             # TypeScript checks every file
60  npm run build                 # the production build in frontend/dist
61  ```
````

**What each line does:**

- Line 1 — the title; in Markdown, `#` at the start of a line means a heading.
- Lines 3–4 — one paragraph on what the app does.
- Line 5 — points to doc 1 for the full description.
- Line 7 — the backend folder: FastAPI, PostgreSQL, Alembic (database migrations) and pytest, on Python 3.13.
- Line 8 — the frontend folder: React and TypeScript, built with Vite, on Node 22.
- Line 10 — the heading of the run instructions.
- Line 12 — what must be installed first: PostgreSQL 16 or newer, Python 3.13 and Node.js 22.
- Line 14 — step 1 heading: the databases.
- Line 16 — why two: one for the app, one only for the tests, because **the tests empty their database before every test**; never point them at data you care about.
- Lines 18–21 — the two `psql` commands that create the databases `shared_wallet` and `shared_wallet_test`.
- Line 23 — step 2 heading: the backend, in the first terminal.
- Lines 25–33 — the commands, one per line: go into `backend`; make a virtual environment (`python -m venv .venv`); switch it on (`.venv\Scripts\activate`); install the libraries listed in `requirements.txt`; copy `.env.example` to `.env` (and edit it); create the 14 tables with `alembic upgrade head`; start the server with `uvicorn app.main:app --reload` (the address is `http://localhost:8000` and the generated API page is at `/docs`; `--reload` restarts the server when you change a file).
- Line 35 — step 3 heading: the frontend, in the second terminal.
- Lines 37–41 — go into `frontend`, install the libraries (`npm install`), and start the dev server with `npm run dev` at `http://localhost:5173`.
- Lines 43–44 — how to try it: register two or three accounts (one private browser window per extra person, because each window keeps its own login), create a wallet and invite the others.
- Line 46 — the Tests heading.
- Lines 48–52 — activate the virtual environment and run `pytest`: 54 tests against `shared_wallet_test`.
- Lines 54–55 — the tests expect the user `postgres` with the password `postgres`; if yours differs, change `DATABASE_URL` at the top of `backend/tests/conftest.py`.
- Lines 57–61 — for the frontend, `npm run typecheck` makes TypeScript check every file and `npm run build` creates the production build in `frontend/dist`.

**Who uses this file:** nothing imports it; it is started or read directly (GitHub shows it automatically on the repository's front page).

### Connecting back

[Doc 1](01%20app%20overview.md) explains what the app does (line 5 points to it). The databases, the backend and the migration are explained in this part; the tests are in part 10 and the frontend files in parts 11 to 14.

---

## Folder: `backend/` (4 files)

The backend's settings files: the libraries it needs, a sample of the secrets file, pytest's settings and Alembic's settings. (The app, the migrations and the tests are in their own folders.)

**The files in this folder, in the order they are explained:**

- [`requirements.txt`](#72-backendrequirementstxt-the-libraries-the-backend-needs-with-exact-versions) — one line per library; `pip install -r requirements.txt` installs them all.
- [`.env.example`](#73-backendenvexample-a-safe-sample-of-the-settings-file) — placeholder values for `.env`; copy it to `.env` and change them.
- [`pytest.ini`](#74-backendpytestini-pytests-settings) — tells pytest where the tests and the app are.
- [`alembic.ini`](#75-backendalembicini-alembics-settings) — where the migration scripts are, how their files are named, and how Alembic logs.

## 72. `backend/requirements.txt`: the libraries the backend needs, with exact versions

### Simple version

A shopping list for Python. Each line names a library and its **exact version** (`==`), so the app you run is the same app that was tested.

### Real-life example

A recipe that says "flour 500 g, butter 200 g" instead of "some flour": the cake comes out the same every time.

### Real-world use case

**Pinning** versions makes a build repeatable. Without it, a new release of a library can silently break the project next month.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  # the versions the app and its 54 tests were run with
 2  fastapi==0.165.0
 3  uvicorn==0.54.0
 4  sqlalchemy==2.1.9
 5  asyncpg==0.32.0
 6  alembic==1.20.1
 7  pydantic==2.13.5
 8  pydantic-settings==2.16.3
 9  email-validator==2.4.0
10  bcrypt==5.0.0
11  pyjwt==2.15.0
12  python-multipart==0.0.32
13  openpyxl==3.1.5
14  websockets==17.4
15  # tests only
16  pytest==9.1.1
17  httpx==0.29.0
```

**What each line does:**

- Line 1 — a comment: the versions the app and its 54 tests were run with.
- Line 2 — `fastapi`: the web framework: routes, validation, dependency injection, the `/docs` page.
- Line 3 — `uvicorn`: the server program that listens on a port and runs the FastAPI app.
- Line 4 — `sqlalchemy`: the library that turns Python classes and method calls into SQL (version 2.1, with async support).
- Line 5 — `asyncpg`: the fast **async** driver that actually talks to PostgreSQL; SQLAlchemy uses it (the `postgresql+asyncpg://` in the database address).
- Line 6 — `alembic`: database migrations, which create and change tables step by step.
- Line 7 — `pydantic`: validation and the shapes in `schemas/`; FastAPI is built on it.
- Line 8 — `pydantic-settings`: reads settings from the environment and `.env` (`app/config.py`).
- Line 9 — `email-validator`: needed by pydantic's `EmailStr` type, which checks email addresses.
- Line 10 — `bcrypt`: the password hashing algorithm.
- Line 11 — `pyjwt`: creates and checks the JSON Web Tokens used for login.
- Line 12 — `python-multipart`: lets FastAPI read form data and file uploads (the login form and the statement upload need it).
- Line 13 — `openpyxl`: reads Excel `.xlsx` files for the statement import.
- Line 14 — `websockets`: the library uvicorn uses to speak the websocket protocol.
- Line 15 — a comment: the rest are for tests only.
- Line 16 — `pytest`: the test runner.
- Line 17 — `httpx`: the HTTP client the tests use to call the app without a network.

**Who uses this file:** nothing imports it; it is started or read directly (pip reads it when you run `pip install -r requirements.txt`).

### Connecting back

`README.md` (above) runs `pip install -r requirements.txt`. Doc 2 [section 1](02%20architecture.md#1-the-big-picture-three-programs) names the same technologies in the big picture.

---

## 73. `backend/.env.example`: a safe sample of the settings file

### Simple version

The app reads its settings (the database address, a secret key, how long a login lasts) from a file called `.env`. That file holds secrets and is never saved in git, so this **example** file, with harmless placeholders, shows which settings exist.

### Real-life example

A blank form with the field names printed on it. Everyone fills in their own copy and keeps it private.

### Real-world use case

This is how real teams share configuration: the example lists every setting, and each person (or server) supplies the real values. The names here are the names `app/config.py` reads, in capitals.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  # copy this file to .env and change the values; .env is never committed
2  DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/shared_wallet
3  SECRET_KEY=put-a-long-random-value-here-at-least-32-characters
4  ACCESS_TOKEN_EXPIRE_MINUTES=60
5  CORS_ORIGINS=["http://localhost:5173"]
6  RUN_SCHEDULER=true
7  SCHEDULER_INTERVAL_SECONDS=3600
```

**What each line does:**

- Line 1 — a comment: copy this file to `.env` and change the values; `.env` is never committed.
- Line 2 — `DATABASE_URL`: where the database is. The parts: `postgresql+asyncpg` (database type and driver), `postgres:postgres` (user and password, only a local default), `localhost` (this computer) and `shared_wallet` (the database name).
- Line 3 — `SECRET_KEY`: the secret used to sign login tokens. Anyone who knows it can forge a login, so on a real server it must be a long random value (the comment in `config.py` shows a one-line command that makes one).
- Line 4 — `ACCESS_TOKEN_EXPIRE_MINUTES`: a login token stops working after 60 minutes.
- Line 5 — `CORS_ORIGINS`: the browser addresses allowed to call the API; written as a JSON list because it is a list. The React dev server's address is `http://localhost:5173`.
- Line 6 — `RUN_SCHEDULER`: whether this process runs the hourly job (recurring bills and notification clean-up).
- Line 7 — `SCHEDULER_INTERVAL_SECONDS`: how often that job wakes up: 3600 seconds, one hour.

**Who uses this file:** nothing imports it; it is started or read directly (copied to `.env`, which `app/config.py` reads when the app starts).

### Connecting back

`app/config.py` (part 1) defines each of these as a field of `Settings`; line 1 of `.gitignore` explains why `.env` stays out of git. In the tests the same values are set in code (`tests/conftest.py`, part 10).

---

## 74. `backend/pytest.ini`: pytest's settings

### Simple version

Four lines that make plain `pytest` work from the backend folder: add the folder to Python's search path, look for tests in `tests`, and print short output.

### Real-life example

A note on the lab door: "experiments are in the cupboard marked tests; keep the report short".

### Real-world use case

Without `pythonpath`, the test files could not `import app`. Putting the setting in a file means everyone runs the tests with the same one word.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  # plain "pytest" finds the app package and the tests folder (fastapi doc 10 section 2)
2  [pytest]
3  pythonpath = .
4  testpaths = tests
5  addopts = -q
```

**What each line does:**

- Line 1 — a comment: plain `pytest` finds the `app` package and the `tests` folder.
- Line 2 — `[pytest]`: the section name.
- Line 3 — `pythonpath = .`: add the current folder (`backend`) to Python's import path, so `import app` works.
- Line 4 — `testpaths = tests`: only look for tests in `tests`.
- Line 5 — `addopts = -q`: always run in quiet mode (`-q`), so a pass prints a short line of dots.

**Who uses this file:** nothing imports it; it is started or read directly (pytest reads it when you run `pytest` in the `backend` folder).

### Connecting back

[Doc 10, section 2](../docs/10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_1.md) explained this file. The tests it finds are in part 10.

---

## 75. `backend/alembic.ini`: Alembic's settings

### Simple version

The settings file for the `alembic` command. Note what is **not** here: the database address. `env.py` reads that from the app's own settings, so there is only one place to change it.

### Real-life example

The label on the cabinet of building plans: which drawer, how the sheets are named, and how loudly the clerk reports.

### Real-world use case

The file name template starts with the date, so migration files sort in the order they were made, which makes a folder of 50 migrations readable.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  # alembic's settings; the database address is not here, env.py reads it from app/config.py
 2  [alembic]
 3  script_location = %(here)s/alembic
 4  prepend_sys_path = .
 5  path_separator = os
 6  # file names like 2027_01_05_1030-a1b2c3_create_tables.py, so they sort by date
 7  file_template = %%(year)d_%%(month).2d_%%(day).2d_%%(hour).2d%%(minute).2d-%%(rev)s_%%(slug)s
 8  
 9  [loggers]
10  keys = root,sqlalchemy,alembic
11  
12  [handlers]
13  keys = console
14  
15  [formatters]
16  keys = generic
17  
18  [logger_root]
19  level = WARNING
20  handlers = console
21  qualname =
22  
23  [logger_sqlalchemy]
24  level = WARNING
25  handlers =
26  qualname = sqlalchemy.engine
27  
28  [logger_alembic]
29  level = INFO
30  handlers =
31  qualname = alembic
32  
33  [handler_console]
34  class = StreamHandler
35  args = (sys.stderr,)
36  level = NOTSET
37  formatter = generic
38  
39  [formatter_generic]
40  format = %(levelname)-5.5s [%(name)s] %(message)s
```

**What each line does:**

- Line 1 — a comment: the database address is not here; `env.py` reads it from `app/config.py`.
- Line 2 — `[alembic]`: the main section.
- Line 3 — `script_location`: where the Alembic folder is; `%(here)s` means "the folder this file is in".
- Line 4 — `prepend_sys_path = .`: lets `env.py` do `import app`.
- Line 5 — `path_separator = os`: the character that separates several paths in a list setting; `os` means the operating system's own. Only one path is used here, so it makes no difference in practice.
- Line 6 — a comment with an example of the file names.
- Line 7 — `file_template`: how new migration files are named: year, month, day, hour and minute, then the revision id and a short name. Each `%%` is one `%` after escaping. The real file is `2026_12_13_1433-eae4d3bc05ef_create_tables.py`.
- Lines 9–10 — `[loggers]` lists three loggers: `root`, `sqlalchemy` and `alembic`.
- Lines 12–13 — `[handlers]` lists one: `console`.
- Lines 15–16 — `[formatters]` lists one: `generic`.
- Lines 18–21 — the root logger only shows warnings and worse, and sends them to the console handler.
- Lines 23–26 — the `sqlalchemy.engine` logger is set to `WARNING`, which hides the SQL; change it to `INFO` to watch every statement.
- Lines 28–31 — the `alembic` logger is set to `INFO`, so you see which migration runs.
- Lines 33–37 — the console handler writes to the error stream (`sys.stderr`) with the `generic` format.
- Lines 39–40 — the format: the level, the logger's name and the message. Real output: `INFO  [alembic.runtime.migration] Running upgrade  -> eae4d3bc05ef, create tables`.

**Who uses this file:** nothing imports it; it is started or read directly (the `alembic` command reads it from the folder where you run the command (`backend`)).

### Connecting back

[Doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md) explained Alembic. `env.py` (below) is the script this file points to; the migration it finds is the last file of this part.

---

## Folder: `backend/alembic/` (3 files)

The database migrations: the script that connects and migrates, the template for new migrations, and the first (and only) migration, which creates all 14 tables.

**The files in this folder, in the order they are explained:**

- [`env.py`](#76-backendalembicenvpy-the-script-alembic-runs-to-connect-and-migrate) — connects to the database with the async driver and runs the migration scripts; also supports printing SQL instead.
- [`script.py.mako`](#77-backendalembicscriptpymako-the-template-for-new-migration-files) — the blueprint Alembic fills in each time you run `alembic revision`.
- [`2026_12_13_1433-eae4d3bc05ef_create_tables.py`](#78-backendalembicversions2026_12_13_1433-eae4d3bc05ef_create_tablespy-the-first-migration-which-creates-all-14-tables) — `upgrade` builds the 14 tables, their keys and indexes; `downgrade` removes them in reverse order.

## 76. `backend/alembic/env.py`: the script Alembic runs to connect and migrate

### Simple version

Alembic is a normal (not async) tool, but our database driver is async. This script is the bridge: it connects the async way, then hands the connection to Alembic's normal code, which runs the migration scripts inside one transaction. It can also run in **offline** mode, which only prints the SQL.

### Real-life example

An interpreter at a meeting. The foreign delegate (Alembic) speaks one language and the host (the async database driver) another; the interpreter sits between them.

### Real-world use case

Reading the database address from the app's settings (rather than from `alembic.ini`) means the app, the tests and the migrations all use one definition of "where is the database". The offline `--sql` mode lets a database administrator **review** the SQL before it runs.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import asyncio
 2  from logging.config import fileConfig
 3  
 4  from sqlalchemy.ext.asyncio import create_async_engine
 5  
 6  from alembic import context
 7  from app.config import settings
 8  from app.models import Base
 9  
10  config = context.config
11  if config.config_file_name is not None:
12      fileConfig(config.config_file_name)
13  
14  # the tables alembic compares against the database when you run "revision --autogenerate"
15  target_metadata = Base.metadata
16  
17  
18  def run_migrations_offline() -> None:
19      """ "alembic upgrade head --sql": prints the sql instead of running it """
20      context.configure(url=settings.database_url, target_metadata=target_metadata, literal_binds=True)
21      with context.begin_transaction():
22          context.run_migrations()
23  
24  
25  def do_run_migrations(connection) -> None:
26      """ runs the migration scripts on one connection, inside one transaction """
27      context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
28      with context.begin_transaction():
29          context.run_migrations()
30  
31  
32  async def run_migrations_online() -> None:
33      """ connects with the async driver and hands the connection to the sync migration code (fastapi doc 05) """
34      engine = create_async_engine(settings.database_url)
35      async with engine.connect() as connection:
36          await connection.run_sync(do_run_migrations)
37      await engine.dispose()
38  
39  
40  if context.is_offline_mode():
41      run_migrations_offline()
42  else:
43      asyncio.run(run_migrations_online())
```

**What each line does:**

- Line 1 — `asyncio`, Python's tool for running async code.
- Line 2 — `fileConfig`, which reads the logging section of `alembic.ini`.
- Line 4 — `create_async_engine`.
- Line 6 — `context`, Alembic's object that holds the current run.
- Line 7 — the app's `settings`.
- Line 8 — `Base`, the parent of every table class; its `metadata` is the list of all tables.
- Line 10 — `config`: the loaded `alembic.ini`.
- Lines 11–12 — if Alembic was started with an ini file, set up logging from it.
- Line 14 — a comment about what the next line is for.
- Line 15 — `target_metadata`: the tables as the **code** describes them; `alembic revision --autogenerate` compares this with the real database to write a migration.
- Lines 18–19 — `run_migrations_offline` and its docstring: print the SQL instead of running it.
- Line 20 — configures Alembic with just the address (no connection); `literal_binds=True` writes the values straight into the SQL text.
- Lines 21–22 — wraps the migrations in a transaction block (`BEGIN` ... `COMMIT`) and runs them. Real output is shown in the migration section below.
- Lines 25–26 — `do_run_migrations` and its docstring: the ordinary (not async) part.
- Line 27 — configures Alembic with a live connection; `compare_type=True` makes autogenerate notice when a column's **type** changed.
- Lines 28–29 — begins one transaction and runs the migration scripts inside it; if one fails, all are rolled back.
- Lines 32–33 — `run_migrations_online` and its docstring.
- Line 34 — creates an async engine from the app's database address.
- Lines 35–36 — connects, then `run_sync` runs the ordinary function on that async connection.
- Line 37 — `dispose` closes the engine's connections.
- Lines 40–41 — if Alembic was started with `--sql`, run offline.
- Lines 42–43 — otherwise run online; `asyncio.run` starts the event loop that the async code needs.

**Who uses this file:** nothing imports it; it is started or read directly (the `alembic` command runs it every time you use `alembic upgrade`, `downgrade` or `revision`).

### Connecting back

[Doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md) built this file. `app.models.Base` (part 2) knows every table; `app/config.py` (part 1) holds the address.

---

## 77. `backend/alembic/script.py.mako`: the template for new migration files

### Simple version

A **template**: a half-written Python file with blanks. When you ask Alembic to make a new migration, it fills the blanks (the name, the revision id, the date, and the commands it worked out) and saves the result as a new file.

### Real-life example

A letter template with "Dear ____" and "Date: ____". The office fills in the blanks and prints a fresh letter.

### Real-world use case

Templates keep every migration file looking the same, so the next person knows where to look. The `.mako` ending tells you it uses the Mako template language: `${...}` is a blank to fill.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  """${message}
 2  
 3  Revision ID: ${up_revision}
 4  Revises: ${down_revision | comma,n}
 5  Create Date: ${create_date}
 6  
 7  """
 8  from typing import Sequence, Union
 9  
10  from alembic import op
11  import sqlalchemy as sa
12  ${imports if imports else ""}
13  
14  # revision identifiers, used by Alembic.
15  revision: str = ${repr(up_revision)}
16  down_revision: Union[str, Sequence[str], None] = ${repr(down_revision)}
17  branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
18  depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}
19  
20  
21  def upgrade() -> None:
22      """Upgrade schema."""
23      ${upgrades if upgrades else "pass"}
24  
25  
26  def downgrade() -> None:
27      """Downgrade schema."""
28      ${downgrades if downgrades else "pass"}
```

**What each line does:**

- Line 1 — the first line of the docstring: `${message}` becomes the name you gave (`create tables`).
- Line 3 — `${up_revision}` becomes the new revision id.
- Line 4 — `${down_revision | comma,n}` becomes the id of the migration before this one (empty for the first).
- Line 5 — `${create_date}` becomes the time it was made.
- Line 7 — the end of the docstring.
- Line 8 — imports for the type hints below.
- Line 10 — `op`, the object that holds the migration commands (`create_table`, `add_column`, ...).
- Line 11 — `sa`, SQLAlchemy, which describes columns and types.
- Line 12 — any extra imports a migration needs, or nothing.
- Line 14 — a comment that marks the identifiers below.
- Line 15 — `revision`: this migration's id, as text.
- Line 16 — `down_revision`: the id of the migration that must run before this one, or `None` for the first.
- Line 17 — `branch_labels`: for parallel branches of migrations (not used here).
- Line 18 — `depends_on`: for migrations that need others from other branches (not used here).
- Lines 21–23 — `upgrade`: the commands that move the database **forward**; if Alembic has nothing, it writes `pass`.
- Lines 26–28 — `downgrade`: the commands that undo it, in reverse.

**Who uses this file:** nothing imports it; it is started or read directly (Alembic reads it when you run `alembic revision`).

### Connecting back

Compare this file with the real migration that comes after it: line 1 here becomes `"""create tables`, and the commands in `upgrade` come from comparing the tables in `app/models` with an empty database.

---

## 78. `backend/alembic/versions/2026_12_13_1433-eae4d3bc05ef_create_tables.py`: the first migration, which creates all 14 tables

### Simple version

A migration is a **numbered step** that changes the database. This is step one: from an empty database to the whole Shared Wallet schema. `upgrade` goes forward, `downgrade` undoes it. Alembic remembers which step the database is at in a one-row table called `alembic_version`.

### Real-life example

The architect's construction plan for the first day: lay the foundations, then walls, then the rooms, in an order where nothing is built before the thing it stands on. The demolition plan is the same list backwards.

### Real-world use case

Migrations let a database change **safely and repeatably**, on your laptop, in the tests and on a server, instead of someone typing `CREATE TABLE` by hand. Foreign keys decide the order: a table can only be created after the tables it points to, and dropped before them.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  """create tables
  2  
  3  Revision ID: eae4d3bc05ef
  4  Revises: 
  5  Create Date: 2026-12-13 14:33:29.691675
  6  
  7  """
  8  from typing import Sequence, Union
  9  
 10  from alembic import op
 11  import sqlalchemy as sa
 12  
 13  
 14  # revision identifiers, used by Alembic.
 15  revision: str = 'eae4d3bc05ef'
 16  down_revision: Union[str, Sequence[str], None] = None
 17  branch_labels: Union[str, Sequence[str], None] = None
 18  depends_on: Union[str, Sequence[str], None] = None
 19  
 20  
 21  def upgrade() -> None:
 22      """Upgrade schema."""
 23      # ### commands auto generated by Alembic - please adjust! ###
 24      op.create_table('users',
 25      sa.Column('id', sa.Integer(), nullable=False),
 26      sa.Column('username', sa.String(length=30), nullable=False),
 27      sa.Column('display_name', sa.String(length=50), nullable=False),
 28      sa.Column('email', sa.String(length=254), nullable=False),
 29      sa.Column('hashed_password', sa.String(length=100), nullable=False),
 30      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 31      sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
 32      sa.UniqueConstraint('email', name=op.f('uq_users_email')),
 33      sa.UniqueConstraint('username', name=op.f('uq_users_username'))
 34      )
 35      op.create_table('wallets',
 36      sa.Column('id', sa.Integer(), nullable=False),
 37      sa.Column('name', sa.String(length=50), nullable=False),
 38      sa.Column('description', sa.String(length=200), nullable=False),
 39      sa.Column('archived', sa.Boolean(), nullable=False),
 40      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 41      sa.PrimaryKeyConstraint('id', name=op.f('pk_wallets'))
 42      )
 43      op.create_table('activity',
 44      sa.Column('id', sa.Integer(), nullable=False),
 45      sa.Column('wallet_id', sa.Integer(), nullable=False),
 46      sa.Column('actor_id', sa.Integer(), nullable=True),
 47      sa.Column('action', sa.String(length=40), nullable=False),
 48      sa.Column('entity_type', sa.String(length=20), nullable=False),
 49      sa.Column('entity_id', sa.Integer(), nullable=True),
 50      sa.Column('summary', sa.String(length=300), nullable=False),
 51      sa.Column('changes', sa.JSON(), nullable=False),
 52      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 53      sa.ForeignKeyConstraint(['actor_id'], ['users.id'], name=op.f('fk_activity_actor_id_users')),
 54      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_activity_wallet_id_wallets')),
 55      sa.PrimaryKeyConstraint('id', name=op.f('pk_activity'))
 56      )
 57      op.create_index(op.f('ix_activity_wallet_id'), 'activity', ['wallet_id'], unique=False)
 58      op.create_table('categories',
 59      sa.Column('id', sa.Integer(), nullable=False),
 60      sa.Column('wallet_id', sa.Integer(), nullable=False),
 61      sa.Column('name', sa.String(length=30), nullable=False),
 62      sa.Column('hidden', sa.Boolean(), nullable=False),
 63      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 64      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_categories_wallet_id_wallets')),
 65      sa.PrimaryKeyConstraint('id', name=op.f('pk_categories')),
 66      sa.UniqueConstraint('wallet_id', 'name', name=op.f('uq_categories_wallet_id'))
 67      )
 68      op.create_table('import_jobs',
 69      sa.Column('id', sa.Integer(), nullable=False),
 70      sa.Column('wallet_id', sa.Integer(), nullable=False),
 71      sa.Column('uploaded_by_id', sa.Integer(), nullable=False),
 72      sa.Column('filename', sa.String(length=200), nullable=False),
 73      sa.Column('content', sa.LargeBinary(), nullable=False),
 74      sa.Column('status', sa.String(length=10), nullable=False),
 75      sa.Column('total_rows', sa.Integer(), nullable=False),
 76      sa.Column('added', sa.Integer(), nullable=False),
 77      sa.Column('skipped', sa.Integer(), nullable=False),
 78      sa.Column('problems', sa.JSON(), nullable=False),
 79      sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
 80      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 81      sa.ForeignKeyConstraint(['uploaded_by_id'], ['users.id'], name=op.f('fk_import_jobs_uploaded_by_id_users')),
 82      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_import_jobs_wallet_id_wallets')),
 83      sa.PrimaryKeyConstraint('id', name=op.f('pk_import_jobs'))
 84      )
 85      op.create_index(op.f('ix_import_jobs_wallet_id'), 'import_jobs', ['wallet_id'], unique=False)
 86      op.create_table('invites',
 87      sa.Column('id', sa.Integer(), nullable=False),
 88      sa.Column('wallet_id', sa.Integer(), nullable=False),
 89      sa.Column('user_id', sa.Integer(), nullable=False),
 90      sa.Column('invited_by_id', sa.Integer(), nullable=False),
 91      sa.Column('role', sa.String(length=10), nullable=False),
 92      sa.Column('status', sa.String(length=10), nullable=False),
 93      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
 94      sa.ForeignKeyConstraint(['invited_by_id'], ['users.id'], name=op.f('fk_invites_invited_by_id_users')),
 95      sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_invites_user_id_users')),
 96      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_invites_wallet_id_wallets')),
 97      sa.PrimaryKeyConstraint('id', name=op.f('pk_invites'))
 98      )
 99      op.create_table('memberships',
100      sa.Column('id', sa.Integer(), nullable=False),
101      sa.Column('wallet_id', sa.Integer(), nullable=False),
102      sa.Column('user_id', sa.Integer(), nullable=False),
103      sa.Column('role', sa.String(length=10), nullable=False),
104      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
105      sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_memberships_user_id_users')),
106      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_memberships_wallet_id_wallets')),
107      sa.PrimaryKeyConstraint('id', name=op.f('pk_memberships')),
108      sa.UniqueConstraint('wallet_id', 'user_id', name=op.f('uq_memberships_wallet_id'))
109      )
110      op.create_table('notifications',
111      sa.Column('id', sa.Integer(), nullable=False),
112      sa.Column('user_id', sa.Integer(), nullable=False),
113      sa.Column('wallet_id', sa.Integer(), nullable=True),
114      sa.Column('kind', sa.String(length=30), nullable=False),
115      sa.Column('message', sa.String(length=300), nullable=False),
116      sa.Column('link', sa.String(length=200), nullable=False),
117      sa.Column('read', sa.Boolean(), nullable=False),
118      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
119      sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_notifications_user_id_users')),
120      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_notifications_wallet_id_wallets')),
121      sa.PrimaryKeyConstraint('id', name=op.f('pk_notifications'))
122      )
123      op.create_index(op.f('ix_notifications_user_id'), 'notifications', ['user_id'], unique=False)
124      op.create_table('settlements',
125      sa.Column('id', sa.Integer(), nullable=False),
126      sa.Column('wallet_id', sa.Integer(), nullable=False),
127      sa.Column('from_user_id', sa.Integer(), nullable=False),
128      sa.Column('to_user_id', sa.Integer(), nullable=False),
129      sa.Column('amount_paise', sa.BigInteger(), nullable=False),
130      sa.Column('settled_on', sa.Date(), nullable=False),
131      sa.Column('note', sa.String(length=100), nullable=False),
132      sa.Column('created_by_id', sa.Integer(), nullable=False),
133      sa.Column('deleted', sa.Boolean(), nullable=False),
134      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
135      sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], name=op.f('fk_settlements_created_by_id_users')),
136      sa.ForeignKeyConstraint(['from_user_id'], ['users.id'], name=op.f('fk_settlements_from_user_id_users')),
137      sa.ForeignKeyConstraint(['to_user_id'], ['users.id'], name=op.f('fk_settlements_to_user_id_users')),
138      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_settlements_wallet_id_wallets')),
139      sa.PrimaryKeyConstraint('id', name=op.f('pk_settlements'))
140      )
141      op.create_index(op.f('ix_settlements_wallet_id'), 'settlements', ['wallet_id'], unique=False)
142      op.create_table('budget_alerts',
143      sa.Column('id', sa.Integer(), nullable=False),
144      sa.Column('wallet_id', sa.Integer(), nullable=False),
145      sa.Column('category_id', sa.Integer(), nullable=False),
146      sa.Column('month', sa.String(length=7), nullable=False),
147      sa.Column('level', sa.Integer(), nullable=False),
148      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
149      sa.ForeignKeyConstraint(['category_id'], ['categories.id'], name=op.f('fk_budget_alerts_category_id_categories')),
150      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_budget_alerts_wallet_id_wallets')),
151      sa.PrimaryKeyConstraint('id', name=op.f('pk_budget_alerts')),
152      sa.UniqueConstraint('wallet_id', 'category_id', 'month', 'level', name=op.f('uq_budget_alerts_wallet_id'))
153      )
154      op.create_table('budgets',
155      sa.Column('id', sa.Integer(), nullable=False),
156      sa.Column('wallet_id', sa.Integer(), nullable=False),
157      sa.Column('category_id', sa.Integer(), nullable=False),
158      sa.Column('limit_paise', sa.BigInteger(), nullable=False),
159      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
160      sa.ForeignKeyConstraint(['category_id'], ['categories.id'], name=op.f('fk_budgets_category_id_categories')),
161      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_budgets_wallet_id_wallets')),
162      sa.PrimaryKeyConstraint('id', name=op.f('pk_budgets')),
163      sa.UniqueConstraint('wallet_id', 'category_id', name=op.f('uq_budgets_wallet_id'))
164      )
165      op.create_table('recurring_bills',
166      sa.Column('id', sa.Integer(), nullable=False),
167      sa.Column('wallet_id', sa.Integer(), nullable=False),
168      sa.Column('description', sa.String(length=100), nullable=False),
169      sa.Column('amount_paise', sa.BigInteger(), nullable=False),
170      sa.Column('category_id', sa.Integer(), nullable=False),
171      sa.Column('paid_by_id', sa.Integer(), nullable=False),
172      sa.Column('split_type', sa.String(length=10), nullable=False),
173      sa.Column('split', sa.JSON(), nullable=False),
174      sa.Column('frequency', sa.String(length=10), nullable=False),
175      sa.Column('day', sa.Integer(), nullable=False),
176      sa.Column('next_due_date', sa.Date(), nullable=False),
177      sa.Column('status', sa.String(length=10), nullable=False),
178      sa.Column('created_by_id', sa.Integer(), nullable=False),
179      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
180      sa.ForeignKeyConstraint(['category_id'], ['categories.id'], name=op.f('fk_recurring_bills_category_id_categories')),
181      sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], name=op.f('fk_recurring_bills_created_by_id_users')),
182      sa.ForeignKeyConstraint(['paid_by_id'], ['users.id'], name=op.f('fk_recurring_bills_paid_by_id_users')),
183      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_recurring_bills_wallet_id_wallets')),
184      sa.PrimaryKeyConstraint('id', name=op.f('pk_recurring_bills'))
185      )
186      op.create_index(op.f('ix_recurring_bills_wallet_id'), 'recurring_bills', ['wallet_id'], unique=False)
187      op.create_table('expenses',
188      sa.Column('id', sa.Integer(), nullable=False),
189      sa.Column('wallet_id', sa.Integer(), nullable=False),
190      sa.Column('description', sa.String(length=100), nullable=False),
191      sa.Column('amount_paise', sa.BigInteger(), nullable=False),
192      sa.Column('expense_date', sa.Date(), nullable=False),
193      sa.Column('category_id', sa.Integer(), nullable=False),
194      sa.Column('paid_by_id', sa.Integer(), nullable=False),
195      sa.Column('split_type', sa.String(length=10), nullable=False),
196      sa.Column('created_by_id', sa.Integer(), nullable=True),
197      sa.Column('recurring_bill_id', sa.Integer(), nullable=True),
198      sa.Column('occurrence_date', sa.Date(), nullable=True),
199      sa.Column('import_id', sa.Integer(), nullable=True),
200      sa.Column('deleted', sa.Boolean(), nullable=False),
201      sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
202      sa.Column('version', sa.Integer(), nullable=False),
203      sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
204      sa.ForeignKeyConstraint(['category_id'], ['categories.id'], name=op.f('fk_expenses_category_id_categories')),
205      sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], name=op.f('fk_expenses_created_by_id_users')),
206      sa.ForeignKeyConstraint(['import_id'], ['import_jobs.id'], name=op.f('fk_expenses_import_id_import_jobs')),
207      sa.ForeignKeyConstraint(['paid_by_id'], ['users.id'], name=op.f('fk_expenses_paid_by_id_users')),
208      sa.ForeignKeyConstraint(['recurring_bill_id'], ['recurring_bills.id'], name=op.f('fk_expenses_recurring_bill_id_recurring_bills')),
209      sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], name=op.f('fk_expenses_wallet_id_wallets')),
210      sa.PrimaryKeyConstraint('id', name=op.f('pk_expenses')),
211      sa.UniqueConstraint('recurring_bill_id', 'occurrence_date', name=op.f('uq_expenses_recurring_bill_id'))
212      )
213      op.create_index(op.f('ix_expenses_expense_date'), 'expenses', ['expense_date'], unique=False)
214      op.create_index(op.f('ix_expenses_wallet_id'), 'expenses', ['wallet_id'], unique=False)
215      op.create_table('expense_shares',
216      sa.Column('id', sa.Integer(), nullable=False),
217      sa.Column('expense_id', sa.Integer(), nullable=False),
218      sa.Column('user_id', sa.Integer(), nullable=False),
219      sa.Column('value', sa.BigInteger(), nullable=False),
220      sa.Column('share_paise', sa.BigInteger(), nullable=False),
221      sa.ForeignKeyConstraint(['expense_id'], ['expenses.id'], name=op.f('fk_expense_shares_expense_id_expenses'), ondelete='CASCADE'),
222      sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_expense_shares_user_id_users')),
223      sa.PrimaryKeyConstraint('id', name=op.f('pk_expense_shares'))
224      )
225      op.create_index(op.f('ix_expense_shares_expense_id'), 'expense_shares', ['expense_id'], unique=False)
226      # ### end Alembic commands ###
227  
228  
229  def downgrade() -> None:
230      """Downgrade schema."""
231      # ### commands auto generated by Alembic - please adjust! ###
232      op.drop_index(op.f('ix_expense_shares_expense_id'), table_name='expense_shares')
233      op.drop_table('expense_shares')
234      op.drop_index(op.f('ix_expenses_wallet_id'), table_name='expenses')
235      op.drop_index(op.f('ix_expenses_expense_date'), table_name='expenses')
236      op.drop_table('expenses')
237      op.drop_index(op.f('ix_recurring_bills_wallet_id'), table_name='recurring_bills')
238      op.drop_table('recurring_bills')
239      op.drop_table('budgets')
240      op.drop_table('budget_alerts')
241      op.drop_index(op.f('ix_settlements_wallet_id'), table_name='settlements')
242      op.drop_table('settlements')
243      op.drop_index(op.f('ix_notifications_user_id'), table_name='notifications')
244      op.drop_table('notifications')
245      op.drop_table('memberships')
246      op.drop_table('invites')
247      op.drop_index(op.f('ix_import_jobs_wallet_id'), table_name='import_jobs')
248      op.drop_table('import_jobs')
249      op.drop_table('categories')
250      op.drop_index(op.f('ix_activity_wallet_id'), table_name='activity')
251      op.drop_table('activity')
252      op.drop_table('wallets')
253      op.drop_table('users')
254      # ### end Alembic commands ###
```

**What each line does:**

- Lines 1–7 — the docstring, filled in from the template: the message `create tables`, the revision id `eae4d3bc05ef`, `Revises:` empty (nothing came before), and when it was made.
- Line 8 — `Sequence` and `Union`, for the type hints.
- Line 10 — `op`, the migration commands.
- Line 11 — `sa` (SQLAlchemy), which describes columns.
- Line 14 — a comment marking the identifiers below.
- Line 15 — `revision`: this step's id.
- Line 16 — `down_revision = None`: this is the **first** step; there is nothing before it. A second migration would put `'eae4d3bc05ef'` here.
- Line 17 — `branch_labels`: not used.
- Line 18 — `depends_on`: not used.
- Lines 21–22 — `upgrade` and its docstring.
- Line 23 — a comment from Alembic's autogenerate: "please adjust": a generated migration is a draft to check, not something to run blind.
- Line 24 — `op.create_table('users', ...)`: the first table. In SQL the real output starts `CREATE TABLE users (`.
- Lines 25–30 — the six columns. `sa.Column('id', sa.Integer(), nullable=False)` means a whole-number column that must not be empty; in PostgreSQL the primary key becomes `id SERIAL NOT NULL` (a number that counts up by itself). `String(length=30)` is `VARCHAR(30)`. `created_at` is `TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL`: the database fills in the current time when a row is inserted (`server_default`).
- Lines 31–34 — the constraints: the primary key `pk_users`, and two **unique** constraints, `uq_users_email` and `uq_users_username`, so two people cannot have the same email or username. `op.f(...)` marks a name that is already final, so Alembic does not apply its naming rule a second time.
- Line 35 — the `wallets` table.
- Lines 36–40 — its columns: name (50), description (200), `archived` (true/false) and `created_at`. Booleans have no database default here: the model supplies `False` when it creates a row.
- Lines 41–42 — the primary key.
- Line 43 — `activity`, the history table.
- Lines 44–52 — columns: the wallet and the **actor** (`nullable=True`: empty for changes made by the app itself), the action code, the kind of thing, its id (also optional), the summary sentence, `changes` as `JSON` (a flexible field for the old and new values) and `created_at`.
- Lines 53–56 — two foreign keys, to `users.id` and `wallets.id` (a **foreign key** makes the database refuse an actor or wallet that does not exist), and the primary key.
- Line 57 — an **index** on `wallet_id`, so listing one wallet's history does not read the whole table.
- Line 58 — `categories`.
- Lines 59–63 — columns, including `hidden`.
- Lines 64–67 — the foreign key to `wallets`, the primary key, and a unique pair of `(wallet_id, name)`: the same category name cannot appear twice in one wallet. Alembic's naming rule names it after only the first column, `uq_categories_wallet_id`, though it covers both.
- Line 68 — `import_jobs`, the uploaded statements.
- Lines 69–80 — columns, including `content` as `LargeBinary` (the file's raw bytes, kept so the background task can read it later), the counts, `problems` as JSON and `finished_at` (empty until the job ends).
- Lines 81–84 — foreign keys to the uploader and the wallet, and the primary key.
- Line 85 — an index on `wallet_id`.
- Line 86 — `invites`.
- Lines 87–93 — columns: the wallet, the invited person, who invited them, the role and the status.
- Lines 94–98 — three foreign keys (two of them to `users`, for the invitee and the inviter) and the primary key.
- Line 99 — `memberships`.
- Lines 100–104 — columns: wallet, user, role.
- Lines 105–109 — foreign keys, the primary key and a unique pair `(wallet_id, user_id)`: a person can be in a wallet **once**.
- Line 110 — `notifications`.
- Lines 111–118 — columns, including `read` and an optional `wallet_id`.
- Lines 119–122 — foreign keys and the primary key.
- Line 123 — an index on `user_id`: the bell asks for one person's notifications.
- Line 124 — `settlements`.
- Lines 125–134 — columns. Money is `BigInteger` (`BIGINT`), because paise amounts can exceed what a 32-bit integer holds. `settled_on` is a `Date`; `deleted` is the soft-delete flag.
- Lines 135–140 — four foreign keys (the wallet, both people and the creator) and the primary key.
- Line 141 — an index on `wallet_id`.
- Line 142 — `budget_alerts`.
- Lines 143–148 — columns: wallet, category, the month as text (`2027-01`) and the level (80 or 100).
- Lines 149–153 — foreign keys and a unique constraint over **four** columns, `(wallet_id, category_id, month, level)`. This is the key that lets `INSERT ... ON CONFLICT DO NOTHING` make sure each alert is saved once.
- Line 154 — `budgets`.
- Lines 155–159 — columns, with the limit as `BIGINT`.
- Lines 160–164 — foreign keys, the primary key and a unique pair `(wallet_id, category_id)`: one budget per category.
- Line 165 — `recurring_bills`.
- Lines 166–179 — columns: the template (description, amount, category, payer, split type), `split` as JSON, the schedule (`frequency`, `day`), `next_due_date`, `status` and the creator.
- Lines 180–185 — four foreign keys and the primary key.
- Line 186 — an index on `wallet_id`.
- Line 187 — `expenses`, the biggest table.
- Lines 188–203 — columns. Several are **optional** (`nullable=True`): `created_by_id` (empty for recurring and imported expenses), `recurring_bill_id` and `occurrence_date` (set only for expenses made by a recurring bill) and `import_id` (set only for imported ones). `version` is the number used for optimistic locking, and `updated_at` has a database default of `now()`.
- Lines 204–212 — six foreign keys (category, creator, import job, payer, recurring bill and wallet), the primary key, and a unique pair `(recurring_bill_id, occurrence_date)`: a bill can add only one expense per due date, enforced by the database. For ordinary expenses both columns are empty, and PostgreSQL treats empty values as different from each other, so they never clash.
- Lines 213–214 — two indexes: `expense_date` (for date filters and month totals) and `wallet_id` (every query starts with one wallet).
- Line 215 — `expense_shares`, one row per person per expense.
- Lines 216–220 — columns: the expense, the person, `value` (what was typed) and `share_paise` (what was worked out), both `BIGINT`.
- Lines 221–224 — the foreign key to `expenses` has `ondelete='CASCADE'`: if an expense row were ever deleted, its shares go with it (the app only soft-deletes, so this is a safety net). The foreign key to `users` and the primary key follow.
- Line 225 — an index on `expense_id`, because every expense is loaded together with its shares.
- Line 226 — a closing comment from Alembic.
- Lines 229–230 — `downgrade` and its docstring.
- Line 231 — a comment from Alembic.
- Lines 232–233 — drops the index and the table `expense_shares` **first**, because it points at `expenses`. Real output: `DROP INDEX ix_expense_shares_expense_id;` then `DROP TABLE expense_shares;`.
- Lines 234–236 — then `expenses` and its two indexes.
- Lines 237–238 — `recurring_bills` and its index.
- Lines 239–240 — `budgets` and `budget_alerts`.
- Lines 241–242 — `settlements` and its index.
- Lines 243–244 — `notifications` and its index.
- Lines 245–246 — `memberships` and `invites`.
- Lines 247–248 — `import_jobs` and its index.
- Line 249 — `categories`.
- Lines 250–251 — `activity` and its index.
- Lines 252–253 — `wallets` and `users` last, because everything pointed at them. Real output ends with `DELETE FROM alembic_version WHERE alembic_version.version_num = 'eae4d3bc05ef'` and `COMMIT`.
- Line 254 — a closing comment from Alembic.

**Who uses this file:** nothing imports it; it is started or read directly (the `alembic upgrade head` command finds it through `script_location` in `alembic.ini`; the tests run it too).

### Connecting back

[Doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md) explained migrations. Every table here is a class in `app/models` (part 2); doc 2 [section 4](02%20architecture.md#4-the-data-tables-and-how-they-connect) draws how they connect. The real SQL for each table is shown below, produced with `alembic upgrade head --sql`; the end of that output is `INSERT INTO alembic_version (version_num) VALUES ('eae4d3bc05ef')` followed by `COMMIT`.

---
