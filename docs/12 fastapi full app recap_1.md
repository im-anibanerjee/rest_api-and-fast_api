# 12 — The Full App, Recapped, part 1 of 6: the folder, the big picture, and startup (FastAPI)

This doc is a recap of the whole FastAPI series: the finished Accounts API from docs 01–10, every file, every line, and how they connect. Nothing new is taught here; every explanation links to the doc and section that teaches it from zero. Every code listing is the real file, and every trace and output was produced by running the finished app for real (FastAPI `0.165.0`, SQLAlchemy `2.1.9`, PostgreSQL 16). Every diagram has a "How to read this diagram" note under it.

This is part 1 of the recap, which has 6 parts. This part covers the folder and every file's job ([section 1](#1-what-this-recap-is-and-the-whole-folder)), one request through the layers ([section 2](#2-the-big-picture-one-request-through-the-whole-app)), and what happens at startup ([section 3](#3-what-happens-when-the-app-starts)). **Part 2**, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)). **Part 3**, `12 fastapi full app recap_3.md`: the helpers, line by line: `security.py`, `dependencies.py`, `exceptions.py`, `middleware.py`, `audit.py` and `ws_manager.py` (sections [11](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)–[16](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)). **Part 4**, `12 fastapi full app recap_4.md`: the routes and the app, line by line: `auth.py`, `accounts.py`, `transfers.py`, `ws.py` and `main.py` (sections [17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)–[21](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)). **Part 5**, `12 fastapi full app recap_5.md`: connecting the dots: who imports and calls whom ([section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)), and three real requests traced line by line with their SQL (sections [23](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line)–[25](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)). **Part 6**, `12 fastapi full app recap_6.md`: the tests (sections [26](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup)–[27](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)), Alembic ([section 28](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)), and a table of every concept with links to its doc ([section 29](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)).

**Common questions about this recap, and where each one is answered:**

