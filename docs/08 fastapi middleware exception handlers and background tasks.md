# 08 — Middleware, Exception Handlers & Background Tasks (FastAPI)

This is doc 8, and it covers three separate FastAPI features that don't depend on each other but tend to show up together in a real app: **middleware** (code that runs around every request, not just certain routes), **exception handlers** (a clean way to turn a raised exception into an HTTP response without that exception knowing anything about HTTP), and **background tasks** (work scheduled to happen after a response is already on its way back to the client).

This doc also finds and fixes a real, pre-existing gap in `transfers.py`: nothing in docs 04–07 ever checked whether an account actually had enough balance to cover a transfer. That's a genuine bug this app has had since doc 04, caught here by actually trying to overdraw an account and watching it succeed.

---

## 1. A real bug, caught by actually trying it: transfers can overdraw an account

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

## 2. Exception handlers: a business rule that doesn't need to know about HTTP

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
# app/main.py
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
# app/routers/transfers.py
if from_acc.balance < transfer.amount:
    raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
```

What each part does:

- `class InsufficientFundsError(Exception):` — a plain Python exception, with no FastAPI import anywhere in it (its docstring explains why that's on purpose).
- `self.account_id`, `self.requested`, `self.available` — saved on the exception so whoever catches it can read the details back.
- `super().__init__(f"...")` — gives the exception its normal text message, the one you'd see in a traceback.
- `@app.exception_handler(InsufficientFundsError)` — registers `insufficient_funds_handler` as the function FastAPI calls whenever this exception type escapes from any route.
- `request` and `exc` — FastAPI passes in the request being handled and the exception object itself, so `exc.account_id`, `exc.requested` and `exc.available` are the values saved above.
- `JSONResponse(status_code=422, content={...})` — builds the actual HTTP response by hand: the status code, and the JSON body the caller receives.
- `if from_acc.balance < transfer.amount: raise InsufficientFundsError(...)` — the route only checks the rule and raises. It never builds an HTTP response itself.

Real output — the same overdraft attempt from section 1, now rejected, with the account's real balance untouched afterward:

```
OVERDRAFT (fixed) 422 {'error': 'insufficient_funds', 'account_id': 3, 'requested': 1000.0, 'available': 50.0}
ACCOUNT 3 BALANCE UNCHANGED 200 {'id': 3, 'holder': 'Still Valid Val', 'balance': 50.0}
```

### Connecting back

This is the first custom-shaped error response in the series — every earlier doc's errors (`HTTPException`'s `{"detail": "..."}`) used FastAPI's default error shape. A registered handler is what makes a genuinely different, structured error body (`error`/`account_id`/`requested`/`available`) possible, while still going through the same `raise` statement a route would use for anything else.

---

## 3. Middleware: code that runs around every request, not just some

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
# app/main.py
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

## 4. Background tasks: work that happens after the response is already gone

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
# app/routers/transfers.py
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
8. What's the real-world risk of overdrawing an account that this doc's section 1 bug represents, and why wouldn't Pydantic's `Field(gt=0)` validation on `TransferRequest.amount` have caught it?
9. If two different routes both needed to raise `InsufficientFundsError`, would you need to register the exception handler twice? Why or why not?
10. Why is `write_audit_log` defined as a plain `def` function (not `async def`), and does that matter given doc 04's async-vs-blocking lesson about `def` routes running in FastAPI's thread pool?

## Practice questions

1. **Reproduce the overdraft bug and the fix yourself, from scratch.** Comment out the `InsufficientFundsError` check in `transfers.py`, prove the overdraft succeeds again with a real request, then restore the check and prove it's rejected — capturing real output both times.
2. **Add a second custom exception and handler**, for a rule of your choosing (for example, rejecting a transfer where `amount` exceeds some fixed maximum), and verify it with a real request.
3. **Add a second piece of middleware** that rejects any request whose `User-Agent` header is missing, returning a 400 before the request ever reaches a route — and verify with a real request that it actually runs before FastAPI's own routing/dependency logic.
4. **Add a background task to account creation** (`POST /accounts`) that writes a similar audit line, and prove — against a real running server, not `TestClient` — that account creation returns before that audit entry is written.
5. **Deliberately reproduce this doc's `TestClient`-vs-real-server timing discrepancy on your own background task.** Time the same endpoint both ways (`TestClient` and a real `uvicorn` server with a real HTTP client) and capture both real numbers side by side, to see for yourself how different the same code's "apparent" timing can be depending on how it's tested.

### How to run the practice code and test

Same two app-running options as every doc before this one. For this doc specifically, the background-task timing proof requires the **real server** option — `TestClient` will not show the effect, for the reason explained in section 4:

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

The overdraft bug in section 1 was reproduced for real against the live PostgreSQL database, leaving a genuine negative balance that was then restored. The exception-handler fix in section 2 was verified with a real rejected request and a real confirmation that the balance was untouched. The middleware headers in section 3 were read off a real HTTP response, not asserted. Section 4's background-task proof was run twice: once with `TestClient` (which produced the misleading 1010.9ms figure, shown here specifically because it's a real gotcha worth knowing about, not hidden), and once for real against a genuinely running `uvicorn` server on `127.0.0.1:8008`, hit with a real `urllib` HTTP client measuring real wall-clock time, with the audit log file's actual existence (or absence) checked on disk at each point in time.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 09 (WebSockets) without waiting.*
