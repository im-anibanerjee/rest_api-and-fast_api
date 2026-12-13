# 12 — The Full App, Recapped, part 2 of 6: settings, tables, domain, repositories and the service (FastAPI)

This is part 2 of the recap, which has 6 parts. This part covers the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](#4-appconfigpy-the-settings)–[10](#10-appservicesaccount_servicepy-the-business-rules)). The section numbers carry on from the earlier parts. **Part 1**, `12 fastapi full app recap_1.md`: the folder and every file's job ([section 1](12%20fastapi%20full%20app%20recap_1.md#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](12%20fastapi%20full%20app%20recap_1.md#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](12%20fastapi%20full%20app%20recap_1.md#3-what-happens-when-the-app-starts)). **Part 3**, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)). **Part 4**, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)). **Part 5**, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)). **Part 6**, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).

---

## 4. `app/config.py`: the settings

### Simple version

One class, `Settings`, lists every value that changes between your laptop, the tests and a real server: the database address, the secret key for tokens, the algorithm, how long a token lives, the API key, and whether we're testing. Each value comes from an environment variable if one is set, otherwise from a `.env` file, otherwise from the default written here. One object, `settings`, is built from it and used everywhere else.

### Real-life example

The settings menu on your phone: brightness, language, ringtone. Apps don't each keep their own brightness; they all read the one settings menu. Changing it in one place changes it for everyone.

### Real-world use case

Every deployed app reads its secrets and addresses from the environment, so the same code runs on a laptop, in CI and in production with different values. Secrets never live in the code.

### Technical deep dive — the code, line by line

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

What each line does:

- Line 1 — `BaseSettings` is a Pydantic model that fills its fields from environment variables; `SettingsConfigDict` holds its options.
- Line 4 — `class Settings(BaseSettings):` — one field per setting. The environment variable for each field is its name in capitals (`database_url` ← `DATABASE_URL`).
- Line 5 — `env_file=".env"`: also read a `.env` file in the folder the app starts from; `extra="ignore"`: skip `.env` lines that aren't fields.
- Line 7 — `database_url` — where PostgreSQL is. Format: `driver://user:password@host/database`. `+asyncpg` picks the async driver (doc 04).
- Lines 8–9 — `secret_key` and `algorithm` — used to sign and check JWTs ([section 11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)).
- Line 10 — `access_token_expire_minutes` — how long a token lives; `int`, so `"30"` from the environment becomes `30`.
- Line 11 — `valid_api_key` — the key `/transfers` needs ([section 12](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)).
- Line 12 — `testing` — `bool`; when true, the engine uses `NullPool` ([section 12](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)).
- Line 15 — `settings = Settings()` — runs once, at import. A value of the wrong type stops the app right here.

**Who uses this file:** `dependencies.py` (`database_url`, `valid_api_key`, `testing`) and `security.py` (`secret_key`, `algorithm`, `access_token_expire_minutes`). It imports nothing from the app.

**Read more:** [doc 10 section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings) (environment variables and `.env` from zero, with which source wins), [doc 10 section 10](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#10-centralizing-config-pydantic-settings) (the original explanation), [doc 10 section 11](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#11-pydantic-settings-validates-and-fails-fast-on-bad-input) (fail fast on a bad value).

### Connecting back

- **The one settings menu** is the one `settings` object on line 15; **every app reading it** is `dependencies.py` and `security.py` importing it instead of keeping their own copies.

---

## 5. `app/models.py`: the database tables

### Simple version

This file describes the two tables in PostgreSQL as Python classes: `accounts` (id, holder, balance) and `users` (id, username, hashed password). SQLAlchemy uses these classes to write the SQL for you: `db.get(Account, 1)` becomes `SELECT ... FROM accounts WHERE id = 1`.

### Real-life example

The printed form a bank uses for every new account: which boxes exist, and what goes in each one. Every filled-in form (row) has the same boxes.

### Real-world use case

Almost every Python backend describes its tables this way (an ORM, object-relational mapping). Alembic (doc 05) compares these classes with the real database to write migrations.

### Technical deep dive — the code, line by line

```
 1  from sqlalchemy import Float, String
 2  from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
 3
 4
 5  class Base(DeclarativeBase):
 6      pass
 7
 8
 9  class Account(Base):
10      __tablename__ = "accounts"
11
12      id: Mapped[int] = mapped_column(primary_key=True)
13      holder: Mapped[str] = mapped_column(String(50))
14      balance: Mapped[float] = mapped_column(Float)
15
16
17  class User(Base):
18      __tablename__ = "users"
19
20      id: Mapped[int] = mapped_column(primary_key=True)
21      username: Mapped[str] = mapped_column(String(50), unique=True)
22      hashed_password: Mapped[str] = mapped_column(String(100))
```

What each line does:

- Lines 1–2 — the column types (`Float`, `String`) and the tools for declaring a table.
- Lines 5–6 — `class Base(DeclarativeBase): pass` — the parent class of every table. `Base.metadata` collects every table defined below it; `create_all` and Alembic read that list.
- Line 9 — `class Account(Base):` — one class per table.
- Line 10 — `__tablename__ = "accounts"` — the table's real name in PostgreSQL.
- Line 12 — `id: Mapped[int] = mapped_column(primary_key=True)` — the row's unique number; PostgreSQL hands out the next one automatically.
- Line 13 — `holder` — text, at most 50 characters.
- Line 14 — `balance` — a decimal number.
- Lines 17–22 — `User`: `username` must be unique in the whole table (line 21), and `hashed_password` stores the bcrypt hash, never the password ([section 11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)).

Two classes are called `Account` in this app: this one (a database row) and `domain/account.py`'s (a plain object). `sqlalchemy_repo.py` imports this one as `AccountModel` to keep them apart ([section 8](#8-apprepositoriessqlalchemy_repopy-the-postgresql-repository)).

**Who uses this file:** `sqlalchemy_repo.py` (Account), `dependencies.py` and `routers/auth.py` (User), `routers/accounts.py` (User, as a type), `routers/transfers.py` (Account, directly), and Alembic. It imports nothing from the app.

**Read more:** [doc 04 section 2](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#2-the-extended-demo-app) (the first models and the async session), [doc 05 section 2](05%20fastapi%20alembic%20migrations_1.md#2-setting-alembic-up-against-this-app) (how Alembic reads `Base.metadata`), [doc 06 section 3](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#3-where-the-new-folders-came-from-and-the-two-account-classes) (the two `Account` classes), [doc 07 section 3](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#3-where-everything-lives-the-files-and-folders-of-the-login-app) (the `User` table).

### Connecting back

- **The printed form** is each class; **its boxes** are the `mapped_column` lines; **one filled-in form** is one row, like `AccountModel row(id=1, holder='Ravi Kumar', balance=5000.0)` in the traces of [section 23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line).

---

## 6. `app/domain/account.py`: what an account is

### Simple version

A tiny class with three facts: `id`, `holder`, `balance`. No database, no web framework. The service and the routes pass this plain object around, so they never depend on how the data is stored.

### Real-life example

A business card: just the facts about a person, printed on paper. It doesn't matter whether the facts came from a phone book, a database or memory; the card looks the same.

### Real-world use case

Keeping a plain "domain" object separate from the database row is what lets you swap storage (doc 06's in-memory and JSON-file repositories) and test business rules without a database.

### Technical deep dive — the code, line by line

```
 1  from dataclasses import dataclass
 2
 3
 4  @dataclass
 5  class Account:
 6      '''
 7      what an account is: three facts, nothing else
 8      no fastapi, no sqlalchemy, no pydantic
 9      every layer passes this same object around
10      '''
11
12      id: int
13      holder: str
14      balance: float
```

What each line does:

- Line 1 — `dataclass` writes the boring parts of a class for you (`__init__`, `__repr__`, `==`).
- Line 4 — `@dataclass` — turns the three annotated fields below into constructor arguments: `Account(id=1, holder="Ravi Kumar", balance=5000.0)`.
- Lines 12–14 — the three fields and their types.

**Who uses this file:** `repositories/base.py`, `sqlalchemy_repo.py`, `in_memory.py`, `services/account_service.py`. The routes receive it from the service and FastAPI converts it to JSON with `AccountOut` (`from_attributes=True` lets Pydantic read its attributes). It imports nothing from the app.

**Read more:** [doc 06 section 7](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#7-why-a-domain) (why a domain), [doc 06 section 3](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#3-where-the-new-folders-came-from-and-the-two-account-classes) (the two `Account` classes).

### Connecting back

- **The business card** is `Account(id=1, holder='Ravi Kumar', balance=5000.0)` — exactly what the service returns in every trace of [section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom).

---

## 7. `app/repositories/base.py`: the repository contract

### Simple version

A list of four methods that every "account storage" must have: get one, list some, add one, update a balance. It has no code inside the methods — it's a promise. Anything that keeps this promise (PostgreSQL, a dict, a JSON file) can be plugged in, and the service won't notice the difference.

### Real-life example

A wall socket. Any appliance with the right plug works in it: a lamp, a charger, a kettle. The socket doesn't care what's on the other end, as long as the plug fits.

### Real-world use case

This "interface" (or "port") is how teams swap a real database for a fake one in tests, or move from one database to another without touching business logic.

### Technical deep dive — the code, line by line

```
 1  from abc import ABC, abstractmethod
 2
 3  from app.domain.account import Account
 4
 5
 6  class AccountRepository(ABC):
 7      '''
 8      the contract: every repository must have these four methods
 9      every method hands back the domain account, never a database row
10      '''
11
12      @abstractmethod
13      async def get(self, account_id: int) -> Account | None: ...
14
15      @abstractmethod
16      async def list(self, skip: int, limit: int) -> list[Account]: ...
17
18      @abstractmethod
19      async def add(self, holder: str, balance: float) -> Account: ...
20
21      @abstractmethod
22      async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...
```

What each line does:

- Line 1 — `ABC` makes a class "abstract": it can't be used on its own; `abstractmethod` marks the methods every subclass must write.
- Line 3 — the domain `Account`, used in the return types.
- Line 6 — `class AccountRepository(ABC):` — the contract.
- Lines 12–13 — `get(account_id)` → one `Account`, or `None` if there's no such id.
- Lines 15–16 — `list(skip, limit)` → a list of `Account`s (skip some, return at most `limit`).
- Lines 18–19 — `add(holder, balance)` → the new `Account`, with its new id.
- Lines 21–22 — `update_balance(account_id, new_balance)` → the updated `Account`, or `None`.
- `...` as the body — "nothing here"; the subclasses provide the real code. A subclass that forgets one of the four can't even be created (`TypeError`, proven in [doc 06 section 6](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy)).

**Who uses this file:** both repositories inherit from it; `services/account_service.py` and `dependencies.py` use it as a type.

**Read more:** [doc 06 section 6](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_2.md#6-why-a-repository-and-why-the-abstract-class-in-basepy) (why the abstract class), [doc 06 section 12](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#12-the-repository-interface-and-two-real-implementations-of-it) (the interface and two implementations).

### Connecting back

- **The socket** is `AccountRepository`; **the plugs that fit** are `SqlAlchemyAccountRepository` and `InMemoryAccountRepository` (sections [8](#8-apprepositoriessqlalchemy_repopy-the-postgresql-repository) and [9](#9-apprepositoriesin_memorypy-the-dict-repository)).

---

## 8. `app/repositories/sqlalchemy_repo.py`: the PostgreSQL repository

### Simple version

The real storage. It keeps the four promises of the contract by talking to PostgreSQL through a SQLAlchemy session, and it turns every database row into a plain domain `Account` before handing it back. It's the only place account rows and SQL meet.

### Real-life example

The records-room clerk. You ask "account 1, please"; they find the paper file, copy the three facts onto a business card, and hand you the card — never the original file.

### Real-world use case

In real projects this is where queries, joins and database-specific tricks live. Keeping them here means the rest of the code never changes when a query does.

### Technical deep dive — the code, line by line

```
 1  from sqlalchemy import select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3
 4  from app.domain.account import Account
 5  from app.models import Account as AccountModel
 6  from app.repositories.base import AccountRepository
 7
 8
 9  class SqlAlchemyAccountRepository(AccountRepository):
10      '''
11      keeps the same contract with the real postgresql database
12      the only file that imports app.models
13      '''
14
15      def __init__(self, session: AsyncSession):
16          self._session = session
17
18      def _to_domain(self, row: AccountModel) -> Account:
19          '''
20          turns a database row into the plain domain account
21          '''
22          return Account(id=row.id, holder=row.holder, balance=row.balance)
23
24      async def get(self, account_id: int) -> Account | None:
25          row = await self._session.get(AccountModel, account_id)
26          return self._to_domain(row) if row is not None else None
27
28      async def list(self, skip: int, limit: int) -> list[Account]:
29          result = await self._session.execute(select(AccountModel).offset(skip).limit(limit))
30          return [self._to_domain(row) for row in result.scalars().all()]
31
32      async def add(self, holder: str, balance: float) -> Account:
33          row = AccountModel(holder=holder, balance=balance)
34          self._session.add(row)
35          await self._session.commit()
36          await self._session.refresh(row)
37          return self._to_domain(row)
38
39      async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
40          row = await self._session.get(AccountModel, account_id)
41          if row is None:
42              return None
43          row.balance = new_balance
44          await self._session.commit()
45          await self._session.refresh(row)
46          return self._to_domain(row)
```

What each line does:

- Lines 1–2 — `select` builds a SELECT query; `AsyncSession` is one conversation with the database (doc 04).
- Lines 4–6 — the domain `Account`, the database `Account` renamed `AccountModel`, and the contract.
- Line 9 — `class SqlAlchemyAccountRepository(AccountRepository):` — keeps the contract.
- Lines 15–16 — `__init__` stores the session it's given (by `get_account_repository`, [section 12](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)).
- Lines 18–22 — `_to_domain(row)` — copies `row.id`, `row.holder`, `row.balance` into a domain `Account`.
- Lines 24–26 — `get`: `session.get(AccountModel, account_id)` → `SELECT ... WHERE accounts.id = $1` ([section 23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line), step 28). Returns `None` if there's no row.
- Lines 28–30 — `list`: `SELECT ... OFFSET skip LIMIT limit`, every row turned into a domain `Account`.
- Lines 32–37 — `add`: build the row, `add` it to the session, `commit` (sends `INSERT ... RETURNING accounts.id` and `COMMIT`), `refresh` (reloads the row, now with its id), return it as a domain `Account` ([section 24](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token), steps 48–62).
- Lines 39–46 — `update_balance`: load the row, `None` if missing, change the balance in Python, `commit` (sends the `UPDATE`), `refresh`, return.

**Who uses this file:** `dependencies.py` builds it (`get_account_repository`, line 45). It's used through the service by the account routes.

**Read more:** [doc 06 section 12](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#12-the-repository-interface-and-two-real-implementations-of-it) (the original), [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced) (three routes traced through it with real SQL), [doc 04 section 2](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#2-the-extended-demo-app) (sessions, `commit`, `refresh`).

### Connecting back

- **Copying the facts onto a business card** is `_to_domain`; **never handing over the original file** is that the service only ever sees domain `Account`s, never `AccountModel` rows.

---

## 9. `app/repositories/in_memory.py`: the dict repository

### Simple version

The same four promises, kept with a plain Python dict instead of a database. It forgets everything when the program stops. It exists so tests can run the account routes without PostgreSQL ([doc 10 section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all)).

### Real-life example

A whiteboard instead of a filing cabinet: quick to write on, nothing to set up, and wiped at the end of the day.

### Real-world use case

Fake ("in-memory") repositories are a standard way to test business logic fast and without a database server.

### Technical deep dive — the code, line by line

```
 1  from app.domain.account import Account
 2  from app.repositories.base import AccountRepository
 3
 4
 5  class InMemoryAccountRepository(AccountRepository):
 6      '''
 7      keeps the same contract with a plain dict
 8      used for tests, no database needed
 9      '''
10
11      def __init__(self):
12          self._accounts: dict[int, Account] = {}
13          self._next_id = 1
14
15      async def get(self, account_id: int) -> Account | None:
16          return self._accounts.get(account_id)
17
18      async def list(self, skip: int, limit: int) -> list[Account]:
19          return list(self._accounts.values())[skip : skip + limit]
20
21      async def add(self, holder: str, balance: float) -> Account:
22          account = Account(id=self._next_id, holder=holder, balance=balance)
23          self._accounts[self._next_id] = account
24          self._next_id += 1
25          return account
26
27      async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
28          account = self._accounts.get(account_id)
29          if account is None:
30              return None
31          account.balance = new_balance
32          return account
```

What each line does:

- Line 5 — keeps the same contract as [section 8](#8-apprepositoriessqlalchemy_repopy-the-postgresql-repository).
- Lines 11–13 — `self._accounts` — id → `Account`; `self._next_id` — the next id to hand out (the dict's version of PostgreSQL's automatic id).
- Lines 15–16 — `get`: `dict.get` returns `None` for a missing key — the contract's "or `None`".
- Lines 18–19 — `list`: the values, sliced with `skip` and `limit`.
- Lines 21–25 — `add`: make the `Account` with the next id, store it, move the counter on.
- Lines 27–32 — `update_balance`: find it, change it, return it (or `None`).

**Who uses this file:** only tests and demos, through `app.dependency_overrides` ([doc 10 section 15](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_5.md#15-testing-the-account-routes-with-no-real-database-at-all), [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)). The running app never uses it unless overridden.

**Read more:** [doc 06 section 12](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#12-the-repository-interface-and-two-real-implementations-of-it), [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) (the "one shared instance" lesson), [doc 10 section 9](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_4.md#9-dependency_overrides-must-be-undone-after-each-test) (why the override must be removed after the test).

### Connecting back

- **The whiteboard** is `self._accounts`; **wiped at the end of the day** is that a new `InMemoryAccountRepository()` starts empty — the cause of [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)'s "fresh instance" bug.

---

## 10. `app/services/account_service.py`: the business rules

### Simple version

The service is where the bank's rules live: an account can't start with a negative balance; a withdrawal must be more than zero and not more than the balance. It doesn't know about HTTP or SQL. It asks the repository (whatever kind it was given) to read and save, and raises `ValueError` when a rule is broken.

### Real-life example

The back-office officer who knows the bank's rulebook. They don't talk to customers (that's the counter) and they don't touch the filing cabinet themselves (that's the records clerk); they decide whether something is allowed.

### Real-world use case

Putting each rule in one place means a rule change is one edit, and every route, script or job that uses the service follows it ([doc 06 section 11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all) proves the "rule written twice" bug).

### Technical deep dive — the code, line by line

```
 1  from app.domain.account import Account
 2  from app.repositories.base import AccountRepository
 3
 4
 5  class AccountService:
 6      '''
 7      the business rules live here
 8      it talks only to the repository contract, never to a database
 9      '''
10
11      def __init__(self, repo: AccountRepository):
12          self._repo = repo
13
14      async def get_account(self, account_id: int) -> Account | None:
15          return await self._repo.get(account_id)
16
17      async def list_accounts(self, skip: int, limit: int) -> list[Account]:
18          return await self._repo.list(skip, limit)
19
20      async def create_account(self, holder: str, balance: float) -> Account:
21          if balance < 0:
22              raise ValueError("balance cannot be negative")
23          return await self._repo.add(holder, balance)
24
25      async def withdraw(self, account_id: int, amount: float) -> Account | None:
26          '''
27          rule 1: the amount must be more than zero
28          rule 2: you cannot take out more than the balance
29          returns none when the account does not exist
30          '''
31          if amount <= 0:
32              raise ValueError("amount must be more than zero")
33          account = await self._repo.get(account_id)
34          if account is None:
35              return None
36          if amount > account.balance:
37              raise ValueError(f"not enough money: balance is {account.balance}, tried to withdraw {amount}")
38          return await self._repo.update_balance(account_id, account.balance - amount)
```

What each line does:

- Lines 1–2 — the domain `Account` and the contract; nothing from FastAPI, SQLAlchemy or the database.
- Lines 11–12 — the service is given a repository when it's built (by `get_account_service`, [section 12](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)) and keeps it.
- Lines 14–15 — `get_account` — just asks the repository.
- Lines 17–18 — `list_accounts` — just asks the repository.
- Lines 20–23 — `create_account` — rule: balance can't be negative; then `repo.add`. (The route's `AccountIn` already refuses negatives with `Field(ge=0)`, so this rule matters when the service is used from somewhere other than that route.)
- Lines 25–38 — `withdraw` — rule 1 (line 31): amount must be more than zero; load the account (line 33), `None` if missing (line 35); rule 2 (line 36): not more than the balance; then save the new balance (line 38).

**Who uses this file:** `dependencies.py` builds it (`get_account_service`); `routers/accounts.py` calls it. `routers/transfers.py` does **not** use it — the transfer route talks to the database directly ([section 19](12%20fastapi%20full%20app%20recap_4.md#19-approuterstransferspy-transfers)).

**Read more:** [doc 06 section 5](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#5-why-a-service-and-not-just-depends) (why a service, not just `Depends`), [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced) (the withdraw route traced line by line), [doc 06 section 11](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#11-why-split-into-layers-at-all) (why split at all).

### Connecting back

- **The officer with the rulebook** is `AccountService`; **refusing a request** is `raise ValueError(...)`, which the withdraw route turns into a `400` ([section 18](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes)).

---

*Continued in part 3, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)).*
