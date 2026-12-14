# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 8 of 14)

This is part 8 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the routes: `api/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- **part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69** (this part)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `backend/app/api/` do, in one line? → [the `backend/app/api/` file list](#folder-backendappapi-12-files)
- What does `__init__.py` in `backend/app/api/` do, line by line? → [section 58](#58-backendappapi__init__py-the-package-marker)
- What does `auth.py` in `backend/app/api/` do, line by line? → [section 59](#59-backendappapiauthpy-register-log-in-profile-and-password-routes)
- What does `wallets.py` in `backend/app/api/` do, line by line? → [section 60](#60-backendappapiwalletspy-wallet-routes)
- What does `members.py` in `backend/app/api/` do, line by line? → [section 61](#61-backendappapimemberspy-member-and-invite-routes)
- What does `categories.py` in `backend/app/api/` do, line by line? → [section 62](#62-backendappapicategoriespy-category-routes)
- What does `expenses.py` in `backend/app/api/` do, line by line? → [section 63](#63-backendappapiexpensespy-expense-routes-and-the-search-filters)
- What does `balances.py` in `backend/app/api/` do, line by line? → [section 64](#64-backendappapibalancespy-balance-and-settle-up-routes)
- What does `budgets.py` in `backend/app/api/` do, line by line? → [section 65](#65-backendappapibudgetspy-budget-routes)
- What does `recurring.py` in `backend/app/api/` do, line by line? → [section 66](#66-backendappapirecurringpy-recurring-bill-routes)
- What does `imports.py` in `backend/app/api/` do, line by line? → [section 67](#67-backendappapiimportspy-statement-import-routes)
- What does `history.py` in `backend/app/api/` do, line by line? → [section 68](#68-backendappapihistorypy-activity-report-and-notification-routes)
- What does `ws.py` in `backend/app/api/` do, line by line? → [section 69](#69-backendappapiwspy-the-two-websocket-endpoints)

---

## Folder: `backend/app/api/` (12 files)

The routes: 49 HTTP endpoints and 2 websockets. Each file reads a request, calls one service method and returns its answer.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#58-backendappapi__init__py-the-package-marker) — marks `api` as a package; its docstring states the one job of a route.
- [`auth.py`](#59-backendappapiauthpy-register-log-in-profile-and-password-routes) — `/auth/register`, `/auth/token`, `/auth/me` (get and patch) and `/auth/me/password`.
- [`wallets.py`](#60-backendappapiwalletspy-wallet-routes) — `/wallets` (list and create), `/wallets/{wallet_id}` (get and patch), `/archive` and `/dashboard`.
- [`members.py`](#61-backendappapimemberspy-member-and-invite-routes) — eleven addresses for members, roles, leaving, ownership and invites.
- [`categories.py`](#62-backendappapicategoriespy-category-routes) — `GET`, `POST` and `PATCH` under `/wallets/{wallet_id}/categories`.
- [`expenses.py`](#63-backendappapiexpensespy-expense-routes-and-the-search-filters) — list (with filters and pages), add, get one, edit and delete under `/wallets/{wallet_id}/expenses`, plus `get_filters`.
- [`balances.py`](#64-backendappapibalancespy-balance-and-settle-up-routes) — `GET /balances`, and `GET`, `POST` and `DELETE` for `/settlements`, under `/wallets/{wallet_id}`.
- [`budgets.py`](#65-backendappapibudgetspy-budget-routes) — `GET`, `PUT` and `DELETE` under `/wallets/{wallet_id}/budgets`.
- [`recurring.py`](#66-backendappapirecurringpy-recurring-bill-routes) — list, add, edit and `PATCH .../status` under `/wallets/{wallet_id}/recurring`.
- [`imports.py`](#67-backendappapiimportspy-statement-import-routes) — `GET` the past imports and `POST` a file (status 202 Accepted) under `/wallets/{wallet_id}/imports`.
- [`history.py`](#68-backendappapihistorypy-activity-report-and-notification-routes) — `GET .../activity`, `GET .../reports/monthly`, `GET /notifications`, and the two "mark read" posts.
- [`ws.py`](#69-backendappapiwspy-the-two-websocket-endpoints) — `/ws/wallets/{wallet_id}` and `/ws/me`, with the token check `_check` and the keep-open loop `_listen`.

**All the HTTP endpoints, as the running app lists them** (the app's own routes, read from the routers in the order `main.py` includes them; `/health` is defined in `main.py`, not in `api/`):

| Method | Path | Success status | Route function | File in `api/` |
|---|---|---|---|---|
| POST | `/auth/register` | 201 | `register` | `auth.py` |
| POST | `/auth/token` | 200 | `login` | `auth.py` |
| GET | `/auth/me` | 200 | `me` | `auth.py` |
| PATCH | `/auth/me` | 200 | `update_me` | `auth.py` |
| POST | `/auth/me/password` | 204 | `change_password` | `auth.py` |
| GET | `/wallets` | 200 | `my_wallets` | `wallets.py` |
| POST | `/wallets` | 201 | `create_wallet` | `wallets.py` |
| GET | `/wallets/{wallet_id}` | 200 | `get_wallet` | `wallets.py` |
| PATCH | `/wallets/{wallet_id}` | 200 | `update_wallet` | `wallets.py` |
| PUT | `/wallets/{wallet_id}/archive` | 200 | `archive_wallet` | `wallets.py` |
| GET | `/wallets/{wallet_id}/dashboard` | 200 | `dashboard` | `wallets.py` |
| GET | `/wallets/{wallet_id}/members` | 200 | `list_members` | `members.py` |
| PATCH | `/wallets/{wallet_id}/members/{user_id}` | 200 | `change_role` | `members.py` |
| DELETE | `/wallets/{wallet_id}/members/{user_id}` | 204 | `remove_member` | `members.py` |
| POST | `/wallets/{wallet_id}/leave` | 204 | `leave` | `members.py` |
| POST | `/wallets/{wallet_id}/transfer-ownership` | 204 | `transfer_ownership` | `members.py` |
| POST | `/wallets/{wallet_id}/invites` | 201 | `invite` | `members.py` |
| GET | `/wallets/{wallet_id}/invites` | 200 | `wallet_invites` | `members.py` |
| DELETE | `/wallets/{wallet_id}/invites/{invite_id}` | 204 | `cancel_invite` | `members.py` |
| GET | `/invites` | 200 | `my_invites` | `members.py` |
| POST | `/invites/{invite_id}/accept` | 204 | `accept_invite` | `members.py` |
| POST | `/invites/{invite_id}/decline` | 204 | `decline_invite` | `members.py` |
| GET | `/wallets/{wallet_id}/categories` | 200 | `list_categories` | `categories.py` |
| POST | `/wallets/{wallet_id}/categories` | 201 | `add_category` | `categories.py` |
| PATCH | `/wallets/{wallet_id}/categories/{category_id}` | 200 | `update_category` | `categories.py` |
| GET | `/wallets/{wallet_id}/expenses` | 200 | `list_expenses` | `expenses.py` |
| POST | `/wallets/{wallet_id}/expenses` | 201 | `add_expense` | `expenses.py` |
| GET | `/wallets/{wallet_id}/expenses/{expense_id}` | 200 | `get_expense` | `expenses.py` |
| PUT | `/wallets/{wallet_id}/expenses/{expense_id}` | 200 | `edit_expense` | `expenses.py` |
| DELETE | `/wallets/{wallet_id}/expenses/{expense_id}` | 204 | `delete_expense` | `expenses.py` |
| GET | `/wallets/{wallet_id}/balances` | 200 | `balances` | `balances.py` |
| GET | `/wallets/{wallet_id}/settlements` | 200 | `settlements` | `balances.py` |
| POST | `/wallets/{wallet_id}/settlements` | 201 | `record_payment` | `balances.py` |
| DELETE | `/wallets/{wallet_id}/settlements/{settlement_id}` | 204 | `delete_payment` | `balances.py` |
| GET | `/wallets/{wallet_id}/budgets` | 200 | `budgets` | `budgets.py` |
| PUT | `/wallets/{wallet_id}/budgets/{category_id}` | 200 | `set_budget` | `budgets.py` |
| DELETE | `/wallets/{wallet_id}/budgets/{category_id}` | 204 | `remove_budget` | `budgets.py` |
| GET | `/wallets/{wallet_id}/recurring` | 200 | `list_bills` | `recurring.py` |
| POST | `/wallets/{wallet_id}/recurring` | 201 | `add_bill` | `recurring.py` |
| PUT | `/wallets/{wallet_id}/recurring/{bill_id}` | 200 | `edit_bill` | `recurring.py` |
| PATCH | `/wallets/{wallet_id}/recurring/{bill_id}/status` | 200 | `set_bill_status` | `recurring.py` |
| GET | `/wallets/{wallet_id}/imports` | 200 | `list_imports` | `imports.py` |
| POST | `/wallets/{wallet_id}/imports` | 202 | `upload_statement` | `imports.py` |
| GET | `/wallets/{wallet_id}/activity` | 200 | `activity` | `history.py` |
| GET | `/wallets/{wallet_id}/reports/monthly` | 200 | `monthly_report` | `history.py` |
| GET | `/notifications` | 200 | `notifications` | `history.py` |
| POST | `/notifications/{notification_id}/read` | 204 | `mark_read` | `history.py` |
| POST | `/notifications/read-all` | 204 | `mark_all_read` | `history.py` |
| GET | `/health` | 200 | `health` | (`main.py`) |

That is 48 routes in `api/` plus `/health`, which makes **49 HTTP endpoints**. The two websocket endpoints are `/ws/wallets/{wallet_id}` and `/ws/me`, both in `ws.py`.

**How to read this table:** each row is one address the frontend can call. The *Method* says what kind of action it is (GET reads, POST creates or acts, PUT replaces, PATCH changes part, DELETE removes). *Success status* is what comes back when everything works (201 created, 202 accepted and still working, 204 done with nothing to send back). The *Route function* is the function you will find in the file named in the last column; the file's section below explains it line by line.


## 58. `backend/app/api/__init__.py`: the package marker

### Simple version

A marker file with one docstring. It says what a **route** does in this app: read the request, call one service method, and return its answer. Nothing else.

### Real-life example

The front desk of the club. The desk clerk takes your form, passes it to the manager's office (the service) and hands you whatever comes back. The clerk never decides anything.

### Real-world use case

Thin routes make a codebase easy to read: to learn what the app does you read the services, and to learn which address triggers which service you read the routes, which are one short function each.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ the routers: http and websocket endpoints; they read the request, call a service, and return its answer """
```