- What files does the finished app have, what is each one for, and which routes does it offer? → [section 1](#1-what-this-recap-is-and-the-whole-folder)
- How does one request travel through the layers, and which file is each step in? → [section 2](#2-the-big-picture-one-request-through-the-whole-app)
- What runs when the app starts, and which objects exist for every request? → [section 3](#3-what-happens-when-the-app-starts)
- What does each line of `config.py`, `models.py` and `domain/account.py` do? → [section 4 (part 2)](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings), [section 5 (part 2)](12%20fastapi%20full%20app%20recap_2.md#5-appmodelspy-the-database-tables), [section 6 (part 2)](12%20fastapi%20full%20app%20recap_2.md#6-appdomainaccountpy-what-an-account-is)
- What do the repository contract and its two implementations do, line by line? → [section 7 (part 2)](12%20fastapi%20full%20app%20recap_2.md#7-apprepositoriesbasepy-the-repository-contract), [section 8 (part 2)](12%20fastapi%20full%20app%20recap_2.md#8-apprepositoriessqlalchemy_repopy-the-postgresql-repository), [section 9 (part 2)](12%20fastapi%20full%20app%20recap_2.md#9-apprepositoriesin_memorypy-the-dict-repository)
- Where do the business rules live, and what are they? → [section 10 (part 2)](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)
- How are passwords stored and tokens made and checked? → [section 11 (part 3)](12%20fastapi%20full%20app%20recap_3.md#11-appsecuritypy-passwords-and-tokens)
- What does every dependency in `dependencies.py` do, and in what order does FastAPI build them? → [section 12 (part 3)](12%20fastapi%20full%20app%20recap_3.md#12-appdependenciespy-everything-a-route-asks-for-with-depends)
- How do the exception, the middleware, the background task and the WebSocket manager work? → [section 13 (part 3)](12%20fastapi%20full%20app%20recap_3.md#13-appexceptionspy-insufficientfundserror), [section 14 (part 3)](12%20fastapi%20full%20app%20recap_3.md#14-appmiddlewarepy-requesttimingmiddleware), [section 15 (part 3)](12%20fastapi%20full%20app%20recap_3.md#15-appauditpy-the-background-audit-task), [section 16 (part 3)](12%20fastapi%20full%20app%20recap_3.md#16-appws_managerpy-the-websocket-connection-manager)
- What does each route do, line by line? → [section 17 (part 4)](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token), [section 18 (part 4)](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes), [section 19 (part 4)](12%20fastapi%20full%20app%20recap_4.md#19-approuterstransferspy-transfers), [section 20 (part 4)](12%20fastapi%20full%20app%20recap_4.md#20-approuterswspy-the-websocket-route)
- How does `main.py` put it all together? → [section 21 (part 4)](12%20fastapi%20full%20app%20recap_4.md#21-appmainpy-building-the-app)
- Which file imports which, and which function calls which during a request? → [section 22 (part 5)](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom)
- What really happens, line by line with the SQL, for GET /accounts/1, POST /accounts and POST /transfers? → [section 23 (part 5)](12%20fastapi%20full%20app%20recap_5.md#23-trace-a-get-accounts1-line-by-line), [section 24 (part 5)](12%20fastapi%20full%20app%20recap_5.md#24-trace-b-post-accounts-with-a-token), [section 25 (part 5)](12%20fastapi%20full%20app%20recap_5.md#25-trace-c-post-transfers)
- How are the tests set up, and what does each test check? → [section 26 (part 6)](12%20fastapi%20full%20app%20recap_6.md#26-pytestini-and-testsconftestpy-the-test-setup), [section 27 (part 6)](12%20fastapi%20full%20app%20recap_6.md#27-the-four-test-files)
- Where does Alembic fit? → [section 28 (part 6)](12%20fastapi%20full%20app%20recap_6.md#28-where-alembic-fits)
- Where is each concept explained in full? → [section 29 (part 6)](12%20fastapi%20full%20app%20recap_6.md#29-quick-reference-every-concept-and-where-its-explained)

---

## 1. What this recap is, and the whole folder

### Simple version

Docs 01–11 built one app a little at a time: a bank "Accounts API" where you can register, log in, open accounts, move money between them, and watch a balance change live. Each doc added or changed a few files, so the finished program is spread across eleven docs.

This recap puts the **finished app in one place**: every file, every line, what it means, which file calls which, and what values pass between them. It's a map for revision, not a new topic. Whenever a line needs the full story, there's a link to the doc and section that explains it from zero.

The finished app is the one at the end of doc 10 (doc 11 used its own small demo apps, so it didn't change these files).

### Real-life example

A finished house, after months of building. The builders' diaries (docs 01–11) say what was done each week. This recap is the house's floor plan with every room labelled — "kitchen: here's every switch and what it turns on" — plus a note in each room saying which diary page explains how it was built.

### Real-world use case

On a new job, nobody hands you the diaries. You get the finished codebase and have to build this map yourself: open the folder, find where a request comes in, follow it through the files. Being able to explain a codebase file by file, and trace one request end to end, is exactly what "walk me through your project" means in an interview.

### Technical deep dive — the folder, and what each file is for

**1. The folder** (`fast_api/`), as it is after doc 10:

```
fast_api/
    pytest.ini                       <- doc 10: pytest's settings (section 26)
    alembic.ini, alembic/            <- doc 05: database migrations (section 28)
    transfer_audit.log               <- created at run time by audit.py
    app/
        __init__.py                  <- empty: marks app/ as a package (doc 03 section 2)
        config.py                    <- section 4   settings from the environment (doc 10)
        models.py                    <- section 5   the database tables (docs 04, 07)
        domain/
            __init__.py
            account.py               <- section 6   the plain Account (doc 06)
        repositories/
            __init__.py
            base.py                  <- section 7   the repository contract (doc 06)
            sqlalchemy_repo.py       <- section 8   the PostgreSQL repository (doc 06)
            in_memory.py             <- section 9   the dict repository (doc 06)
        services/
            __init__.py
            account_service.py       <- section 10  the business rules (doc 06)
        security.py                  <- section 11  passwords and tokens (doc 07)
        dependencies.py              <- section 12  everything routes ask for with Depends (docs 03-10)
        exceptions.py                <- section 13  InsufficientFundsError (doc 08)
        middleware.py                <- section 14  RequestTimingMiddleware (doc 08)
        audit.py                     <- section 15  the background audit task (doc 08)
        ws_manager.py                <- section 16  the WebSocket connection manager (doc 09)
        routers/
            __init__.py
            auth.py                  <- section 17  /register and /token (doc 07)
            accounts.py              <- section 18  /accounts routes (docs 03, 06, 07)
            transfers.py             <- section 19  /transfers (docs 03, 08, 09)
            ws.py                    <- section 20  /ws/accounts/{id} (doc 09)
        main.py                      <- section 21  builds the app and plugs everything in
    tests/
        conftest.py                  <- section 26  the shared test setup (doc 10)
        test_auth.py, test_accounts.py,
        test_accounts_in_memory.py,
        test_transfers.py            <- section 27  the 10 tests (doc 10)
```

Every empty `__init__.py` does the same one job, so they're not repeated below.

**2. The four kinds of files.** It helps to sort them before reading them:

| Kind | Files | What they have in common |
| --- | --- | --- |
| Plain Python, no FastAPI at all | `domain/account.py`, `repositories/*.py`, `services/account_service.py`, `exceptions.py`, `audit.py`, `security.py` | They could be used by a script or a different web framework without changes ([doc 08 section 2](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#2-framework-agnostic-what-it-means-and-why-insufficientfundserror-doesnt-import-fastapi) calls this "framework-agnostic"). |
| Database | `models.py`, `config.py` (the address) | What the tables look like, and where the database is. |
| FastAPI glue | `dependencies.py`, `middleware.py`, `ws_manager.py`, `routers/*.py`, `main.py` | They connect HTTP and WebSockets to the plain Python code. |
| Tests | `pytest.ini`, `tests/*.py` | They use the app the way a client would, and check the answers. |

**3. The routes the finished app has** — every address a client can call:

| Method and path | File | Needs | What it does |
| --- | --- | --- | --- |
| `POST /register` | `routers/auth.py` | — | create a user ([section 17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)) |
| `POST /token` | `routers/auth.py` | — | log in, get a JWT ([section 17](12%20fastapi%20full%20app%20recap_4.md#17-approutersauthpy-register-and-token)) |
| `GET /accounts` | `routers/accounts.py` | — | list accounts, with `skip`/`limit` ([section 18](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes)) |
| `GET /accounts/{account_id}` | `routers/accounts.py` | — | one account, or 404 ([section 18](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes)) |
| `POST /accounts` | `routers/accounts.py` | a token | open an account ([section 18](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes)) |
| `POST /accounts/{account_id}/withdraw` | `routers/accounts.py` | — | take money out, with the service's rules ([section 18](12%20fastapi%20full%20app%20recap_4.md#18-approutersaccountspy-the-account-routes)) |
| `POST /transfers` | `routers/transfers.py` | the API key | move money, push to watchers, audit later ([section 19](12%20fastapi%20full%20app%20recap_4.md#19-approuterstransferspy-transfers)) |
| WebSocket `/ws/accounts/{account_id}` | `routers/ws.py` | — | watch one account's balance live ([section 20](12%20fastapi%20full%20app%20recap_4.md#20-approuterswspy-the-websocket-route)) |

### Connecting back

- **The floor plan** is the folder tree above; **the label on each room** is the section number next to each file; **the note pointing to the builders' diary** is the doc in brackets.
- The next two sections show the house in use: [section 2](#2-the-big-picture-one-request-through-the-whole-app) follows one request through the files, [section 3](#3-what-happens-when-the-app-starts) shows what happens when the app starts.

---

## 2. The big picture: one request through the whole app

### Simple version

Every HTTP request goes through the same layers, top to bottom, and the answer comes back up the same way:

1. **The middleware** starts a stopwatch and gives the request an id.
2. **FastAPI** finds the route that matches the method and the path.
3. **The dependencies** the route asked for are built first: a database session, the repository, the service, the logged-in user, the API key check.
4. **The route function** reads the request and calls the service. It only knows about HTTP.
5. **The service** applies the business rules (no negative balance, no overdraw).
6. **The repository** talks to the database and hands back plain `Account` objects.
7. **PostgreSQL** stores the data.

Then the answer travels back up: the repository returns an `Account`, the service returns it, the route returns it, FastAPI turns it into JSON (using the route's `response_model`), and the middleware adds its two headers on the way out.

A few things happen off to the side: an exception that has a handler turns into a specific error response, a background task runs after the answer has been sent, and the WebSocket manager pushes new balances to anyone watching.

### Real-life example

A bank branch. The security guard at the door (middleware) notes the time everyone comes in and out. The receptionist (FastAPI) sends you to the right counter (route). Before you're served, the counter checks your ID and fetches your file (dependencies). The clerk (route) only takes your form and hands it to the back office (service), which applies the bank's rules, and the back office asks the records room (repository) to look up or update the ledger (database).

### Real-world use case

This exact layering — router, service, repository, database, with dependency injection connecting them — is how most production FastAPI codebases are organised. When something breaks, knowing the layers tells you where to look: a wrong status code is usually the route, a wrong rule is the service, a wrong number from the database is the repository.

### Technical deep dive — the picture

![The whole app, what a request passes through and which file each step lives in, as a column of boxes from top to bottom: CLIENT (browser, curl, Swagger, TestClient); RequestTimingMiddleware in middleware.py, which wraps every HTTP request; FastAPI matches the route, main.py includes the four routers; dependencies run first, dependencies.py: get_db, verify_api_key, get_current_user, get_account_service; the route function in routers/auth.py, accounts.py, transfers.py or ws.py, HTTP only; AccountService in services/account_service.py, the business rules; AccountRepository in repositories/base.py (the contract), sqlalchemy_repo.py or in_memory.py; PostgreSQL, tables from models.py (accounts, users), address from config.py; arrows down the left side say the request goes down, arrows up the right side say the answer comes back up; side paths: exceptions.py plus the handler in main.py (422 for insufficient funds), audit.py (background task after the answer), ws_manager.py (push to watchers), security.py (passwords and tokens)](../diagrams/recap_big_picture.png)

**How to read this diagram:**

- **Read the boxes top to bottom.** Each box is one step a request passes through, and the text after the dash names the file it lives in.
- **The black arrows on the left** are the request travelling down: client → middleware → route matching → dependencies → route → service → repository → database.
- **The grey arrows on the right** are the answer travelling back up the same boxes, in reverse.
- **The colours group the boxes:** purple = middleware, blue = FastAPI and the routes, amber = dependencies, green = the plain-Python layers (service, repository), grey = outside the app (client, database).
- **The italic line at the bottom** lists the four side paths that aren't in the main column; sections [13](12%20fastapi%20full%20app%20recap_3.md#13-appexceptionspy-insufficientfundserror), [15](12%20fastapi%20full%20app%20recap_3.md#15-appauditpy-the-background-audit-task), 16 and 11 explain them.
- Not every request goes through every box: `POST /transfers` skips the service and repository and talks to the database through `get_db` directly ([section 19](12%20fastapi%20full%20app%20recap_4.md#19-approuterstransferspy-transfers)), and a WebSocket skips the middleware ([section 20](12%20fastapi%20full%20app%20recap_4.md#20-approuterswspy-the-websocket-route)).

### Connecting back

- **The guard at the door** is the purple box; **the counter checking your ID** is the amber box; **the back office and the records room** are the two green boxes.
- [Section 22](12%20fastapi%20full%20app%20recap_5.md#22-who-imports-whom-and-who-calls-whom) shows the real version of this picture with real values, line by line, for three requests.

---

## 3. What happens when the app starts

### Simple version

`uvicorn app.main:app` means "import the file `app/main.py` and use the object called `app` in it". Importing `main.py` runs it from top to bottom — and its `import` lines import the other files, which import more files, and so on. By the time `main.py` finishes, every file has run once, and a handful of objects exist in memory that will be used for every request:

- `settings` — the configuration (config.py);
- `engine` and `SessionLocal` — the database connection setup (dependencies.py);
- `oauth2_scheme` — the "read the bearer token" helper (dependencies.py);
- `manager` — the one WebSocket connection manager (ws_manager.py);
- `app` — the FastAPI app, with its middleware, its four routers and its exception handler (main.py).

None of these are rebuilt per request. That's why setting an environment variable after the import is too late ([doc 10 section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything)), and why there is exactly one `manager` ([doc 09 section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)).

### Real-life example

Opening a shop in the morning. Before the first customer, you switch on the lights (settings), unlock the till (database engine), put the "now serving" display in place (the WebSocket manager) and open the door (the app). Each customer then uses those same things; you don't rebuild the till for every customer.

### Real-world use case

Startup errors are some of the most common problems in real deployments: a missing environment variable, a wrong database address, an import that fails. Knowing that everything at "module level" runs once at import, in a fixed order, tells you where to look when `uvicorn` won't even start ([doc 10 section 3](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#3-settings-from-zero-environment-variables-the-env-file-and-pydantic-settings) shows a real one: a bad `ACCESS_TOKEN_EXPIRE_MINUTES` stops the app at `config.py` line 15).

### Technical deep dive — proven for real

**1. The real import order.** `python -X importtime -c "import app.main"` makes Python print every module it imports. Filtered to the app's own files:

```
   app
   app.exceptions
   app.middleware
   app.routers
       app.config
       app.models
         app.repositories
           app.domain
         app.domain.account
       app.repositories.base
       app.repositories.sqlalchemy_repo
       app.security
         app.services
       app.services.account_service
     app.dependencies
   app.routers.accounts
   app.routers.auth
     app.audit
     app.ws_manager
   app.routers.transfers
   app.routers.ws
 app.main
```

How to read it:

- **A file is printed when it has finished loading**, so the files it imports are printed *before* it, indented one step more. `app.main` is the last line, with no indent: it's the file that started everything, and it finished last.
- `app.exceptions` and `app.middleware` load first: they're the first imports in `main.py` (lines 4–5) and import nothing from the app.
- `app.routers` (line 6 of `main.py`) starts the long chain: `routers/accounts.py` imports `dependencies.py`, which imports `config.py`, `models.py`, the repositories (which pull in `domain`), `security.py` and the service. `app.dependencies` is printed once all of those are done.
- Then the rest of the routers: `auth`, then `transfers` (which needs `audit` and `ws_manager`), then `ws`.
- Each file is imported **once**: `routers/transfers.py` also imports `dependencies.py`, but it's already loaded, so it isn't run or printed again.

**2. What runs at import, file by file** (everything else is inside functions, and only runs when called):

| File | Line(s) that run at import | What exists afterwards |
| --- | --- | --- |
| `config.py` | line 15 `settings = Settings()` | `settings`, filled from the environment / `.env` / defaults |
| `dependencies.py` | lines 17–19 | `engine` (with `NullPool` if `settings.testing`), `SessionLocal` |
| `dependencies.py` | line 52 `oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")` | `oauth2_scheme` |
| `ws_manager.py` | line 24 `manager = ConnectionManager()` | `manager`, with an empty `_watchers` dict |
| each router file | `router = APIRouter(...)` and the `@router...` decorators | the routes, attached to their router |
| `main.py` | lines 8–13 and the `@app.exception_handler` | `app`, with the middleware, 4 routers and 1 handler registered |

### Connecting back

- **Switching on the lights before the first customer** is everything in the table above happening once, at import.
- **Each customer using the same till** is every request sharing `engine`, `SessionLocal` and `manager`.
- [Doc 10 section 4](10%20fastapi%20testing%20with%20pytest%20and%20pydantic-settings_2.md#4-why-conftestpy-sets-the-environment-before-it-imports-anything) is the full story of "once, at import" and why the test setup depends on it.

---

*Continued in part 2, `12 fastapi full app recap_2.md`: the data and business layers, line by line: `config.py`, `models.py`, `domain/account.py`, the repository contract, both repositories and the service (sections [4](12%20fastapi%20full%20app%20recap_2.md#4-appconfigpy-the-settings)–[10](12%20fastapi%20full%20app%20recap_2.md#10-appservicesaccount_servicepy-the-business-rules)).*
