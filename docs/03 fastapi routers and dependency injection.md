# 03 — Routers & Dependency Injection (FastAPI)

This is doc 3 of the FastAPI series, picking up right after doc 02's deep dive into Pydantic models. Doc 01 and doc 02 both put every route in one file on one `app` object — fine for a demo, but no real API stays that small. This doc covers the two things that let a FastAPI codebase grow without turning into one unreadable file: splitting routes across **routers**, and sharing logic across routes with **dependency injection** (`Depends()`). Everything below was run for real against the extended demo app in [section 2](#2-the-extended-demo-app), using the same `TestClient` approach doc 01 and doc 02 used (see the last section of this doc for the exact method) — every status code and every response body shown here is genuine captured output.

Goal of this doc: stop thinking of `Depends()` as "a thing you occasionally see in FastAPI tutorials" and start seeing routers and dependencies as the two tools that let you organize a growing API — splitting *where* routes live, and sharing *what runs before* a route, without copy-pasting the same checks into every function.

> **Follow-up: these two ideas didn't land — explain "splitting routes across routers" and "sharing logic across routes with dependency injection (`Depends()`)" in much more detail and in a very simple way, like every other confusing part in this series.**

## Thing 1: "splitting routes across routers"

### Simple version
A "route" is just one single rule your API knows: "when someone visits this exact web address with this exact method (GET, POST, etc.), run this one function." Every FastAPI app built so far (doc 01, doc 02) wrote every single one of these rules, one after another, in one file, all stuck under the same `app` object. "Splitting routes across routers" just means: instead of writing all your rules in one giant file, you group related rules together into their own smaller files, and then connect those smaller files back to the main one.

### Real-life example
Imagine you're organizing a house that currently has everything — clothes, dishes, tools, books — dumped into one single room. You can technically still find things, but it's a mess, and it gets worse every time you buy something new. So instead, you make separate rooms: a bedroom for clothes, a kitchen for dishes, a garage for tools. Each room is still part of the same house — you haven't built a second house — you've just decided "clothes-related stuff lives here, kitchen-related stuff lives there." A router is one of those rooms. It's not a new building; it's a labeled section of the same one house.

### Real-world use case
In the actual demo app: every rule about accounts (`create_account`, `get_account`, `list_accounts`) got moved into its own file, `accounts.py`. Every rule about transfers (`create_transfer`) got moved into its own file, `transfers.py`. Each of those files has its own small `router` object — think of it as "the box these rules get packed into" — and then `main.py` has exactly two lines that say "take the accounts box, and the transfers box, and plug them both into the real app." That's it. Nothing more mysterious than: decide which rules belong together, put them in their own file, then plug that file's box into the main app.

### Technical deep dive
Mechanically, here's the whole sequence, step by step, with no skipped steps:
1. In `accounts.py`, you write `router = APIRouter(...)`. This creates an empty box. It is not connected to anything yet — if you ran your server right now with only this, none of these routes would actually work, because this box isn't plugged in.
2. Still in `accounts.py`, every route you write — `@router.get(...)`, `@router.post(...)` — gets added into that box, not onto the real app.
3. In `main.py`, you write `app.include_router(accounts.router)`. This is the literal "plug the box into the house" step. Before this line runs, the routes inside that box are invisible to anyone using your API. After this line runs, they work exactly like any normal route.
4. You do the exact same thing for `transfers.py`'s box.

So the entire idea of "routers" is just: write groups of related routes in their own file, inside a box (`APIRouter()`), then plug each box into the real app with one line (`include_router`). Nothing about how an individual route works has changed at all — `@router.get(...)` behaves exactly like `@app.get(...)` always did; it's purely about *where you physically write the code* and *how it gets reconnected*.

### Connecting back
So "splitting routes across routers" is not a new way of writing a single route — it's a new way of *organizing many routes* once you have too many to comfortably keep in one file. Nothing changes about how any one route works; only where it physically lives, and the one extra step (`include_router`) needed to reconnect it.

## Thing 2: "sharing logic across routes with dependency injection (`Depends()`)"

### Simple version
Sometimes, before a route's actual job can run, something needs to be checked or prepared first — "does this account exist," "did they send a valid password," "what page of results did they ask for." If more than one route needs the exact same check, you'd normally have to copy-paste that same checking code into every route that needs it. Dependency injection is a way to write that checking code *once*, in its own separate function, and then just tell FastAPI "run this first, automatically, before this route" — using `Depends(...)` — instead of pasting the same code over and over.

### Real-life example
Think about starting a new job. On your very first day, HR checks your ID, verifies your paperwork, and sets you up in the system — once. After that, you don't re-do that whole process every single time you walk into a different department. Each department just trusts that "HR already checked this person, here they are, already verified." Dependency injection is that HR step: a check written once, that every route who needs it can just ask for, instead of each department re-inventing its own ID-checking process from scratch.

### Real-world use case
In the demo app, `get_account_or_404` is exactly this. Three different routes (`get_account`, `update_balance`, and anything else that needs one specific account) all need to answer the same question first: "does this account ID actually exist, and if not, send back a 404." Instead of writing that same `if account not found: error` check inside all three route functions, it's written once, as its own function, and each route just says `account: dict = Depends(get_account_or_404)` in its parameter list. FastAPI sees that, runs `get_account_or_404` by itself first, and only calls your actual route function afterward, handing it the real account it already found.

### Technical deep dive
Here's the literal mechanical sequence, with no steps skipped:
1. You write a normal Python function, `get_account_or_404`, that does one specific job — check something, and either raise an error or return a result.
2. In a route's own parameter list, you write `something = Depends(get_account_or_404)`. This is the actual instruction to FastAPI: "before you call this route, call `get_account_or_404` first."
3. When a real request comes in, FastAPI sees that `Depends(...)`, calls `get_account_or_404` on its own, and waits for it to either raise an error (in which case your route never even runs) or return a value.
4. If it returned a value, FastAPI hands that value to your route as the parameter you named — in this case, `account`.
5. Your route's own code never has to perform the check itself. It just trusts that if its own body is running at all, the check already passed.

The actual word "Depends" is just a plain Python function — there's no special syntax happening. Writing `Depends(get_account_or_404)` as a parameter's default value is simply the specific spot FastAPI looks for this instruction.

### Connecting back
So dependency injection isn't some separate, exotic FastAPI feature — it's the direct answer to "I don't want to copy-paste this same check into five different routes." You write the check once, as its own function, and `Depends(...)` is the one-word instruction that tells FastAPI "run this before the route, every time this route is called."

## 1. Why split into routers at all

### Simple version
`APIRouter` is a mini version of `FastAPI` itself — you define routes on it exactly the way you'd define them on `app`, except it isn't live until you plug it into the real app with `app.include_router(...)`. This lets you put related routes (all the account routes, all the transfer routes) in their own file instead of one giant `main.py`.

### Real-life example
Think of a filing cabinet. One drawer holding every single paper the office has ever produced — invoices, contracts, HR forms, all mixed together — technically works, but finding anything means digging through everything. A filing cabinet with labeled drawers ("Accounts", "Transfers") means you open exactly one drawer for the thing you're looking for, and a new hire can guess where something lives without being told. `APIRouter` is the labeled drawer; `app.include_router()` is sliding that drawer into the cabinet.

### Real-world use case
Doc 01 and doc 02's demo app put `create_account`, `get_account`, `create_transfer` and friends all directly on `app` in one file. The real app below splits them into `app/routers/accounts.py` and `app/routers/transfers.py`, each with its own `APIRouter`. Here's the actual first line written inside `accounts.py`, before a single route is defined — this is where `APIRouter(prefix="/accounts", tags=["accounts"])`, the line the technical deep dive below is all about, actually gets written:

