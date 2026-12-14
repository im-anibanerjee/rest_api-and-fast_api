# Shared Wallet, doc 2 of 5: architecture and design

[Doc 1](01%20app%20overview.md) said **what** the app does. This document says **how it is built**: which programs there are, how the backend code is split into layers and why, what one request does on its way through those layers, how the data is shaped, how live updates and background work fit in, how the frontend is organised, and what every folder and every file in the project is for. Everything shown here is real: the traces, the counts and the error messages were produced by running the app that is in `shared_wallet/`, not written from memory.

The other three documents build on this one: doc 3 goes through every file line by line, doc 4 follows every button from the React code to the database and back, and doc 5 lists the whole code as call chains, topic by topic. Words in **bold** are terms worth knowing; the running story is Ravi (the owner of Flat 302), Priya and Arjun.

**Common questions about this doc, and where each one is answered:**

- What programs make up the app, and how do they talk to each other? → [section 1](#1-the-big-picture-three-programs)
- What are the layers of the backend, what does each one do, and why not put everything in one place? → [section 2](#2-the-backend-in-layers-and-why)
- What exactly happens, function by function and SQL statement by SQL statement, when someone adds an expense? → [section 3](#3-one-request-through-every-layer)
- What tables are there and how are they connected? → [section 4](#4-the-data-tables-and-how-they-connect)
- How does everyone's screen update by itself, and why is the message sent only after the save? → [section 5](#5-live-updates-commit-first-then-tell-people)
- What runs without anyone clicking anything (recurring bills, statement imports)? → [section 6](#6-work-that-happens-without-a-request)
- What does the backend answer when something goes wrong, and what are the outermost layers? → [section 7](#7-errors-security-and-the-outermost-layers)
- How is the React app organised? → [section 8](#8-the-frontend-in-layers)
- What is every folder and file for? → [section 9](#9-the-complete-folder-tree)
- Why was it built this way, and what might an interviewer ask about it? → [section 10](#10-design-decisions-and-interview-questions)

---

## 1. The big picture: three programs

### Simple version

Shared Wallet is **three programs** running side by side, and each has one job:

- **The React app** is what you see. It runs inside your browser, draws the screens, and asks for data.
- **The FastAPI app** is the backend. It is the only thing allowed to touch the data. It checks who you are, applies the rules, and answers.
- **PostgreSQL** is the database. It keeps every row, and nothing else keeps anything.

The React app never talks to the database. The only road to the data goes through the backend.

### Real-life example

Think of a restaurant. The **dining room** is the React app: tables, menus, a waiter who takes your order. The **kitchen** is the FastAPI app: it decides whether an order is allowed, cooks it, and sends it back. The **pantry** is PostgreSQL: all the ingredients, locked, and only the kitchen has the key. You never walk into the pantry yourself, and the dining room never cooks.

When Priya adds "Groceries ₹900" in the dining room, the waiter (the React code) carries the order to the kitchen (a request to FastAPI). The kitchen checks that Priya may order, takes ingredients from the pantry (SQL), and sends the dish back. A moment later the kitchen also rings a bell in everyone's dining room: "a new expense was added". That bell is the websocket.

### Real-world use case

Almost every web product is these three pieces in some shape: a front end in the browser or an app, a server that holds the rules, and a database. Splitting them is what lets a team change the screens without touching the rules, and what makes the server the single place where security is enforced: whatever the browser claims, the server checks again.

### Technical deep dive

![Shared Wallet's three programs. The Vite dev server on port 5173 hands the browser the HTML, JS and CSS files (arrow 1). The React app in the browser sends HTTP and JSON requests with an Authorization Bearer token to the FastAPI app on port 8000 (arrow 2). FastAPI runs as one Python process under uvicorn and contains the middleware, 49 HTTP endpoints and 2 websockets, the ConnectionManager and the scheduler loop. FastAPI sends SQL through asyncpg to PostgreSQL on port 5432, which has 14 tables (arrow 3). FastAPI also pushes websocket messages back to the React app on channels such as wallet:3 and user:7 (arrow 4)](../diagrams/wallet_arch_big_picture.png)

**How to read this diagram:** each box is a program; each arrow is a different kind of traffic, numbered in the order it happens when you open the app and use it. Arrow **1** happens once, when the page loads: the files come from the Vite server (in production, from any static file server). Arrows **2** and **3** happen on every click: the browser asks FastAPI, FastAPI asks PostgreSQL. Arrow **4** is the only one that goes the other way without being asked: FastAPI pushes a message to the browser.

**1. The three addresses**

The code:

```text
React app (Vite dev server)   http://localhost:5173
FastAPI app (uvicorn)         http://localhost:8000      /docs shows the interactive API page
PostgreSQL                    localhost:5432             databases: shared_wallet, shared_wallet_test
```

What each part does:

- Port **5173** is fixed in `frontend/vite.config.ts` (`strictPort: true`): if something else already holds it, Vite stops with an error instead of quietly moving to 5174.
- The reason it matters: the backend's CORS setting (`cors_origins` in `app/config.py`, line 15) allows exactly `http://localhost:5173`. A page served from any other address is refused by the browser when it calls the backend ([react doc 06 section 4](../../react/docs/06%20talking%20to%20the%20backend.md#4-cors-from-the-browser-side) explains CORS from the browser's side).
- Port **8000** is the uvicorn default. The frontend finds it through `VITE_API_URL`, whose default is `http://localhost:8000` ([react doc 07 section 5](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#5-environment-variables)).
- The second database, `shared_wallet_test`, exists only for the tests; every test empties it first.

**2. Is the backend alive? The one endpoint that needs nothing**

The code (a real request and its real answer):

```text
$ curl -i localhost:8000/health
HTTP/1.1 200 OK
server: uvicorn
content-length: 15
content-type: application/json
x-request-id: 98737e95
x-process-time: 0.5ms
vary: Origin

{"status":"ok"}
```

What each part does:

- `/health` does not touch the database or need a token. A load balancer or a person with `curl` uses it to ask "is the server up?".
- `x-request-id` and `x-process-time` were not written by the route. The **middleware** added them on the way out ([section 7](#7-errors-security-and-the-outermost-layers)). Every answer from this backend has them.

**3. What the backend consists of, in numbers**

The code (counted from the running app):

```text
49 HTTP endpoints (auth 5, wallets 6, members 11, categories 3, expenses 5, balances 4,
                   budgets 3, recurring 4, imports 2, history 5, health 1)
 2 websockets     /ws/wallets/{id}?token=...   /ws/me?token=...
14 tables of data (plus alembic's own bookkeeping table, alembic_version)
32 foreign keys
```

What each part does:

- The counts come from the app's own `/openapi.json` (endpoints) and from the database (tables and foreign keys), not from reading the code.
- The two websockets are not in `/openapi.json`; they are counted from `app/api/ws.py`.

### Connecting back

The three-program split is why doc 1 could describe every rule as "the backend checks". The next sections open the middle box: [section 2](#2-the-backend-in-layers-and-why) shows how the FastAPI app is organised inside, and [section 8](#8-the-frontend-in-layers) does the same for the React box.

---

## 2. The backend in layers, and why

### Simple version

The backend code is split into **layers**, like floors of a building. Each floor has one kind of job and only talks to the floor below it:

- **api** (routes) reads the request and returns the answer. No rules, no SQL.
- **services** hold the rules: who may do what, what is allowed, what to record and announce.
- **repositories** hold every SQL query. No rules, no HTTP.
- **models** are the Python classes that mirror the tables.

Beside the stack there are three helper packages: **domain** (pure rules like "how to split ₹100 three ways"), **schemas** (the shapes of requests and answers) and **core** (plumbing every layer uses).

### Real-life example

A bank branch. The **counter clerk** (api) takes your slip and hands back a receipt; the clerk does not decide anything. The **manager** (service) decides: is this account yours, is the amount allowed, who must be told. The **vault staff** (repository) fetch and store the actual cash. Nobody except the vault staff touches the vault, and nobody except the manager decides. If the bank changes how its vault works, the counter does not notice.

### Real-world use case

This is the standard shape of production backends (it has many names: layered architecture, clean architecture, hexagonal). The practical payoff is testing and change: a rule can be tested without a web server, a query can be rewritten without touching a rule, and a new kind of client (say a mobile app) reuses the same services. The series covered the idea in [doc 06](../docs/06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md#2-the-four-layers-in-plain-words); this project is the same idea at full size.

### Technical deep dive

![The layers of the Shared Wallet backend. api (routes) reads the request, calls one service method and returns the answer, with no rules and no SQL. services (business logic) hold the rules and own the transaction. repositories (database access) hold every SELECT and INSERT. models are the Python classes for the 14 tables, above PostgreSQL. schemas, domain and core are used by several layers: schemas describe requests and answers, domain holds pure rules, core holds deps, errors, security, middleware, realtime and the scheduler](../diagrams/wallet_arch_layers.png)

**How to read this diagram:** solid arrows are the main road a request travels: **api → services → repositories → models → PostgreSQL**. Dashed arrows are "also uses": the routes and services use the `schemas` shapes, services call `domain` rules. Dotted arrows go to `core`, the plumbing that every layer uses. A layer may use the layers below it, never the ones above.

**1. What each layer may import (the real import matrix)**

The code (produced by reading the `import` lines of every file under `app/`; `/tmp` script `layers07.py`, run for this doc):

```text
package        imports from
main           api, config, core, database
api            config, core, database, models, repositories, schemas, services
services       config, core, database, domain, models, repositories, schemas
repositories   domain, models
schemas        domain
domain         (nothing from app)
models         (nothing from app)
core           config, database, domain, models, services
config         (nothing from app)
database       config

imports written inside a function (not at the top of the file):
app/core/scheduler.py: app.services.history
app/core/scheduler.py: app.services.recurring
```

What each part does:

- Read a row as "this package imports from these packages". `domain`, `models` and `config` import **nothing** from the rest of the app, so they can never end up in a circle.
- `repositories` imports only `domain` (just the `Role` enum) and `models`. It does not know services exist.
- `schemas` imports `domain` for one constant (`MAX_AMOUNT_PAISE`, the biggest allowed expense) so the size check lives in one place.
- `api` imports services and schemas, but two files bend the rule on purpose: `api/expenses.py` imports `ExpenseFilters` from `repositories` (the list filter is a plain data class the route fills in from the query string), and `api/ws.py` imports `SessionLocal` and `User` (it opens a short session of its own just to check the token; holding a session open for the whole life of a websocket would tie up the connection pool, says the comment in the file).
- `core` imports `services` **only inside two functions** (the last lines of the output). `services` already imports `core`, so doing it at the top of `scheduler.py` would make a circle; the import inside the function is the standard way around it.

**2. The rule of thumb for "where does this code go?"**

The code:

```text
Does it read the request or build the HTTP answer?                api/
Is it a decision (who may, what is allowed, what to announce)?    services/
Is it a SELECT / INSERT / UPDATE?                                 repositories/
Is it pure arithmetic or pure rule, with no database at all?      domain/
Is it the shape of JSON going in or out?                          schemas/
Is it plumbing that many layers share?                            core/
```

What each part does:

- The same question settles every new feature. "A member can't edit someone else's expense" is a decision: a service. "Find the expenses between two dates" is a query: a repository. "Split ₹100 three ways so the paise add up" is pure arithmetic: `domain/splits.py`, which can be tested without a database at all.
- **Services own the transaction.** Each service method is one use case and ends with a single `commit()`. The repositories never commit; they only add and query. That is how "save the expense **and** the history line **and** the notifications" is all-or-nothing.

**3. Why not one big file?**

The code (what the alternative looks like, in words):

```text
@app.post("/wallets/{id}/expenses")
def add_expense(...):
    check token -> look up user -> look up membership -> check role ->
    validate the category -> compute the shares -> INSERT expense -> INSERT shares ->
    INSERT history -> INSERT notifications -> check the budget -> COMMIT -> push to websockets
```

What each part does:

- That works for one route. But there are 49 routes, and `edit expense`, `delete expense`, `import statement` and `recurring bill` all need the same middle steps (role check, split, history, notify). In layers, each step exists once and every route reuses it.
- Mixing HTTP, rules and SQL in one function also makes each hard to test alone: you could not test the split rule without a web server and a database.

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) listed who can do what; in the backend, each row of that table is one `require_...` call in a service. [Section 3](#3-one-request-through-every-layer) now follows one request through all six layers with real output, so each layer in this section appears with a real function name.

---

## 3. One request through every layer

### Simple version

When Priya adds an expense, the request passes through the layers in a fixed order: **middleware → dependencies → route → service → repositories → commit → answer**. Each stop does one small job, and the next stop trusts that the previous one did its job.

### Real-life example

Posting a parcel: the **post office door** checks the parcel is a legal size (middleware and pydantic), the **clerk** looks up your account and your address book (dependencies), the **sorting manager** applies the rules (service), the **warehouse** shelves it (repository), and only when it is shelved does the **bell ring** for the receiver (commit, then the live message).

### Real-world use case

Following one request end to end is how engineers debug and how interviewers probe: "what happens when a request arrives?" is one of the most common backend questions. The answer that impresses is the real one: where the session opens, where the user is found, where the permission check is, where the transaction commits, and where the response is built.

### Technical deep dive

![One POST request through the backend, nine steps from top to bottom: 1. the browser sends POST /wallets/1/expenses with a bearer token and a JSON body; 2. middleware does the CORS check, gives the request an id and starts a timer; 3. dependencies open a database session, find the user from the token, find the membership and role, and build the service; 4. the route add_expense receives the body that pydantic has already checked and calls service.create; 5. ExpenseService.create checks the role, the open wallet and the category, and builds the shares with domain.compute_shares; 6. repositories add the expense and flush it as INSERTs, with SELECTs for names and categories; 7. the service records a history line, notifies people, queues a live message and checks the budget, all queued and nothing sent yet; 8. commit() saves with COMMIT first and only then sends the queued messages over websockets; 9. the answer is the expense as JSON with status 201, the middleware adds X-Request-ID and get_db closes the session](../diagrams/wallet_arch_request.png)

**How to read this diagram:** read top to bottom; each box is one stop and the colour tells you the layer (blue = api, purple = services and plumbing, yellow = repositories, green = the commit). Step 7 says "all queued, nothing sent yet" and step 8 is where it finally goes out: that gap is the heart of [section 5](#5-live-updates-commit-first-then-tell-people).

**1. The real trace**

The code (the real output of `POST /wallets/1/expenses` as priya, a member, adding "Groceries" ₹900 split equally between ravi, priya and arjun; produced by `calltrace.py`, which runs the real app in one process and records every function of `app/`, every SQL statement and every return value; lines are cut at the right edge where they were very long):

```text
HTTP  POST /wallets/1/expenses   (as priya)
register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
get_db()    [app/database.py:14]
get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
  read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
    -> 2
  SQL  BEGIN
  SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
       params (2)
  -> User(id=2, username='priya')
get_wallet_access(wallet_id=1, user=User(id=2, username='priya'))    [app/core/deps.py:56]
  load_wallet_access(wallet_id=1, user=User(id=2, username='priya'))    [app/core/deps.py:45]
    SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
         params (1, 2)
    SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
         params (1)
    -> WalletAccess(wallet=1, user=2, role=MEMBER)
  -> WalletAccess(wallet=1, user=2, role=MEMBER)
get_service()    [app/api/expenses.py:15]
  ExpenseService.__init__()    [app/services/expenses.py:70]
    BaseService.__init__()    [app/services/base.py:53]
  -> ExpenseService
add_expense(data=ExpenseIn(description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, paid_by_id=2, split_...), access ...
  ExpenseService.create(access=WalletAccess(wallet=1, user=2, role=MEMBER), data=ExpenseIn(description='Groceries', amount_paise=90000, expense_da ...
    require_money_role(access=WalletAccess(wallet=1, user=2, role=MEMBER), action='add expenses')    [app/services/base.py:34]
      can_handle_money(role=Role.MEMBER)    [app/domain/roles.py:12]
        -> True
    ensure_open(access=WalletAccess(wallet=1, user=2, role=MEMBER))    [app/services/base.py:22]
    ExpenseService._check_fields(access=WalletAccess(wallet=1, user=2, role=MEMBER), data=ExpenseIn(description='Groceries', amount_paise=90000, e ...
      CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
        SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.i ...
             params (1, 2)
        -> Category(id=2, name='Groceries')
      -> 'Groceries'
    build_shares(wallet_id=1, amount_paise=90000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=2, value=0), ShareIn(us ...
      WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
        SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
             params (1)
        -> {1: 'owner', 2: 'member', 3: 'member'}
      UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
        SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
             params (1, 2, 3)
        -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
      compute_shares(total_paise=90000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=2, value=0), ShareI ...
        -> {1: 30000, 2: 30000, 3: 30000}
      -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
    ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
    SQL  INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_b ...
         params (1, 'Groceries', 90000, 2027-01-15, ...)
    SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
         params (1, 1, 0, 30000, ...)
    announce_new_expense(service=ExpenseService, expense=Expense(id=1), actor_id=2, actor_name='Priya')    [app/services/expenses.py:57]
      UserRepository.names(user_ids={2})    [app/repositories/users.py:29]
        SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
             params (2)
        -> {2: 'Priya'}
      format_rupees(paise=90000)    [app/domain/money.py:21]
        -> '₹900.00'
      BaseService.record(wallet_id=1, actor_id=2, action='expense.added', entity_type='expense', entity_id=1, summary='Priya added "Groceries" ₹90 ...
      BaseService.notify(user_ids={1, 3}, wallet_id=1, kind='expense_added', message='Priya added "Groceries" ₹900.00, paid...', link='/wallets/1/ ...
      BaseService.broadcast(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/services/base.py:69]
    check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
      BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
             params (1, 2, 'expense.added', 'expense', ...)
        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) SELECT ... FROM (VALUES ...) RETURNING notifications.id, ...
             params (1, 1, 'expense_added', 'Priya added "Groceries" ₹900.00, paid...', ...)
        SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2 ...
             params (1, 2)
    BaseService.commit()    [app/services/base.py:73]
      SQL  COMMIT
      ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'expense_added', message: 'Priya added "Groceries" ₹900.00, paid.. ...
        ConnectionManager.send(channel='user:1', message={type: 'notification', kind: 'expense_added', message: 'Priya added "Groceries" ₹900.00,  ...
      ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', message: 'Priya added "Groceries" ₹900.00, paid.. ...
        ConnectionManager.send(channel='user:3', message={type: 'notification', kind: 'expense_added', message: 'Priya added "Groceries" ₹900.00,  ...
      ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
        ConnectionManager.send(channel='wallet:1', message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:26]
    expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
      UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
        SQL  BEGIN
        SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
             params (1, 2, 3)
        -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
      CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
        SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
             params (2)
        -> {2: 'Groceries'}
      -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
    -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
  -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
SQL  ROLLBACK
HTTP  <- 201   headers: x-request-id=a9a19fdb, x-process-time=56.2ms
HTTP  <- body {"id":1,"wallet_id":1,"description":"Groceries","amount_paise":90000,"expense_date":"2027-01-15","category_id":2,"category_name":"Gr ...
```

What each part does:

- **Indentation is "who called whom".** `ExpenseService.create` is called by `add_expense`, and `require_money_role` is called by `create`. The trace lists the functions of `app/` only. The ones the **framework** calls (the middleware, the dependencies and the route) sit at the left edge, because FastAPI calls them, not our own code.
- `get_db()` runs first: it opens the session. Then `get_current_user` turns the token into `User(id=2, username='priya')` with one SELECT, and `get_wallet_access` finds the membership (`role=MEMBER`) and the wallet with two more. These are all **dependencies**: they ran before the route body, in the order they were needed.
- `add_expense` is the route (`app/api/expenses.py:39`). It does nothing but hand over to `ExpenseService.create`. Notice the route never mentions SQL.
- In `create`, the checks come first: `require_money_role` (a viewer would stop here with a 403), `ensure_open` (an archived wallet would stop here with a 409), `_check_fields` (the category must belong to this wallet). Only then are the shares built: `build_shares` loads the membership roles and names, then hands the pure arithmetic to `domain.compute_shares`, which returns `{1: 30000, 2: 30000, 3: 30000}` paise.
- `ExpenseRepository.add` and the two INSERT lines are the write. The shares are written with **one** INSERT for all three rows, not three INSERTs.
- `announce_new_expense` then calls `record`, `notify` and `broadcast`. These only **add rows to the session and queue messages**; nothing has been committed or sent yet.
- The `INSERT INTO activity` and `INSERT INTO notifications` lines appear under `BudgetRepository.for_category` in the trace. That is an effect of **autoflush**: the session had pending rows, and the next query (the budget lookup) made SQLAlchemy write them first. It is the same transaction either way.
- `BaseService.commit()` prints `SQL COMMIT` **before** any `ConnectionManager` line: the data is saved first, and only then are the three queued messages sent (two to `user:` channels, one to `wallet:1`).
- After the service returns, `expenses_out` builds the answer. It opens a **new** transaction (the second `BEGIN`), because the commit ended the first one.
- The last lines are `get_db() continues after its yield`, then `ROLLBACK`: the response is ready, the session is closed, and the transaction that `expenses_out` opened for its reads (nothing pending in it) is ended. The answer is `201`, with `x-request-id` and `x-process-time` added by the middleware.

**2. The same trace, counted**

The code (from the same trace):

```text
functions of app/ that ran, by package:
  services      14
  core          11
  repositories  8
  domain        3
  database      2
  api           2
  total         40

SQL statements, by kind:
  SELECT        10
  INSERT        4
  BEGIN         2
  COMMIT        1
  ROLLBACK      1
  total         18
```

What each part does:

- **40 functions of the app ran, and 18 SQL statements** (10 SELECT, 4 INSERT, 2 BEGIN, 1 COMMIT, 1 ROLLBACK). The api layer is only 2 of the 40 functions (`get_service` and `add_expense`): the routes really are thin.
- Services (14) and core (11) do most of the running; repositories (8) hold every query; domain (3) is the pure rules (`can_handle_money`, `compute_shares`, `format_rupees`).
- There is no query for "who is the user" inside the service: the dependency already loaded it. This is the payoff of splitting "who is asking" (core) from "what is allowed" (services).

### Connecting back

[Section 2](#2-the-backend-in-layers-and-why) said what each layer is for; this trace shows each one doing it. Doc 4 follows the same path for every button in the app, starting from the React code that sent the request, and doc 3 explains each of these functions line by line.

---

## 4. The data: tables and how they connect

### Simple version

The database has **14 tables**. Think of each as a spreadsheet: `users`, `wallets`, `memberships` (who is in which wallet, with what role), `categories`, `expenses` and `expense_shares` (who owes how much of each expense), `settlements` (payments between people), `budgets` and `budget_alerts`, `recurring_bills`, `import_jobs`, `invites`, `activity` (the history) and `notifications`.

Rows point at each other with **ids**, like a list of friends' phone numbers: an expense row does not contain Priya's name, it contains Priya's id.

### Real-life example

A filing cabinet with one drawer per kind of paper. The expense slip says "paid by person #2, category #4, wallet #1". To read it you open the `users`, `categories` and `wallets` drawers and look those numbers up. Changing Priya's display name means editing one card in the `users` drawer, and every slip shows the new name immediately.

### Real-world use case

This is **relational modelling**, and interviewers expect you to talk about it: one-to-many (a wallet has many expenses), many-to-many (users and wallets, through `memberships`), foreign keys that make a dangling reference impossible, unique constraints that make a duplicate impossible, and money stored as whole numbers (paise) so that no rounding error can appear.

### Technical deep dive

![The 14 tables, drawn as arrows from the table that holds a foreign key to the table it points at. users, memberships, wallets and invites are on the top row; categories, settlements, activity and notifications on the second row; expenses, budgets and recurring_bills on the third; expense_shares, budget_alerts and import_jobs on the bottom. expenses, recurring_bills, budgets and budget_alerts point at categories; expense_shares points at expenses with a cascade delete; expenses point at recurring_bills and import_jobs with dashed lines because those links are optional. A note says the arrows to wallets and users are not drawn, because almost every table has them](../diagrams/wallet_arch_data.png)

**How to read this diagram:** an arrow `A → B` means "table A has a column that stores the id of a row in table B" (a **foreign key**). A dashed arrow means the column may be empty (`NULL`): an expense does not have to come from a recurring bill or an import. The arrows to `wallets` and `users` are left out, because nearly every table has a `wallet_id` and most have a user id, and drawing them would bury the picture.

**1. The real table list**

The code (read from the migrated database, `shared_wallet_test`, with the column count of each table):

```text
table             columns
activity              9
alembic_version       1
budget_alerts         6
budgets               5
categories            5
expense_shares        5
expenses             16
import_jobs          12
invites               7
memberships           5
notifications         8
recurring_bills      14
settlements          10
users                 6
wallets               5
```

What each part does:

- 14 app tables, plus `alembic_version`, which has one row recording which migration the database is at ([doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md#1-the-problem-create_all-doesnt-solve) explained why).
- `expenses` is the widest table at 16 columns: it carries the amount, the date, the split type, who paid, who created it, the soft-delete flag and the version number.
- `recurring_bills` (14) and `import_jobs` (12) are wide because each stores a whole workflow's state: when the bill is next due, how many rows of a statement were added, which rows had problems.

**2. The design choices behind the tables**

The code:

```text
money is an integer number of paise    (₹900.00 is stored as 90000)
expenses.deleted is a flag             (a deleted expense is hidden, never removed)
expenses.version is a counter          (two people editing the same expense: the second save gets a 409)
activity is append-only                (history lines are added, never edited or deleted)
budget_alerts has a unique key         (category, month, level): an alert fires once per level per month
balances are not stored                (always worked out from expenses and settlements)
```

What each part does:

- **Paise as integers.** Floating-point money (`0.1 + 0.2`) drifts; integers do not. The split rule hands out the leftover paise one by one, so the shares always add up to the total exactly. The screens convert to "₹900.00" only for display (`format_rupees` on the backend, `lib/money.ts` on the frontend).
- **Soft delete.** Deleting an expense sets `deleted = true`; balances and lists skip it, and the activity log can still say what was deleted and by whom.
- **Optimistic locking with `version`.** The edit request carries the version it started from. If someone saved in between, the version no longer matches and the answer is `409 conflict: This expense was changed by someone else, reload it` (a real answer, shown in [section 7](#7-errors-security-and-the-outermost-layers)). The ORM does this with one setting (`version_id_col`).
- **A unique key for alerts.** The database itself refuses a second "Groceries, December, 80%" row. Two requests racing to create the same alert cannot both succeed, which is stronger than "check first, then insert".
- **Balances are never stored.** A stored balance can drift from the expenses it came from; a computed one cannot. `load_balances` in `services/base.py` sums what was paid, what was owed and what was settled.

**3. The 32 foreign keys**

The code (from the database, one line per foreign key):

```text
activity.actor_id -> users.id
activity.wallet_id -> wallets.id
budget_alerts.category_id -> categories.id
budget_alerts.wallet_id -> wallets.id
budgets.category_id -> categories.id
budgets.wallet_id -> wallets.id
categories.wallet_id -> wallets.id
expense_shares.expense_id -> expenses.id
expense_shares.user_id -> users.id
expenses.category_id -> categories.id
expenses.created_by_id -> users.id
expenses.import_id -> import_jobs.id
expenses.paid_by_id -> users.id
expenses.recurring_bill_id -> recurring_bills.id
expenses.wallet_id -> wallets.id
import_jobs.uploaded_by_id -> users.id
import_jobs.wallet_id -> wallets.id
invites.invited_by_id -> users.id
invites.user_id -> users.id
invites.wallet_id -> wallets.id
memberships.user_id -> users.id
memberships.wallet_id -> wallets.id
notifications.user_id -> users.id
notifications.wallet_id -> wallets.id
recurring_bills.category_id -> categories.id
recurring_bills.created_by_id -> users.id
recurring_bills.paid_by_id -> users.id
recurring_bills.wallet_id -> wallets.id
settlements.created_by_id -> users.id
settlements.from_user_id -> users.id
settlements.to_user_id -> users.id
settlements.wallet_id -> wallets.id
```

What each part does:

- Each line is `table.column -> table.id`. The database refuses to save a row that points at an id that does not exist, and refuses to delete a row that others point at (except where `ON DELETE CASCADE` is set: deleting an expense deletes its shares).
- Count them: every table that belongs to a wallet has a `wallet_id` line. That one column is also how the code enforces **isolation**: every query is filtered by the wallet the caller is a member of.

### Connecting back

[Doc 1 section 2](01%20app%20overview.md#2-people-accounts-and-wallets) described people and wallets in words; here they are `users`, `wallets` and `memberships`. [Doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md) covered how a migration creates tables; the one real migration of this project is `alembic/versions/..._create_tables.py` (254 lines), explained line by line in doc 3.

---

## 5. Live updates: commit first, then tell people

### Simple version

When Priya adds an expense, Ravi and Arjun's screens change without them clicking anything. The backend does it in a strict order: **save first, announce second**. While saving, it only writes the announcements on a to-do list (the **outbox**). When the save is final, it works through the list.

### Real-life example

A shop assistant takes your order and writes "tell the warehouse" on a sticky note. They finish the sale at the till first. Only after the payment goes through do they pick up the phone. If the payment fails, the sticky note is thrown away, and the warehouse never hears about a sale that did not happen.

### Real-world use case

This is the **transactional outbox** idea, used wherever "do a database change and also tell someone" must not disagree: sending emails after an order, publishing to a queue, pushing to a websocket. The bug it prevents is "ghost news": a notification for something that was rolled back. The ordering is also what makes a refresh safe: when Ravi's screen reloads in response to the message, the new expense is already in the database.

### Technical deep dive

![Live updates. Priya's browser POSTs to /wallets/1/expenses. ExpenseService.create flushes the rows inside the open transaction, not yet visible to others. From there, the queued messages sit in the outbox, a list inside the service: ('user', 1, notification), ('user', 3, notification) and ('wallet', 1, expense_added). If an error happens, the outbox is simply dropped. If all goes well, commit() first does await db.commit() and only then goes through the outbox. The ConnectionManager has channels wallet:1, user:1 and user:3. Ravi's browser has a socket on user:1 (the bell goes up by one) and on wallet:1 (reload the lists); Arjun's browser has sockets on user:3 and wallet:1](../diagrams/wallet_arch_live.png)

**How to read this diagram:** follow the arrows from the top. The yellow box is the outbox; the green box is the single moment where the order matters. The red box on the right is the road not taken: if anything fails before the commit, the list is dropped and nobody is told.

**1. The outbox, in the real code**

The code (`app/services/base.py`, lines 50-81, real):

```text
50  class BaseService:
51      """ shared plumbing: the session, history lines, notifications, and live messages sent only after commit """
52  
53      def __init__(self, db: AsyncSession):
54          self.db = db
55          self._outbox: list[tuple[str, int, dict]] = []
56  
57      def record(self, wallet_id: int, actor_id: int | None, action: str, entity_type: str, entity_id: int | None,
58                 summary: str, changes: dict | None = None) -> None:
59          """ adds one line to the wallet's activity history (same transaction as the change itself) """
60          self.db.add(Activity(wallet_id=wallet_id, actor_id=actor_id, action=action, entity_type=entity_type,
61                               entity_id=entity_id, summary=summary, changes=changes or {}))
62  
63      def notify(self, user_ids, wallet_id: int | None, kind: str, message: str, link: str = "") -> None:
64          """ a notification row per person, plus a live "your bell changed" message after commit """
65          for user_id in set(user_ids):
66              self.db.add(Notification(user_id=user_id, wallet_id=wallet_id, kind=kind, message=message, link=link))
67              self._outbox.append(("user", user_id, {"type": "notification", "kind": kind, "message": message}))
68  
69      def broadcast(self, wallet_id: int, message: dict) -> None:
70          """ queues a message for everyone with the wallet open """
71          self._outbox.append(("wallet", wallet_id, message))
72  
73      async def commit(self) -> None:
74          """ saves everything, then sends the queued messages; a rollback means nothing was announced (fastapi doc 09 section 10) """
75          await self.db.commit()
76          outbox, self._outbox = self._outbox, []
77          for target, target_id, message in outbox:
78              if target == "wallet":
79                  await manager.to_wallet(target_id, message)
80              else:
81                  await manager.to_user(target_id, message)
```

What each part does:

- Lines 53-55: every service instance gets its own empty `_outbox` list. It is per request, so one person's pending messages can never mix with another's.
- Lines 57-61 (`record`): adds a history row to the **session**. Nothing is sent; the row is saved by the commit, in the same transaction as the expense.
- Lines 63-67 (`notify`): adds a notification row for each person **and** queues a live "your bell changed" message for them. `set(user_ids)` makes sure nobody is notified twice.
- Lines 69-71 (`broadcast`): queues one message for everyone who has the wallet open.
- Lines 73-81 (`commit`): `await self.db.commit()` comes **first**. Only after it returns do lines 76-81 take the list, empty it, and send each message. If `commit()` raises, execution never reaches line 76: the messages are never sent.

**2. Who is listening where**

The code (`app/core/realtime.py`, lines 8-45, real; the class that remembers sockets):

```text
 8  class ConnectionManager:
 9      """ remembers who is listening on which channel: "wallet:3" for a wallet screen, "user:7" for one person's bell """
10  
11      def __init__(self) -> None:
12          self.channels: dict[str, set[WebSocket]] = {}
13  
14      async def connect(self, channel: str, websocket: WebSocket) -> None:
15          """ accepts the socket and adds it to the channel """
16          await websocket.accept()
17          self.channels.setdefault(channel, set()).add(websocket)
18  
19      def disconnect(self, channel: str, websocket: WebSocket) -> None:
20          """ forgets the socket; drops the channel when nobody is left """
21          sockets = self.channels.get(channel, set())
22          sockets.discard(websocket)
23          if not sockets:
24              self.channels.pop(channel, None)
25  
26      async def send(self, channel: str, message: dict) -> None:
27          """ sends one json message to everyone on the channel; a dead socket is dropped, not fatal """
28          for websocket in list(self.channels.get(channel, set())):
29              try:
30                  await websocket.send_json(message)
31              except Exception:
32                  log.info("dropping a closed socket on %s", channel)
33                  self.disconnect(channel, websocket)
34  
35      async def to_wallet(self, wallet_id: int, message: dict) -> None:
36          """ everyone who has this wallet open """
37          await self.send(f"wallet:{wallet_id}", message)
38  
39      async def to_user(self, user_id: int, message: dict) -> None:
40          """ every open tab of one person """
41          await self.send(f"user:{user_id}", message)
42  
43  
44  # one manager for the whole process (fastapi doc 09 section 5)
45  manager = ConnectionManager()
```

What each part does:

- `channels` (line 12) is a dictionary from a **channel name** to the set of open sockets on it. Two kinds of channel exist: `wallet:3` (everyone with wallet 3's screens open) and `user:7` (all of one person's open tabs).
- `connect` (lines 14-17) accepts a socket and files it under its channel; `disconnect` (19-24) removes it and deletes the channel when empty.
- `send` (26-33) sends to every socket on a channel; a socket that fails is dropped and does not stop the others.
- `manager = ConnectionManager()` (line 45), with `to_wallet` (35-37) and `to_user` (39-41) as the two ways to address a channel, is **one object for the whole process**. This is also the design's limit: it only works while there is **one** backend process. With two processes, a message sent in one would never reach a socket held by the other; the usual fix is a shared broker such as Redis, which this project deliberately leaves out.

**3. The frontend's side**

The code (what the React app does with these messages):

```text
useSocket("/ws/wallets/1")  -> every message bumps a "version"; screens that depend on it load again
                               (a budget_alert also shows a banner; import_progress is ignored here,
                                only the Import screen shows it)
useSocket("/ws/me")         -> every message bumps the bell's version; the notification count loads again
```

What each part does:

- The `useSocket` hook (`src/hooks/useSocket.ts`) opens a websocket, calls a function for each message, and **reconnects** after two seconds when the connection drops. The `BellContext` listens on `/ws/me`; `WalletLayout` listens on `/ws/wallets/{id}`. Browsers cannot add an `Authorization` header to a websocket, so the token goes in the address (`?token=`).
- The messages are hints, not data. The screen does not read the numbers out of the message; it asks the API again. That keeps one source of truth and means a missed message is repaired by the next reload. After a reconnect the hook sends itself a `reconnected` message, so pages reload whatever they missed.

**4. The one message that does not wait for the commit**

The code (`app/services/imports.py`, lines 178-180, real):

```text
178              if (number - 1) % 10 == 0 or number - 1 == len(rows):
179                  # progress is not saved data, so it goes out at once rather than after commit
180                  await manager.to_wallet(wallet_id, {"type": "import_progress", "import_id": job.id, "row": number - 1, "total": len(rows)})
```

What each part does:

- During a statement import, an `import_progress` message goes out every 10 rows (and after the last one) **at once**, straight to the manager, without the outbox. The comment says why: progress is not saved data; there is nothing to "un-announce" if the import later fails.
- Everything that **is** saved data (the final `import_finished`, the notification) still goes through the outbox and is sent only after `commit()`.

### Connecting back

[Doc 1 section 11](01%20app%20overview.md#11-live-updates) described the behaviour; this is the mechanism. The ordering rule was introduced in [doc 09 section 10](../docs/09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit); this project applies it everywhere through `BaseService.commit()`.

---

## 6. Work that happens without a request

### Simple version

Two kinds of work run **without** anyone pressing a button:

- **The scheduler** wakes up when the app starts and then every hour. It adds any recurring bills that are due (rent on the 1st) and deletes notifications older than 90 days.
- **A statement import** starts when someone uploads a file, but the slow part (reading every row) happens **after** the answer was already sent, so the screen never freezes.

### Real-life example

The scheduler is the **alarm clock on the kitchen wall**: every hour it rings, and the house checks "is rent due?". The import is like **handing in a form at a counter**: the clerk stamps "received" and gives you a slip straight away, then processes the pile behind the counter while you leave.

### Real-world use case

Every product has these: nightly reports, expiring sessions, welcome emails, video processing, CSV imports. Two standard answers exist: an in-process loop and background tasks (small, no extra software, what this project uses), or a separate worker with a queue (Celery, RQ, cloud queues) when the work must survive restarts or run on many machines. Knowing where the first stops being enough is a common interview question.

### Technical deep dive

![Two kinds of background work. A, the scheduler, started in lifespan in main.py: scheduler_loop(3600) runs run_jobs_once() and then sleeps an hour; each job runs in its own session: RecurringService.run_due(today) adds an expense for each active bill that is due, moves next_due_date and catches up missed days; NotificationService.cleanup() deletes notifications older than 90 days. B, a statement import: POST /wallets/1/imports saves the file as an import_jobs row with status pending and answers at once; ImportService.process(job_id) runs after the response with its own session; every row becomes an expense, a progress websocket message goes out every 10 rows, import_finished is sent at the end, and the status becomes done or failed. Both write to PostgreSQL](../diagrams/wallet_arch_jobs.png)

**How to read this diagram:** the two dashed frames are two separate mechanisms. Frame **A** (top) is time-driven: it starts itself. Frame **B** (bottom) is event-driven: a request starts it, then the request ends and the work continues. Both end at the same database.

**1. Starting the scheduler (the lifespan)**

The code (`app/main.py`, lines 21-32, real):

```text
21  @asynccontextmanager
22  async def lifespan(app: FastAPI):
23      """ start-up: launch the scheduled job; shut-down: stop it and close database connections """
24      task = None
25      if settings.run_scheduler and not settings.testing:
26          task = asyncio.create_task(scheduler_loop(settings.scheduler_interval_seconds))
27      yield
28      if task:
29          task.cancel()
30          with suppress(asyncio.CancelledError):
31              await task
32      await engine.dispose()
```

What each part does:

- Everything before `yield` (lines 24-26) runs once at **start-up**; everything after it (lines 28-32) runs once at **shut-down**. This replaces the older `on_event("startup")` hooks.
- Line 25: the scheduler starts only if `run_scheduler` is true **and** `testing` is false. In the tests it is off, so a test never finds a surprise expense added by a background loop.
- Line 26 starts `scheduler_loop` as a background task; `asyncio.create_task` returns immediately, and the loop keeps running beside the web server.
- Lines 28-32: on shut-down the loop is cancelled, the cancellation is waited for and ignored (`suppress`), and `engine.dispose()` closes every database connection.

**2. One pass of the scheduled work**

The code (`app/core/scheduler.py`, lines 10-31, real):

```text
10  async def run_jobs_once(today: date | None = None) -> dict:
11      """ one pass of the scheduled work: due recurring bills, then old notifications """
12      # imported here because services import core; importing at the top would make a circle
13      from app.services.history import NotificationService
14      from app.services.recurring import RecurringService
15  
16      async with SessionLocal() as db:
17          added = await RecurringService(db).run_due(today or date.today())
18      async with SessionLocal() as db:
19          removed = await NotificationService(db).cleanup()
20      log.info("scheduled jobs: %s recurring expenses added, %s old notifications removed", added, removed)
21      return {"recurring_added": added, "notifications_removed": removed}
22  
23  
24  async def scheduler_loop(interval_seconds: int) -> None:
25      """ runs the jobs at start-up and then every interval; one failure doesn't stop the loop """
26      while True:
27          try:
28              await run_jobs_once()
29          except Exception:
30              log.exception("scheduled jobs failed; trying again next time")
31          await asyncio.sleep(interval_seconds)
```

What each part does:

- `run_jobs_once` opens a **separate** session for each job (lines 16 and 18). A failure in one job does not roll back the other.
- The `from app.services...` imports (lines 13-14) sit inside the function, for the circular-import reason from [section 2](#2-the-backend-in-layers-and-why).
- `scheduler_loop` (lines 24-31) catches every exception, logs it and carries on after the sleep: one bad day must not stop the loop for ever. The first pass runs immediately at start-up, then once per `scheduler_interval_seconds` (3600).
- Inside `RecurringService.run_due`, each due bill is **locked** (`FOR UPDATE SKIP LOCKED`, so a second process skips a bill that is already being handled) before it is processed, and an expense for a given due date is added only if none exists yet. Running the job twice, or from two processes, therefore cannot add the same rent twice (the test `test_added_once_on_the_due_date_even_if_the_job_runs_twice` checks this).

**3. The import, in the order it happens**

The code (the real names, from `app/api/imports.py` and `app/services/imports.py`):

```text
POST /wallets/1/imports       (a file)
  -> ImportService.start(...)         saves an import_jobs row, status "pending"
  -> background.add_task(run_import, job.id, today)
  <- 202 Accepted                     the answer goes out now
  ... after the response ...
  run_import(job_id, today)           opens ITS OWN session
    -> ImportService.process(job_id, today)
         status "running"  -> one expense per row  -> status "done"  (or "failed")
         -> one websocket message: {"type": "import_finished", ...}
```

What each part does:

- `start` stores the file bytes and returns at once; this is what the browser waits for.
- FastAPI's `BackgroundTasks` runs `run_import` after the response has been sent. The request's session is already closed by then, which is why `run_import` opens its own.
- The statuses are `pending`, `running`, `done` and `failed`. While the rows are processed, an `import_progress` message goes out every 10 rows; at the end `import_finished` tells the screen to look again.
- The whole file is **one transaction** ("a crash adds nothing", says the docstring of `process`). If anything unexpected goes wrong, the session is rolled back, the outbox is cleared, and a **new** small transaction marks the job `failed`, notifies the uploader and announces it. A bad row (an empty description, a future date, a duplicate) is not a failure: it is listed in the job's `problems` and the other rows are added.
- If the whole process dies in the middle, the job stays `running` for ever. A queue with a worker would resume it; `BackgroundTasks` does not. That is the trade-off of keeping everything in one process.

### Connecting back

[Doc 1 sections 12 and 13](01%20app%20overview.md#12-recurring-bills) described the behaviour of both. `BackgroundTasks` were introduced in [doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08); the lifespan is the modern replacement for startup events.

---

## 7. Errors, security and the outermost layers

### Simple version

Every failure comes back in **one shape**: `{"error": "<code>", "detail": "<message>"}`. The frontend only has to understand one shape. The outermost layers (CORS and the request-id middleware) wrap every answer, including the error ones.

### Real-life example

A customer-service desk that always answers on the same printed form: a "reason code" box and a "what to do" box. Whether you were refused entry, asked for a missing document or sent to the wrong desk, the form looks the same, so the person reading it always knows where to look.

### Real-world use case

A uniform error format is what lets a frontend show a good message for every failure, lets monitoring group errors by `error` code, and lets mobile and web clients share one handler. It is also a security habit: asking for a wallet you are not in is answered `404 Wallet not found`, the same as for a wallet that does not exist, so a stranger cannot even tell which ids are real.

### Technical deep dive

**1. The six real answers**

The code (real requests against the running app; the one very long line, the validation error, is cut at the right edge):

```text
401 no token
  GET /auth/me  (no token)
  -> 401 {"error":"not_authenticated","detail":"Not authenticated"}

404 a wallet that is not yours (or does not exist)
  GET /wallets/999/expenses  (as priya)
  -> 404 {"error":"not_found","detail":"Wallet not found"}

403 a member tries an owner-only action
  PUT /wallets/1/archive  (as priya)
  -> 403 {"error":"permission_denied","detail":"Only the owner can archive the wallet"}

422 a rule broken: a date in the future
  POST /wallets/1/expenses  (as priya)
  -> 422 {"error":"rule_broken","detail":"The date can't be in the future"}

422 the request has the wrong shape
  POST /wallets/1/expenses  (as priya)
  -> 422 {"error":"validation_error","detail":"amount_paise: Field required","fields":[{"field":"amount_paise","message":"Field required"},{"field":"expense_date","me ...

409 saving an old copy: someone else saved first
  PUT /wallets/1/expenses/1  (as priya)
  -> 409 {"error":"conflict","detail":"This expense was changed by someone else, reload it"}
```

What each part does:

- `not_authenticated` (401): no token, a bad token or an expired one. The answer carries `WWW-Authenticate: Bearer`.
- `not_found` (404): not yours **or** does not exist: deliberately indistinguishable.
- `permission_denied` (403): you are in the wallet, but your role cannot do this.
- `rule_broken` (422): the shape was fine but a business rule was not (a date in the future, a split that does not add up).
- `validation_error` (422): the shape was wrong. pydantic found the problem before any of our code ran. Our handler lists every bad field in `fields`, so a form can mark each one.
- `conflict` (409): the request clashes with the current state (here, an old copy of an expense was saved).

**2. How the app is assembled**

The code (`app/main.py`, lines 47-65, real):

```text
47  def create_app() -> FastAPI:
48      """ builds the app: middleware, error handlers and every router """
49      app = FastAPI(title="Shared Wallet", version="1.0.0", lifespan=lifespan)
50      register_middleware(app)
51      # added last, so it is the outermost layer and even error responses get cors headers (fastapi doc 11)
52      app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
53                         allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Request-ID"])
54      register_error_handlers(app)
55      app.add_exception_handler(RequestValidationError, validation_error_handler)
56      app.add_exception_handler(IntegrityError, integrity_error_handler)
57      for module in (auth, wallets, members, categories, expenses, balances, budgets, recurring, imports, history, ws):
58          app.include_router(module.router)
59  
60      @app.get("/health", tags=["health"])
61      async def health():
62          """ for a load balancer or a quick check that the server is up """
63          return {"status": "ok"}
64  
65      return app
```

What each part does:

- Line 49 creates the app and attaches the `lifespan` from [section 6](#6-work-that-happens-without-a-request).
- Line 50 adds the request-id and timing middleware. Lines 52-53 add **CORS afterwards**. Middleware added last is the **outermost**, so CORS wraps everything: even an error answer gets the headers the browser needs. If CORS were inside, a crash would reach the browser without them and show up as a confusing "CORS error" instead of the real one ([doc 11 section 4](../docs/11%20fastapi%20middleware%20in%20depth_1.md#4-more-than-one-middleware-the-order-they-run-in) is the order rule).
- Line 54 registers the handler for every `AppError` (`NotAuthenticated`, `PermissionDenied`, `NotFound`, `Conflict`, `RuleBroken`; in `core/errors.py` each class is just a status code and a code word). Lines 55 and 56 add two more handlers: one that reshapes pydantic's 422, one that turns a database `IntegrityError` into a 409.
- Lines 57-58 mount the 11 routers; lines 60-63 add `/health`.
- Line 68 (`app = create_app()`) is what `uvicorn app.main:app` finds.

**3. The middleware that surrounds every request**

The code (`app/core/middleware.py`, lines 11-29, real):

```text
11  def register_middleware(app: FastAPI) -> None:
12      """ adds the request-id and timing middleware (fastapi doc 11) """
13  
14      @app.middleware("http")
15      async def request_id_and_timing(request: Request, call_next):
16          """ gives every request an id, times it, and turns a crash into a clean 500 """
17          request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
18          start = time.perf_counter()
19          try:
20              response = await call_next(request)
21          except Exception:
22              # without this, a crash skips the lines below and the 500 has no request id (fastapi doc 11)
23              log.exception("request %s crashed: %s %s", request_id, request.method, request.url.path)
24              response = JSONResponse({"error": "server_error", "detail": "Something went wrong"}, status_code=500)
25          took_ms = (time.perf_counter() - start) * 1000
26          response.headers["X-Request-ID"] = request_id
27          response.headers["X-Process-Time"] = f"{took_ms:.1f}ms"
28          log.info("%s %s %s -> %s in %.1fms", request_id, request.method, request.url.path, response.status_code, took_ms)
29          return response
```

What each part does:

- Line 17: the request id is the caller's own `X-Request-ID` if it sent one, otherwise the first 8 characters of a fresh uuid.
- Lines 19-24: the whole inner app runs inside a `try`. A crash is logged with the id and turned into a clean `{"error":"server_error"}` 500, so even a crash returns a request id.
- Lines 25-28: the timing and the id go on the response header, and one log line per request records method, path, status and time.

**4. Who can see what**

The code (the three checks, in the order they run):

```text
1. Is there a valid token?                       get_current_user   -> else 401
2. Is this person a member of THIS wallet?       get_wallet_access  -> else 404
3. Does the role allow this action?              service            -> else 403
```

What each part does:

- Check 2 comes before check 3 on purpose: a non-member gets a 404 and never learns anything about the wallet, even that it exists.
- The frontend also hides buttons by role (`lib/roles.ts`), but that is only manners; these three backend checks are the protection.

### Connecting back

[Doc 1 section 17](01%20app%20overview.md#17-rules-for-tricky-situations) listed the tricky cases; each one maps to one of these six answers. The handler mechanism was built in [doc 08 section 3](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response).

---

## 8. The frontend in layers

### Simple version

The React app has the same habit as the backend: small folders with one job each, talking in one direction. `pages/` are the 14 screens of doc 1 plus `WalletLayout`, the frame shared by a wallet's tabs. `components/` are pieces used on many screens. `auth/` shares who is logged in. `hooks/` are the reusable helpers for loading data and listening to the websocket. `api/` is the **only** place that knows the backend's addresses. `lib/` is tiny pure helpers.

### Real-life example

A theatre: the **stage** (pages) is what the audience sees; **props and costumes** (components) are used in many scenes; the **stage manager** (auth contexts) keeps track of who is on stage; and one **door to the outside** (the api folder) is the only way anyone talks to the box office.

### Real-world use case

Keeping "how to talk to the server" in one folder means a change of server address, a new header or a new way to handle errors is made in one file, not in fifteen screens. It also keeps the screens short and readable: a screen says `endpoints.addExpense(...)`, not "build a URL, set a header, parse JSON, handle 401".

### Technical deep dive

![The frontend. main.tsx wraps the app in StrictMode, BrowserRouter and AuthProvider, then App. App.tsx maps addresses to screens and RequireAuth guards the logged-in ones. pages (14 screens plus WalletLayout) use components (AppLayout, Feedback, SplitEditor), lib (money, dates, roles), hooks (useLoad: fetch with loading and error; useSocket: live messages and reconnect) and auth (AuthContext: who is logged in; BellContext: unread count; WalletLayout shares the wallet itself). hooks and auth call api/endpoints.ts, one function per backend endpoint, which calls api/client.ts request(), which handles base url, token, json and errors, and talks to the FastAPI backend. useSocket reaches the backend through a dashed websocket line](../diagrams/wallet_arch_frontend.png)

**How to read this diagram:** the top box is where the app starts (`main.tsx`) and the bottom is the backend. Between them the arrows show "uses". The blue boxes are what the user sees, the yellow ones share state or behaviour, the green ones talk to the backend. The dashed line is the websocket, which skips `endpoints.ts` because it is not a normal request.

**1. The real import matrix of the frontend**

The code (produced by reading the `import` lines of every file under `src/`):

```text
src folder     imports from
main           App, auth, styles
App            auth, components, pages
pages          api, auth, components, hooks, lib
components     api, auth, lib
auth           api, hooks
hooks          api
api            (nothing from src)
lib            api
styles         (nothing from src)
```

What each part does:

- `api` imports **nothing** from the rest of `src`: it is the lowest layer, and anything above may use it.
- `pages` is the top: it imports `api`, `auth`, `components`, `hooks` and `lib`, and nobody imports a page except `App`.
- `auth` imports `api` (to log in) and `hooks` (the bell uses `useSocket`). `hooks` imports only `api`.
- `lib` imports `api` for one thing only (the shared types), and `styles` imports nothing.

**2. Where the state lives**

The code:

```text
AuthContext      the logged-in person and token         (src/auth/AuthContext.tsx)
BellContext      the unread notification count          (src/auth/BellContext.tsx)
WalletContext    the open wallet, its members, role     (defined in src/pages/WalletLayout.tsx)
useLoad          one screen's loading / data / error    (src/hooks/useLoad.ts)
```

What each part does:

- The first three are **contexts**: values many screens need, without passing them through every level ([react doc 05 section 2](../../react/docs/05%20context%20and%20custom%20hooks.md#2-createcontext-and-usecontext)).
- `useLoad` is a **custom hook** ([react doc 05 section 4](../../react/docs/05%20context%20and%20custom%20hooks.md#4-custom-hooks)): each screen calls it to fetch its own data and gets back `loading`, `data` and `error`.
- There is no global store library. The server is the source of truth; screens re-ask it, and the websocket tells them when to.

**3. The single door: `api/client.ts`**

The code (what `request()` does, in order; the real file is 82 lines and is explained in doc 3):

```text
request(method, path, body?, withToken = true)
  1. take the token from localStorage (unless withToken is false)
  2. send  fetch(API_URL + path)  with  Authorization: Bearer <token>  and the body as json
     (a FormData body, for the file upload, is sent as it is)
  3. no answer at all            -> throw ApiError(0, "network", "Can't reach the server. Is the backend running?")
  4. status 204 (nothing to say) -> return undefined
  5. status 401 and a token was sent -> call the handler AuthProvider registered:
                                        forget the token, no user, show "session expired"
  6. any other error status       -> throw ApiError(status, error code, detail) from the backend's {error, detail}
  7. otherwise                    -> return the json
```

What each part does:

- Because the backend always answers errors in one shape ([section 7](#7-errors-security-and-the-outermost-layers)), step 6 is one piece of code for every screen: a screen catches an `ApiError` and shows its message.
- `withToken = false` is used only for logging in: a wrong password also answers 401, and without this a wrong password would look like an expired session (a bug fixed in the project, see doc 3).
- `api/endpoints.ts` holds one object called `api` with one small function per backend endpoint (`api.addExpense(walletId, data)`, `api.editExpense(...)`, ...), each of which calls `request`. The shapes of the data are in `types.ts`, one TypeScript type per pydantic schema.

### Connecting back

The React concepts used here are the ones from the [React series](../../react/docs/04%20routing.md#1-what-a-router-is): routing (doc 04), contexts and hooks (doc 05), the fetch wrapper and websockets (doc 06) and Vite (doc 07). Doc 3 goes through every file; doc 4 follows each button from the page down to this door and through to the database.

---

## 9. The complete folder tree

### Simple version

This is the whole project, folder by folder, with one line on **every** file: what it is and how many lines it has. Files the computer makes by itself (`__pycache__`, `node_modules`, `.venv`, `dist`) are not in git and are left out.

### Real-life example

A house plan with every room and cupboard labelled. You do not read it to learn how to cook; you read it to know which door to open when you need the saucepan.

### Real-world use case

The first thing a new teammate does is read the tree. A tree where every folder name says its job (and where "where does this go?" has a one-sentence answer, as in [section 2](#2-the-backend-in-layers-and-why)) is a sign of a codebase that will stay tidy.

### Technical deep dive

**1. The tree**

The code (generated from the real folder; the number is the line count of the file):

```text
fast_api/project/                                                   the five project docs, and the app
├── 01 app overview.md                                              doc 1: what the app does
├── 02 architecture.md                                              doc 2: this document
└── shared_wallet/                                                  the app itself
    ├── backend/                                                    the FastAPI app, its migrations and its tests (Python)
    │   ├── alembic/                                                database migrations
    │   │   ├── versions/                                           one file per migration
    │   │   │   └── 2026_12_13_1433-eae4d3bc05ef_create_tables.py   the one migration: creates all 14 tables, indexes and constraints  [254 lines]
    │   │   ├── env.py                                              tells alembic which database and which tables (the models) to compare  [43 lines]
    │   │   └── script.py.mako                                      the template for every new migration file  [28 lines]
    │   ├── app/                                                    the application package
    │   │   ├── api/                                                ROUTES: the thin layer that reads a request and returns an answer
    │   │   │   ├── __init__.py                                     marks the routers folder as a package  [1 line]
    │   │   │   ├── auth.py                                         register, login (token), me, change profile, change password (5 endpoints)  [48 lines]
    │   │   │   ├── balances.py                                     balances with who-pays-whom suggestions; settle-ups: list, add, delete (4 endpoints)  [41 lines]
    │   │   │   ├── budgets.py                                      this month's budgets; set and remove one (3 endpoints)  [37 lines]
    │   │   │   ├── categories.py                                   list, add and hide categories (3 endpoints)  [35 lines]
    │   │   │   ├── expenses.py                                     list, read, add, edit and delete expenses (5 endpoints)  [60 lines]
    │   │   │   ├── history.py                                      activity, the monthly report and notifications (5 endpoints)  [58 lines]
    │   │   │   ├── imports.py                                      upload a statement (202, processed later) and list past imports (2 endpoints)  [34 lines]
    │   │   │   ├── members.py                                      members, invites, roles, leaving, handing over ownership (11 endpoints)  [89 lines]
    │   │   │   ├── recurring.py                                    recurring bills: list, add, edit, pause / resume / stop (4 endpoints)  [41 lines]
    │   │   │   ├── wallets.py                                      list mine, create, open, rename, archive, dashboard (6 endpoints)  [54 lines]
    │   │   │   └── ws.py                                           the two websockets: /ws/wallets/{id} and /ws/me  [54 lines]
    │   │   ├── core/                                               PLUMBING used by every layer
    │   │   │   ├── __init__.py                                     marks the plumbing folder as a package  [1 line]
    │   │   │   ├── deps.py                                         dependencies: the session, the current user, the wallet access (role), today's date  [69 lines]
    │   │   │   ├── errors.py                                       the error classes (401, 403, 404, 409, 422) and the handler that makes one JSON shape  [59 lines]
    │   │   │   ├── middleware.py                                   request id, timing and a clean 500 around every request  [29 lines]
    │   │   │   ├── realtime.py                                     ConnectionManager: which sockets listen on which channel  [45 lines]
    │   │   │   ├── scheduler.py                                    the hourly loop: due recurring bills, old notifications  [31 lines]
    │   │   │   └── security.py                                     password hashing (bcrypt) and tokens (JWT)  [36 lines]
    │   │   ├── domain/                                             PURE RULES: no framework, no database
    │   │   │   ├── __init__.py                                     marks the pure-rules folder as a package  [1 line]
    │   │   │   ├── balances.py                                     compute_balances and suggest_payments (who pays whom)  [35 lines]
    │   │   │   ├── money.py                                        rupees to paise and back, format_rupees; the largest allowed amount  [31 lines]
    │   │   │   ├── roles.py                                        the Role enum and who may handle money  [14 lines]
    │   │   │   ├── schedule.py                                     Frequency and the next due date of a recurring bill  [26 lines]
    │   │   │   └── splits.py                                       equal, exact and percent splits that always add up to the total  [57 lines]
    │   │   ├── models/                                             TABLES as Python classes
    │   │   │   ├── __init__.py                                     imports every model so alembic and the tests see all tables  [14 lines]
    │   │   │   ├── activity.py                                     the append-only history table  [21 lines]
    │   │   │   ├── base.py                                         the declarative base, naming rules for constraints, created_at mixin  [24 lines]
    │   │   │   ├── budget.py                                       budgets and budget_alerts  [29 lines]
    │   │   │   ├── expense.py                                      expenses (version, soft delete), expense_shares and settlements  [62 lines]
    │   │   │   ├── notification.py                                 one notification per person  [19 lines]
    │   │   │   ├── recurring.py                                    recurring_bills  [27 lines]
    │   │   │   ├── statement_import.py                             import_jobs  [25 lines]
    │   │   │   ├── user.py                                         the users table  [16 lines]
    │   │   │   └── wallet.py                                       wallets, memberships, invites and categories  [52 lines]
    │   │   ├── repositories/                                       QUERIES: all the SQL
    │   │   │   ├── __init__.py                                     marks the queries folder as a package  [1 line]
    │   │   │   ├── budgets.py                                      budgets with their categories; alerts already recorded  [40 lines]
    │   │   │   ├── categories.py                                   categories, the default set for a new wallet, names by id  [43 lines]
    │   │   │   ├── expenses.py                                     the expense queries: filters, pages, totals for balances, duplicates  [154 lines]
    │   │   │   ├── history.py                                      activity lines, import jobs and notifications  [84 lines]
    │   │   │   ├── invites.py                                      invites with the names of both people  [47 lines]
    │   │   │   ├── recurring.py                                    a wallet's bills, the ids due today, one bill locked for update  [43 lines]
    │   │   │   ├── users.py                                        users by id, username or email; names by id  [34 lines]
    │   │   │   └── wallets.py                                      a user's wallets, memberships, roles, the owner's id  [71 lines]
    │   │   ├── schemas/                                            SHAPES of requests and answers (pydantic)
    │   │   │   ├── __init__.py                                     marks the schemas folder as a package  [1 line]
    │   │   │   ├── auth.py                                         register, token, user, profile and password-change shapes  [41 lines]
    │   │   │   ├── budgets.py                                      budgets, their status, and the dashboard answer  [40 lines]
    │   │   │   ├── common.py                                       the base class every answer shape inherits  [16 lines]
    │   │   │   ├── expenses.py                                     expenses (in, update, out), balances, suggestions and settle-ups  [115 lines]
    │   │   │   ├── misc.py                                         imports, activity, notifications and the monthly report  [81 lines]
    │   │   │   ├── recurring.py                                    recurring bill shapes  [55 lines]
    │   │   │   └── wallets.py                                      wallets, members, invites and categories  [108 lines]
    │   │   ├── services/                                           BUSINESS RULES, one method per use case
    │   │   │   ├── __init__.py                                     marks the services folder as a package  [1 line]
    │   │   │   ├── auth.py                                         register, login, profile and password change  [49 lines]
    │   │   │   ├── balances.py                                     balances, suggestions and settle-ups  [89 lines]
    │   │   │   ├── base.py                                         BaseService: record, notify, broadcast, commit and the outbox; shared checks  [81 lines]
    │   │   │   ├── budgets.py                                      budgets and check_budget, which fires the 80 and 100 percent alerts  [95 lines]
    │   │   │   ├── categories.py                                   add and hide categories  [60 lines]
    │   │   │   ├── expenses.py                                     add, edit, delete, list expenses; the shares; the version check  [192 lines]
    │   │   │   ├── history.py                                      the activity page, notifications, and the old-notification cleanup  [55 lines]
    │   │   │   ├── imports.py                                      reads a statement, adds expenses row by row, reports problems and progress  [201 lines]
    │   │   │   ├── members.py                                      members, roles, leaving, ownership; invites (two classes)  [192 lines]
    │   │   │   ├── recurring.py                                    recurring bills and run_due, which adds the due ones  [199 lines]
    │   │   │   ├── reports.py                                      the monthly report  [41 lines]
    │   │   │   └── wallets.py                                      create, list mine, rename, archive, dashboard  [89 lines]
    │   │   ├── __init__.py                                         marks app as a package; its docstring names the layers  [1 line]
    │   │   ├── config.py                                           Settings: every value that differs between laptop, tests and server  [24 lines]
    │   │   ├── database.py                                         the engine, the session factory and get_db (one session per request)  [17 lines]
    │   │   └── main.py                                             builds the app: lifespan, middleware, CORS, error handlers, 11 routers, /health  [68 lines]
    │   ├── tests/                                                  the pytest suite (54 tests)
    │   │   ├── __init__.py                                         marks the tests folder as a package  [1 line]
    │   │   ├── conftest.py                                         the test database, the api client and the flat fixture (ravi, priya, arjun)  [131 lines]
    │   │   ├── test_auth.py                                        register, login, unique names, wrong password, token rules, profile  [70 lines]
    │   │   ├── test_budgets_and_live.py                            alerts once per level, a new month, dashboard, live messages, socket checks  [85 lines]
    │   │   ├── test_expenses.py                                    splits, field rules, who can edit, version conflicts, soft delete, filters, balances, settle-up  [146 lines]
    │   │   ├── test_history.py                                     activity, notifications, the cleanup, the monthly report  [78 lines]
    │   │   ├── test_imports.py                                     csv and excel imports, the same file twice, file checks, live progress  [88 lines]
    │   │   ├── test_recurring.py                                   recurring bills and catching up missed days  [115 lines]
    │   │   └── test_wallets.py                                     wallets, strangers (404), invites, roles, leaving, ownership, archive, categories  [129 lines]
    │   ├── .env.example                                            the settings to copy into .env (database address, secret key, allowed origins)  [7 lines]
    │   ├── alembic.ini                                             alembic's own settings; the database address is read in env.py, not here  [40 lines]
    │   ├── pytest.ini                                              where the tests are and how pytest runs  [5 lines]
    │   └── requirements.txt                                        the exact package versions the app and tests were run with  [17 lines]
    ├── frontend/                                                   the React + TypeScript app (Vite)
    │   ├── src/                                                    all the app's source code
    │   │   ├── api/                                                the only code that knows the backend's addresses
    │   │   │   ├── client.ts                                       request(): base url, token, json, errors; token storage  [82 lines]
    │   │   │   ├── endpoints.ts                                    the api object: one function per backend endpoint  [104 lines]
    │   │   │   └── types.ts                                        TypeScript types for every shape the backend sends and accepts  [209 lines]
    │   │   ├── auth/                                               shared state: the user and the bell
    │   │   │   ├── AuthContext.tsx                                 who is logged in; login, logout, the expired-session flag  [60 lines]
    │   │   │   ├── BellContext.tsx                                 the unread count, kept live through /ws/me  [30 lines]
    │   │   │   └── RequireAuth.tsx                                 the guard: no user means go to log in  [14 lines]
    │   │   ├── components/                                         pieces used on many screens
    │   │   │   ├── AppLayout.tsx                                   the top bar on every logged-in screen  [35 lines]
    │   │   │   ├── Feedback.tsx                                    small pieces: ErrorBox, Money, BalanceText, BudgetBar, Pager  [43 lines]
    │   │   │   └── SplitEditor.tsx                                 the row-per-person split editor in the expense form  [90 lines]
    │   │   ├── hooks/                                              reusable behaviour: loading, websocket
    │   │   │   ├── useLoad.ts                                      loads data when a page opens or its inputs change  [37 lines]
    │   │   │   └── useSocket.ts                                    opens a websocket, passes messages on, reconnects  [43 lines]
    │   │   ├── lib/                                                small pure helpers
    │   │   │   ├── dates.ts                                        date helpers (dates travel as YYYY-MM-DD text)  [22 lines]
    │   │   │   ├── money.ts                                        paise to text and back, percent helpers  [30 lines]
    │   │   │   └── roles.ts                                        isOwner and canHandleMoney: which buttons a role may see  [8 lines]
    │   │   ├── pages/                                              the screens
    │   │   │   ├── ActivityPage.tsx                                screen 12: the activity history  [47 lines]
    │   │   │   ├── BalancesPage.tsx                                screen 7: balances, suggestions, settle up  [109 lines]
    │   │   │   ├── BudgetsPage.tsx                                 screen 8: budgets and the monthly report  [109 lines]
    │   │   │   ├── DashboardPage.tsx                               screen 4: the wallet dashboard  [58 lines]
    │   │   │   ├── ExpenseFormPage.tsx                             screen 6: add, edit and delete an expense  [123 lines]
    │   │   │   ├── ExpensesPage.tsx                                screen 5: the expense list with filters and pages  [93 lines]
    │   │   │   ├── ImportPage.tsx                                  screen 10: upload a statement and watch progress  [78 lines]
    │   │   │   ├── LoginPage.tsx                                   screen 1: log in  [48 lines]
    │   │   │   ├── MembersPage.tsx                                 screen 11: people, roles, invites, settings  [137 lines]
    │   │   │   ├── NotificationsPage.tsx                           screen 13: notifications across wallets  [47 lines]
    │   │   │   ├── ProfilePage.tsx                                 screen 14: profile and password  [52 lines]
    │   │   │   ├── RecurringPage.tsx                               screen 9: recurring bills  [139 lines]
    │   │   │   ├── RegisterPage.tsx                                screen 2: register  [43 lines]
    │   │   │   ├── WalletLayout.tsx                                the frame and tabs of an open wallet; shares the wallet and listens live  [103 lines]
    │   │   │   └── WalletsPage.tsx                                 screen 3: my wallets, invites, new wallet  [77 lines]
    │   │   ├── App.tsx                                             the routes: which address shows which screen, and the login guard  [50 lines]
    │   │   ├── main.tsx                                            where the app starts: providers around App, drawn into the root div  [19 lines]
    │   │   └── styles.css                                          the one stylesheet for the whole app  [92 lines]
    │   ├── .env.example                                            the setting for pointing the frontend at another backend  [2 lines]
    │   ├── index.html                                              the one HTML page; the app is drawn into its root div  [13 lines]
    │   ├── package-lock.json                                       the exact version of every installed package (never edited by hand)  [1364 lines]
    │   ├── package.json                                            the app's name, scripts (dev, build, typecheck) and dependencies  [24 lines]
    │   ├── tsconfig.json                                           the TypeScript checker's settings  [18 lines]
    │   └── vite.config.ts                                          Vite settings: the React plugin, port 5173 and strictPort  [9 lines]
    ├── .gitignore                                                  files git must never keep: caches, .venv, node_modules, dist, .env  [7 lines]
    └── README.md                                                   how to run the app on Windows, step by step, and how to run the tests  [61 lines]
```

What each part does:

- `fast_api/project/` holds the five project docs; the app itself is in `shared_wallet/`, with `backend/` and `frontend/` as the two independent halves. Each has its own dependency file (`requirements.txt`, `package.json`), its own example settings (`.env.example`) and its own tests or type checker.
- The Alembic migration is **254 lines** because it creates every table, index and constraint. It is generated by Alembic from the models and then checked by hand.
- `frontend/package-lock.json` is long and nobody edits it; `npm ci` installs exactly the versions it lists ([react doc 07 section 1](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#1-npm-and-packagejson)).

**2. Totals**

The code:

```text
part                                 files  lines
backend/app (routes, services, ...)     69   3703
backend/alembic (migration)              2    297
backend/tests                            9    843
frontend/src (code)                     31   2139
frontend/src/styles.css                  1     92
```

What each part does:

- The counts are of lines in files (blank lines and comments included), without `package-lock.json`.
- The backend's tests are 54 tests in 7 files plus `conftest.py`; they cover the rules of doc 1.

### Connecting back

Each file in this tree has its own section in doc 3, in the same order, and each folder's list of files is repeated at the start of that folder's part, so you can use doc 3 as a reference book next to this tree.

---

## 10. Design decisions, and interview questions

### Simple version

Every design here is a trade-off: something was chosen, and something else was given up. Being able to say **what was given up** is what shows you understand the choice.

### Real-life example

Choosing a house near the office means a smaller garden. Neither is wrong; but you should know you made that trade.

### Real-world use case

"Walk me through the architecture of a project you built" is the most common open-ended interview question for backend and full-stack roles. A strong answer names the layers, one request through them, one thing that was hard, and one thing you would change.

### Technical deep dive

**1. The decisions and what each one costs**

The code:

```text
Decision                          Gain                                   Gave up
layers (api/services/repos)       rules testable, queries replaceable    more files, a little indirection
services own the commit           a use case is all-or-nothing           services need a session
money as integer paise            exact arithmetic                       convert for display
balances computed, not stored     can never drift                        a query per balance view
outbox: commit, then announce     no ghost news                          a small list per service instance
                                  (import progress goes out at once: it is not saved data)
one process, in-memory sockets    no extra software                      cannot scale to several processes
BackgroundTasks / scheduler loop  no worker, no queue                    a crash loses in-flight work
optimistic locking (version)      no lost updates, no locks held         the loser must reload
soft delete + append-only log     history and undo possible              tables only grow
one error shape                   one frontend handler                   every error must be a known type
404 for foreign wallets           ids do not leak                        less specific message
```

What each part does:

- Each row is a sentence you can say aloud: "I chose X for Y; the cost is Z, and here is when I would change it."

**2. Likely interview questions, with short answers**

The code:

```text
Q: Why separate services and repositories?
A: Services decide, repositories query. A rule can be tested without SQL; a query can change without touching a rule.

Q: Where is the transaction boundary?
A: In the service: each use case ends with one commit(). Repositories only add and query.

Q: How do you avoid telling people about a change that was rolled back?
A: Messages go into an outbox list and are sent only after the commit succeeds.

Q: Two people edit the same expense at once. What happens?
A: Optimistic locking: each edit carries the version it started from; the second save gets a 409 and must reload.

Q: Why integer paise?
A: Floating-point money drifts; integers are exact, and the split rule hands out leftover paise so shares always sum to the total.

Q: What would break if you ran two backend processes?
A: The websocket manager lives in one process's memory, so a message sent by one process would never reach a socket held by the other; a shared broker such as Redis would fix that. The scheduler is already safe to run twice: each due bill is locked (FOR UPDATE SKIP LOCKED) and an expense for that due date is never added twice.

Q: How does a viewer's attempt to add an expense fail?
A: get_current_user passes, get_wallet_access finds role=VIEWER, require_money_role raises PermissionDenied, the handler answers 403.

Q: Why does a stranger asking for your wallet get 404, not 403?
A: 403 would confirm the wallet exists. 404 reveals nothing.
```

What each part does:

- Each answer is the real design of this project, so you can back it up with a file name and a line.

### Connecting back

This closes the architecture doc. Doc 3 now takes the tree above and explains every file in it, line by line; doc 4 and doc 5 connect those files back into the flows a user actually triggers.
