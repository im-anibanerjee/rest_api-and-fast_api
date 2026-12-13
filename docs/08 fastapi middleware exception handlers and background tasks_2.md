# 08 — Middleware, Exception Handlers & Background Tasks, part 2 of 2: the exception's message, jobs vs middleware, and the original deep dive (FastAPI)

This is part 2 of doc 08. **Part 1**, `08 fastapi middleware exception handlers and background tasks_1.md`, covers what doc 08 adds and the folder after it, "framework-agnostic", and how an exception handler is registered and used (sections [1](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08)–[3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response)). This part picks up at [section 4](#4-why-super__init__-and-why-its-message-isnt-in-the-json) — the section numbers carry on from part 1 — and ends with the interview and practice questions for the whole of doc 08.

Everything below was run for real, with FastAPI `0.165.0` and Starlette, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 4. Why `super().__init__(...)`, and why its message isn't in the JSON

### Simple version

**What `super().__init__(...)` does.** `InsufficientFundsError` is built on Python's own `Exception` class (its *parent*). `Exception` has its own `__init__`, which stores the error's **message**. When our class writes its own `__init__`, Python stops running the parent's one automatically — so `super().__init__(message)` means "now also run the parent's `__init__`, with this message". After that:

- `str(exc)` is the readable message: `"Account 3 has 50.0, cannot cover a transfer of 1000.0"`.
- `exc.args` holds that message.
- If nobody catches the error, Python's traceback ends with that message, so a developer reading the logs sees a clear sentence.

Without it, `str(exc)` would be just `"(3, 1000.0, 50.0)"` — the raw numbers, with no explanation (piece 1 shows both).

**Why the message wasn't in the JSON.** Because the handler never puts it there. The handler builds the JSON by hand, from four things it chooses: `"error": "insufficient_funds"`, `exc.account_id`, `exc.requested`, `exc.available`. It never uses `str(exc)`, so the message isn't sent. The message is for *developers* (logs, tracebacks); the JSON fields are for *programs* (a frontend can read `available` and show "you have ₹50"). If you want the sentence in the JSON too, add `"message": str(exc)` to the handler (piece 2 does).

**Why it wasn't printed anywhere either.** Python only prints an error's message when the error is **not caught** (that's the traceback). Here, FastAPI caught it and the handler turned it into a normal `422` response, so there was nothing to print. The only line printed was the middleware's own `[...] POST /transfers -> 422 (...)` log line. Piece 3 removes the handler and shows the message printed in the server's log.

### Real-life example

A bank clerk fills in a rejection form for a cheque. The form has an internal note at the top ("Account 3 has 50, cannot cover 1000" — `super().__init__`'s message) and some boxes the customer gets a copy of (`error`, `account_id`, `requested`, `available`). What the customer receives is only the boxes the clerk copies onto the slip (the handler's JSON). The internal note stays in the bank's files, and only gets read when something goes wrong with nobody handling it (a traceback in the logs).

### Real-world use case

At work, error messages are written for the logs and for developers; API error bodies are designed for the frontend, usually as fixed fields and codes (`"error": "insufficient_funds"`) that the frontend can check without reading English sentences. Some teams also include a human-readable `"message"` field — it's a design choice, made in the handler.

### Technical deep dive — proven for real

**1. With and without `super().__init__`.** Two copies of the same error class, one calling `super().__init__(message)` and one not:

```python
# super_demo.py
import traceback


class WithSuper(Exception):
    def __init__(self, account_id, requested, available):
        self.account_id = account_id
        self.requested = requested
        self.available = available
        super().__init__(f"Account {account_id} has {available}, cannot cover a transfer of {requested}")


class WithoutSuper(Exception):
    def __init__(self, account_id, requested, available):
        self.account_id = account_id
        self.requested = requested
        self.available = available


for cls in (WithSuper, WithoutSuper):
    exc = cls(3, 1000.0, 50.0)
    print(f"=== {cls.__name__} ===")
    print("   str(exc)  :", str(exc))
    print("   exc.args  :", exc.args)
    print("   details   :", exc.account_id, exc.requested, exc.available)

print("=== the last line of the traceback Python prints when nobody catches it ===")
for cls in (WithSuper, WithoutSuper):
    print("  ", traceback.format_exception_only(cls(3, 1000.0, 50.0))[-1].strip())
```

What each part does:

- `WithSuper` — exactly `InsufficientFundsError`'s shape.
- `WithoutSuper` — the same, minus the `super().__init__(...)` line.
- `str(exc)`, `exc.args` — what the parent `Exception` stored as the message.
- `traceback.format_exception_only(...)` — gives the last line Python's traceback would print if nobody caught the error.

Real output:

```
=== WithSuper ===
   str(exc)  : Account 3 has 50.0, cannot cover a transfer of 1000.0
   exc.args  : ('Account 3 has 50.0, cannot cover a transfer of 1000.0',)
   details   : 3 1000.0 50.0
=== WithoutSuper ===
   str(exc)  : (3, 1000.0, 50.0)
   exc.args  : (3, 1000.0, 50.0)
   details   : 3 1000.0 50.0
=== the last line of the traceback Python prints when nobody catches it ===
   WithSuper: Account 3 has 50.0, cannot cover a transfer of 1000.0
   WithoutSuper: (3, 1000.0, 50.0)
```

What it shows:

- **With `super().__init__`** — `str(exc)` and the traceback's last line are the readable sentence.
- **Without it** — Python falls back to the raw arguments the object was created with, `(3, 1000.0, 50.0)`. The three facts (`account_id`, `requested`, `available`) are there either way, because our own lines set them — only the message is lost.

**2. Putting the message into the JSON.** The real app, sending the overdraft transfer twice: once with the handler as written, once after swapping in a handler that adds `"message": str(exc)`:

```python
# message_demo.py
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.exceptions import InsufficientFundsError
from app.main import app

body = {"from_account_id": 3, "to_account_id": 1, "amount": 1000}
key = {"X-API-Key": "topsecret123"}


async def handler_with_message(request, exc: InsufficientFundsError):
    '''
    the same handler, plus the exception's own message as one more field
    '''
    return JSONResponse(
        status_code=422,
        content={
            "error": "insufficient_funds",
            "message": str(exc),
            "account_id": exc.account_id,
            "requested": exc.requested,
            "available": exc.available,
        },
    )


with TestClient(app) as client:
    print("=== 1. the handler as written: only the four fields it picks ===")
    r = client.post("/transfers", json=body, headers=key)
    print("  ", r.status_code, r.json())

    app.exception_handlers[InsufficientFundsError] = handler_with_message
    app.middleware_stack = None
    print("=== 2. a handler that also puts str(exc) in the JSON ===")
    r = client.post("/transfers", json=body, headers=key)
    print("  ", r.status_code, r.json())
```

What each part does:

- `handler_with_message` — the same as `insufficient_funds_handler`, plus one line, `"message": str(exc)`.
- `app.exception_handlers[InsufficientFundsError] = handler_with_message` — replaces the table's row for the rest of this run.
- `app.middleware_stack = None` — FastAPI builds its error-catching layer from the table on the first request; this tells it to build it again, so the new row is used.
- Both requests use the same `TestClient`, so the database connection stays on the same event loop (doc 10's lesson).

Real output:

```
=== 1. the handler as written: only the four fields it picks ===
[e431f389-c55e-4a3a-9862-ab96b53e131e] POST /transfers -> 422 (53.59ms)
   422 {'error': 'insufficient_funds', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
=== 2. a handler that also puts str(exc) in the JSON ===
[9165079f-cfd1-42a5-9dad-2367c15bea91] POST /transfers -> 422 (4.42ms)
   422 {'error': 'insufficient_funds', 'message': 'Account 3 has 50.0, cannot cover a transfer of 1000.0', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
```

The first response has only the four fields the handler picks. The second has the sentence too — because that handler chose to include it.

**3. Where the message *does* get printed: when nobody handles the error.** A copy of the app with the same routers but **no** handler registered, started with uvicorn, and sent the same overdraft transfer:

```python
# no_handler_app.py
from fastapi import FastAPI

from app.routers import accounts, auth, transfers

'''
the same routers, but no exception handler registered for InsufficientFundsError
'''
app = FastAPI()
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transfers.router)
```

```bash
# run_no_handler.sh
uvicorn no_handler_app:app --port 8013 > no_handler.log 2>&1 &
sleep 3
echo "--- what the client gets"
curl -s -w ' [%{http_code}]' -X POST localhost:8013/transfers -H 'Content-Type: application/json' \
  -H 'X-API-Key: topsecret123' -d '{"from_account_id": 3, "to_account_id": 1, "amount": 1000}'; echo
kill %1; sleep 1
echo "--- what the server's log shows (first and last lines of the traceback)"
grep -E "Exception in ASGI|^Traceback|InsufficientFundsError:" no_handler.log
```

What each part does:

- `no_handler_app.py` — the same three routers, but no `@app.exception_handler(...)`, so the table has no row for `InsufficientFundsError`.
- `run_no_handler.sh` — starts it on port 8013, sends the transfer, stops it, then shows the first and last lines of the error report uvicorn wrote to its log.

Real output:

```
--- what the client gets
Internal Server Error [500]
--- what the server's log shows (first and last lines of the traceback)
ERROR:    Exception in ASGI application
Traceback (most recent call last):
app.exceptions.InsufficientFundsError: Account 3 has 50.0, cannot cover a transfer of 1000.0
```

With no row in the table, nothing turns the error into a nice response: the client gets a bare `500 Internal Server Error`, and the server's log gets the full traceback, whose last line is **the message from `super().__init__`**. That's the message's real job: telling a developer what went wrong when an error isn't handled.

### Connecting back

- **The internal note** is `super().__init__`'s message (piece 1): it's what `str(exc)` and tracebacks show.
- **The customer's copy** is the handler's JSON: it has exactly the boxes the handler fills in (piece 2), and the note only appears if the handler copies it.
- **Read only when nobody handles it**: piece 3's server log, where the unhandled error's traceback ends with the note.

---

## 5. Middleware, background tasks and scheduled jobs: three different things

### Simple version

They all run "outside" your route's main code, which is why they get mixed up, but they're triggered by different things:

- **Middleware** ([section 8](#8-middleware-code-that-runs-around-every-request-not-just-some)) runs **around every request**: once before the route, once after. No request, no middleware. Example: the request timer.
- **A background task** ([section 9](#9-background-tasks-work-that-happens-after-the-response-is-already-gone)) runs **once, after one particular response has been sent**, because that route asked for it with `background_tasks.add_task(...)`. Example: the audit log after a transfer. **The audit log is a background task, not middleware**: it's queued by one route for one request, and it doesn't wrap anything.
- **A scheduled job** runs **on a clock** — every hour, every day at 6 a.m. — whether or not anyone sends a request. Example: "every hour, fetch today's USD→INR rate from a website and save it". **That is neither middleware nor a background task.** It's a scheduled (or periodic) job.

Where a scheduled job lives, in a FastAPI project:

- **Inside the app's process**, started when the server starts (in `lifespan`, doc 04), either with a small `asyncio` loop (piece 1 below) or with a scheduling library such as APScheduler.
- **Outside the app**, as a separate program started by a scheduler: Linux `cron`, Windows Task Scheduler, Celery beat, or a cloud scheduler. It runs a script, or calls one of the app's routes on a timer.

### Real-life example

A shop:

- **Middleware** is the door counter that clicks for every customer who comes in and goes out.
- **A background task** is the cashier filing a customer's receipt *after* that customer has left — once per sale, only because there was a sale.
- **A scheduled job** is the shopkeeper phoning the supplier every morning at 9 to check today's prices — it happens even if no customer ever walks in.

### Real-world use case

At work: request logging, timing, CORS and authentication headers are middleware; sending a confirmation email or writing an audit row after one request are background tasks (or, for heavy work, a job queue like Celery); refreshing exchange rates, nightly reports, clean-up of old records and reminder emails are scheduled jobs. When a job must run even with several copies of the app running, teams usually move it outside the app (cron, Celery beat, a cloud scheduler) so it runs exactly once, not once per copy.

### Technical deep dive — proven for real

**1. All three in one small app, on one timeline.** A small separate demo, kept apart from the bank app so the three ideas are easy to see. `rates_site.py` stands in for the outside website (a local server, so the run doesn't depend on a real website being up), and `bank_app.py` has a scheduled job, a middleware, a route and a background task, each printing when it runs:

```python
# rates_site.py
import itertools

from fastapi import FastAPI

'''
stands in for an outside website that publishes the usd to inr rate
each call returns a slightly different number, like a live rate
'''
app = FastAPI()
rates = itertools.cycle([84.10, 84.12, 84.09, 84.15, 84.11])


@app.get("/usd-inr")
def usd_inr():
    return {"usd_inr": next(rates)}
```

```python
# bank_app.py
import asyncio
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import BackgroundTasks, FastAPI, Request

START = time.perf_counter()
RATES_URL = "http://127.0.0.1:8011/usd-inr"


def log(who, text):
    print(f"t={time.perf_counter() - START:5.1f}s  [{who}] {text}", flush=True)


async def refresh_rate_every(seconds: int, app: FastAPI):
    '''
    the scheduled job: wakes up on a timer, not because of any request
    '''
    async with httpx.AsyncClient() as client:
        while True:
            reply = await client.get(RATES_URL)
            app.state.usd_inr = reply.json()["usd_inr"]
            log("scheduled job", f"fetched usd_inr = {app.state.usd_inr} from the rates website")
            await asyncio.sleep(seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    starts the job when the server starts, stops it when the server stops
    '''
    job = asyncio.create_task(refresh_rate_every(2, app))
    yield
    job.cancel()


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def log_every_request(request: Request, call_next):
    '''
    middleware: runs around every request, and only when a request comes in
    '''
    log("middleware", f"{request.method} {request.url.path} arrived")
    response = await call_next(request)
    log("middleware", f"{request.method} {request.url.path} -> {response.status_code}")
    return response


def write_audit(amount_usd: float, amount_inr: float):
    '''
    a background task: runs once, after this one response has been sent
    '''
    log("background task", f"audit: converted {amount_usd} usd to {amount_inr} inr")


@app.get("/convert")
def convert(usd: float, background_tasks: BackgroundTasks):
    inr = round(usd * app.state.usd_inr, 2)
    background_tasks.add_task(write_audit, usd, inr)
    log("route", f"/convert answering {usd} usd = {inr} inr")
    return {"usd": usd, "inr": inr, "rate": app.state.usd_inr}
```

```bash
# run_jobs.sh
uvicorn rates_site:app --port 8011 --log-level warning &
SITE=$!
sleep 2
uvicorn bank_app:app --port 8012 --log-level warning > bank_app.log 2>&1 &
APP=$!
sleep 5
curl -s "localhost:8012/convert?usd=100" > client_reply.txt
sleep 3
kill $APP $SITE
sleep 1
echo "--- the bank app's log"
cat bank_app.log
echo "--- what the client got"
cat client_reply.txt; echo
```

What each part does:

- `rates_site.py` — a tiny server with one route, `/usd-inr`, returning a slightly different rate each time, like a live website.
- `refresh_rate_every(seconds, app)` — **the scheduled job**: a loop that fetches the rate with `httpx` (an HTTP client), saves it in `app.state.usd_inr`, then sleeps. Nothing in it waits for a request.
- `lifespan` — starts the job with `asyncio.create_task(...)` when the server starts, and cancels it when the server stops.
- `log_every_request` — **middleware** (the decorator form from doc 11): logs before and after every request.
- `write_audit` — **the background task**: queued by `/convert` with `background_tasks.add_task(...)`.
- `/convert` — **the route**: converts USD to INR with the latest rate.
- `run_jobs.sh` — starts both servers, waits 5 seconds without any request, sends **one** request, waits 3 more seconds, stops both, and shows the bank app's log.

Real output:

```
--- the bank app's log
t=  0.1s  [scheduled job] fetched usd_inr = 84.1 from the rates website
t=  2.1s  [scheduled job] fetched usd_inr = 84.12 from the rates website
t=  4.1s  [scheduled job] fetched usd_inr = 84.09 from the rates website
t=  4.6s  [middleware] GET /convert arrived
t=  4.6s  [route] /convert answering 100.0 usd = 8409.0 inr
t=  4.6s  [middleware] GET /convert -> 200
t=  4.6s  [background task] audit: converted 100.0 usd to 8409.0 inr
t=  6.1s  [scheduled job] fetched usd_inr = 84.15 from the rates website
--- what the client got
{"usd":100.0,"inr":8409.0,"rate":84.09}
```

![Three different things, from one real run: on a timeline from 0 to 7 seconds, the SCHEDULED JOB (lifespan + asyncio task, a timer) fetched the rate at 0.1s, 2.1s, 4.1s and 6.1s; the MIDDLEWARE (around every request) ran only at 4.6s, request in and response out; the ROUTE GET /convert ran only at 4.6s, answering 100 usd = 8409.0 inr; and the BACKGROUND TASK ran only at 4.6s, the audit after the response; the job ran 4 times with no request at all, while middleware, route and background task ran only for the one request](../diagrams/doc08_job_vs_middleware_vs_background.png)

What it shows:

- **The scheduled job** ran at 0.1s, 2.1s, 4.1s and 6.1s — four times, with **no request** involved in three of them. It's driven by a timer.
- **The middleware** printed only at 4.6s, around the one request — twice (in, then out).
- **The background task** ran once, at 4.6s, right after that request's response — and only because the route queued it.
- The route used the rate the job had fetched at 4.1s (`84.09`), so the client got `8409.0` for 100 USD.

**2. Side by side.**

| | Middleware | Background task | Scheduled job |
|---|---|---|---|
| What starts it | every incoming request | one route calling `background_tasks.add_task(...)` | a clock / timer |
| How often | twice per request (before and after) | once, for that one request | every N minutes, or at set times |
| Runs with no requests? | no | no | yes |
| Can change the response? | yes ([section 8](#8-middleware-code-that-runs-around-every-request-not-just-some)'s middleware adds two headers) | no — the response has already gone | no — there's no response |
| In this series | `RequestTimingMiddleware` ([section 8](#8-middleware-code-that-runs-around-every-request-not-just-some)), doc 11 | `write_audit_log` ([section 9](#9-background-tasks-work-that-happens-after-the-response-is-already-gone)) | `refresh_rate_every` (piece 1) |
| Typical tools | `app.add_middleware`, `@app.middleware("http")` | `BackgroundTasks` | `lifespan` + `asyncio`, APScheduler, `cron`, Celery beat, cloud schedulers |

What each part does:

- **What starts it** — the real difference between the three.
- **Runs with no requests?** — the quickest test: if it must happen even when nobody calls the API, it's a scheduled job.
- **Can change the response?** — only middleware sits on the response's way out.

### Connecting back

- **The door counter** is the middleware lines at 4.6s; **filing the receipt after the customer left** is the background task line at 4.6s; **phoning the supplier every morning** is the job lines at 0.1s, 2.1s, 4.1s and 6.1s.
- So the audit log in [section 9](#9-background-tasks-work-that-happens-after-the-response-is-already-gone) is a background task, and "fetch the USD→INR rate on a schedule" is a scheduled job — neither of them is middleware.

---

## 6. A real bug, caught by actually trying it: transfers can overdraw an account

### Simple version

`create_transfer` (doc 04) does exactly two things: subtract from one account, add to another. It never checks whether the "subtract" would take the account below zero.

### Real-life example

It's like a vending machine that dispenses a snack and only afterward checks whether you actually inserted enough coins — by then the snack is already gone.

### Real-world use case

An account going negative without anyone noticing is exactly the kind of bug that looks fine in every happy-path demo and then causes a real problem the first time a real user (or a bug somewhere upstream) sends an amount larger than the balance.

### Technical deep dive — proven for real, before any fix

Account 3 ("Still Valid Val") had a real balance of 50.0 (left over from doc 07). A transfer of 1000 was sent against it, with no check in place yet:

```python
r = client.post("/transfers", json={"from_account_id": 3, "to_account_id": 1, "amount": 1000},
                 headers={"X-API-Key": "topsecret123"})
```

```
OVERDRAFT TRANSFER (no check exists yet) 200 {'status': 'ok', 'transfer': {...}}
AFTER  200 {'id': 3, 'holder': 'Still Valid Val', 'balance': -950.0}
```

A real 200 success response, and a real negative balance left in the real database afterward. (The account's balance was restored to 50.0 immediately after confirming this, before building the fix below.)

### Connecting back

This is the same kind of thing doc 04's `TestClient` lifespan gotcha and doc 06's "fresh repository instance" bug were: a real failure, found by actually running the code, not by reading the code and guessing. The fix below uses this doc's two new tools — a custom exception plus an exception handler — specifically because it's a cleaner shape than scattering `raise HTTPException(...)` calls inline wherever a business rule might be violated.

---

## 7. Exception handlers: a business rule that doesn't need to know about HTTP

### Simple version

Instead of raising `HTTPException(422, "insufficient funds")` directly inside the route, this app defines its own plain Python exception (`InsufficientFundsError`, no FastAPI import at all) and registers a handler, once, that knows how to turn *that specific exception type* into an HTTP response — no matter where in the app it gets raised from.

### Real-life example

It's like a translator who sits at one desk at the airport. Any traveler speaking a particular language gets sent to that one desk, regardless of which gate they arrived at — the translator doesn't need to be duplicated at every single gate.

### Real-world use case

If this business rule later needed to be checked from three different places (the transfer route, a scheduled batch job, an admin tool) they could all just raise `InsufficientFundsError` and never need to know they're (sometimes) running inside a web framework at all. Only the one registered handler needs to know HTTP exists.

### Technical deep dive — proven for real

```python
# app/exceptions.py
class InsufficientFundsError(Exception):
    """Framework-agnostic on purpose - this could just as easily be raised
    from deep inside a service object (doc 06) that has never imported
    FastAPI at all. A registered exception handler (see app/main.py) is the
    one place that knows how to turn it into an actual HTTP response."""

    def __init__(self, account_id: int, requested: float, available: float):
        self.account_id = account_id
        self.requested = requested
        self.available = available
        super().__init__(
            f"Account {account_id} has {available}, cannot cover a transfer of {requested}"
        )
```

```python
# app/main.py (the whole file, with line numbers, is in section 1)
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import InsufficientFundsError


@app.exception_handler(InsufficientFundsError)
async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
    # This is the one place InsufficientFundsError ever gets turned into an
    # actual HTTP response - wherever in the app it gets raised from, it
    # always lands here, since FastAPI matches handlers by exception type,
    # not by which route raised it.
    return JSONResponse(
        status_code=422,
        content={
            "error": "insufficient_funds",
            "account_id": exc.account_id,
            "requested": exc.requested,
            "available": exc.available,
        },
    )
```

```python
# app/routers/transfers.py (the whole file, with its imports and line numbers, is in section 1)
from app.exceptions import InsufficientFundsError

if from_acc.balance < transfer.amount:
    raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
```

What each part does:

- `class InsufficientFundsError(Exception):` — a plain Python exception, with no FastAPI import anywhere in it (its docstring explains why that's on purpose).
- `self.account_id`, `self.requested`, `self.available` — saved on the exception so whoever catches it can read the details back.
- `super().__init__(f"...")` — gives the exception its normal text message, the one you'd see in a traceback ([section 4](#4-why-super__init__-and-why-its-message-isnt-in-the-json) shows what happens without it, and why that message isn't in the JSON).
- `from fastapi import FastAPI, Request`, `from fastapi.responses import JSONResponse`, `from app.exceptions import InsufficientFundsError` — what the handler needs: the `Request` type, the response class, and the exception type it handles.
- `@app.exception_handler(InsufficientFundsError)` — registers `insufficient_funds_handler` as the function FastAPI calls whenever this exception type escapes from any route ([section 3](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#3-how-the-exception-handler-is-registered-and-how-it-turns-the-exception-into-an-http-response) shows the table this adds a row to, and the whole journey from `raise` to the response).
- `request` and `exc` — FastAPI passes in the request being handled and the exception object itself, so `exc.account_id`, `exc.requested` and `exc.available` are the values saved above.
- `JSONResponse(status_code=422, content={...})` — builds the actual HTTP response by hand: the status code, and the JSON body the caller receives.
- `if from_acc.balance < transfer.amount: raise InsufficientFundsError(...)` — the route only checks the rule and raises. It never builds an HTTP response itself.

Real output — the same overdraft attempt from [section 6](#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account), now rejected, with the account's real balance untouched afterward:

```
OVERDRAFT (fixed) 422 {'error': 'insufficient_funds', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
ACCOUNT 3 BALANCE UNCHANGED 200 {'id': 3, 'holder': 'Still Valid Val', 'balance': 50.0}
```

### Connecting back

This is the first custom-shaped error response in the series — every earlier doc's errors (`HTTPException`'s `{"detail": "..."}`) used FastAPI's default error shape. A registered handler is what makes a genuinely different, structured error body (`error`/`account_id`/`requested`/`available`) possible, while still going through the same `raise` statement a route would use for anything else.

---

## 8. Middleware: code that runs around every request, not just some

### Simple version

A dependency (doc 03) only runs for routes that explicitly declare it. Middleware runs for every single request this app handles, no matter which router or route matched — it wraps the entire request/response cycle from the outside.

### Real-life example

A dependency is like a specific door's lock, checked only when someone tries that door. Middleware is like a security camera covering the whole building's entrance — it records every single person who walks in, regardless of which door they used.

### Real-world use case

A request ID and a processing-time measurement are classic middleware use cases: every response should have them, and there's no natural single "route" to attach that logic to.

### Technical deep dive — proven for real

Worth stopping on before the code: this is the first import in the whole series that comes from `starlette` instead of `fastapi`. That's not a typo or a different library by accident — **FastAPI is built directly on top of Starlette**. Starlette is the underlying ASGI toolkit that actually implements requests, responses, routing, and middleware at a low level; FastAPI adds Pydantic-based validation, dependency injection, and the automatic `/docs` page on top of it. Most of the time this doesn't matter — you import everything from `fastapi` and never think about Starlette at all — but middleware specifically is a piece FastAPI never re-implemented on its own, so it's imported from where it actually lives.

```python
# app/middleware.py
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware


class RequestTimingMiddleware(BaseHTTPMiddleware):
    """Runs around every single request this app handles, regardless of
    which router or route matched. Unlike a dependency (which only runs for
    routes that declare it), middleware always runs - it's the right tool
    for something that applies uniformly, like timing or a request id,
    rather than something only certain routes need."""

    async def dispatch(self, request, call_next):
        request_id = str(uuid.uuid4())
        start = time.perf_counter()

        response = await call_next(request)

        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        print(
            f"[{request_id}] {request.method} {request.url.path} "
            f"-> {response.status_code} ({duration_ms:.2f}ms)"
        )
        return response
```

```python
# app/main.py (the whole file, with line numbers, is in section 1)
from app.middleware import RequestTimingMiddleware

app.add_middleware(RequestTimingMiddleware)
```

What each part does:

- `class RequestTimingMiddleware(BaseHTTPMiddleware):` — Starlette's base class for "run some code around every request". You only fill in `dispatch`.
- `async def dispatch(self, request, call_next):` — called once per request. `request` is the incoming request; `call_next` is the rest of the app.
- `request_id = str(uuid.uuid4())` — a random, unique id for this one request.
- `start = time.perf_counter()` — starts a stopwatch.
- `response = await call_next(request)` — runs the rest of the app (routing, dependencies, the route itself) and waits for its response. Everything above this line runs *before* the route; everything below it runs *after*.
- `duration_ms = (time.perf_counter() - start) * 1000` — how long that took, in milliseconds.
- `response.headers["X-Request-ID"] = ...` and `response.headers["X-Process-Time-Ms"] = ...` — add two headers to the response before it goes back to the caller.
- `print(...)` — one log line per request.
- `return response` — hands the (now modified) response back out.
- `app.add_middleware(RequestTimingMiddleware)` — the line that switches it on for the whole app.

Real response headers from an ordinary `GET /accounts/3` call — two headers that didn't exist in any earlier doc, present on a route that has never heard of this middleware:

```
HEADERS {'x-request-id': '10646555-3a28-42d7-a95e-6e1d896778fb', 'x-process-time-ms': '1.90'}
```

And the server-side console line the same middleware printed for that request, and for every other request in this doc:

```
[10646555-3a28-42d7-a95e-6e1d896778fb] GET /accounts/3 -> 200 (1.90ms)
```

### Connecting back

`call_next(request)` is what actually runs the rest of the app — every dependency, every route handler, in doc 03/06/07's full chain — as a single opaque step from the middleware's point of view. The middleware doesn't know or care that `GET /accounts/3` internally runs `get_account_or_404` → `get_account_service` → `get_account_repository` → `get_db`; it only sees "the request went in, a response came out."

---

## 9. Background tasks: work that happens after the response is already gone

### Simple version

`BackgroundTasks.add_task(fn, *args)` schedules `fn` to run *after* the response has been sent back to the client — the caller doesn't wait for it.

### Real-life example

It's like a restaurant handing you your receipt and letting you walk out the door while the kitchen still finishes logging the order in the back-office system — you were never going to wait at the counter for that paperwork.

### Real-world use case

Writing an audit log entry for every transfer is a good candidate: it matters that it eventually happens, but a client transferring money shouldn't have to wait an extra second just because the audit sink is slow.

### Technical deep dive — proven for real, over a real socket

```python
# app/audit.py
import datetime
import time

AUDIT_LOG_PATH = "transfer_audit.log"


def write_audit_log(from_account_id: int, to_account_id: int, amount: float) -> None:
    """Simulates a slow audit sink (a real one might call an external
    logging service over the network) with a deliberate delay, so the
    background-task proof has something real to time against."""
    time.sleep(1)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(AUDIT_LOG_PATH, "a") as f:
        f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")
```

```python
# app/routers/transfers.py (the whole file, with line numbers, is in section 1)
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import write_audit_log
from app.dependencies import get_db, verify_api_key


@router.post("")
async def create_transfer(
    transfer: TransferRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    ...
    await db.commit()
    background_tasks.add_task(
        write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
    )
    return {"status": "ok", "transfer": transfer.model_dump()}
```

What each part does:

- The `import` lines in `transfers.py` — `BackgroundTasks` comes from FastAPI itself; `write_audit_log` from the new `app/audit.py`.
- `write_audit_log(...)` — sleeps for 1 second on purpose (its docstring explains why), then appends one line with a UTC timestamp to `transfer_audit.log`.
- `background_tasks: BackgroundTasks` — a parameter type FastAPI recognises and fills in by itself, with no `Depends(...)` needed: a list of jobs to run after the response is sent.
- `background_tasks.add_task(write_audit_log, ...)` — queues the function plus its arguments. Nothing runs at this line; it runs after the response has gone out.
- Why a plain `def` with a blocking `time.sleep(1)` is safe here — worth noticing before the gotcha below: `write_audit_log` is a plain `def` function, not `async def`, and it calls plain blocking `time.sleep(1)` inside it, which, per doc 04's own lesson, would be exactly the event-loop-freezing bug if this were an `async def` route calling a blocking function directly. It isn't one here, and the reason is mechanical, not a coincidence: Starlette's `BackgroundTasks` checks whether the function you handed it is sync or async, and routes sync functions through the exact same thread pool a plain `def` route already runs in (confirmed directly from Starlette's own source: a sync background function is run via `run_in_threadpool`, the same mechanism `def` routes use; an `async def` one would instead be awaited directly on the event loop).
- What would bring the bug back — `write_audit_log` blocking for a full second is genuinely safe here, because it's quietly running in its own thread, not on the shared event loop. But writing it as `async def` and keeping the blocking `time.sleep(1)` inside it would reintroduce doc 04's exact bug, just moved into a background task instead of a route.

**A real gotcha hit while trying to prove this**: the first attempt measured timing through `TestClient`, and the numbers didn't make sense — the route's own `POST /transfers` response claimed 6.32ms in the middleware's log line, but the Python-side stopwatch around the whole `client.post(...)` call measured 1010.9ms, suspiciously close to `write_audit_log`'s 1-second sleep. `TestClient` doesn't talk to the app over a real network socket — it drives the ASGI application in-process, and it waits for the *entire* ASGI call to finish, background tasks included, before handing the response back to test code. That makes `TestClient` genuinely the wrong tool to prove "the client doesn't wait for the background task" — by its own design, it does wait, even though a real client wouldn't.

So this was proven against a real `uvicorn` server instead, with a real HTTP client (`urllib`) measuring real wall-clock time over an actual socket:

```python
import urllib.request

req = urllib.request.Request(
    "http://127.0.0.1:8008/transfers",
    data=json.dumps({"from_account_id": 1, "to_account_id": 3, "amount": 5}).encode(),
    method="POST",
    headers={"Content-Type": "application/json", "X-API-Key": "topsecret123"},
)

t0 = time.perf_counter()
with urllib.request.urlopen(req) as resp:
    body = resp.read()
elapsed = time.perf_counter() - t0
```

Real output:

```
client-perceived response time: 29.6ms
response body: {"status":"ok","transfer":{...}}
audit log immediately after response returned:
(file does not exist yet)
```

```
--- audit log ~1.3s later ---
2026-11-29T13:13:27.303762+00:00 transfer from=1 to=3 amount=5.0
```

The client had its full response in ~30ms. The audit file didn't exist at all the instant the response came back, and only appeared about a second later — exactly matching `write_audit_log`'s own 1-second delay. The background task genuinely ran after the client was already done waiting.

### Connecting back

This is the same real-vs-apparent distinction doc 04's async-vs-blocking timing proof made: don't trust what a tool *should* do, measure what it actually does — and in this case, the measuring tool itself (`TestClient`) turned out to behave differently from a real deployed server, which is its own useful lesson for doc 10's testing work later in this series.

![One request's full round trip, all three of this doc's features in one picture: RequestTimingMiddleware.dispatch wraps the entire request, recording start_time before and adding the X-Process-Time header after; inside it, call_next(request) runs the full router/service/repository/SQLAlchemy chain as one opaque step, branching either into the happy path (route returns normally, 200) or into InsufficientFundsError being raised and caught by the registered @app.exception_handler - either way call_next(...) returns exactly one response object back to the middleware; and off to the side, background_tasks.add_task(write_audit_log, ...) is scheduled inside the route but only actually fires after the client already has its response (~30ms vs ~1.3s later)](../diagrams/doc08_request_flow.png)

---

## Interview questions

1. What's the actual difference between something implemented as middleware versus something implemented as a dependency — when would each be the right choice?
2. Why does `InsufficientFundsError` not inherit from `HTTPException` or import anything from FastAPI?
3. How does FastAPI decide which registered `@app.exception_handler` to call when an exception is raised — by the route that raised it, or by something else?
4. In `RequestTimingMiddleware.dispatch`, what does `call_next(request)` actually represent — summarize everything that happens "inside" that single call for a request to `GET /accounts/3`.
5. Why did `TestClient` measure the full 1-second background-task delay as part of the request's response time, while a real `urllib` client against a real `uvicorn` server did not?
6. What would happen to the response the client receives if `write_audit_log` raised an exception partway through?
7. Why does the audit log file not exist at all in the instant right after the client receives its response, in the real-server proof?
8. What's the real-world risk of overdrawing an account that this doc's [section 6](#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account) bug represents, and why wouldn't Pydantic's `Field(gt=0)` validation on `TransferRequest.amount` have caught it?
9. If two different routes both needed to raise `InsufficientFundsError`, would you need to register the exception handler twice? Why or why not?
10. Why is `write_audit_log` defined as a plain `def` function (not `async def`), and does that matter given doc 04's async-vs-blocking lesson about `def` routes running in FastAPI's thread pool?

## Practice questions

1. **Reproduce the overdraft bug and the fix yourself, from scratch.** Comment out the `InsufficientFundsError` check in `transfers.py`, prove the overdraft succeeds again with a real request, then restore the check and prove it's rejected — capturing real output both times.
2. **Add a second custom exception and handler**, for a rule of your choosing (for example, rejecting a transfer where `amount` exceeds some fixed maximum), and verify it with a real request.
3. **Add a second piece of middleware** that rejects any request whose `User-Agent` header is missing, returning a 400 before the request ever reaches a route — and verify with a real request that it actually runs before FastAPI's own routing/dependency logic.
4. **Add a background task to account creation** (`POST /accounts`) that writes a similar audit line, and prove — against a real running server, not `TestClient` — that account creation returns before that audit entry is written.
5. **Deliberately reproduce this doc's `TestClient`-vs-real-server timing discrepancy on your own background task.** Time the same endpoint both ways (`TestClient` and a real `uvicorn` server with a real HTTP client) and capture both real numbers side by side, to see for yourself how different the same code's "apparent" timing can be depending on how it's tested.

### How to run the practice code and test

Same two app-running options as every doc before this one. For this doc specifically, the background-task timing proof requires the **real server** option — `TestClient` will not show the effect, for the reason explained in [section 9](#9-background-tasks-work-that-happens-after-the-response-is-already-gone):

```
uvicorn app.main:app --host 127.0.0.1 --port 8008
```

```
curl -X POST http://127.0.0.1:8008/transfers -H "Content-Type: application/json" \
  -H "X-API-Key: topsecret123" \
  -d '{"from_account_id": 1, "to_account_id": 3, "amount": 5}'
```

Then check `transfer_audit.log` in the project folder immediately afterward (it won't be there yet) and again about a second later (it will be).

## How the output in this doc was actually captured

The overdraft bug in [section 6](#6-a-real-bug-caught-by-actually-trying-it-transfers-can-overdraw-an-account) was reproduced for real against the live PostgreSQL database, leaving a genuine negative balance that was then restored. The exception-handler fix in [section 7](#7-exception-handlers-a-business-rule-that-doesnt-need-to-know-about-http) was verified with a real rejected request and a real confirmation that the balance was untouched. The middleware headers in [section 8](#8-middleware-code-that-runs-around-every-request-not-just-some) were read off a real HTTP response, not asserted. [Section 9](#9-background-tasks-work-that-happens-after-the-response-is-already-gone)'s background-task proof was run twice: once with `TestClient` (which produced the misleading 1010.9ms figure, shown here specifically because it's a real gotcha worth knowing about, not hidden), and once for real against a genuinely running `uvicorn` server on `127.0.0.1:8008`, hit with a real `urllib` HTTP client measuring real wall-clock time, with the audit log file's actual existence (or absence) checked on disk at each point in time. The demos in sections [1](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md#1-what-doc-08-adds-and-where-it-lives-the-folder-after-doc-08)–[5](#5-middleware-background-tasks-and-scheduled-jobs-three-different-things) (`agnostic_demo.py`, `registration_demo.py`, the line-by-line trace of the overdraft request, `super_demo.py`, `message_demo.py`, `run_no_handler.sh` against a real uvicorn server, and the scheduled-job timeline from `run_jobs.sh`) were run for real too, with FastAPI `0.165.0`.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 09 (WebSockets) without waiting.*