```python
# app/routers/accounts.py (top of the file, before any @router... routes)
from fastapi import APIRouter

router = APIRouter(prefix="/accounts", tags=["accounts"])
```

`transfers.py` has the exact same kind of line at its own top, just with `/transfers` and `["transfers"]` instead of `/accounts` and `["accounts"]`. Then `app/main.py` just imports both files and plugs their routers into the real app:

```python
# app/main.py
from fastapi import FastAPI
from app.routers import accounts, transfers

app = FastAPI(title="Demo Accounts API v3 - routers & dependency injection")

app.include_router(accounts.router)
app.include_router(transfers.router)
```

That's the entire file. Every route doc 01/02 would have put here now lives in `routers/accounts.py` or `routers/transfers.py` instead.

### Technical deep dive
`APIRouter(prefix="/accounts", tags=["accounts"])` does two things worth calling out separately — and you just saw exactly where that line gets written, at the top of `accounts.py`, above. `prefix` is prepended to every route's path *on that router* — a route declared as `@router.get("/{account_id}")` becomes `GET /accounts/{account_id}` once included, so every route on the router writes its path relative to the prefix, never repeating `/accounts` itself (writing `@router.get("/accounts/{account_id}")` on a router that already has `prefix="/accounts"` would produce `/accounts/accounts/{account_id}`, which is a real, easy-to-make mistake). `tags=["accounts"]` is purely cosmetic — it's what groups these routes together under an "accounts" heading in the `/docs` Swagger UI rather than one long undifferentiated list.

Here's that grouping actually happening, captured from this exact demo app's real `/docs` page — "accounts" and "transfers" show up as two separate, labeled, collapsible sections instead of one long flat list of routes:

