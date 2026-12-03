# 05 — Alembic Migrations (FastAPI)

This is doc 5, picking up right after doc 04 wired a real PostgreSQL database in behind the Accounts API. Doc 04's `app/main.py` created the `accounts` table with one line in its `lifespan` function: `await conn.run_sync(Base.metadata.create_all)`. That line quietly has a serious limitation, one that only shows up the moment your schema needs to *change* after it already has real data in it — which is every real app, eventually. This doc is about Alembic, the tool SQLAlchemy's own ecosystem uses to solve exactly that problem, and the one genuinely dangerous habit it's easy to fall into if you trust it blindly.

Everything below was run for real, against a real PostgreSQL database, using Alembic's actual command-line tool — every migration shown was actually generated, actually applied, and actually reversed, with the real table structure and real row data checked directly in `psql` before and after each step.

---

## Before anything else: where Alembic fits next to FastAPI and SQLAlchemy

A common misunderstanding to clear up first: `create_all` (doc 04) does **not** create a fresh database every time. It only creates tables that are missing, and it never changes a table that already exists (doc 04's second-start log shows the first part, and section 1 below proves the second). That second part is exactly why Alembic is needed.

Everything below was run for real on a copy of this Accounts app, against a real PostgreSQL database. It was a separate, fresh run from the one in sections 3–4, so its revision IDs (`d345b25d84fc`, `bcffdaf47eb1`) are different from theirs — Alembic makes new random IDs on every run.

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

You edit `env.py` once, with the same two lines section 2 explains in detail:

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

That's also why section 6 below removes `create_all` from `main.py`'s `lifespan`: once Alembic owns the table shapes, the app shouldn't also be creating tables.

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
- **`create_all` first, Alembic later: no — pick one.** FastAPI itself never creates tables. In doc 04 it was *our* `lifespan` code calling SQLAlchemy's `create_all`. Once a project uses Alembic, Alembic creates even the very first tables, and `create_all` is removed (section 6 below). Mixing the two leaves Alembic's history with no record of how the tables were made, which breaks every new database (proven below).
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

The upgrade "worked", but the new database has **no `accounts`, `users` or `transfers` table at all** — because the history says the first step was "do nothing". That's why, in a project that uses Alembic, the very first tables come from the first migration (section 3 below) and `create_all` is taken out of the app (section 6 below).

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

---

## 3. Generating and applying the first real migration

### Simple version
`alembic revision --autogenerate -m "some description"` is the actual command that does the comparison described above: it looks at your SQLAlchemy models, looks at the real database, and writes a new migration file containing its best guess at the `upgrade()`/`downgrade()` code needed to make the database match the models.

### Real-world use case
With no tables in the database yet and the `Account` model already defining `id`, `holder`, and `balance`, running `alembic revision --autogenerate -m "create accounts table"` produced this real output:

```
INFO  [alembic.autogenerate.compare.tables] Detected added table 'accounts'
Generating /tmp/doc05_demo/alembic/versions/ad74f6e82597_create_accounts_table.py ...  done
```

And the actual generated file:

```python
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

Running `alembic upgrade head` actually applied it — and the real table showed up in Postgres, checked directly with `\d accounts`, completely independent of FastAPI or SQLAlchemy:

```
                                    Table "public.accounts"
 Column  |         Type          | Collation | Nullable |               Default
---------+-----------------------+-----------+----------+--------------------------------------
 id      | integer               |           | not null | nextval('accounts_id_seq'::regclass)
 holder  | character varying(50) |           | not null |
 balance | double precision      |           | not null |
```

### Technical deep dive
The migration file shown above was trimmed down to just its `upgrade()`/`downgrade()` functions for readability — every real migration file Alembic generates also has a header above those functions, left out until now, and it's worth seeing for real since it's the actual mechanism behind everything in this section. A separate, illustrative run (same Alembic, a throwaway demo project, purely to confirm the header's real shape without re-cluttering this app's own output) shows the full, untrimmed file:

```python
"""create accounts table

Revision ID: ff7f48000e39
Revises:
Create Date: 2026-11-29 ...

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'ff7f48000e39'
down_revision: Union[str, Sequence[str], None] = None
branch_labels = None
depends_on = None
```

What each part does:

- `revision` — this migration file's own permanent ID.
- `down_revision` — the ID of the migration that has to be applied *immediately before this one*. `None` here means "this is the very first migration, nothing comes before it."
- The same two fields in this app's own real run (not the separate illustrative one above) — the first migration's `revision` is `ad74f6e82597`, the same ID already shown generated above and confirmed in `alembic_version` below. The second migration generated later in this doc (section 4's `account_type` one) has its own `revision`, `5a459da3ef8a`, with `down_revision` set to `'ad74f6e82597'`.
- Proof of that link — this app's own real downgrade log further down already proves it directly: `Running downgrade 5a459da3ef8a -> ad74f6e82597` is Alembic literally reading that migration's own `down_revision` field and walking back along it.

Chain enough migrations together this way and you get exactly what a linked list is: each file points at the one before it via `down_revision`, so Alembic can always work out the one correct order to apply them in, no matter how many exist, just by following that chain from `None` forward. `alembic history` (used in the practice questions below) is simply Alembic printing that chain out for you to read.

![This app's real migration chain drawn as a linked list: None points to ad74f6e82597 (create accounts table) via down_revision, which points to 5a459da3ef8a (add account_type to accounts) via its own down_revision - alembic upgrade head walks this chain forward from None, and the alembic_version table just stores the one ID at the current tip of the chain, here "5a459da3ef8a" after both migrations](../diagrams/doc05_migration_chain.png)

`alembic upgrade head` doesn't just run the migration — it also writes `ad74f6e82597` (this migration's own `revision` ID, the exact same value from the header above) into the real `alembic_version` table, which is exactly how Alembic knows, the next time it runs, that this specific change has already been applied and shouldn't be re-run. Confirmed for real:

```
 version_num
--------------
 ad74f6e82597
```

### Connecting back
This is the exact capability `create_all` was missing: a record, kept inside the database itself, of precisely which schema changes have already happened — not just "does a table with this name exist," but "which specific, numbered version of the schema is this, and what has to come before it."

---

## 4. A real schema change: adding a column, with existing data already in the table

### Simple version
This is the actual day-to-day use case Alembic exists for: the app has been running, real rows already exist, and now the model needs one more field. `account_type` was added to the `Account` model — and because existing rows obviously don't have a value for a column that didn't exist yet, `server_default="checking"` was added too, so SQLAlchemy tells the database "any row that doesn't specify this gets `'checking'` automatically," rather than leaving it undefined.

### Real-world use case
A row was inserted *before* the migration ran — `Ravi Kumar`, no `account_type` column existing yet — specifically to prove existing data survives a real schema change, not just new rows created afterward.

### Technical deep dive
`alembic revision --autogenerate -m "add account_type to accounts"` compared the updated model against the real database and correctly detected the new column:

```
INFO  [alembic.autogenerate.compare.tables] Detected added column 'accounts.account_type'
```

```python
def upgrade() -> None:
    op.add_column('accounts', sa.Column('account_type', sa.String(length=20), server_default='checking', nullable=False))

def downgrade() -> None:
    op.drop_column('accounts', 'account_type')
```

Running `alembic upgrade head` applied it against the real database, with `Ravi Kumar`'s row already sitting there — and the real result shows the pre-existing row picked up the default automatically, with no data loss:

```
 id |   holder   | balance | account_type
----+------------+---------+--------------
  1 | Ravi Kumar |    5000 | checking
```

Then `alembic downgrade -1` was run, for real, to prove the change genuinely reverses:

```
INFO  [alembic.runtime.migration] Running downgrade 5a459da3ef8a -> ad74f6e82597, add account_type to accounts
```

```
 id |   holder   | balance
----+------------+---------
  1 | Ravi Kumar |    5000
```

The `account_type` column is completely gone, and `Ravi Kumar`'s other data is untouched either way. `alembic upgrade head` was then run once more to return to the latest state before continuing.

### Connecting back
This is the entire value proposition in one real example: a schema change that adds a new column, safely, on a table that already has real rows in it, with a tested and genuine way to undo it again if something about the change turns out to be wrong — none of which `create_all` could do at all.

---

## 5. The real gotcha: autogenerate doesn't understand "rename," and it can go two different ways

### Simple version
Alembic's `--autogenerate` only ever compares two snapshots — "here's every column that currently exists" versus "here's every column the model now says should exist" — and reports the differences as a list of adds and removes. It has no way to know that you *meant* "keep this column's data, just call it something else." Renaming `holder` to `account_holder` in the model produces a migration that looks like two completely unrelated changes: add a new column called `account_holder`, and separately, drop the old column called `holder`.

### Real-life example
Imagine moving house, and instead of relabeling the box marked "kitchen" to "cookware," you throw that box away and buy a brand-new empty box labeled "cookware." From the outside, "a box called cookware now exists, and the box called kitchen is gone" looks like the same end state as a relabel — right up until you notice the new box is completely empty.

### Real-world use case — tested both ways, for real
This was actually reproduced, on a table with one real row already in it (`Ravi Kumar`), not just described. Renaming `holder` to `account_holder` in the model and running `--autogenerate` produced exactly the two-unrelated-changes migration predicted above:

```
INFO  [alembic.autogenerate.compare.tables] Detected added column 'accounts.account_holder'
INFO  [alembic.autogenerate.compare.tables] Detected removed column 'accounts.holder'
```

```python
def upgrade() -> None:
    op.add_column('accounts', sa.Column('account_holder', sa.String(length=50), nullable=False))
    op.drop_column('accounts', 'holder')
```

Run exactly as generated (`nullable=False`, no default), applying it against the real table with `Ravi Kumar` already in it **failed outright** — Postgres itself refused the change:

```
sqlalchemy.exc.IntegrityError: (...)NotNullViolationError: column "account_holder" of relation "accounts" contains null values
[SQL: ALTER TABLE accounts ADD COLUMN account_holder VARCHAR(50) NOT NULL]
```

That failure is actually a safety net, not a bug — Postgres is refusing to create a required column with no value for a row that already exists. But the exact same migration, with only `nullable=False` changed to `nullable=True` (a one-word edit that looks harmless), **succeeded**, and the real result shows exactly what "add a new, unrelated, empty column" actually means for existing data:

```
 id | account_holder | balance | account_type
----+----------------+---------+--------------
  1 |                |    5000 | checking
```

`Ravi Kumar` is gone. Not renamed — erased. The name that used to be in `holder` was never copied anywhere; the column it lived in was simply dropped.

### The actual fix
The correct migration for a genuine rename uses `op.alter_column(...)` with `new_column_name=`, which operates on the *same* column in place instead of creating a new one and deleting the old one — this has to be hand-written, since autogenerate never produces it on its own:

```python
def upgrade() -> None:
    op.alter_column('accounts', 'holder', new_column_name='account_holder')

def downgrade() -> None:
    op.alter_column('accounts', 'account_holder', new_column_name='holder')
```

Run for real, against the same table, same existing row:

```
 id | account_holder | balance | account_type
----+----------------+---------+--------------
  1 | Ravi Kumar     |    5000 | checking
```

`Ravi Kumar` survives intact. Same starting data, same intent ("rename this column"), two completely different real outcomes depending on which migration code actually ran.

### Technical deep dive
Alembic's `--autogenerate` works by diffing two independent lists of column names — it has no way to infer "these two different names actually refer to the same conceptual thing, just relabeled." Anything that isn't a pure add or a pure remove — a rename, a type change with real data conversion, splitting one column into two — has to be reviewed and, where necessary, hand-written, every single time. This is exactly why every migration file this doc has shown ends with `# ### commands auto generated by Alembic - please adjust! ###` printed directly inside it — that comment is Alembic's own built-in warning that autogenerate is a draft, not a final answer.

### Connecting back
This is the single most important habit this doc can hand you: **never run an autogenerated migration without reading it first.** Everything else about Alembic — the folder structure, the `upgrade`/`downgrade` pattern, the `alembic_version` bookkeeping — exists specifically to make schema changes safe and reversible. All of that safety is undone the moment a generated migration gets applied to a real table without a human actually reading what it's about to do.

---

## 6. What changed in `app/main.py`

Doc 04's `lifespan` function called `Base.metadata.create_all(...)` every time the app started. That line is now gone entirely:

```python
# app/main.py
import time
import asyncio

from fastapi import FastAPI

from app.routers import accounts, transfers

# NOTE: the lifespan's Base.metadata.create_all(...) call from doc 04 is
# gone. Now that Alembic owns the schema, the app itself no longer creates
# or changes tables at startup - `alembic upgrade head` is what does that,
# run once (by you, or by a deploy step) before the app ever starts. The
# app just assumes the schema Alembic last left it in is already correct.
app = FastAPI(title="Demo Accounts API v5 - Alembic migrations")

app.include_router(accounts.router)
app.include_router(transfers.router)
```

This was verified for real too — with the `lifespan` function removed entirely, and the schema already at `alembic upgrade head`'s latest state from the migrations above, `TestClient` requests against `/accounts` and `/accounts/1` worked exactly as before, with no code in the app itself creating or touching the schema at all:

```
200 [{'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}]
200 {'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}
```

This is a genuine, deliberate split of responsibility worth stating plainly: **the app's job is to read and write rows; Alembic's job is to own the shape of the table.** Mixing those two back together (for instance, leaving `create_all` in alongside Alembic "just in case") reintroduces exactly the silent-no-op problem from section 1, since `create_all` would just keep seeing a table that already exists and doing nothing — it stops being a useful safety net once Alembic is managing changes.

---

## Interview questions

1. What's the actual difference between `Base.metadata.create_all(...)` and an Alembic migration?
2. What table does Alembic add to your real database, and what is it actually for?
3. What does `--autogenerate` compare against what, to decide what a new migration file should contain?
4. Why does every autogenerated migration file contain a comment telling you to review and adjust it?
5. Why does renaming a column produce an "add one column, drop another" migration instead of a rename, when autogenerate writes it?
6. In the rename gotcha, why did the `nullable=False` version of the migration fail outright, while the `nullable=True` version silently lost data instead?
7. What does `op.alter_column(..., new_column_name=...)` do differently from `op.add_column(...)` + `op.drop_column(...)`, mechanically, that makes it preserve existing data?
8. Why does this app's `main.py` no longer call `Base.metadata.create_all(...)` at all, now that Alembic exists?
9. What would happen if two developers each wrote a migration independently, both based on the same starting schema, and both tried to apply theirs? (Think about what `down_revision` actually represents.)
10. If you deleted the `alembic_version` table from the real database by hand, but left every real data table untouched, what would Alembic get confused about the next time it ran?

## Practice questions

Attempt these yourself first — reuse doc 04's app plus this doc's Alembic setup (`alembic init -t async alembic`, point `env.py` at `app.models.Base` and `app.dependencies.DATABASE_URL`), run every command for real, and see what happens before checking anything.

1. **Generate and apply your own additive migration.** Add a new column of your own choosing to `Account` (something like `opened_at` with a sensible default). Autogenerate the migration, read the generated file before applying it, run `alembic upgrade head`, and confirm with real `psql` output that an existing row picked up the default correctly.
2. **Reproduce the rename gotcha yourself, both ways.** Rename any column on `Account`, autogenerate the migration, and apply it exactly as generated against a table that already has at least one row — capture the real result (either a hard failure, or silent data loss, depending on whether the new column ends up nullable). Then hand-write the correct version using `op.alter_column(..., new_column_name=...)` and prove the data survives this time.
3. **Add a `NOT NULL` constraint to an existing column that currently allows nulls.** Pick a column, make some existing rows have a NULL value in it on purpose, then try adding a `NOT NULL` constraint via a migration. Capture the real error Postgres gives you, and explain in writing what a real migration would need to do first (hint: update the NULLs to a real value) before a `NOT NULL` constraint could actually be added successfully.
4. **Downgrade all the way back to nothing, then upgrade back to head.** Run `alembic downgrade base` (every migration reversed, back to an empty schema) and confirm with real `psql` output that the `accounts` table is completely gone. Then run `alembic upgrade head` and confirm every migration reapplies cleanly and the table is back, structurally identical to before (though now empty, since downgrading a `drop_table` can't bring deleted rows back — explain in writing why that specific kind of data loss is different from the rename gotcha above).
5. **Write a migration that isn't autogenerated at all.** Use `alembic revision -m "..."` (no `--autogenerate`) to create a blank migration, and hand-write an `upgrade()`/`downgrade()` pair that does something autogenerate can't represent well — for example, backfilling a new column's values from an existing column's data using `op.execute("UPDATE ...")`, rather than just setting a static default.

### How to run the practice code and test

Same two app-running options as every doc before this one (`TestClient` or a real `uvicorn` server — see doc 04's "How to run" section for both). For the Alembic commands themselves, there's no TestClient equivalent — run them directly from your terminal, from the `fast_api` folder:

```
alembic revision --autogenerate -m "describe your change here"
# read the generated file in alembic/versions/ before continuing
alembic upgrade head
alembic current
alembic history
alembic downgrade -1
```

## How the output in this doc was actually captured

Every migration shown above was actually generated with `alembic revision --autogenerate`, actually applied with `alembic upgrade head` against a real running PostgreSQL 16 database, and actually reversed with `alembic downgrade` — nothing here is a predicted or hand-written example of what Alembic "would" output. Every table structure and every row of data shown was checked directly with `psql` (`\d accounts`, `select * from accounts`), completely outside of FastAPI and SQLAlchemy, specifically so the proof doesn't depend on trusting the ORM's own view of its own changes. The `create_all` limitation in section 1, and the two different real outcomes of the rename gotcha in section 5 (hard failure vs. silent data loss), were both reproduced live rather than asserted from documentation or general knowledge.

---

*When you've worked through these, share your code and the real output you captured. Once this one's checked off, I'll continue straight on to doc 06.*