**What each line does:**

- Line 1 — the docstring: the routers (HTTP and websocket endpoints); they read the request, call a service and return its answer.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

Doc 2 [section 2](02%20architecture.md#2-the-backend-in-layers-and-why) shows the routes as the top layer. This is the last backend folder of doc 3; the 12 files in it define **49 HTTP endpoints and 2 websockets**.

---

## 59. `backend/app/api/auth.py`: register, log in, profile and password routes

### Simple version

Five addresses for the account. Each is a tiny function: FastAPI has already turned the request into Python objects (the form, the logged-in user, the service), so the function just calls the service and returns the result. This file also shows the **pattern every route file repeats**: a `router`, a `get_service` function and a `Service` shortcut.

### Real-life example

Five windows at the front desk: "sign up", "log in", "who am I?", "change my name" and "change my password". Each window has a clerk with one job.

### Real-world use case

A route file in FastAPI is mostly **declarations**: the decorator says the method, the path and the answer's shape; the parameters say what must be present. FastAPI does the checking and the converting, and the generated `/docs` page comes from the same declarations.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  from fastapi.security import OAuth2PasswordRequestForm
 5  
 6  from app.core.deps import DB, CurrentUser
 7  from app.schemas.auth import PasswordChange, ProfileUpdate, RegisterIn, TokenOut, UserOut
 8  from app.services.auth import AuthService
 9  
10  router = APIRouter(prefix="/auth", tags=["auth"])
11  
12  
13  def get_service(db: DB) -> AuthService:
14      """ one service per request, sharing the request's session """
15      return AuthService(db)
16  
17  
18  Service = Annotated[AuthService, Depends(get_service)]
19  
20  
21  @router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
22  async def register(data: RegisterIn, service: Service):
23      """ creates an account """
24      return await service.register(data)
25  
26  
27  @router.post("/token", response_model=TokenOut)
28  async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], service: Service):
29      """ the oauth2 password flow: form fields username and password in, a jwt out (fastapi doc 07) """
30      return TokenOut(access_token=await service.login(form.username, form.password))
31  
32  
33  @router.get("/me", response_model=UserOut)
34  async def me(user: CurrentUser):
35      """ the logged-in user """
36      return user
37  
38  
39  @router.patch("/me", response_model=UserOut)
40  async def update_me(data: ProfileUpdate, user: CurrentUser, service: Service):
41      """ changes the display name """
42      return await service.update_profile(user, data)
43  
44  
45  @router.post("/me/password", status_code=status.HTTP_204_NO_CONTENT)
46  async def change_password(data: PasswordChange, user: CurrentUser, service: Service):
47      """ changes the password after checking the old one """
48      await service.change_password(user, data)
```

**What each line does:**

- Line 1 — `Annotated`, which attaches extra information (here: "this comes from a dependency") to a type.
- Line 3 — `APIRouter` (a group of routes), `Depends` (run this function first and pass in its result) and `status` (named HTTP status codes).
- Line 4 — `OAuth2PasswordRequestForm`, FastAPI's ready-made class for the standard login form with the fields `username` and `password`.
- Line 6 — `DB` (the request's database session) and `CurrentUser` (the logged-in user), both defined in `core/deps.py`.
- Line 7 — the schemas used for the request and answer shapes.
- Line 8 — `AuthService`.
- Line 10 — the router. `prefix="/auth"` puts `/auth` in front of every path in this file; `tags=["auth"]` groups them on the `/docs` page.
- Lines 13–15 — `get_service` builds an `AuthService` around the request's session. Because `db: DB` is itself a dependency, FastAPI creates the session once per request and shares it with every other function that asks for it, so the service and `CurrentUser` use **the same transaction**.
- Line 18 — `Service` is a shortcut type: "an `AuthService`, made by `get_service`". A parameter written `service: Service` gets one automatically.
- Line 21 — the decorator: `POST /auth/register`, the answer is shaped like `UserOut` (so the password hash can never leave), and the success status is 201 Created.
- Lines 22–23 — `register` takes the JSON body as `RegisterIn` (FastAPI validates it first: a bad body never reaches the function and becomes a 422 answer) and a service.
- Line 24 — calls the service and returns the user; `response_model` turns it into a `UserOut`.
- Line 27 — `POST /auth/token`, answer shaped as `TokenOut`.
- Lines 28–29 — `login` takes the `OAuth2PasswordRequestForm`, which reads **form-encoded** fields (not JSON): this is what the OAuth2 standard and the `/docs` Authorize button send.
- Line 30 — calls `service.login` with the two fields, wraps the token text in a `TokenOut` and returns it.
- Line 33 — `GET /auth/me`.
- Lines 34–35 — `me` needs only `CurrentUser`: the dependency reads the `Authorization: Bearer <token>` header, checks the token, loads the user, or answers 401.
- Line 36 — returns the user object; `response_model=UserOut` picks the four public fields.
- Line 39 — `PATCH /auth/me`.
- Lines 40–41 — takes the profile form, the user and the service.
- Line 42 — calls `update_profile`.
- Line 45 — `POST /auth/me/password` with status 204 No Content (success, nothing to send back).
- Lines 46–47 — takes the password form, the user and the service.
- Line 48 — calls `change_password` and returns nothing, which FastAPI turns into the empty 204 answer.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 03 (routers and dependency injection)](../docs/03%20fastapi%20routers%20and%20dependency%20injection.md) taught `APIRouter` and `Depends`; [doc 07](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md) built the login flow. The rules are in `services/auth.py` (part 5); the forms are in `schemas/auth.py` (part 3); `DB` and `CurrentUser` are in `core/deps.py` (part 1). Doc 4 traces the login button through this file.

---

## 60. `backend/app/api/wallets.py`: wallet routes

### Simple version

Six addresses about wallets. Two work on your **list** of wallets (the my-wallets screen and creating a new one). The other four work on **one wallet** and take the `Access` dependency, which checks "are you in this wallet, and as what?" before the function even starts.

### Real-life example

The club's front desk again: "list my clubs", "open a new club", and for a club you belong to: "show me its details", "rename it", "close it for the year", "show me its dashboard".

### Real-world use case

Putting the membership check in a **dependency** means no route can forget it. A person who is not in the wallet gets a 404 ("not found", not "forbidden"), so the API does not even reveal which wallet ids exist.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  
 5  from app.core.deps import DB, Access, CurrentUser, Today
 6  from app.schemas.budgets import DashboardOut
 7  from app.schemas.wallets import ArchiveIn, WalletCard, WalletCreate, WalletOut, WalletUpdate
 8  from app.services.wallets import WalletService, wallet_out
 9  
10  router = APIRouter(prefix="/wallets", tags=["wallets"])
11  
12  
13  def get_service(db: DB) -> WalletService:
14      """ one service per request, sharing the request's session """
15      return WalletService(db)
16  
17  
18  Service = Annotated[WalletService, Depends(get_service)]
19  
20  
21  @router.get("", response_model=list[WalletCard])
22  async def my_wallets(user: CurrentUser, service: Service):
23      """ the my-wallets screen """
24      return await service.mine(user)
25  
26  
27  @router.post("", response_model=WalletOut, status_code=status.HTTP_201_CREATED)
28  async def create_wallet(data: WalletCreate, user: CurrentUser, service: Service):
29      """ a new wallet, owned by the caller """
30      return await service.create(user, data)
31  
32  
33  @router.get("/{wallet_id}", response_model=WalletOut)
34  async def get_wallet(access: Access):
35      """ one wallet; 404 if you're not in it """
36      return wallet_out(access.wallet, access.role)
37  
38  
39  @router.patch("/{wallet_id}", response_model=WalletOut)
40  async def update_wallet(data: WalletUpdate, access: Access, service: Service):
41      """ rename or re-describe (owner) """
42      return await service.update(access, data)
43  
44  
45  @router.put("/{wallet_id}/archive", response_model=WalletOut)
46  async def archive_wallet(data: ArchiveIn, access: Access, service: Service):
47      """ archive or reopen (owner) """
48      return await service.set_archived(access, data)
49  
50  
51  @router.get("/{wallet_id}/dashboard", response_model=DashboardOut)
52  async def dashboard(access: Access, service: Service, today: Today):
53      """ everything the dashboard shows """
54      return await service.dashboard(access, today)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends` and `status`.
- Line 5 — `DB`, `Access` (the wallet, the asker and their role), `CurrentUser` and `Today` (today's date as a dependency, so tests can set any day).
- Line 6 — `DashboardOut`.
- Line 7 — the wallet schemas.
- Line 8 — `WalletService` and `wallet_out`.
- Line 10 — the router with the prefix `/wallets`.
- Lines 13–15 — `get_service`, the same pattern as in `auth.py`.
- Line 18 — the `Service` shortcut.
- Line 21 — `GET /wallets`, answer is a list of `WalletCard`. The path is `""` so the full path is just `/wallets`.
- Lines 22–23 — `my_wallets` needs the logged-in user and the service.
- Line 24 — returns `service.mine(user)`.
- Line 27 — `POST /wallets`, 201, answer `WalletOut`.
- Lines 28–30 — `create_wallet`: the form `WalletCreate`, the user and the service; returns the new wallet.
- Line 33 — `GET /wallets/{wallet_id}`; `{wallet_id}` is a **path parameter**.
- Lines 34–36 — `get_wallet` takes only `Access`. `Access` itself needs `wallet_id`, so FastAPI reads it from the path and runs the membership check; the function then builds the answer from what `Access` found, with no service call.
- Line 39 — `PATCH /wallets/{wallet_id}`.
- Lines 40–42 — `update_wallet`: the form, the access object and the service; the service refuses anyone but the owner.
- Line 45 — `PUT /wallets/{wallet_id}/archive`.
- Lines 46–48 — `archive_wallet` passes the `ArchiveIn` form to `set_archived`.
- Line 51 — `GET /wallets/{wallet_id}/dashboard`.
- Lines 52–54 — `dashboard` takes the access object, the service and today's date and returns the one-request dashboard.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 6](01%20app%20overview.md#6-wallets-and-invites) and [section 4](01%20app%20overview.md#4-the-screens) describe the features. `Access` is built by `load_wallet_access` in `core/deps.py` (part 1); the rules are in `services/wallets.py` (part 5).

---

## 61. `backend/app/api/members.py`: member and invite routes

### Simple version

Everything about who is in a wallet and how people get in. Eight addresses are under one wallet (list members, change a role, remove someone, leave, hand over ownership, send an invite, list invites, cancel an invite) and three are about **your own** invites (list, accept, decline), which belong to you rather than to a wallet.

### Real-life example

The membership office window: "who is in the club?", "change this person's badge", "show someone the door", "I'm leaving", "hand over the gold badge", and the post box for invitations.

### Real-world use case

One file can hold **two services** and routes with different path styles: the router here has no prefix, so each route writes its own full path. That is fine when the routes belong together but do not share one prefix.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  
 5  from app.core.deps import DB, Access, CurrentUser
 6  from app.schemas.wallets import InviteCreate, InviteOut, MemberOut, OwnershipTransfer, RoleChange
 7  from app.services.members import InviteService, MemberService
 8  
 9  router = APIRouter(tags=["members"])
10  
11  
12  def get_members(db: DB) -> MemberService:
13      """ one service per request """
14      return MemberService(db)
15  
16  
17  def get_invites(db: DB) -> InviteService:
18      """ one service per request """
19      return InviteService(db)
20  
21  
22  Members = Annotated[MemberService, Depends(get_members)]
23  Invites = Annotated[InviteService, Depends(get_invites)]
24  
25  
26  @router.get("/wallets/{wallet_id}/members", response_model=list[MemberOut])
27  async def list_members(access: Access, service: Members):
28      """ everyone with their role and balance """
29      return await service.list_members(access)
30  
31  
32  @router.patch("/wallets/{wallet_id}/members/{user_id}", response_model=MemberOut)
33  async def change_role(user_id: int, data: RoleChange, access: Access, service: Members):
34      """ member <-> viewer (owner) """
35      return await service.change_role(access, user_id, data.role)
36  
37  
38  @router.delete("/wallets/{wallet_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
39  async def remove_member(user_id: int, access: Access, service: Members):
40      """ take someone out at a zero balance (owner) """
41      await service.remove(access, user_id)
42  
43  
44  @router.post("/wallets/{wallet_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
45  async def leave(access: Access, service: Members):
46      """ leave at a zero balance (not the owner) """
47      await service.leave(access)
48  
49  
50  @router.post("/wallets/{wallet_id}/transfer-ownership", status_code=status.HTTP_204_NO_CONTENT)
51  async def transfer_ownership(data: OwnershipTransfer, access: Access, service: Members):
52      """ hand the owner role to a member (owner) """
53      await service.transfer_ownership(access, data.user_id)
54  
55  
56  @router.post("/wallets/{wallet_id}/invites", response_model=InviteOut, status_code=status.HTTP_201_CREATED)
57  async def invite(data: InviteCreate, access: Access, service: Invites):
58      """ invite a username (owner) """
59      return await service.create(access, data)
60  
61  
62  @router.get("/wallets/{wallet_id}/invites", response_model=list[InviteOut])
63  async def wallet_invites(access: Access, service: Invites):
64      """ the wallet's pending invites """
65      return await service.for_wallet(access)
66  
67  
68  @router.delete("/wallets/{wallet_id}/invites/{invite_id}", status_code=status.HTTP_204_NO_CONTENT)
69  async def cancel_invite(invite_id: int, access: Access, service: Invites):
70      """ take back a pending invite (owner) """
71      await service.cancel(access, invite_id)
72  
73  
74  @router.get("/invites", response_model=list[InviteOut])
75  async def my_invites(user: CurrentUser, service: Invites):
76      """ invites waiting for my answer """
77      return await service.mine(user)
78  
79  
80  @router.post("/invites/{invite_id}/accept", status_code=status.HTTP_204_NO_CONTENT)
81  async def accept_invite(invite_id: int, user: CurrentUser, service: Invites):
82      """ join the wallet """
83      await service.accept(user, invite_id)
84  
85  
86  @router.post("/invites/{invite_id}/decline", status_code=status.HTTP_204_NO_CONTENT)
87  async def decline_invite(invite_id: int, user: CurrentUser, service: Invites):
88      """ say no """
89      await service.decline(user, invite_id)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends` and `status`.
- Line 5 — `DB`, `Access` and `CurrentUser`.
- Line 6 — the five member and invite schemas.
- Line 7 — `InviteService` and `MemberService`.
- Line 9 — the router has **no prefix**, only a tag; every route writes its full path.
- Lines 12–14 — `get_members` builds a `MemberService`.
- Lines 17–19 — `get_invites` builds an `InviteService`.
- Line 22 — the `Members` shortcut.
- Line 23 — the `Invites` shortcut.
- Line 26 — `GET /wallets/{wallet_id}/members`.
- Lines 27–29 — `list_members` returns the members with their balances.
- Line 32 — `PATCH /wallets/{wallet_id}/members/{user_id}`: two path parameters.
- Lines 33–35 — `change_role` takes the `user_id` from the path and the `RoleChange` form; it passes `data.role` (just the text) to the service.
- Line 38 — `DELETE /wallets/{wallet_id}/members/{user_id}`, status 204.
- Lines 39–41 — `remove_member`.
- Line 44 — `POST /wallets/{wallet_id}/leave`, 204. It is a POST because it is an action, not a deletion of something you address by id.
- Lines 45–47 — `leave`.
- Line 50 — `POST /wallets/{wallet_id}/transfer-ownership`, 204.
- Lines 51–53 — `transfer_ownership` passes `data.user_id`.
- Line 56 — `POST /wallets/{wallet_id}/invites`, 201, answer `InviteOut`.
- Lines 57–59 — `invite` sends an invite.
- Line 62 — `GET /wallets/{wallet_id}/invites`.
- Lines 63–65 — `wallet_invites` lists the wallet's pending invites.
- Line 68 — `DELETE /wallets/{wallet_id}/invites/{invite_id}`, 204.
- Lines 69–71 — `cancel_invite`.
- Line 74 — `GET /invites`: **your** pending invites, not tied to a wallet, so it takes `CurrentUser` and no `Access`.
- Lines 75–77 — `my_invites`.
- Line 80 — `POST /invites/{invite_id}/accept`, 204.
- Lines 81–83 — `accept_invite`.
- Line 86 — `POST /invites/{invite_id}/decline`, 204.
- Lines 87–89 — `decline_invite`.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) and [section 6](01%20app%20overview.md#6-wallets-and-invites) describe the rules, which live in `services/members.py` (part 5).

---

## 62. `backend/app/api/categories.py`: category routes

### Simple version

Three addresses: list a wallet's categories, add one, and rename or hide one. There is no delete address: categories are hidden, never removed.

### Real-life example

The labelled bins of the club: look at the bins, add a bin, change a label or put a "not in use" sign on one.

### Real-world use case

A **router prefix can contain a path parameter**. Here `{wallet_id}` is in the prefix, so every route in the file gets it for free and `Access` can read it.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  
 5  from app.core.deps import DB, Access
 6  from app.schemas.wallets import CategoryCreate, CategoryOut, CategoryUpdate
 7  from app.services.categories import CategoryService
 8  
 9  router = APIRouter(prefix="/wallets/{wallet_id}/categories", tags=["categories"])
10  
11  
12  def get_service(db: DB) -> CategoryService:
13      """ one service per request """
14      return CategoryService(db)
15  
16  
17  Service = Annotated[CategoryService, Depends(get_service)]
18  
19  
20  @router.get("", response_model=list[CategoryOut])
21  async def list_categories(access: Access, service: Service):
22      """ all categories, hidden ones too """
23      return await service.for_wallet(access)
24  
25  
26  @router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
27  async def add_category(data: CategoryCreate, access: Access, service: Service):
28      """ a new category (owner) """
29      return await service.create(access, data)
30  
31  
32  @router.patch("/{category_id}", response_model=CategoryOut)
33  async def update_category(category_id: int, data: CategoryUpdate, access: Access, service: Service):
34      """ rename, hide or unhide (owner) """
35      return await service.update(access, category_id, data)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends` and `status`.
- Line 5 — `DB` and `Access`.
- Line 6 — the three category schemas.
- Line 7 — `CategoryService`.
- Line 9 — the router with the prefix `/wallets/{wallet_id}/categories`.
- Lines 12–14 — `get_service`.
- Line 17 — the `Service` shortcut.
- Line 20 — `GET /wallets/{wallet_id}/categories`.
- Lines 21–23 — `list_categories`.
- Line 26 — `POST` (201).
- Lines 27–29 — `add_category`.
- Line 32 — `PATCH /wallets/{wallet_id}/categories/{category_id}`.
- Lines 33–35 — `update_category`: the `category_id` comes from the path, the form is `CategoryUpdate`.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 7](01%20app%20overview.md#7-categories) describes categories; the rules are in `services/categories.py` (part 5).

---

## 63. `backend/app/api/expenses.py`: expense routes and the search filters

### Simple version

The five expense addresses. The interesting part is the list: its filters arrive in the **query string** (`?category_id=2&amount_min=50000&q=gro&page=2`), and one small function, `get_filters`, gathers them into a single `ExpenseFilters` object that FastAPI hands to the route.

### Real-life example

The cashier's counter. "Show me January's groceries over ₹500" is a spoken request with several conditions; the clerk first writes the conditions on one slip (`get_filters`) and passes the slip along.

### Real-world use case

A **function dependency** is the clean way to turn many loose query parameters into one object, and to attach rules (`ge=0`, `max_length=100`) to each. The `/docs` page then shows every filter box, with its rule.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  from typing import Annotated
 3  
 4  from fastapi import APIRouter, Depends, Query, status
 5  
 6  from app.core.deps import DB, Access, Today
 7  from app.repositories.expenses import ExpenseFilters
 8  from app.schemas.common import Page
 9  from app.schemas.expenses import ExpenseIn, ExpenseOut, ExpenseUpdate
10  from app.services.expenses import ExpenseService
11  
12  router = APIRouter(prefix="/wallets/{wallet_id}/expenses", tags=["expenses"])
13  
14  
15  def get_service(db: DB) -> ExpenseService:
16      """ one service per request """
17      return ExpenseService(db)
18  
19  
20  Service = Annotated[ExpenseService, Depends(get_service)]
21  
22  
23  def get_filters(
24      date_from: date | None = None, date_to: date | None = None, category_id: int | None = None, paid_by_id: int | None = None,
25      amount_min: Annotated[int | None, Query(ge=0)] = None, amount_max: Annotated[int | None, Query(ge=0)] = None,
26      q: Annotated[str | None, Query(max_length=100)] = None, include_deleted: bool = False,
27  ) -> ExpenseFilters:
28      """ the query string's filters as one object (fastapi doc 03, a class-like dependency) """
29      return ExpenseFilters(date_from, date_to, category_id, paid_by_id, amount_min, amount_max, q, include_deleted)
30  
31  
32  @router.get("", response_model=Page[ExpenseOut])
33  async def list_expenses(access: Access, service: Service, filters: Annotated[ExpenseFilters, Depends(get_filters)],
34                          page: Annotated[int, Query(ge=1)] = 1):
35      """ filtered, newest first, 20 per page """
36      return await service.search(access, filters, page)
37  
38  
39  @router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
40  async def add_expense(data: ExpenseIn, access: Access, service: Service, today: Today):
41      """ a new expense (owner or member) """
42      return await service.create(access, data, today)
43  
44  
45  @router.get("/{expense_id}", response_model=ExpenseOut)
46  async def get_expense(expense_id: int, access: Access, service: Service):
47      """ one expense """
48      return await service.get(access, expense_id)
49  
50  
51  @router.put("/{expense_id}", response_model=ExpenseOut)
52  async def edit_expense(expense_id: int, data: ExpenseUpdate, access: Access, service: Service, today: Today):
53      """ replace an expense and its split; send back the version you loaded """
54      return await service.update(access, expense_id, data, today)
55  
56  
57  @router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
58  async def delete_expense(expense_id: int, access: Access, service: Service):
59      """ soft delete """
60      await service.delete(access, expense_id)
```

**What each line does:**

- Line 1 — `date`.
- Line 2 — `Annotated`.
- Line 4 — `APIRouter`, `Depends`, `Query` (rules for a query parameter) and `status`.
- Line 6 — `DB`, `Access` and `Today`.
- Line 7 — `ExpenseFilters`, the dataclass from the repository.
- Line 8 — `Page`.
- Line 9 — the expense schemas.
- Line 10 — `ExpenseService`.
- Line 12 — the router with the prefix `/wallets/{wallet_id}/expenses`.
- Lines 15–17 — `get_service`.
- Line 20 — the `Service` shortcut.
- Lines 23–27 — `get_filters`: each parameter that is not a path parameter or a body becomes a **query parameter**. Dates are checked and converted (`2027-01-01` becomes a `date`; a wrong text like `2027-1-5` gives `Input should be a valid date or datetime, input is too short`). `amount_min` and `amount_max` must be 0 or more (`Query(ge=0)`; real message for -1: `Input should be greater than or equal to 0`). `q`, the search text, may be at most 100 characters (real message for 101: `String should have at most 100 characters`). `include_deleted` is a true/false, default false.
- Line 28 — the docstring.
- Line 29 — builds the `ExpenseFilters` object. The values are passed **by position**, so they must follow the order of the fields in the dataclass; the query name `q` becomes the field `text`.
- Line 32 — `GET /wallets/{wallet_id}/expenses`, the answer is a `Page` of `ExpenseOut`.
- Lines 33–34 — `list_expenses` takes the access, the service, the filters (made by running `get_filters` through `Depends`) and `page`, which must be 1 or more (real message for 0: `Input should be greater than or equal to 1`) and defaults to 1.
- Line 35 — the docstring: filtered, newest first, 20 per page.
- Line 36 — calls `search`.
- Line 39 — `POST` (201), the answer is the saved `ExpenseOut`.
- Lines 40–42 — `add_expense` takes the `ExpenseIn` body, the access, the service and today's date, and calls `create`.
- Line 45 — `GET .../{expense_id}`.
- Lines 46–48 — `get_expense`.
- Line 51 — `PUT .../{expense_id}`: PUT means "replace the whole thing", which matches an edit that sends every field (and the version) again.
- Lines 52–54 — `edit_expense` calls `update`.
- Line 57 — `DELETE .../{expense_id}`, status 204.
- Lines 58–60 — `delete_expense` calls `delete`, which is a soft delete.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 03](../docs/03%20fastapi%20routers%20and%20dependency%20injection.md) taught dependencies on query parameters. [Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) and [section 16](01%20app%20overview.md#16-reports-and-search) describe the screen. The rules are in `services/expenses.py` (part 6) and the SQL in `repositories/expenses.py` (part 4). Doc 4 traces the add-expense button through `add_expense`.

---

## 64. `backend/app/api/balances.py`: balance and settle-up routes

### Simple version

Four addresses: the balances screen (with the suggested payments), the list of recorded payments, recording a payment and deleting one.

### Real-life example

The treasurer's window: "what does everyone owe?", "show the payments made so far", "note that Arjun paid Ravi", "cross out that payment, it was a mistake".

### Real-world use case

A prefix like `/wallets/{wallet_id}` shared by several resources (`balances` and `settlements`) keeps related addresses in one file without a deeper prefix.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  
 5  from app.core.deps import DB, Access, Today
 6  from app.schemas.expenses import BalancesOut, SettlementIn, SettlementOut
 7  from app.services.balances import BalanceService
 8  
 9  router = APIRouter(prefix="/wallets/{wallet_id}", tags=["balances"])
10  
11  
12  def get_service(db: DB) -> BalanceService:
13      """ one service per request """
14      return BalanceService(db)
15  
16  
17  Service = Annotated[BalanceService, Depends(get_service)]
18  
19  
20  @router.get("/balances", response_model=BalancesOut)
21  async def balances(access: Access, service: Service):
22      """ balances and who should pay whom """
23      return await service.balances(access)
24  
25  
26  @router.get("/settlements", response_model=list[SettlementOut])
27  async def settlements(access: Access, service: Service):
28      """ recorded payments, newest first """
29      return await service.settlements(access)
30  
31  
32  @router.post("/settlements", response_model=SettlementOut, status_code=status.HTTP_201_CREATED)
33  async def record_payment(data: SettlementIn, access: Access, service: Service, today: Today):
34      """ record a payment made outside the app """
35      return await service.record_payment(access, data, today)
36  
37  
38  @router.delete("/settlements/{settlement_id}", status_code=status.HTTP_204_NO_CONTENT)
39  async def delete_payment(settlement_id: int, access: Access, service: Service):
40      """ soft delete a payment """
41      await service.delete_payment(access, settlement_id)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends` and `status`.
- Line 5 — `DB`, `Access` and `Today`.
- Line 6 — the balance and settlement schemas.
- Line 7 — `BalanceService`.
- Line 9 — the router with the prefix `/wallets/{wallet_id}`.
- Lines 12–14 — `get_service`.
- Line 17 — the `Service` shortcut.
- Line 20 — `GET /wallets/{wallet_id}/balances`.
- Lines 21–23 — `balances`.
- Line 26 — `GET .../settlements`, a list of `SettlementOut`.
- Lines 27–29 — `settlements`.
- Line 32 — `POST .../settlements` (201).
- Lines 33–35 — `record_payment` takes the form, the access, the service and today's date.
- Line 38 — `DELETE .../settlements/{settlement_id}` (204).
- Lines 39–41 — `delete_payment`.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 9](01%20app%20overview.md#9-balances-and-settling-up) describes the screen; the rules are in `services/balances.py` (part 6).

---

## 65. `backend/app/api/budgets.py`: budget routes

### Simple version

Three addresses. The list takes an optional `?month=2027-01`; if it is left out the current month (from the `Today` dependency) is used. A budget is set with `PUT` on the category's address, which creates it or changes it, and removed with `DELETE`.

### Real-life example

The wall chart of monthly limits: look at any month, set the limit for one bin, or take a limit away.

### Real-world use case

`PUT` is **idempotent**: sending the same limit twice leaves the same result. That is why setting a limit is a PUT on the category's address rather than a POST that creates something new each time.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  from typing import Annotated
 3  
 4  from fastapi import APIRouter, Depends, Query, status
 5  
 6  from app.core.deps import DB, Access, Today
 7  from app.schemas.budgets import BudgetIn, BudgetsOut
 8  from app.services.budgets import BudgetService
 9  
10  router = APIRouter(prefix="/wallets/{wallet_id}/budgets", tags=["budgets"])
11  
12  
13  def get_service(db: DB) -> BudgetService:
14      """ one service per request """
15      return BudgetService(db)
16  
17  
18  Service = Annotated[BudgetService, Depends(get_service)]
19  
20  
21  @router.get("", response_model=BudgetsOut)
22  async def budgets(access: Access, service: Service, today: Today,
23                    month: Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")] = None):
24      """ every budget with spending for the month (this month if none is given) """
25      return await service.for_month(access, date.fromisoformat(month + "-01") if month else today)
26  
27  
28  @router.put("/{category_id}", response_model=BudgetsOut)
29  async def set_budget(category_id: int, data: BudgetIn, access: Access, service: Service, today: Today):
30      """ set or change a category's limit (owner) """
31      return await service.set(access, category_id, data, today)
32  
33  
34  @router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
35  async def remove_budget(category_id: int, access: Access, service: Service):
36      """ remove a category's limit (owner) """
37      await service.delete(access, category_id)
```

**What each line does:**

- Line 1 — `date`.
- Line 2 — `Annotated`.
- Line 4 — `APIRouter`, `Depends`, `Query` and `status`.
- Line 6 — `DB`, `Access` and `Today`.
- Line 7 — the budget schemas.
- Line 8 — `BudgetService`.
- Line 10 — the router with the prefix `/wallets/{wallet_id}/budgets`.
- Lines 13–15 — `get_service`.
- Line 18 — the `Service` shortcut.
- Line 21 — `GET`, the answer is a `BudgetsOut`.
- Lines 22–23 — `budgets` takes the access, the service, today and an optional `month`. The pattern `^\d{4}-(0[1-9]|1[0-2])$` means four digits, a dash, and a month from 01 to 12. Real message for `2027-13`: `String should match pattern '^\d{4}-(0[1-9]|1[0-2])$'`.
- Line 24 — the docstring.
- Line 25 — if a month was given, adds `-01` and turns it into the date of its first day with `date.fromisoformat`; otherwise uses today.
- Line 28 — `PUT .../{category_id}`.
- Lines 29–31 — `set_budget`: the category id from the path, the `BudgetIn` form with the limit, and today's date (for the alert check).
- Line 34 — `DELETE .../{category_id}` (204).
- Lines 35–37 — `remove_budget`.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) describes budgets; the rules and the alerts are in `services/budgets.py` (part 6).

---

## 66. `backend/app/api/recurring.py`: recurring-bill routes

### Simple version

Four addresses. A bill is added with a schedule, edited with `PUT` (the full template again) and paused, resumed or stopped with a small `PATCH` that carries only the new status. There is no address that adds the expenses: that is the scheduled job's work, not a route's.

### Real-life example

The standing-orders window: list the standing orders, add one, change one, or put one on hold.

### Real-world use case

Splitting "change the whole thing" (`PUT`) from "change one field" (`PATCH`) keeps each address's body small and its meaning obvious.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, status
 4  
 5  from app.core.deps import DB, Access, Today
 6  from app.schemas.recurring import RecurringIn, RecurringOut, RecurringStatus
 7  from app.services.recurring import RecurringService
 8  
 9  router = APIRouter(prefix="/wallets/{wallet_id}/recurring", tags=["recurring"])
10  
11  
12  def get_service(db: DB) -> RecurringService:
13      """ one service per request """
14      return RecurringService(db)
15  
16  
17  Service = Annotated[RecurringService, Depends(get_service)]
18  
19  
20  @router.get("", response_model=list[RecurringOut])
21  async def list_bills(access: Access, service: Service):
22      """ every recurring bill """
23      return await service.for_wallet(access)
24  
25  
26  @router.post("", response_model=RecurringOut, status_code=status.HTTP_201_CREATED)
27  async def add_bill(data: RecurringIn, access: Access, service: Service, today: Today):
28      """ a new recurring bill (owner) """
29      return await service.create(access, data, today)
30  
31  
32  @router.put("/{bill_id}", response_model=RecurringOut)
33  async def edit_bill(bill_id: int, data: RecurringIn, access: Access, service: Service, today: Today):
34      """ change a bill from its next due date on (owner) """
35      return await service.update(access, bill_id, data, today)
36  
37  
38  @router.patch("/{bill_id}/status", response_model=RecurringOut)
39  async def set_bill_status(bill_id: int, data: RecurringStatus, access: Access, service: Service, today: Today):
40      """ pause, resume or stop (owner) """
41      return await service.set_status(access, bill_id, data.status, today)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends` and `status`.
- Line 5 — `DB`, `Access` and `Today`.
- Line 6 — the recurring schemas.
- Line 7 — `RecurringService`.
- Line 9 — the router with the prefix `/wallets/{wallet_id}/recurring`.
- Lines 12–14 — `get_service`.
- Line 17 — the `Service` shortcut.
- Line 20 — `GET`, a list of `RecurringOut`.
- Lines 21–23 — `list_bills`.
- Line 26 — `POST` (201).
- Lines 27–29 — `add_bill` (owner only, enforced by the service).
- Line 32 — `PUT .../{bill_id}`.
- Lines 33–35 — `edit_bill`.
- Line 38 — `PATCH .../{bill_id}/status`.
- Lines 39–41 — `set_bill_status` passes `data.status`, the text from the small `RecurringStatus` form.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes bills; the rules and the scheduled job are in `services/recurring.py` (part 7).

---

## 67. `backend/app/api/imports.py`: statement import routes

### Simple version

Two addresses. Uploading a statement saves the file and answers **at once** with status **202 Accepted** ("received, being worked on"); the actual reading of rows happens after the answer has been sent, as a background task, and the browser follows its progress over the websocket.

### Real-life example

Handing a big envelope to the clerk. The clerk stamps "received" and gives you a slip straight away, then does the sorting at the back desk.

### Real-world use case

**202 Accepted** is the honest status for work that is not finished yet. `BackgroundTasks` runs a function after the response goes out, which suits short jobs; very large or critical jobs would use a real job queue.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, BackgroundTasks, Depends, UploadFile, status
 4  
 5  from app.config import settings
 6  from app.core.deps import DB, Access, Today
 7  from app.schemas.misc import ImportOut
 8  from app.services.imports import ImportService, run_import
 9  
10  router = APIRouter(prefix="/wallets/{wallet_id}/imports", tags=["imports"])
11  
12  
13  def get_service(db: DB) -> ImportService:
14      """ one service per request """
15      return ImportService(db)
16  
17  
18  Service = Annotated[ImportService, Depends(get_service)]
19  
20  
21  @router.get("", response_model=list[ImportOut])
22  async def list_imports(access: Access, service: Service):
23      """ past imports and their results """
24      return await service.for_wallet(access)
25  
26  
27  @router.post("", response_model=ImportOut, status_code=status.HTTP_202_ACCEPTED)
28  async def upload_statement(file: UploadFile, access: Access, service: Service, background: BackgroundTasks, today: Today):
29      """ saves the file and answers at once; the rows are processed after the response (fastapi doc 08 section 9) """
30      # read one byte more than allowed, so a too-big file is caught without reading all of it
31      content = await file.read(settings.max_import_bytes + 1)
32      job = await service.start(access, file.filename or "statement", content)
33      background.add_task(run_import, job.id, today)
34      return job
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `BackgroundTasks` (a list of jobs to run after the response), `Depends`, `UploadFile` (an uploaded file) and `status`.
- Line 5 — `settings`, for the size limit.
- Line 6 — `DB`, `Access` and `Today`.
- Line 7 — `ImportOut`.
- Line 8 — `ImportService` and `run_import`.
- Line 10 — the router with the prefix `/wallets/{wallet_id}/imports`.
- Lines 13–15 — `get_service`.
- Line 18 — the `Service` shortcut.
- Line 21 — `GET`, a list of `ImportOut`.
- Lines 22–24 — `list_imports`.
- Line 27 — `POST`, status **202**.
- Lines 28–29 — `upload_statement` takes the uploaded `file` (sent as `multipart/form-data`), the access, the service, `BackgroundTasks` and today's date.
- Line 30 — a comment explaining the next line.
- Line 31 — reads **at most one byte more** than the allowed size, so a file that is too big is noticed without loading the whole thing into memory.
- Line 32 — `service.start` checks the type and size, saves the file and the job row, and commits; a missing file name becomes `"statement"`.
- Line 33 — `background.add_task(run_import, job.id, today)` registers `run_import` to run **after** the response is sent, with the job id and today's date. It gets its own database session, because the request's session is closed by then.
- Line 34 — returns the job, which the client receives immediately as the 202 answer.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md) built background tasks. [Doc 1 section 13](01%20app%20overview.md#13-importing-a-bank-statement) describes the screen; `services/imports.py` (part 7) does the work, and `run_import` there is the function scheduled on line 33. Doc 4 traces the upload button.

---

## 68. `backend/app/api/history.py`: activity, report and notification routes

### Simple version

Five read-mostly addresses: the history list with filters, the monthly report, the bell's list, marking one notification read and marking all read. Three different services share one file, so each route asks for the one it needs.

### Real-life example

The notice board and the log book: read the log, read the month-end sheet, and look in your pigeonhole.

### Real-world use case

The `Annotated[Service, Depends(...)]` shortcut can also be written **inline** in a parameter, as most of this file does, instead of naming an alias; both mean the same thing.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from typing import Annotated
 2  
 3  from fastapi import APIRouter, Depends, Query, status
 4  
 5  from app.core.deps import DB, Access, CurrentUser
 6  from app.schemas.common import Page
 7  from app.schemas.misc import ActivityOut, MonthlyReport, NotificationsOut
 8  from app.services.history import ActivityService, NotificationService
 9  from app.services.reports import ReportService
10  
11  router = APIRouter(tags=["history"])
12  
13  
14  def get_activity(db: DB) -> ActivityService:
15      """ one service per request """
16      return ActivityService(db)
17  
18  
19  def get_notifications(db: DB) -> NotificationService:
20      """ one service per request """
21      return NotificationService(db)
22  
23  
24  def get_reports(db: DB) -> ReportService:
25      """ one service per request """
26      return ReportService(db)
27  
28  
29  @router.get("/wallets/{wallet_id}/activity", response_model=Page[ActivityOut])
30  async def activity(access: Access, service: Annotated[ActivityService, Depends(get_activity)],
31                     actor_id: int | None = None, action: Annotated[str | None, Query(max_length=40)] = None,
32                     page: Annotated[int, Query(ge=1)] = 1):
33      """ the wallet's history, newest first, 30 per page """
34      return await service.page(access, actor_id, action, page)
35  
36  
37  @router.get("/wallets/{wallet_id}/reports/monthly", response_model=MonthlyReport)
38  async def monthly_report(month: str, access: Access, service: Annotated[ReportService, Depends(get_reports)]):
39      """ totals by category and by person for ?month=YYYY-MM """
40      return await service.monthly(access, month)
41  
42  
43  @router.get("/notifications", response_model=NotificationsOut)
44  async def notifications(user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
45      """ the bell's list """
46      return await service.mine(user)
47  
48  
49  @router.post("/notifications/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
50  async def mark_read(notification_id: int, user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
51      """ one notification read """
52      await service.mark_read(user, notification_id)
53  
54  
55  @router.post("/notifications/read-all", status_code=status.HTTP_204_NO_CONTENT)
56  async def mark_all_read(user: CurrentUser, service: Annotated[NotificationService, Depends(get_notifications)]):
57      """ all notifications read """
58      await service.mark_all_read(user)
```

**What each line does:**

- Line 1 — `Annotated`.
- Line 3 — `APIRouter`, `Depends`, `Query` and `status`.
- Line 5 — `DB`, `Access` and `CurrentUser`.
- Line 6 — `Page`.
- Line 7 — the three answer shapes.
- Line 8 — `ActivityService` and `NotificationService`.
- Line 9 — `ReportService`.
- Line 11 — the router has no prefix, only a tag.
- Lines 14–16 — `get_activity`.
- Lines 19–21 — `get_notifications`.
- Lines 24–26 — `get_reports`.
- Line 29 — `GET /wallets/{wallet_id}/activity`, a `Page` of `ActivityOut`.
- Lines 30–32 — `activity` takes the access, the service (inline `Annotated`), an optional `actor_id`, an optional `action` of at most 40 characters (real message for 41: `String should have at most 40 characters`) and the page number from 1.
- Line 33 — the docstring.
- Line 34 — calls `page`.
- Line 37 — `GET /wallets/{wallet_id}/reports/monthly`.
- Line 38 — `monthly_report` takes `month` as a **required** query parameter (a parameter with no default is required); the service checks its format.
- Line 39 — the docstring.
- Line 40 — calls `monthly`.
- Line 43 — `GET /notifications`.
- Line 44 — `notifications` takes only the user, because notifications belong to a person, not a wallet.
- Line 45 — the docstring.
- Line 46 — calls `mine`.
- Line 49 — `POST /notifications/{notification_id}/read` (204).
- Line 50 — `mark_read` takes the id from the path.
- Line 51 — the docstring.
- Line 52 — calls `mark_read` on the service.
- Line 55 — `POST /notifications/read-all` (204).
- Line 56 — `mark_all_read`.
- Line 57 — the docstring.
- Line 58 — calls `mark_all_read`.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 1 section 14](01%20app%20overview.md#14-activity-history), [section 15](01%20app%20overview.md#15-notifications) and [section 16](01%20app%20overview.md#16-reports-and-search) describe the features; the services are in `services/history.py` and `services/reports.py` (part 7).

---

## 69. `backend/app/api/ws.py`: the two websocket endpoints

### Simple version

Two **live** channels. The browser opens a websocket and keeps it open; the server only **pushes** messages down it (it ignores anything the browser sends). One channel is for a wallet's changes, the other for a person's notifications. Because browsers cannot set headers on a websocket, the token travels in the address (`?token=...`) and is checked before the connection is kept.

### Real-life example

A walkie-talkie left switched on. You show your badge at the door once, and after that the office can speak to you whenever something changes.

### Real-world use case

**Authenticate before you accept.** A websocket stays open for a long time, so the check happens once at the start: a bad token or a wallet you are not in is refused with close code 1008 (policy violation).

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
 2  
 3  from app.core.deps import load_wallet_access
 4  from app.core.errors import AppError
 5  from app.core.realtime import manager
 6  from app.core.security import read_access_token
 7  from app.database import SessionLocal
 8  from app.models import User
 9  
10  router = APIRouter(tags=["live"])
11  
12  
13  async def _check(token: str, wallet_id: int | None) -> int | None:
14      """ the user id if the token is good (and they're in the wallet), else None """
15      # a short session just for the check; holding one open for the whole connection would tie up the pool
16      async with SessionLocal() as db:
17          try:
18              user = await db.get(User, read_access_token(token))
19              if user is None:
20                  return None
21              if wallet_id is not None:
22                  await load_wallet_access(db, wallet_id, user)
23              return user.id
24          except AppError:
25              return None
26  
27  
28  async def _listen(websocket: WebSocket, channel: str) -> None:
29      """ keeps the socket open; the browser sends nothing we need, we only push to it """
30      await manager.connect(channel, websocket)
31      try:
32          while True:
33              await websocket.receive_text()
34      except WebSocketDisconnect:
35          manager.disconnect(channel, websocket)
36  
37  
38  @router.websocket("/ws/wallets/{wallet_id}")
39  async def wallet_updates(websocket: WebSocket, wallet_id: int, token: str = ""):
40      """ live changes for one wallet; the token travels in ?token= because browsers can't set headers on websockets """
41      if await _check(token, wallet_id) is None:
42          await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
43          return
44      await _listen(websocket, f"wallet:{wallet_id}")
45  
46  
47  @router.websocket("/ws/me")
48  async def my_updates(websocket: WebSocket, token: str = ""):
49      """ live notifications for the logged-in person, on any screen """
50      user_id = await _check(token, None)
51      if user_id is None:
52          await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
53          return
54      await _listen(websocket, f"user:{user_id}")
```

**What each line does:**

- Line 1 — `APIRouter`, `WebSocket`, `WebSocketDisconnect` and `status`.
- Line 3 — `load_wallet_access`, the same membership check the HTTP routes use.
- Line 4 — `AppError`, the parent of every app error.
- Line 5 — `manager`.
- Line 6 — `read_access_token`.
- Line 7 — `SessionLocal`, the session factory.
- Line 8 — the `User` model.
- Line 10 — the router, tagged `live`.
- Lines 13–14 — `_check` and its docstring: it returns the user id when the token is good (and the person is in the wallet), else `None`.
- Line 15 — a comment: a short session just for the check, because holding one for the whole connection would tie up the pool.
- Line 16 — opens its own session (a websocket route does not use the per-request dependency).
- Line 17 — `try`.
- Line 18 — `read_access_token(token)` returns the user id inside the token, or raises an `AppError` for a bad or expired token; `db.get` loads that user.
- Lines 19–20 — no such user: `None`.
- Lines 21–22 — if a wallet id was given, `load_wallet_access` raises `NotFound` unless the person is in that wallet.
- Line 23 — success: returns the user id.
- Lines 24–25 — any `AppError` (bad token, not in the wallet) is caught and becomes `None`.
- Lines 28–29 — `_listen` and its docstring: the browser sends nothing we need; we only push.
- Line 30 — `manager.connect(channel, websocket)` accepts the connection and adds it to the channel's list.
- Line 31 — `try`.
- Lines 32–33 — an endless loop that waits for a message from the browser (and ignores it). Reading is what notices when the browser goes away.
- Lines 34–35 — when the browser disconnects, `WebSocketDisconnect` is raised and the connection is removed from the channel.
- Line 38 — `@router.websocket("/ws/wallets/{wallet_id}")`.
- Line 39 — `wallet_updates` takes the socket, the wallet id from the path and the `token` from the query string (empty text if missing).
- Line 40 — the docstring explains why the token is in the address.
- Lines 41–43 — if `_check` gives `None`, the socket is closed with code 1008 (`WS_1008_POLICY_VIOLATION`) and the function returns without ever joining a channel.
- Line 44 — otherwise listens on the channel `wallet:<id>`; every service `broadcast` for that wallet reaches it.
- Line 47 — `@router.websocket("/ws/me")`.
- Lines 48–49 — `my_updates` takes the socket and the token; the docstring says it is for notifications on any screen.
- Line 50 — checks the token only (no wallet).
- Lines 51–53 — refuses a bad token the same way.
- Line 54 — listens on the channel `user:<id>`; every `notify` for that person reaches it.

**Who uses this file:** [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app).

### Connecting back

[Doc 09](../docs/09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager) built the manager. Doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) shows who sends to which channel; `core/realtime.py` (part 1) is the manager and `BaseService.commit` (part 5) is the sender. The frontend side is `useSocket` (part 12). The tests are in `tests/test_budgets_and_live.py` (part 10).

---