![Swagger UI /docs page showing routes grouped under separate 'accounts' and 'transfers' headings, produced purely by each router's tags=[...] value](../diagrams/router_tags_swagger_grouping.png)

That "accounts" / "transfers" heading text is literally just the string you put inside `tags=[...]` on each router — nothing fancier than that, and nothing you have to additionally configure anywhere else.

`prefix` and `tags` don't have to be set on the router itself — they can instead be passed to `include_router()` at the point where the router gets plugged in:

```python
# in accounts.py: leave the router bare, no prefix, no tags here
router = APIRouter()

# then in main.py, set them later, at include time, instead:
app.include_router(accounts.router, prefix="/accounts", tags=["accounts"])
```

Both ways produce the exact same running API when a router is only ever mounted once. Mounting the *same router module* more than once is where "internal vs external API" comes in — and there are actually two different things people mean by that, worth telling apart clearly instead of blurring together.

**Pattern A — the literal same router object, mounted twice, identical behavior at two URLs.** You build one `APIRouter`, call `include_router()` on it twice with two different prefixes, and both mounts behave completely identically: same routes, same fields, same everything, just reachable under two different URL prefixes:

```python
app.include_router(accounts.router, prefix="/internal/accounts", tags=["internal-accounts"])
app.include_router(accounts.router, prefix="/external/accounts", tags=["external-accounts"])
```

This genuinely works, and genuinely produces two separate, separately-labeled Swagger groups — real and used in practice for things like offering `/v1/accounts` and `/v2/accounts` as aliases of the exact same routes, or keeping an old path alive alongside a new one. But notice what it *can't* do: it's the literal same route functions and the literal same `response_model` answering both times, just at two different URL prefixes. If the internal and external versions need to actually *differ* — different fields allowed through, an extra admin-only route that only one of them has — pattern A alone cannot produce that, no matter which prefix you mount it under.

**Pattern B — a router *factory*: a function that builds a fresh, differently-configured `APIRouter` each time you call it.** This is the actual mechanism behind a real internal-vs-external split. Rather than take that on faith, here's a complete, separate, standalone demo — not part of this doc's main app — built and genuinely run to verify it:

```python
class AccountExternalOut(BaseModel):
    """What a customer or an outside developer is allowed to see."""
    id: int
    holder: str
    balance: float


class AccountInternalOut(AccountExternalOut):
    """Everything external callers get, PLUS fields only your own
    company's tools should ever see."""
    internal_notes: str
    debug_raw_id: str


def build_accounts_router(audience: str) -> APIRouter:
    """Builds a FRESH APIRouter every time it's called - audience is
    either "internal" or "external", and that one parameter is what
    makes the two mounts genuinely different, not just reachable at
    different URLs."""
    router = APIRouter()
    response_model = AccountInternalOut if audience == "internal" else AccountExternalOut

    @router.get("/{account_id}", response_model=response_model)
    def get_account(account: dict = Depends(get_account_or_404)):
        return account

    if audience == "internal":
        # only ever added to the router when audience == "internal" -
        # the external router instance never gets this route at all
        @router.get("/_debug/raw")
        def debug_raw_accounts():
            return accounts

    return router


app.include_router(build_accounts_router("internal"), prefix="/internal/accounts", tags=["internal-accounts"])
app.include_router(build_accounts_router("external"), prefix="/external/accounts", tags=["external-accounts"])
```

What each part does:

- `build_accounts_router("internal")` and `build_accounts_router("external")` — each call `APIRouter()` fresh and get back a genuinely separate router object, not the same one reused (unlike pattern A).
- `if audience == "internal":` — makes the earlier "extra route" idea literal: `GET /_debug/raw` is defined *only inside that `if`*.
- What that means for the external router — that route simply does not exist at all when `build_accounts_router` runs with `"external"`. Not hidden, not blocked by a permission check, just never registered in the first place.

Here is what that actually produces, captured from the real, live `/docs` page of exactly this running code:

![Swagger UI /docs page showing two mounts of the same accounts router factory: the internal-accounts group has two routes (Get Account and the internal-only Debug Raw Accounts), the external-accounts group has only one route, and the AccountExternalOut / AccountInternalOut schemas are expanded side by side showing the external model has three fields while the internal model has those same three plus internal_notes and debug_raw_id](../diagrams/internal_external_router_mounts.png)

And the real request/response bodies behind that same running app — the same account, fetched through each mount:

```
GET /internal/accounts/1
status: 200
{
  "id": 1,
  "holder": "Priya Shah",
  "balance": 3000.0,
  "internal_notes": "VIP customer, waived overdraft fee 2026-03-02",
  "debug_raw_id": "acct_row_000441"
}

GET /external/accounts/1
status: 200
{
  "id": 1,
  "holder": "Priya Shah",
  "balance": 3000.0
}

GET /internal/accounts/_debug/raw
status: 200
{
  "1": {
    "id": 1,
    "holder": "Priya Shah",
    "balance": 3000.0,
    "internal_notes": "VIP customer, waived overdraft fee 2026-03-02",
    "debug_raw_id": "acct_row_000441"
  }
}

GET /external/accounts/_debug/raw
status: 404
{"detail": "Not Found"}
```

Same account, same underlying data, fetched through two different URL prefixes — the internal mount's response genuinely contains two fields (`internal_notes`, `debug_raw_id`) the external mount's response never includes at all. That's not a filter hiding them at request time; it's `response_model` itself: Pydantic builds the actual response from whichever model the route declared, and `AccountExternalOut` simply never mentions those two field names, so there's nothing for them to appear as. The internal-only route 404s cleanly when requested through the external mount, for the plainer reason that it was never registered on that router instance at all.

This doc's own demo app ([section 2](#2-the-extended-demo-app) onward) never actually does this — it mounts each router exactly once, same as "pattern A, used once" above. The internal/external split above is a separate, small, standalone demo, built and run purely to verify this one concept for real; nothing in [sections 2](#2-the-extended-demo-app) onward depends on it existing.

### Connecting back
Routers don't add any new capability FastAPI didn't already have — every route on a router could, in principle, be written directly on `app`. What routers buy you is purely organizational: as the Accounts API grows past the handful of routes in this doc into dozens of real endpoints, "every route lives directly on `app` in one file" stops being viable long before "every route lives on a router in its own file, with `app` just wiring routers together" does.

## 2. The extended demo app

This builds on doc 02's Accounts domain, simplified slightly (holder + balance only, no nested address/account_type) so the file split and the dependency logic are the clear focus. Four files:

### The folder layout these four files live in

Before looking at any code, here's the actual folder structure being built — this matters because the code below only works if the files sit exactly here, and nothing about this layout was shown before now:

```
fast_api/
    app/
        __init__.py
        main.py
        dependencies.py
        routers/
            __init__.py
            accounts.py
            transfers.py
```

`app/` holds `main.py` and `dependencies.py` directly, and a `routers/` folder sits inside `app/` holding `accounts.py` and `transfers.py`. That nesting is exactly what makes `from app.dependencies import ...` and `from app.routers.accounts import ...` valid later — the dots in `app.routers.accounts` are literally walking down this folder structure, `app/routers/accounts.py`, one slash at a time.

The two `__init__.py` files are completely empty — open one, there's nothing inside it. Historically, their entire job was to tell Python "this folder isn't just a loose pile of scripts, it's an importable package" — without one, older Python versions would refuse `from app.dependencies import ...` entirely. Modern Python (3.3 onward) relaxed this and can actually import a plain folder without an `__init__.py` too (verified this directly rather than assuming it) — but keeping an empty one in every package folder is still the overwhelmingly common real-world convention, including in this demo app, because it's explicit and some tools still expect it. So: create the two empty files exactly where the tree above shows them, and don't worry about them beyond that — they do nothing active, they're just a marker.

```python
# app/dependencies.py
"""
Shared dependencies for the Accounts API.

These are the building blocks every router below plugs into FastAPI's
Depends() system. None of this is route-specific logic - that's the point.
"""
from fastapi import Header, HTTPException, Query

db_log: list[str] = []
VALID_API_KEY = "topsecret123"
call_count = {"n": 0}


def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    """Gate dependency: doesn't feed data into the route, just decides
    whether the request is even allowed to reach it."""
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


def get_account_or_404(account_id: int) -> dict:
    """Path-parameter dependency: FastAPI sees this needs 'account_id'
    and pulls it from the URL path automatically, same as it would for
    a route function."""
    from app.routers.accounts import accounts

    account = accounts.get(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


class Pagination:
    """A class used as a dependency instead of a function. FastAPI calls
    Pagination(...) the same way it would call a function, resolving
    skip/limit from the query string, and hands your route an instance."""

    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


def count_call() -> int:
    """Used twice in one route signature purely to demonstrate FastAPI's
    per-request dependency caching (section 8)."""
    call_count["n"] += 1
    return call_count["n"]


def get_db():
    """Yield dependency: everything before yield is setup, everything
    after is teardown, guaranteed to run even if the route raises."""
    db_log.append("OPEN session")
    session = {"log": db_log}
    try:
        yield session
    finally:
        db_log.append("CLOSE session")
```

```python
# app/routers/accounts.py
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies import Pagination, count_call, get_account_or_404, get_db

router = APIRouter(prefix="/accounts", tags=["accounts"])

accounts: dict[int, dict] = {
    1: {"id": 1, "holder": "Ravi Kumar", "balance": 5000.00},
    2: {"id": 2, "holder": "Priya Shah", "balance": 3000.00},
    3: {"id": 3, "holder": "Anjali Mehta", "balance": 12500.00},
}
next_id = 4


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    id: int
    holder: str
    balance: float


@router.get("", response_model=list[AccountOut])
def list_accounts(pagination: Pagination = Depends()):
    values = list(accounts.values())
    return values[pagination.skip : pagination.skip + pagination.limit]


# NOTE: this route is defined BEFORE "/{account_id}" below on purpose -
# see section 1's technical deep dive about route-matching order.
@router.get("/_dependency_cache_demo")
def dependency_cache_demo(first: int = Depends(count_call), second: int = Depends(count_call)):
    return {"first": first, "second": second}


@router.get("/{account_id}", response_model=AccountOut)
def get_account(account: dict = Depends(get_account_or_404)):
    return account


@router.post("", status_code=201, response_model=AccountOut)
def create_account(account: AccountIn, db: dict = Depends(get_db)):
    global next_id
    new_account = {"id": next_id, "holder": account.holder, "balance": account.balance}
    accounts[next_id] = new_account
    db["log"].append(f"INSERT account id={next_id}")
    next_id += 1
    return new_account


@router.patch("/{account_id}/balance", response_model=AccountOut)
def update_balance(
    new_balance: float,
    account: dict = Depends(get_account_or_404),
    db: dict = Depends(get_db),
):
    account["balance"] = new_balance
    db["log"].append(f"UPDATE account id={account['id']} balance={new_balance}")
    return account
```

```python
# app/routers/transfers.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator

from app.dependencies import get_db, verify_api_key
from app.routers.accounts import accounts

# dependencies=[Depends(verify_api_key)] applies to EVERY route on this
# router - no route below mentions verify_api_key itself.
router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float = Field(gt=0)

    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("from_account_id and to_account_id must be different")
        return self


@router.post("")
def create_transfer(transfer: TransferRequest, db: dict = Depends(get_db)):
    from_acc = accounts.get(transfer.from_account_id)
    to_acc = accounts.get(transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")

    from_acc["balance"] -= transfer.amount
    to_acc["balance"] += transfer.amount
    db["log"].append(f"TRANSFER {transfer.amount} from={transfer.from_account_id} to={transfer.to_account_id}")
    return {"status": "ok", "transfer": transfer.model_dump()}
```

```python
# app/main.py
from fastapi import FastAPI
from app.routers import accounts, transfers

app = FastAPI(title="Demo Accounts API v3 - routers & dependency injection")
app.include_router(accounts.router)
app.include_router(transfers.router)
```

### What every new piece is actually doing, and why you'd bother writing it

Each piece below starts with the exact lines of code it's talking about (copied from the four files above), followed by what each part of those lines does.

**In `app/dependencies.py`:**

**1. The imports**

The code:

```python
from fastapi import Header, HTTPException, Query
```

What each part does:

- `from fastapi import Header, HTTPException, Query` — imports three things used across this file.
- `Header` — reads a value out of the incoming HTTP request's headers. It's the same idea as `Query` reading one out of the URL's query string, just pointed at a different part of the request.

**2. The three module-level values: `db_log`, `VALID_API_KEY`, `call_count`**

The code:

```python
db_log: list[str] = []
VALID_API_KEY = "topsecret123"
call_count = {"n": 0}
```

What each part does:

- `db_log: list[str] = []` — creates one plain Python list the moment this file is first imported. Because it's written at the top level of the module (not inside any function), every request, from every route in the whole app, shares this exact same list. That's deliberate; it's what lets [section 5](#5-yield-dependencies--setup-and-guaranteed-teardown) and [section 8](#8-a-quick-note-on-dependency-caching-within-one-request) show a running log across multiple calls.
- `VALID_API_KEY = "topsecret123"` — a plain constant standing in for a real secret. A real app would read this from an environment variable or a secrets manager, never hardcode it; a hardcoded string is enough to demonstrate the mechanism itself.
- `call_count = {"n": 0}` — looks like an odd way to store one number: a dict with a single key, `"n"`, instead of just `call_count = 0`.
- Why a dict instead of a plain number — a Python scoping rule. Inside `count_call()` below, `call_count["n"] += 1` is modifying the dict that already exists, which is always allowed from inside a function. Writing `call_count += 1` on a plain int, instead, would try to create a brand-new *local* variable named `call_count` inside the function, which Python blocks unless you add a `global call_count` line first. Wrapping the number in a dict sidesteps needing `global` at all — a small trick that shows up often in real code.

**3. `verify_api_key` — the gate dependency**

The code:

```python
def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    """Gate dependency: doesn't feed data into the route, just decides
    whether the request is even allowed to reach it."""
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key
```

What each part does:

- `Header(default=None)` — works exactly like the `Query(...)`/`Field(...)` defaults already used before, except it tells FastAPI "find this value among the request's headers," not the query string or body.
- `x_api_key` vs. the real header `X-API-Key` — FastAPI looks for a header literally named `X-API-Key` (capitalized, hyphenated) even though the Python parameter is named `x_api_key` (lowercase, underscored). FastAPI converts between the two naming conventions for you, since real HTTP headers traditionally use hyphens and Python names can't.
- `str | None` — a type hint meaning "a string, or `None`". It's the modern shorthand for what doc 02 would have written as `Optional[str]`.
- The two `if` checks — plain checks, each raising `HTTPException` with a 401 status when something's wrong.
- `return x_api_key` — hands back the validated key string if both checks pass. That return value only matters when this dependency is used per-route rather than router-wide (see [section 6](#6-dependencies-at-the-router-level-vs-per-route)).

**4. `get_account_or_404` — a dependency that reads the URL path**

The code:

```python
def get_account_or_404(account_id: int) -> dict:
    """Path-parameter dependency: FastAPI sees this needs 'account_id'
    and pulls it from the URL path automatically, same as it would for
    a route function."""
    from app.routers.accounts import accounts

    account = accounts.get(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account
```

What each part does:

- `account_id: int` — its only parameter, with no `Query`/`Header` wrapper around it. A bare `int` parameter like this is exactly what tells FastAPI "pull this one from the URL path," the same rule doc 01 already established for route functions themselves.
- `from app.routers.accounts import accounts` — an import written *inside* the function body instead of up at the top of the file with the others. That's not a style choice; it's required here.
- Why it has to be inside the function — `accounts.py` already imports things from this very `dependencies.py` file at its own top (`from app.dependencies import ...`). If `dependencies.py` also tried to import from `accounts.py` at its own top, Python would hit a circular import: each file waiting on the other to finish loading before it can finish loading itself.
- Proven, not assumed — writing that same import at the top of this file produces `ImportError: cannot import name 'accounts' from partially initialized module 'app.routers.accounts' (most likely due to a circular import)`.
- How moving it fixes the problem — moving the import inside the function delays it until the function is actually *called*, by which point both files have already finished loading, so the circular dependency never actually gets hit.

**5. `Pagination` — a class used as a dependency**

The code:

```python
class Pagination:
    """A class used as a dependency instead of a function. FastAPI calls
    Pagination(...) the same way it would call a function, resolving
    skip/limit from the query string, and hands your route an instance."""

    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit
```

What each part does:

- `class Pagination:` — an ordinary Python class, not a Pydantic `BaseModel` like every class in doc 02. There's no validation happening inside this class at all.
- `__init__(self, skip: int = 0, limit: int = Query(default=10, le=100))` — just stores whatever two numbers it's given as `self.skip` and `self.limit`.
- Where the real validation happens — the `le=100` check is still genuinely happening, but it's the `Query(...)` default FastAPI resolves *before* this `__init__` ever runs, not something the class itself checks.

**6. `count_call` — exists only for the caching demo**

The code:

```python
def count_call() -> int:
    """Used twice in one route signature purely to demonstrate FastAPI's
    per-request dependency caching (section 8)."""
    call_count["n"] += 1
    return call_count["n"]
```

What each part does:

- `call_count["n"] += 1` / `return call_count["n"]` — increments the counter and returns the new value, nothing else to it.
- Why it exists — purely to make [section 8](#8-a-quick-note-on-dependency-caching-within-one-request)'s dependency-caching demo visible.

**7. `get_db` — a yield dependency**

The code:

```python
def get_db():
    """Yield dependency: everything before yield is setup, everything
    after is teardown, guaranteed to run even if the route raises."""
    db_log.append("OPEN session")
    session = {"log": db_log}
    try:
        yield session
    finally:
        db_log.append("CLOSE session")
```

What each part does:

- `yield` instead of `return` — the same generator syntax as any other Python generator function, just put to a new use here.
- `db_log.append("OPEN session")` — runs first.
- `yield session` — the point where this function pauses and hands `session` over to whatever called it (the route).
- `finally:` block — everything in it runs only after the route is completely done with the session, guaranteed, even if the route raises an exception along the way (full mechanics in [section 5](#5-yield-dependencies--setup-and-guaranteed-teardown)).

**In `app/routers/accounts.py`:**

**8. The imports**

The code:

```python
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies import Pagination, count_call, get_account_or_404, get_db
```

What each part does:

- `APIRouter` and `Depends` — the two central new names this whole doc is built around. `APIRouter` is the class you instantiate to get a "drawer" object ([section 1](#1-why-split-into-routers-at-all)); `Depends` is the function you wrap around another function or class to tell FastAPI "resolve this first, then hand me the result."
- `from app.dependencies import Pagination, count_call, get_account_or_404, get_db` — pulls four specific names in from the other file. It's the same `from <module> import <names>` syntax already used for `fastapi`/`pydantic`, just now pointed at this project's own file instead of an installed library.

**9. The router object and the in-memory storage**

The code:

```python
router = APIRouter(prefix="/accounts", tags=["accounts"])

accounts: dict[int, dict] = {
    1: {"id": 1, "holder": "Ravi Kumar", "balance": 5000.00},
    2: {"id": 2, "holder": "Priya Shah", "balance": 3000.00},
    3: {"id": 3, "holder": "Anjali Mehta", "balance": 12500.00},
}
next_id = 4
```

What each part does:

- `router = APIRouter(prefix="/accounts", tags=["accounts"])` — the actual line that creates this file's "drawer." Every `@router...` decorator below this line registers a route onto this one object, not onto the real `app`, which doesn't even exist in this file.
- `accounts` and `next_id` — the same in-memory storage pattern from doc 01/02, just living in this file now instead of a single shared `main.py`.

**10. `list_accounts` — a class dependency in action**

The code:

```python
@router.get("", response_model=list[AccountOut])
def list_accounts(pagination: Pagination = Depends()):
    values = list(accounts.values())
    return values[pagination.skip : pagination.skip + pagination.limit]
```

What each part does:

- `@router.get` — the decorator is `@router.get`, not `@app.get`, because this route belongs to the router, not the app directly.
- `""` as the path — just an empty string, because `prefix="/accounts"` already supplies the `/accounts` part. Once this router is included into the real app, this becomes `GET /accounts`.
- `response_model=list[AccountOut]` — new syntax. Doc 02 showed `response_model=AccountOut` for one object; `list[AccountOut]` is the same idea for "a list of that shape": every item in whatever this route returns gets validated and filtered through `AccountOut`, one at a time.
- `pagination: Pagination = Depends()` — the actual, literal syntax `Depends()` uses. Writing `Depends()` (or `Depends(Pagination)`, see [section 4](#4-classes-as-dependencies--pagination)) as a parameter's default value is what tells FastAPI: "before running `list_accounts`, go build a `Pagination` object first, using whatever `Pagination.__init__` needs from the request, and hand me that finished object as `pagination`."
- Nothing special about the word `Depends` — it's not special Python syntax on its own. It's an ordinary function call, used in a spot (a parameter's default value) where FastAPI specifically goes looking for it.

**11. `_dependency_cache_demo`**

The code:

```python
@router.get("/_dependency_cache_demo")
def dependency_cache_demo(first: int = Depends(count_call), second: int = Depends(count_call)):
    return {"first": first, "second": second}
```

What each part does:

- The whole route — explained by its own code comment in the file above and by [section 8](#8-a-quick-note-on-dependency-caching-within-one-request) further down. Its only job is to make dependency caching visible.

**12. `get_account` — a function dependency in action**

The code:

```python
@router.get("/{account_id}", response_model=AccountOut)
def get_account(account: dict = Depends(get_account_or_404)):
    return account
```

What each part does:

- `Depends(get_account_or_404)` — the same `Depends(...)` syntax, this time wrapped around a plain function instead of a class.
- Where `account_id` comes from — it never appears anywhere in `get_account`'s own parameter list. FastAPI sees that `get_account_or_404` (the function `Depends()` points at) needs an `account_id` parameter, and pulls that straight from this route's own URL path (`/{account_id}`) to satisfy it, before ever calling `get_account` itself (full mechanics in [section 3](#3-function-dependencies-that-read-the-path--get_account_or_404)).

**13. `create_account` — a yield dependency in action**

The code:

```python
@router.post("", status_code=201, response_model=AccountOut)
def create_account(account: AccountIn, db: dict = Depends(get_db)):
    global next_id
    new_account = {"id": next_id, "holder": account.holder, "balance": account.balance}
    accounts[next_id] = new_account
    db["log"].append(f"INSERT account id={next_id}")
    next_id += 1
    return new_account
```

What each part does:

- `account: AccountIn` — the same request-body pattern from doc 02.
- `db: dict = Depends(get_db)` — the new part. Because `get_db` is written with `yield`, FastAPI runs its setup code, hands this route the yielded `session` dict as `db`, and only runs `get_db`'s teardown code once this whole function has returned ([section 5](#5-yield-dependencies--setup-and-guaranteed-teardown)).

**14. `update_balance` — two dependencies in one signature**

The code:

```python
@router.patch("/{account_id}/balance", response_model=AccountOut)
def update_balance(
    new_balance: float,
    account: dict = Depends(get_account_or_404),
    db: dict = Depends(get_db),
):
```

What each part does:

- Two `Depends(...)` calls stacked in one signature — `get_account_or_404` and `get_db` both run, independently, before the function body ever executes.

**In `app/routers/transfers.py`:**

**15. Importing the other router's `accounts` dict**

The code:

```python
from app.routers.accounts import accounts
```

What each part does:

- What it does — reaches into the *other* router file and imports its `accounts` dict directly.
- Why this works, and genuinely matters — Python only loads a module's code once and reuses that same loaded result everywhere it's imported. `accounts.py`'s `accounts` dict is one single dict object, and `transfers.py` importing it here gets a reference to that exact same dict, not a separate copy.
- What you see because of it — a transfer processed through this file is immediately visible if you then call a `GET /accounts/{account_id}` route defined in the other file.

**16. A router-wide dependency**

The code:

```python
router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])
```

What each part does:

- `dependencies=[Depends(verify_api_key)]` — the new piece here, passed directly into the `APIRouter(...)` constructor instead of onto one specific route.
- What that changes — `verify_api_key` now runs before *every single route* registered on this router, without any of those routes mentioning it themselves (full mechanics in [section 6](#6-dependencies-at-the-router-level-vs-per-route)).

**17. `TransferRequest` and `create_transfer`**

The code:

```python
@router.post("")
def create_transfer(transfer: TransferRequest, db: dict = Depends(get_db)):
```

What each part does:

- `TransferRequest` and its `@model_validator` — unchanged from doc 02, just relocated into this file, since this is where the transfer route itself now lives.
- `create_transfer` — an ordinary route with one `Depends(get_db)` of its own, on top of whatever `verify_api_key` already enforced at the router level before this function was ever reached.

**In `app/main.py`:**

**18. Plugging both routers into the real app**

The code:

```python
from app.routers import accounts, transfers

app = FastAPI(title="Demo Accounts API v3 - routers & dependency injection")
app.include_router(accounts.router)
app.include_router(transfers.router)
```

What each part does:

- `from app.routers import accounts, transfers` — imports the two *modules themselves*, not specific functions or classes out of them, unlike every other import in this doc.
- Why that matters — it's what makes `accounts.router` and `transfers.router` (used on the last two lines) valid: `accounts` here refers to the whole `accounts.py` file, and `.router` reaches the one router object defined inside it.
- `app.include_router(accounts.router)` and `app.include_router(transfers.router)` — the two lines that actually make everything above this point real. Until this call, `accounts.router` and `transfers.router` are just router objects sitting in their own files, entirely disconnected from the live `app`.
- What `include_router(...)` does — copies every route already registered on that router onto the real `app`, applying that router's own `prefix` and `tags` along the way. Nothing in `accounts.py` or `transfers.py` is reachable over HTTP until these two lines run.

## 3. Function dependencies that read the path — `get_account_or_404`

### Simple version
A dependency function can take the exact same kind of parameters a route function can — including path parameters — and FastAPI fills them in from the request the same way, before your route ever runs.

### Real-life example
Think of airport security before you reach your actual gate. Every gate's agent doesn't re-check your ID and boarding pass from scratch — that check already happened once, at a shared checkpoint everyone passes through, and by the time you reach your gate the airline already knows who you are. `get_account_or_404` is that shared checkpoint for every route that operates on one account by ID: the "does this account exist" question gets asked and answered in exactly one place, and every route downstream just gets a real account, never has to ask again.

### Real-world use case
`get_account_or_404(account_id: int)` never appears explicitly as a parameter on `get_account` — FastAPI sees the route needs `Depends(get_account_or_404)`, sees *that function* needs `account_id`, and pulls it straight from the URL path, exactly as if `get_account` had declared `account_id: int` itself. Two real calls against the same route show both outcomes:

```
GET /accounts/2
status: 200
{"id": 2, "holder": "Priya Shah", "balance": 3000.0}

GET /accounts/999
status: 404
{"detail": "Account 999 not found"}
```

`get_account`'s own body is just `return account` — one line. All the actual logic, including the 404, lives in the dependency, reused identically by `update_balance` further down in [section 2](#2-the-extended-demo-app)'s code.

### Technical deep dive
This works because FastAPI resolves dependencies recursively, re-running its normal "where does this parameter come from" logic *inside* a dependency function exactly the way it does for a route function: no type hint with a special marker means "look in the path/query for a matching name," a `Body(...)`/`Header(...)` annotation means look there instead, and a nested `Depends(...)` means resolve that one first. `get_account_or_404` isn't doing anything magic — it's just a function FastAPI calls for you, with its own arguments filled in the normal way, before calling your actual route function with whatever that dependency returned.

### Connecting back
Any logic a route needs "before it can actually do its job" — checking something exists, checking something is allowed, loading something from a path parameter — is a candidate to pull out into a dependency instead of being the first few lines of every route function. The moment you catch yourself writing the same `if thing is None: raise HTTPException(404, ...)` at the top of two different routes, that's the dependency you're missing.

## 4. Classes as dependencies — `Pagination`

### Simple version
A dependency doesn't have to be a function — a class works too, as long as FastAPI can call it (which every class is, via `__init__`). `Depends()` with no arguments, used as a parameter's default, tells FastAPI "build this from the parameter's own type hint."

### Real-life example
Compare ordering coffee by naming three separate things ("medium, oat milk, extra shot") versus just saying "the usual" and having the barista already know it means all three together. `Pagination` bundles "skip" and "limit" into one object instead of two separate loose parameters threaded through every route that needs pagination — the route asks for "the usual pagination," not three individually-spelled-out values.

### Real-world use case
`list_accounts(pagination: Pagination = Depends())` — note the bare `Depends()`, no argument. FastAPI looks at the type hint (`Pagination`) and calls `Pagination(skip=..., limit=...)` itself, resolving `skip` and `limit` from the query string exactly as if they were ordinary route parameters, because that's literally what `Pagination.__init__` declares them as. A real call:

```
GET /accounts?skip=1&limit=1
status: 200
[{"id": 2, "holder": "Priya Shah", "balance": 3000.0}]
```

Three accounts exist; `skip=1` skips the first, `limit=1` caps the result at one — exactly `Pagination(skip=1, limit=1)`'s job, with `limit`'s `Query(default=10, le=100)` meaning a caller can never ask for more than 100 at once.

### Technical deep dive
Before anything about caching or resolution order, here's what each piece of `__init__(self, skip: int = 0, limit: int = Query(default=10, le=100))` actually is — this is the part worth being completely explicit about:

- **`skip`** — how many records to skip over from the start of the list before returning anything. 10 accounts exist, you ask for `skip=3`, the first 3 are skipped and you get record 4 onward. This is the "where do I start" half of pagination.
- **`limit`** — the maximum number of records to return, counted from wherever `skip` left off. `skip=3&limit=2` means "skip the first 3, then hand me at most 2 more" — records 4 and 5, nothing past that. This is the "how many per page" half of pagination.
- **`Query(...)`** — a FastAPI helper used as a parameter's default value, to say "this value comes from the URL's query string (the `?skip=1&limit=1` part after the `?`), and here is exactly how to default and/or validate it." It's one of three places a route or dependency parameter's value can come from: the URL path itself (`{account_id}`, a path parameter), the request body (JSON, for POST/PUT), or the query string (`Query(...)`, for everything else — filters, pagination, optional flags). FastAPI already infers "this is a query parameter" for a plain scalar default like `skip: int = 0` with no wrapper at all; you only reach for `Query(...)` explicitly once you need to attach validation or metadata beyond a bare default — which `limit` does here, via `le=100`.
- **`default=10`** — the value `limit` takes when the caller's request doesn't include a `?limit=...` at all. Call `GET /accounts` with no query string whatsoever, and `limit` is `10` without any extra code — functionally identical to writing `limit: int = 10` directly, just spelled out inside `Query(...)` because `le=100` also needs to be attached to the same parameter.
- **`le=100`** — "less than or equal to 100": a validation constraint FastAPI checks automatically, before your code runs at all. `le` mirrors Python's own comparison operators (`gt`/`ge`/`lt`/`le` → greater-than / greater-or-equal / less-than / less-or-equal), so `le=100` reads as "this value must be `<= 100`." Ask for more than that and FastAPI never even reaches `Pagination.__init__` — it rejects the request itself with a 422.

Verified — the exact same `Pagination` class, asked for more than the cap allows:

```
GET /accounts?limit=500
status: 422
{
  "detail": [
    {
      "type": "less_than_equal",
      "loc": ["query", "limit"],
      "msg": "Input should be less than or equal to 100",
      "input": "500",
      "ctx": {"le": 100}
    }
  ]
}
```

That `detail` body is FastAPI's own validation-error format — `loc` names exactly which parameter failed (`"query", "limit"`), and `msg`/`ctx` say exactly why. Nothing inside `Pagination.__init__` produced this; the class is never even called.

With the basics settled, here's the part about *when* each piece actually runs:

- `Depends()` with no argument vs. `Depends(Pagination)` — they do the same thing when the parameter is also type-hinted as `Pagination`. The bare form is shorthand that reads the callable off the type hint instead of making you repeat it.
- Why that works — `Pagination.__init__` itself looks exactly like a route function signature to FastAPI: a plain `skip: int = 0` pulled from the query string, and `limit: int = Query(default=10, le=100)` with FastAPI's own validation applied before `Pagination` is even constructed.
- When the `le=100` check happens — if someone requests `limit=500`, FastAPI rejects it with a 422 before `Pagination.__init__` runs at all (exactly the output above), because the `le=100` constraint is checked at the parameter-resolution stage, not inside your class.

### Connecting back
Reach for a class dependency specifically when a dependency's "result" is naturally more than one related value that travel together — pagination (skip + limit), a date range (start + end), a set of filters. A single value with no related fields is usually clearer as a plain function dependency like `get_account_or_404`.

## 5. Yield dependencies — setup and guaranteed teardown

### Simple version
A dependency written with `yield` instead of `return` splits into two halves: everything before `yield` runs *before* your route, and everything after `yield` runs *after* your route returns — and FastAPI guarantees the "after" part runs even if your route raises an exception.

### Real-life example
Think of a library checking out a book. The librarian logs it out before handing it to you (setup), you go use it however you like, and whether you return it in perfect condition or spill coffee on it, the librarian still logs it back in when it comes back (teardown) — the "log it back in" step isn't conditional on how your reading went. `get_db`'s `try/finally` around `yield` is exactly that guarantee: "CLOSE session" happens whether the route finished cleanly or blew up.

### Real-world use case
`get_db()` appends `"OPEN session"` before handing a session dict to the route, and `"CLOSE session"` after, no matter what. Two real sequences, captured by clearing the log and checking it right after each call:

```
POST /accounts {"holder": "Dev Patel", "balance": 1000}
status: 201
db_log: ['OPEN session', 'INSERT account id=4', 'CLOSE session']

POST /transfers (with a valid API key) {"from_account_id": 1, "to_account_id": 2, "amount": 500}
status: 200
db_log: ['OPEN session', 'TRANSFER 500.0 from=1 to=2', 'CLOSE session']
```

In both cases, the route's own line (`INSERT ...` / `TRANSFER ...`) is sandwiched exactly between the dependency's open and close — the route never had to open or close anything itself.

### Technical deep dive
This is the standard pattern for any resource that needs cleanup — a real database session, a file handle, a lock. `try: yield session / finally: ...` is what makes teardown unconditional: if the route function (or anything else between `yield` and the route returning) raises, Python still runs the `finally` block on its way out, so `"CLOSE session"` is logged even on a failed request. A plain `return session` with no `yield` has no equivalent "after the route" hook at all — once a dependency returns a value, FastAPI's involvement with it is over.

### Connecting back
Any dependency representing something that needs to be "closed," "released," or "cleaned up" after the request — not just given to the route — should use `yield`, not `return`. A dependency that just computes or looks up a value with nothing to clean up afterward (`get_account_or_404`, `Pagination`) has no reason to.

## 6. Dependencies at the router level vs. per-route

### Simple version
`Depends(...)` can be listed once on an entire `APIRouter` (`dependencies=[Depends(verify_api_key)]`), applying it to every route on that router automatically, instead of writing `Depends(verify_api_key)` as a parameter on each route individually.

### Real-life example
Think of a building's front-door key card reader versus a separate lock on every individual office door inside. If every employee needs to swipe in at the front door no matter which office they're headed to, you put the reader at the front door once — you don't install an identical reader on every single office door and remember to configure each one the same way.

### Real-world use case
Every route on `transfers.router` needs a valid API key; none of `accounts.router`'s routes do (in this demo app) — a deliberate split to show the contrast. `transfers.router`'s `APIRouter(..., dependencies=[Depends(verify_api_key)])` means `create_transfer`'s own signature never mentions `verify_api_key` at all, yet every call is gated by it:

```
POST /transfers (no X-API-Key header)
status: 401
{"detail": "X-API-Key header is required"}

POST /transfers (X-API-Key: nope)
status: 401
{"detail": "Invalid API key"}

POST /transfers (X-API-Key: topsecret123)
status: 200
{"status": "ok", "transfer": {"from_account_id": 1, "to_account_id": 2, "amount": 500.0}}
```

### Technical deep dive
A router-level dependency still runs exactly like any other dependency — it's resolved before the route function, can raise `HTTPException` to short-circuit the request, and FastAPI still applies it per-route internally. The difference is purely where it's declared. One real consequence worth knowing: `verify_api_key`'s *return value* (the validated key string) is thrown away when it's declared this way — `create_transfer`'s signature has nowhere to receive it, because router-level `dependencies=[...]` entries are only ever run for their side effects (raise or don't raise), never for their return value. If a route genuinely needs the dependency's result as data, it has to be declared as a normal parameter on that specific route instead (`key: str = Depends(verify_api_key)`), not router-wide.

### Connecting back
Router-level `dependencies=[...]` is for "every route here needs this gate," and per-route `Depends(...)` is for "this specific route needs this value (or this specific gate)." Mixing both on the same router is completely normal — `transfers.router` gates everything with `verify_api_key` at the router level, while individual routes still add their own per-route dependencies (`get_db`) for things that aren't shared by every single route.

## 7. Overriding dependencies for testing

### Simple version
`app.dependency_overrides` is a dictionary FastAPI checks before calling the real dependency function — if a dependency is a key in that dict, FastAPI calls the *replacement* function instead, for every request, until you clear it.

### Real-life example
Think of a fire drill. Nobody wants to test "does the real fire alarm actually work" by setting an actual fire — you temporarily swap in a drill procedure that exercises everything else (people leaving, headcounts, the logistics) without the real trigger. `app.dependency_overrides[verify_api_key] = lambda: "test-key"` is the drill switch for authentication specifically: everything downstream behaves as if a valid key was supplied, without a test actually having to know or send one.

### Real-world use case
This is exactly why `TestClient` (the tool this whole doc series verifies itself with) is practical to use against routes with real auth — you don't want every test of `/transfers`'s actual business logic to also have to carry a real API key around. Overriding, using the override, then clearing it again, captured for real:

```
app.dependency_overrides[verify_api_key] = lambda: "test-key"

POST /transfers (NO header at all, override active)
status: 200
{"status": "ok", "transfer": {"from_account_id": 2, "to_account_id": 3, "amount": 100.0}}

app.dependency_overrides.clear()

POST /transfers (no header, override cleared)
status: 401
{"detail": "X-API-Key header is required"}
```

Same exact request both times — the only thing that changed was whether an override was registered.

### Technical deep dive
The dictionary is keyed by the *dependency function object itself* (`verify_api_key`, the function, not a string naming it), which is why both the real app and your test need to import the exact same function to override it correctly. This mechanism works for any dependency, not just auth — a test suite commonly overrides a real `get_db` (one that opens a real database connection) with a version pointed at a throwaway test database, so tests never touch production data. It's deliberately global and mutable on the `app` object, which is exactly why clearing it afterward (`app.dependency_overrides.clear()`) matters — an override left in place silently changes the behavior of every subsequent test that happens to share the same `app` instance.

### Connecting back
`dependency_overrides` is a testing tool, not a production pattern — real request traffic should always go through the real dependency. Its entire value is letting tests isolate "does my route's actual logic work" from "does my auth/db/external-service dependency work," checking each independently instead of needing a real API key or a real database spun up just to test a transfer's math.

## 8. A quick note on dependency caching within one request

### Simple version
"Dependency caching" means this: if the same dependency is needed more than once while FastAPI is handling one single incoming request, it only actually calls that dependency once, and reuses that one result everywhere else it's needed inside that same request. It does **not** mean the result survives between different requests — the very next request, even a second later, starts completely fresh.

### Real-life example
Picture one restaurant order ticket that gets passed to three different stations — grill, salad, dessert. If all three stations need to know "what table is this for," the host writes the table number on the ticket once, and every station reads that same note off the ticket instead of each one walking back to separately ask the host. The table number is resolved once per ticket (once per request) and reused everywhere that ticket travels. A different ticket — a different request — gets its own fresh "ask the host" moment, with its own fresh answer.

### Real-world use case
`dependency_cache_demo` asks for the exact same dependency, `count_call`, twice in its own signature, specifically so the caching behavior is visible from outside instead of invisible:

```python
@router.get("/_dependency_cache_demo")
def dependency_cache_demo(first: int = Depends(count_call), second: int = Depends(count_call)):
    return {"first": first, "second": second}
```

and `count_call` itself does one simple, deliberately observable thing — it bumps a shared counter by 1 and returns the new value, so a real HTTP response can reveal whether the function genuinely ran once or twice:

```python
call_count = {"n": 0}

def count_call() -> int:
    call_count["n"] += 1
    return call_count["n"]
```

If no caching existed, the very first request would show `{"first": 1, "second": 2}` — the function running twice, the counter climbing twice, within that one request. That is **not** what actually happens. Here is the real, verified output of hitting this route twice in a row:

```
GET /accounts/_dependency_cache_demo (1st request)
status: 200
{"first": 1, "second": 1}

GET /accounts/_dependency_cache_demo (2nd request)
status: 200
{"first": 2, "second": 2}
```

### Technical deep dive
Here is exactly what FastAPI does, step by step, for that one single request:

1. FastAPI reads `dependency_cache_demo`'s signature and sees two parameters, `first` and `second`, each needing `Depends(count_call)`.
2. Before calling either one, FastAPI asks itself: "have I already resolved `count_call` once during this specific request?" At the very start of the request, the answer is no.
3. FastAPI calls `count_call()` for real, to resolve `first`. Inside, `call_count["n"] += 1` genuinely runs — the counter genuinely moves (say, 0 → 1) — and `1` is returned. FastAPI stores this result, tagged as "this request's answer for `count_call`," before moving on to the next parameter.
4. FastAPI now needs a value for `second`, which also says `Depends(count_call)`. It asks the same question again — and this time the answer is **yes** (step 3 just answered it). So it does **not** call `count_call()` a second time. It simply hands back the `1` it already has stored. The function body does not run again; the counter does not move again.
5. The route function itself now runs, with `first=1, second=1`, and returns `{"first": 1, "second": 1}` — exactly the real output captured above.
6. The request finishes, and FastAPI discards "this request's" stored results — they only ever belonged to that one request.
7. A brand new request arrives (the 2nd call above). Step 2's question gets asked fresh, and the answer is once again "no" — nothing is cached yet for *this* request. So `count_call()` genuinely runs again, the counter genuinely moves again (1 → 2), and both `first` and `second` land on `2`.

That's the entire mechanism behind why the real output reads `{"first": 1, "second": 1}` then `{"first": 2, "second": 2}`, instead of `{"first": 1, "second": 2}` then `{"first": 3, "second": 4}`: within any one request, the counter only ever moves once, no matter how many separate parameters inside that request ask for `count_call`.

One switch controls this, and you're very rarely the one flipping it: `Depends(count_call, use_cache=True)` — and `use_cache=True` is the default, so plain `Depends(count_call)` already means "cache within the request." If a dependency genuinely needs to re-run every single time it's asked for, even multiple times inside one request — maybe it hands back a fresh random value, or "the exact current timestamp," where reusing the first answer would be wrong — you'd write `Depends(count_call, use_cache=False)` instead, and then even the very first request above would show `{"first": 1, "second": 2}`.

Last thing worth being explicit about: "depended on twice" doesn't require two parameters sitting side by side like this demo does. The far more common real case is two *different* routes, or a route and one of its own sub-dependencies, that each separately declare the same dependency function — for example, two different pieces of one request's dependency tree both writing `Depends(get_current_user)`. FastAPI resolves `get_current_user` once for that whole request and reuses it everywhere it's needed across that request's entire dependency tree, not only when it's written twice on one function's own signature.

### Connecting back
This matters whenever a dependency does real work you don't want repeated for no reason — hitting a database, decoding a JWT, calling another internal service. Without caching, needing "who is the logged-in user" in both an auth-gate dependency and the route itself would mean decoding that same JWT twice per request; with caching (the default), it's decoded once per request and reused everywhere else that request needs it. The one case to actively watch for is the opposite: if a dependency's entire purpose is to produce something fresh on every single use — a random token, "right now" — the default caching will quietly hand back the first use's frozen value for every later use in that same request. That's exactly when `use_cache=False` earns its place.

## Interview questions

1. What problem does `APIRouter` actually solve — what capability does a router have that writing routes directly on `app` doesn't, versus what's purely organizational?
2. What does the `prefix` argument on `APIRouter` do, and what mistake does a developer make if they also include that same prefix inside an individual route's own path string?
3. How does FastAPI resolve `account_id` inside `get_account_or_404` when the route function itself (`get_account`) never declares `account_id` as a parameter at all?
4. Why would you reach for a class as a dependency (like `Pagination`) instead of a plain function? What has to be true about the class for `Depends()` with no arguments to work?
5. What's the actual mechanical difference between a dependency that `return`s a value and one that `yield`s it? Why does the `yield` version wrap its cleanup code in `try/finally` specifically?
6. What's the practical difference between declaring `dependencies=[Depends(verify_api_key)]` on an `APIRouter` versus adding `Depends(verify_api_key)` as a parameter on every individual route in that router? Name one thing you lose by choosing the router-level form.
7. Can a route that depends on a router-level dependency (declared via `dependencies=[...]`) access that dependency's return value directly? Why or why not?
8. What does `app.dependency_overrides` actually do, mechanically, and why is it the dictionary's *key* that matters rather than some string name?
9. If two different routes both depend (directly or through a shared sub-dependency) on the same dependency function within a single request, does that function run once or twice? What determines this, and what flag would change it?
10. A yield dependency's teardown code runs in a `finally` block. If the route function itself raises an unhandled exception, does the teardown still run? What would break if it didn't?

## Practice questions

Attempt these yourself first — recreate the four-file structure from [section 2](#2-the-extended-demo-app) in your own `D:\interview prep\fast_api` folder, extend it, run it for real, and see what happens before checking anything. Then share your code and real output for a check.

1. **Add a new router from scratch.** Create a third `APIRouter` (your choice of domain — a simple `/transactions` history endpoint for an account works well) with its own prefix and tag, add at least one real route to it, wire it into `main.py` with `include_router`, and capture a real successful call against it.

2. **Give a router-level dependency a real side effect you can observe.** Add a second router-level dependency to `accounts.router` (not `transfers.router`) that logs something to a list every time any accounts route is hit — then call two or three different account routes and show, with real captured output, that the log grew once per request regardless of which specific route was called.

3. **Deliberately trigger the route-ordering bug, then fix it.** Take `dependency_cache_demo` and `get_account`, swap their order in the file so `"/{account_id}"` is now defined first, restart, and capture the real (wrong) response when you hit `/accounts/_dependency_cache_demo` — it should get swallowed by the `{account_id}` route instead. Then move it back, confirm the real correct response returns, and explain in writing why the order mattered.

4. **Write your own yield dependency with a failure case.** Add a yield dependency that logs "OPEN" and "CLOSE" the same way `get_db` does, but use it in a route that deliberately raises an `HTTPException` partway through (after the dependency has already opened). Capture real output showing "CLOSE" still appears in the log even though the route raised — this is the guarantee from [section 5](#5-yield-dependencies--setup-and-guaranteed-teardown).

5. **Override a dependency that returns real data, not just an auth gate.** Pick `get_account_or_404` and override it in a small test script so it returns a fake account dict without ever checking the real `accounts` dictionary. Call `/accounts/999` (which would normally 404) and capture the real 200 response the override produces instead, then clear the override and confirm `/accounts/999` goes back to a real 404.

### How to run the practice code and test

Same two options doc 01 and doc 02 walked through — recreate the file structure from [section 2](#2-the-extended-demo-app) in your `D:\interview prep\fast_api` folder, make the change the question asks for, then either:

**Option A — `TestClient`, no server needed.** Add a small script alongside your `app/` package:
```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app, raise_server_exceptions=False)
response = client.get("/accounts", params={"skip": 0, "limit": 2})
print("status:", response.status_code)
print("body:", response.json())
```

**Option B — a real running server**, with `uvicorn app.main:app --reload` (run from the folder containing the `app/` package), then either `curl` or the `/docs` Swagger UI — this time you'll actually see the "accounts" and "transfers" tags grouping routes separately, which is the `tags=[...]` argument from [section 1](#1-why-split-into-routers-at-all) in action.

## How the output in this doc was actually captured

Same method as doc 01 and doc 02: the four files from [section 2](#2-the-extended-demo-app) were written for real, a separate script imported `app.main.app`, built a `TestClient(app, raise_server_exceptions=False)`, and fired one real request per scenario shown in this doc — eleven calls total, covering pagination, the path-parameter dependency's success and 404 paths, a yield dependency's open/close log on two different routes, a router-level auth gate's blocked/wrong-key/success paths, a cross-field validation failure still firing inside a router, a dependency override being applied and then cleared, and the per-request dependency-caching counter across two separate requests. Every status code and response body shown above is that script's real printed output, pasted in verbatim — nothing in this doc was typed from memory or reasoned out without running it.

[Section 1](#1-why-split-into-routers-at-all)'s internal-vs-external router-factory example and [section 4](#4-classes-as-dependencies--pagination)'s `limit=500` validation error were each verified the same way, but as their own separate, standalone scripts outside the four-file app above — the `build_accounts_router("internal" / "external")` example was written as its own tiny app, run under `TestClient`, and hit with all four requests shown (both account fetches, both `_debug/raw` calls); the Swagger screenshot embedded in [section 1](#1-why-split-into-routers-at-all) was captured from that same app actually running (via `uvicorn`), with both tag groups and both schemas expanded, not mocked up or drawn by hand. The `limit=500` 422 body in [section 4](#4-classes-as-dependencies--pagination) came from a separate three-line `Pagination` + route test, also run for real. None of this changes or depends on the main four-file app from [section 2](#2-the-extended-demo-app) — both are small, disposable scripts built solely to confirm these two specific claims before writing them into the doc.

---

*When you've worked through these, share your code and the real output you captured. Once this one's checked off, say "next" and I'll build the next doc.*
