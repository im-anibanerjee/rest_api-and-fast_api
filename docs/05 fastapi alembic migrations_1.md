# 05 — Alembic Migrations, part 1 of 2: what Alembic is, and setting it up (FastAPI)

This doc is split into two files so each one stays easy to read. **This part (1 of 2)** covers where Alembic fits next to FastAPI and SQLAlchemy, the problem `create_all` doesn't solve, and setting Alembic up — including every follow-up question asked along the way. **Part 2**, `05 fastapi alembic migrations_2.md`, covers generating and applying real migrations, a schema change with real data, the rename gotcha, what changes in `app/main.py`, and the interview and practice questions for the whole of doc 05.

This is doc 5, picking up right after doc 04 wired a real PostgreSQL database in behind the Accounts API. Doc 04's `app/main.py` created the `accounts` table with one line in its `lifespan` function: `await conn.run_sync(Base.metadata.create_all)`. That line quietly has a serious limitation, one that only shows up the moment your schema needs to *change* after it already has real data in it — which is every real app, eventually. This doc is about Alembic, the tool SQLAlchemy's own ecosystem uses to solve exactly that problem, and the one genuinely dangerous habit it's easy to fall into if you trust it blindly.

Everything below was run for real, against a real PostgreSQL database, using Alembic's actual command-line tool — every migration shown was actually generated, actually applied, and actually reversed, with the real table structure and real row data checked directly in `psql` before and after each step.

---

## Before anything else: where Alembic fits next to FastAPI and SQLAlchemy

A common misunderstanding to clear up first: `create_all` (doc 04) does **not** create a fresh database every time. It only creates tables that are missing, and it never changes a table that already exists (doc 04's second-start log shows the first part, and [section 1](#1-the-problem-create_all-doesnt-solve) below proves the second). That second part is exactly why Alembic is needed.

Everything below was run for real on a copy of this Accounts app, against a real PostgreSQL database. It was a separate, fresh run from the one in sections [3](05%20fastapi%20alembic%20migrations_2.md#3-generating-and-applying-the-first-real-migration)–[4](05%20fastapi%20alembic%20migrations_2.md#4-a-real-schema-change-adding-a-column-with-existing-data-already-in-the-table) (in part 2), so its revision IDs (`d345b25d84fc`, `bcffdaf47eb1`) are different from theirs — Alembic makes new random IDs on every run.

### Simple version

This project has two separate programs that both touch the same database:

1. **The app** (FastAPI + SQLAlchemy). It runs all the time and reads and writes *rows*, like "add Ravi's account" or "list all accounts".
2. **Alembic**. It's a command you type in the terminal only when the *shape* of a table changes, like "add an `account_type` column".

Alembic is **not part of FastAPI**, and **not part of SQLAlchemy** either. It's its own separate package (`pip install alembic`), built on top of SQLAlchemy. FastAPI doesn't know Alembic exists. Not a single line of `app/main.py` or any other app file mentions Alembic.

You also don't write SQL by hand for Alembic. You change your model class in `models.py`, run one command, and Alembic writes a small Python file describing the change. A second command runs that file against the database, and Alembic turns it into the real SQL.

![Two separate programs and one database: the app (FastAPI + SQLAlchemy, in app/main.py, app/models.py and app/dependencies.py) runs all the time, never mentions Alembic, and reads and writes rows with INSERT / SELECT / UPDATE; Alembic (a separate package, in alembic.ini, alembic/env.py and alembic/versions/) runs only when you type an alembic command, holds upgrade()/downgrade() migrations, reads the app's models and database URL through env.py, and changes table shapes with CREATE TABLE / ALTER TABLE; both connect to the same PostgreSQL database, which holds the accounts table plus Alembic's alembic_version table recording which migration is applied](../diagrams/doc05_where_alembic_fits.png)

### Real-life example

Think of a shop and a building contractor.

- **The shop staff (the app)** serve customers all day: they put things on shelves and take them off. They never knock down walls.
- **The contractor (Alembic)** comes in only when the building needs to change, for example "add a new room". The contractor keeps a logbook of every change ever made. That logbook is the `alembic/versions/` folder, plus a small table inside the database that says "the building is up to change number X". Each change has instructions both to *build it* (`upgrade`) and to *undo it* (`downgrade`).
- **`create_all` (doc 04)** is like a contractor with one rule: "if there's no building, build one". Once the building exists, they do nothing, even if the blueprint now has a new room on it.

### Real-world use case

At work (FastAPI + PostgreSQL + SQLAlchemy + Alembic), the database already has real customer rows in it. You can't throw the table away and recreate it just to add one column. Alembic adds the column to the live table and keeps every existing row. The migration files are committed to git with your code, so every teammate and every server can bring its database to exactly the same shape by running `alembic upgrade head`.

### Technical deep dive — this app, step by step, proven for real

**1. Three separate packages.** Here is what each package lists as its requirements (`pip show`):

```
fastapi     Requires: annotated-doc, anyio, opentelemetry-api, pydantic, starlette, typing-extensions, typing-inspection
SQLAlchemy  Requires: typing-extensions
alembic     Requires: Mako, SQLAlchemy, typing-extensions
```

- FastAPI doesn't need SQLAlchemy or Alembic.
- SQLAlchemy doesn't need Alembic.
- Alembic needs SQLAlchemy, because it uses SQLAlchemy to talk to the database and to read your models.

**2. Where the Alembic code lives.** This is the same app as doc 04: `models.py` with `Account`, `dependencies.py` with `DATABASE_URL`, and `main.py` with the routes. Running `alembic init -t async alembic` once adds these next to `app/`:

```
alembic.ini                 <- alembic's settings file
alembic/
    env.py                  <- tells alembic where your models and database are
    script.py.mako          <- template alembic uses to write new migration files
    versions/               <- empty for now; every migration file goes here
app/
    main.py, models.py, dependencies.py   <- the app, unchanged
```

You edit `env.py` once, with the same two lines [section 2](#2-setting-alembic-up-against-this-app) explains in detail:

```python
from app.models import Base
from app.dependencies import DATABASE_URL

target_metadata = Base.metadata
config.set_main_option("sqlalchemy.url", DATABASE_URL)
```

That's the only place where Alembic and your app meet: Alembic *reads* your models and your database address. Nothing goes the other way.

**3. First migration: Alembic writes the code for you.** `alembic revision --autogenerate -m "create accounts table"` was run. Alembic compared `Base.metadata` (the models) with the real database, found no `accounts` table, and wrote this file into `alembic/versions/`:

```python
revision: str = 'd345b25d84fc'
down_revision: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table('accounts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('holder', sa.String(length=50), nullable=False),
    sa.Column('balance', sa.Float(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    op.drop_table('accounts')
```

This is what "Alembic code" looks like: Python functions using `op.something(...)` (`op` comes from `from alembic import op`). Nothing has touched the database yet. At this point only Alembic's own bookkeeping table `alembic_version` exists there; there's no `accounts` table.

**4. How the SQL gets written: you can see it before it runs.** Adding `--sql` prints the SQL instead of running it. Here's `alembic upgrade head --sql`:

```
CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL,
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> d345b25d84fc

CREATE TABLE accounts (
    id SERIAL NOT NULL,
    holder VARCHAR(50) NOT NULL,
    balance FLOAT NOT NULL,
    PRIMARY KEY (id)
);

INSERT INTO alembic_version (version_num) VALUES ('d345b25d84fc') RETURNING alembic_version.version_num;
```

So `op.create_table(...)` became a real `CREATE TABLE`. Alembic writes the SQL for whichever database you're using; that's why it says `SERIAL` here for PostgreSQL. It also creates its logbook table and records the migration's ID in it.

**5. Running it.** Then `alembic upgrade head` was run for real:

```
Running upgrade  -> d345b25d84fc, create accounts table
```

`\d accounts` in `psql` now shows `id`, `holder` and `balance`, and `alembic_version` holds `d345b25d84fc`.

**6. The app just uses the table.** The app doesn't run anything Alembic-related; it reads and writes rows:

```
POST {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
GET  [{'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}]
```

**7. Changing the shape, with a real row already in the table.** One line was added to `models.py`:

```python
account_type: Mapped[str] = mapped_column(String(20), server_default="savings")
```

Then `alembic revision --autogenerate -m "add account_type to accounts"` was run. Alembic found only the difference (`Detected added column 'accounts.account_type'`) and wrote:

```python
revision: str = 'bcffdaf47eb1'
down_revision: Union[str, Sequence[str], None] = 'd345b25d84fc'

def upgrade() -> None:
    op.add_column('accounts', sa.Column('account_type', sa.String(length=20), server_default='savings', nullable=False))

def downgrade() -> None:
    op.drop_column('accounts', 'account_type')
```

The SQL for just this step (`alembic upgrade d345b25d84fc:head --sql`) is:

```
ALTER TABLE accounts ADD COLUMN account_type VARCHAR(20) DEFAULT 'savings' NOT NULL;

UPDATE alembic_version SET version_num='bcffdaf47eb1' WHERE alembic_version.version_num = 'd345b25d84fc';
```

So **this is the `ALTER` command.** Nobody typed it; Alembic generated it from `op.add_column(...)`. After `alembic upgrade head`, the existing row is still there and has the new column:

```
 id |   holder   | balance | account_type
----+------------+---------+--------------
  1 | Ravi Kumar |    5000 | savings
```

The undo direction is also generated. The SQL behind `downgrade()` is `ALTER TABLE accounts DROP COLUMN account_type;`. `alembic history` prints the chain:

```
d345b25d84fc -> bcffdaf47eb1 (head), add account_type to accounts
<base> -> d345b25d84fc, create accounts table
```

**8. When you do want to write SQL yourself.** Some changes can't be worked out from the models, such as fixing up existing data. For those you make an empty migration with `alembic revision -m "..."` (no `--autogenerate`) and write the SQL inside `op.execute(...)`. One was tried, and its SQL printed without applying it:

```python
def upgrade() -> None:
    op.execute("UPDATE accounts SET holder = UPPER(holder)")
```

```
UPDATE accounts SET holder = UPPER(holder);
```

**9. Who does what, and when.**

| | The app (FastAPI + SQLAlchemy) | Alembic |
|---|---|---|
| Lives in | `app/` | `alembic.ini`, `alembic/env.py`, `alembic/versions/` |
| Runs | all the time (`uvicorn`) | only when you type `alembic ...` in a terminal |
| Its job | read and write rows (`INSERT`, `SELECT`, `UPDATE`) | change table shapes (`CREATE TABLE`, `ALTER TABLE`, `DROP COLUMN`) |
| You write | routes, models | nothing at first: autogenerate writes `upgrade()`/`downgrade()`, and you read them and fix them if needed |

That's also why [section 6](05%20fastapi%20alembic%20migrations_2.md#6-what-changed-in-appmainpy) (in part 2) removes `create_all` from `main.py`'s `lifespan`: once Alembic owns the table shapes, the app shouldn't also be creating tables.

### Connecting back

`upgrade` and `downgrade` are two different things that share a name:

- **Functions** you see inside each migration file (`def upgrade()`, `def downgrade()`).
- **Commands** you type (`alembic upgrade head`, `alembic downgrade -1`), which call those functions in the right order by following the `down_revision` chain.

The day-to-day workflow is three steps:

1. Change `models.py`.
2. Run `alembic revision --autogenerate -m "..."` and read the file it wrote.
3. Run `alembic upgrade head`.

The FastAPI code never changes because of Alembic. It just finds the table already in the right shape.

---

## 1. The problem `create_all` doesn't solve

### Simple version
`Base.metadata.create_all(...)` (from doc 04) does exactly one thing: for every table your models describe, if a table with that name doesn't exist yet in the database, create it. That's genuinely all it does. It was never designed to look at a table that *already exists* and figure out how to change it to match your updated model — it just checks "does a table with this name exist?" and does nothing at all if the answer is yes, even if every column inside it is now completely different from what your model says it should be.

### Real-life example
Imagine `create_all` as a contractor whose only instruction is "if there's no house on this plot of land, build one exactly to this blueprint." The first time, there's no house, so they build it. Now imagine you hand them a *revised* blueprint with an extra room added — and send them back to the same plot. They walk up, see a house is already standing there, and leave, because their one instruction was "build it if it's missing," not "make the existing one match the new blueprint." The extra room never gets built, and they never even mention that anything was skipped.

### Real-world use case
This is fine on day one of a project, when there's no data yet and recreating the database from scratch costs nothing. It stops being fine the moment real accounts, real transactions, and real balances exist — you can't just drop the whole database and let `create_all` rebuild it from an updated model every time you need to add a column, because that would delete every real row along with it.

### Technical deep dive — proven for real
This was tested directly, not just described. A tiny database was created with one model (`Account` with just `id` and `holder`), and `create_all` was run against it — the table appeared, exactly as expected. Then, *without touching the database at all*, the model was changed to add a `balance` column, and `create_all` was run a **second time**, against the same existing table:

```
--- schema after SECOND create_all, with 'balance' added to the model ---
                                   Table "public.accounts"
 Column |         Type          | Collation | Nullable |               Default
--------+-----------------------+-----------+----------+--------------------------------------
 id     | integer               |           | not null | nextval('accounts_id_seq'::regclass)
 holder | character varying(50) |           | not null |
```

No `balance` column. No error. No warning. Nothing printed to say anything was skipped. `create_all` saw a table named `accounts` already existed, and silently did nothing else — even though the Python model it was handed very clearly now had an extra column. This is the real, provable reason `create_all` can't be your ongoing schema-change strategy: it has no concept of "alter," only "create if missing."

### Connecting back
`create_all` is a fine *first-time* convenience — which is exactly how doc 04 used it, to stand the very first version of the schema up with zero ceremony. The instant a schema needs to evolve after real data exists, something else has to take over: a tool that can look at "here's what the database currently looks like" and "here's what the models now say it should look like," and generate the actual `ALTER TABLE` statements to get from one to the other, in order, reversibly. That tool is Alembic.

---

## 2. Setting Alembic up against this app

### Simple version
Alembic works with a folder of small, numbered Python files called **migrations** — each one describes exactly one schema change, in two directions: `upgrade()` (apply this change) and `downgrade()` (undo it). Alembic also keeps a one-row table inside your actual database (`alembic_version`) recording exactly which migration was applied most recently, so it always knows what state the real database is in and which migrations still need to run.

### Real-life example
Think of it like a git history, but for your database's shape instead of your code. Each migration is one commit — a specific, named, reversible change — and `alembic_version` is like a single "you are here" bookmark showing which commit the actual database has been brought up to. `alembic upgrade head` is "fast-forward to the latest commit"; `alembic downgrade -1` is "go back one commit." Nothing is ever guessed — Alembic always checks that bookmark first.

### Real-world use case
This is precisely the Alembic setup from the NPR Intelligence Suite work in `work_notes` — a real FastAPI + PostgreSQL + SQLAlchemy app, with schema changes tracked as versioned migrations instead of ever hand-editing the database or dropping and recreating it.

### Technical deep dive
Alembic was set up against this exact app with `alembic init -t async alembic` (the `-t async` template matters — it generates an `env.py` already wired for an async engine, matching doc 04's `create_async_engine`, instead of the default synchronous template). Two real edits were needed in the generated `alembic/env.py` to connect it to this app specifically:

```python
# add your model's MetaData object here for 'autogenerate' support
from app.models import Base
from app.dependencies import DATABASE_URL

target_metadata = Base.metadata
config.set_main_option("sqlalchemy.url", DATABASE_URL)
```

What each part does:

- `from app.models import Base` and `from app.dependencies import DATABASE_URL` — bring in the two things from this app that Alembic needs: the models, and the connection string.
- `target_metadata = Base.metadata` — the critical line. It's what lets Alembic later *compare* "what the database currently has" against "what your `Account` model currently says," which is the whole mechanism behind autogenerating a migration at all.
- `config.set_main_option("sqlalchemy.url", DATABASE_URL)` — points Alembic at the exact same database `app/dependencies.py` already connects to, by reusing that one constant instead of duplicating the connection string a second time in `alembic.ini`.

### Connecting back
This setup step only happens once per project. After this, Alembic knows two things permanently: what your models currently say the schema should look like, and how to connect to the real database to check what it currently *actually* looks like — which is exactly the information `create_all` never had access to.

**Follow-up question: "`env.py` tells Alembic where your models and database are — but from doc 04, the models are in `models.py`. So how do we write Alembic in `env.py`, and how is it connecting to the models?"**

### Simple version

The models do live in `app/models.py`, and nowhere else. `env.py` does **not** contain the models. It contains one normal Python import, `from app.models import Base`, which loads the **same** `models.py` file the app uses.

`env.py` is a short Python file that Alembic runs, top to bottom, every time you type an `alembic` command. Its job is to answer two questions for Alembic:

1. "What should the tables look like?" It answers by importing your models.
2. "Which database do I connect to?" It answers by importing `DATABASE_URL`.

### Real-life example

Think of `env.py` as a briefing note pinned up for the contractor:

- "The blueprints are in the drawer marked `models.py`. Go and read them there." The contractor doesn't keep their own copy; they read the latest blueprint every time they come in. So when you change `models.py`, Alembic sees the change straight away.
- "The building's address is written in `dependencies.py`." That's `DATABASE_URL`.

### Real-world use case

At work there's one set of models, used by both the running app and by Alembic. You never write the `accounts` table's columns twice. You change `models.py` once, and both the app and Alembic pick it up, because both import the same file.

### Technical deep dive: what happens when you type `alembic revision --autogenerate`

Every step below was checked for real.

**Step 1: Alembic reads `alembic.ini`.** Two lines matter here:

```
script_location = %(here)s/alembic
prepend_sys_path = .
```

- `script_location` tells Alembic where `env.py` is: the `alembic/` folder next to `alembic.ini`.
- `prepend_sys_path = .` adds your project folder to the places Python looks for imports. That's the only reason `from app.models import ...` works from inside `alembic/env.py`. With that line removed, `alembic current` fails with `ModuleNotFoundError: No module named 'app'`.

**Step 2: Alembic runs `env.py`, and the import runs `models.py`.** When Python runs `from app.models import Base`, it executes `models.py`. Every class that inherits from `Base` (here, `Account`) is added to a list SQLAlchemy keeps on `Base`, called `Base.metadata`. It holds every table and column your models describe. Printed for real, just by importing `app.models`:

```
dict_keys(['accounts'])
   id INTEGER
   holder VARCHAR(50)
   balance FLOAT
   account_type VARCHAR(20)
```

This only includes models that actually get imported. With a `User` model put in a separate file that nothing imports:

```
only app.models imported : ['accounts']
after importing user_model: ['accounts', 'users']
```

So if a model lives in a file nobody imports, Alembic never finds out it exists.

**Step 3: `target_metadata = Base.metadata` hands that list to Alembic.** This is the "blueprint" that autogenerate compares against the real database. The line Alembic generates is `target_metadata = None`. With it left like that, autogenerate refuses to run:

```
FAILED: Can't proceed with --autogenerate option; environment script .../alembic/env.py does not provide a MetaData object or sequence of objects to the context.
```

**Step 4: `config.set_main_option("sqlalchemy.url", DATABASE_URL)` gives Alembic the address.** `alembic.ini` only has a placeholder, `sqlalchemy.url = driver://user:pass@localhost/dbname`. This line replaces it with your real `DATABASE_URL` from `dependencies.py`. Without the line, Alembic tries to use the placeholder:

```
sqlalchemy.exc.NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:driver
```

**Step 5: the rest of `env.py`, which you don't edit, connects and runs.** At the bottom of the generated `env.py`, Alembic's own code builds an engine from that URL and passes your models list along:

```python
connectable = async_engine_from_config(
    config.get_section(config.config_ini_section, {}),
    prefix="sqlalchemy.",
    poolclass=pool.NullPool,
)
async with connectable.connect() as connection:
    await connection.run_sync(do_run_migrations)
```

```python
def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()
```

- `async_engine_from_config(...)` reads the `sqlalchemy.url` you just set.
- `context.configure(connection=..., target_metadata=...)` gives Alembic both the live database connection and your models list. From there, Alembic compares the two, or runs migrations.

With both lines in place, autogenerate on an empty database finds the table:

```
Detected added table 'accounts'
Generating alembic/versions/e50506920b70_create_accounts_table.py ...  done
```

### Connecting back

`env.py` never copies your models. You add two imports to it (`Base` from `models.py`, and `DATABASE_URL` from `dependencies.py`) and two lines that hand them to Alembic. The rest of the file is code Alembic generated and you leave as it is. Every `alembic` command reruns `env.py`, so it always reads the current `models.py`. That's how a change you make there shows up in the next autogenerate.

**Follow-up question: "Can `models.py` have multiple models — multiple tables? What would that look like? Will FastAPI take all these tables and do `create_all` the first time, and then for an alter we use Alembic? Where are Alembic commands run — the terminal, or does the app run them? And `env.py` loads the models, but in doc 04 the routers, `accounts.py` and `transfers.py`, were also loading `models.py` — how does that fit together?"**

### Simple version

- **Many models in one file: yes.** `models.py` can hold as many model classes as you like. Each class is one table. They all inherit from the same `Base`, and that's how SQLAlchemy and Alembic find all of them.
- **`create_all` first, Alembic later: no — pick one.** FastAPI itself never creates tables. In doc 04 it was *our* `lifespan` code calling SQLAlchemy's `create_all`. Once a project uses Alembic, Alembic creates even the very first tables, and `create_all` is removed ([section 6](05%20fastapi%20alembic%20migrations_2.md#6-what-changed-in-appmainpy), in part 2). Mixing the two leaves Alembic's history with no record of how the tables were made, which breaks every new database (proven below).
- **Where Alembic runs: a terminal.** A person types `alembic ...` in a terminal, from the project folder (where `alembic.ini` is). The app never runs these commands. In real deployments, the same command is usually put in a start-up script so it runs automatically just before the app starts — still a terminal command, just typed by a script instead of a person.
- **The routers *and* `env.py` both import `models.py`: yes, for different jobs.** The routers use the model *classes* (`Account`, `Transfer`) to read and write rows. `env.py` uses `Base` to learn the table *shapes*. The app and Alembic are two separate programs, so each one loads `models.py` for itself.

### Real-life example

The blueprint book (`models.py`) can have a page for every room: the accounts room, the users room, the transfers room. Two different people read it:

- **The shop staff (the routers)** read it to know where things go on the shelves — that's reading and writing rows.
- **The contractor (Alembic, through `env.py`)** reads it to know what walls to build — that's table shapes.

Neither copies the book; both read the same one. And you'd never let the shop staff put up walls on day one and then call the contractor for later changes — the contractor's logbook would start at "nothing to do", and the next building built from that logbook would have no rooms at all.

### Real-world use case

A real app has many tables. This series already has three: `accounts` (doc 04), `users` (doc 07) and, below, `transfers` as a table of its own. At work, every table goes through Alembic from the first migration on, and `alembic upgrade head` is typically the first line of the deploy or container start command, followed by starting the server.

### Technical deep dive — all four answers, proven for real

**1. Several models in one `models.py`.** Three models, one file:

```python
from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(100))


class Transfer(Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(primary_key=True)
    from_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    to_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    amount: Mapped[float] = mapped_column(Float)
```

What each part does:

- `class Base(DeclarativeBase): pass` — written once. Every model below inherits from this same `Base`.
- `class Account(Base)`, `class User(Base)`, `class Transfer(Base)` — three classes, so three tables. Each `__tablename__` is that table's real name in the database.
- `unique=True` on `username` — the database refuses two users with the same username.
- `ForeignKey("accounts.id")` — `from_account_id` and `to_account_id` must hold an `id` that really exists in the `accounts` table. This is how two tables are linked.

All three land in the same `Base.metadata`, printed for real:

```
accounts -> ['id', 'holder', 'balance']
users -> ['id', 'username', 'hashed_password']
transfers -> ['id', 'from_account_id', 'to_account_id', 'amount']
```

On an empty database, one `alembic revision --autogenerate -m "create accounts users transfers"` found all three:

```
Detected added table 'accounts'
Detected added table 'users'
Detected added table 'transfers'
Generating alembic/versions/141c5ee9a25c_create_accounts_users_transfers.py ...  done
```

and wrote one migration with all three tables in it:

```python
def upgrade() -> None:
    op.create_table('accounts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('holder', sa.String(length=50), nullable=False),
    sa.Column('balance', sa.Float(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('username', sa.String(length=50), nullable=False),
    sa.Column('hashed_password', sa.String(length=100), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('username')
    )
    op.create_table('transfers',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('from_account_id', sa.Integer(), nullable=False),
    sa.Column('to_account_id', sa.Integer(), nullable=False),
    sa.Column('amount', sa.Float(), nullable=False),
    sa.ForeignKeyConstraint(['from_account_id'], ['accounts.id'], ),
    sa.ForeignKeyConstraint(['to_account_id'], ['accounts.id'], ),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('transfers')
    op.drop_table('users')
    op.drop_table('accounts')
```

The SQL it produces (`alembic upgrade head --sql`), for the `transfers` table:

```
CREATE TABLE transfers (
    id SERIAL NOT NULL,
    from_account_id INTEGER NOT NULL,
    to_account_id INTEGER NOT NULL,
    amount FLOAT NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY(from_account_id) REFERENCES accounts (id),
    FOREIGN KEY(to_account_id) REFERENCES accounts (id)
);
```

Two things to notice:

- The order — `accounts` is created before `transfers`, because `transfers` points at it. `downgrade()` drops them in the reverse order, `transfers` first, for the same reason.
- After `alembic upgrade head`, `\dt` in `psql` lists `accounts`, `users`, `transfers` and `alembic_version`.

Models can also be split across several files instead of one `models.py` — but every one of those files has to be imported somewhere, or (as the previous follow-up showed) `Base.metadata` never hears about it, and neither does Alembic.

**2. `create_all` first, then Alembic: what actually goes wrong.** Step 1 — the app's `create_all` makes all three tables:

```
 public | accounts  | table | postgres
 public | transfers | table | postgres
 public | users     | table | postgres
```

Step 2 — now Alembic is brought in, and the "first" migration is autogenerated. The tables already match the models, so there's nothing to write:

```python
def upgrade() -> None:
    """Upgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    pass
    # ### end Alembic commands ###
```

Step 3 — a teammate (or a new server) builds a brand-new database from the migrations alone, with `alembic upgrade head`:

```
Running upgrade  -> c4db74d1fde9, create tables
```

```
 Schema |      Name       | Type  |  Owner
--------+-----------------+-------+----------
 public | alembic_version | table | postgres
```

The upgrade "worked", but the new database has **no `accounts`, `users` or `transfers` table at all** — because the history says the first step was "do nothing". That's why, in a project that uses Alembic, the very first tables come from the first migration ([section 3](05%20fastapi%20alembic%20migrations_2.md#3-generating-and-applying-the-first-real-migration), in part 2) and `create_all` is taken out of the app ([section 6](05%20fastapi%20alembic%20migrations_2.md#6-what-changed-in-appmainpy), in part 2).

**3. Where Alembic commands run.** In a terminal, from the project folder — on Windows that's PowerShell or the VS Code terminal, with your virtual environment active. Typed by a person, they look like every command in this doc:

```
alembic revision --autogenerate -m "add account_type to accounts"
alembic upgrade head
```

The app never runs them: not one file in `app/` mentions Alembic (checked with a search). On a real server, someone puts the same command into the start-up script, in front of the server command. This exact `start.sh` was run for real against an empty database:

```
alembic upgrade head && uvicorn app.main:app --port 8300
```

```
INFO  [alembic.runtime.migration] Running upgrade  -> 141c5ee9a25c, create accounts users transfers
INFO:     Started server process [489]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8300 (Press CTRL+C to quit)
```

- `alembic upgrade head` runs first and brings the database up to date.
- `&&` means "only if that worked, run the next command".
- `uvicorn ...` then starts the app, which finds every table already in place.

**4. The routers and `env.py` both import `models.py`.** A search across this app, with routers in `app/routers/accounts.py` and `app/routers/transfers.py`, finds three imports:

```
app/routers/accounts.py:6:from app.models import Account
app/routers/transfers.py:6:from app.models import Transfer
alembic/env.py:23:from app.models import Base
```

- `from app.models import Account` in `accounts.py` — the router needs the `Account` class to read and write rows, for example `select(Account)`.
- `from app.models import Transfer` in `transfers.py` — the same, for transfers.
- `from app.models import Base` in `env.py` — Alembic needs `Base.metadata`, the list of every table's shape.

To see who actually loads the file, one line was added to the top of `models.py` that prints a message, with the id of the program running it:

```
=== the app (one program) ===
models.py is being executed (process id 424)
GET /accounts  []
GET /transfers []
=== alembic (another program) ===
models.py is being executed (process id 429)
141c5ee9a25c (head)
```

- In the app, `models.py` ran **once**, even though two routers import it. Python loads a file once per program and hands every importer that same loaded copy (the same rule doc 03 showed for the `accounts` dict).
- `alembic current` loaded it again, with a **different process id** — because it's a completely separate program, started from the terminal.

### Connecting back

One `models.py` can describe every table, and it is the single place both programs read: the app's routers use its classes to handle rows, and Alembic, through `env.py`, uses its `Base` to handle table shapes. Alembic is run from a terminal — by you while developing, or by a start-up script before the server starts — and from the first table onward it, not `create_all`, is what creates and changes the tables.

**Follow-up question: "If Alembic runs from the terminal, then these `def upgrade()` / `def downgrade()` scripts — are they all created by the Alembic command itself, and run by Alembic itself?"**

Yes, with one addition: Alembic writes those files and runs them, but **you read them, and sometimes edit them**, in between. Each point below was checked for real.

### Simple version

The migration files in `alembic/versions/` are made by one Alembic command and run by another:

- **Made:** `alembic revision --autogenerate -m "..."` writes a new file with `def upgrade()` and `def downgrade()` already filled in. `alembic revision -m "..."` (no `--autogenerate`) writes the same file, but both functions only say `pass`, so you write them yourself.
- **Run:** `alembic upgrade head` calls the `upgrade()` functions, and `alembic downgrade -1` calls a `downgrade()` function. You never call them yourself.
- **Your part:** open the file after it's made and read it, because autogenerate can get things wrong. [Section 5](05%20fastapi%20alembic%20migrations_2.md#5-the-real-gotcha-autogenerate-doesnt-understand-rename-and-it-can-go-two-different-ways)'s rename gotcha (in part 2) is exactly that case.

### Real-life example

The contractor writes each change into the logbook: "page 2: add the account_type wall, and here's how to remove it". You read the page and correct it if it's wrong. When you say "bring the building up to date", the contractor goes through the logbook and carries out every page that hasn't been done yet, in order. You never carry out a page yourself.

### Real-world use case

At work you'd make a migration on your laptop, read it, and commit it to git with your model change. Every other database gets updated by running `alembic upgrade head`: a teammate's, the test server's, and production (usually from the start-up script). Each one runs only the pages that database hasn't had yet.

### Technical deep dive

Using the three-table app from the previous follow-up (migration `141c5ee9a25c`).

**1. Running the file yourself does nothing.**

```
python alembic/versions/141c5ee9a25c_create_accounts_users_transfers.py
(exit code 0)
```

Python only *defines* `upgrade()` and `downgrade()`; nothing calls them, so the database didn't change. Only the `alembic` command calls them.

**2. `alembic upgrade head` only runs what's missing.** The database was already at `141c5ee9a25c`, so running it again printed no "Running upgrade" line and did nothing. Alembic checks `alembic_version` first and skips anything already applied.

**3. `alembic downgrade -1` calls `downgrade()`.**

```
Running downgrade 141c5ee9a25c -> , create accounts users transfers
```

That migration's `downgrade()` drops the three tables, and afterwards `\dt` showed only `alembic_version`. Running `alembic upgrade head` again called `upgrade()` and brought all three tables back:

```
Running upgrade  -> 141c5ee9a25c, create accounts users transfers
```

**4. Without `--autogenerate`, you write the functions.** `alembic revision -m "my own change"` produced:

```python
def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
```

This is where you'd write something like `op.execute("UPDATE ...")` yourself, as in step 8 of the "Before anything else" section.

### Connecting back

| Step | Who does it | Command |
|---|---|---|
| Write the migration file | Alembic (or you, for an empty one) | `alembic revision --autogenerate -m "..."` / `alembic revision -m "..."` |
| Read it and fix it if needed | You | open the file in your editor |
| Run `upgrade()` | Alembic | `alembic upgrade head` |
| Run `downgrade()` | Alembic | `alembic downgrade -1` |

---

*Continued in part 2, `05 fastapi alembic migrations_2.md`: [section 3](05%20fastapi%20alembic%20migrations_2.md#3-generating-and-applying-the-first-real-migration) (generating and applying the first real migration) onward, plus the interview and practice questions for all of doc 05.*
