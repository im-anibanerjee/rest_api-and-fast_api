# 11 — Middleware in Depth, part 1 of 2: writing your own middleware (FastAPI)

This doc is split into two files so each one stays easy to read. **This part (1 of 2)** covers what middleware is and how to write your own: the decorator style, the class style, the order several middlewares run in, stopping a request early, passing data to a route, and what middleware sees when something goes wrong (sections [1](#1-what-middleware-actually-is)–[6](#6-what-middleware-sees-when-something-goes-wrong)). **Part 2**, `11 fastapi middleware in depth_2.md`, covers the built-in middleware (CORS, GZip, TrustedHost, HTTPSRedirect), pure ASGI middleware, choosing between middleware and a dependency (sections [7](11%20fastapi%20middleware%20in%20depth_2.md#7-built-in-middleware-cors-the-one-your-react-frontend-needs)–[10](11%20fastapi%20middleware%20in%20depth_2.md#10-middleware-or-dependency-choosing-the-right-tool)), and the follow-up, interview and practice questions for the whole of doc 11.

This is doc 11. Doc 08 used one piece of middleware, `RequestTimingMiddleware`, as one of three topics in a single doc. This doc gives middleware its own full treatment: the two ways to write it, the order several of them run in, stopping a request before it ever reaches a route, passing information from middleware to a route, what middleware sees when something breaks, the built-in middleware you'll actually use at work (CORS above all, since your frontend is React — part 2), and the "pure ASGI" kind that sits underneath all of it.

Everything below was run for real, with FastAPI `0.165.0` and Starlette `1.7.0`, using FastAPI's own `TestClient` (the same in-process method as docs 01–03 — middleware behaves the same way in-process, and nothing here depends on real network timing). Every printed line and every response shown is the genuine output.

---

## 1. What middleware actually is

### Simple version

Middleware is code that wraps around **every** request your app receives. It runs once on the way in, before any route is chosen, and once on the way out, after the route has produced its response. A route only runs for its own URL; middleware runs for all of them — even for a URL that doesn't exist.

### Real-life example

Think of the security desk in the lobby of an office building. Everyone who comes in walks past it — whether they're going to the 3rd floor, the 10th floor, or a floor that doesn't exist. The guard can write your name in the visitor log, give you a badge, turn you away at the door, or note the time you leave. The guard never does the actual meeting upstairs (that's the route), but sees every single visitor, coming and going.

### Real-world use case

Anything that has to happen for every request, the same way, no matter which route it's for:

- logging every request and timing how long it took (doc 08's `RequestTimingMiddleware`)
- giving every request a unique id, so one user's problem can be found in the logs
- **CORS**, which your React frontend needs before the browser will let it read your API's answers ([section 7](11%20fastapi%20middleware%20in%20depth_2.md#7-built-in-middleware-cors-the-one-your-react-frontend-needs), in part 2)
- compressing big responses (GZip), rejecting requests sent to the wrong host name, forcing HTTPS ([section 8](11%20fastapi%20middleware%20in%20depth_2.md#8-built-in-middleware-gzip-trustedhost-httpsredirect), in part 2)
- switching the whole API into "maintenance mode" in one place ([section 5](#5-stopping-a-request-early-and-passing-data-to-the-route))

### Technical deep dive

Where middleware sits in one request's journey:

```
client
  -> middleware (outermost first)       <- runs for EVERY request
    -> routing: which route matches this method + path?
      -> dependencies (Depends(...))    <- only for routes that declare them
        -> the route function
      <- response
    <- middleware again, in reverse order, on the way out
client
```

How it compares with the two other "run extra code" tools this series has used:

| | Middleware | Dependency (`Depends`) | Exception handler |
|---|---|---|---|
| Runs for | every request, even unknown URLs and `/docs` | only routes (or routers) that declare it | only when a matching exception is raised |
| Sees | the raw request before routing, and the finished response | the parsed request values the route will get | the exception object |
| Can change the response | yes, on the way out | no (it feeds the route instead) | yes, it builds the response |
| Typical job | logging, timing, request ids, CORS, compression | auth for certain routes, a database session, pagination | turning an error into a clean HTTP response |

[Section 10](11%20fastapi%20middleware%20in%20depth_2.md#10-middleware-or-dependency-choosing-the-right-tool) (in part 2) proves the "every request vs only declared routes" difference with real output.

### Connecting back

The lobby guard is the middleware; the meetings upstairs are the routes. The guard can't do a meeting, and a meeting can't see the visitors who went to other floors — which is exactly why "do this for every request" belongs in middleware, and "do this for these particular routes" belongs in a dependency.

---

## 2. The short way: `@app.middleware("http")`

### Simple version

The quickest way to write middleware is one ordinary `async` function with a decorator on top. FastAPI hands it two things: the incoming request, and a function called `call_next` that means "now let the rest of the app handle this". Code before `call_next` runs on the way in; code after it runs on the way out.

### Real-life example

The guard writes "arrived 9:02" in the log, waves you through to the lifts (`call_next`), and when you come back down, writes "left 9:40" next to your name.

### Real-world use case

A request timer that adds an `X-Process-Time-Ms` header to every response, so you (or a monitoring tool) can see how slow each request was without changing a single route.

### Technical deep dive — proven for real

**1. The middleware function and one route**

The code:

```python
import time

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

app = FastAPI()


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    '''
    runs for every request, before and after the route
    '''
    print(f"[middleware] before: {request.method} {request.url.path}")
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
    print(f"[middleware] after:  status {response.status_code}")
    return response


@app.get("/accounts")
def list_accounts():
    print("[route]      list_accounts is running")
    return [{"id": 1, "holder": "Ravi Kumar", "balance": 5000.0}]


with TestClient(app) as client:
    r = client.get("/accounts")
    print("status:", r.status_code, "| X-Process-Time-Ms header:", "X-Process-Time-Ms" in r.headers, "| body:", r.json())
    print("---- a path that doesn't exist ----")
    r = client.get("/nope")
    print("status:", r.status_code, "| header present:", "X-Process-Time-Ms" in r.headers, "| body:", r.json())
```

What each part does:

- `@app.middleware("http")` — registers the function below as middleware for every HTTP request this app receives. `"http"` is the only value this decorator accepts.
- `request: Request` — the incoming request: method, URL, headers, and so on. Nothing has been routed yet.
- `call_next` — a function FastAPI passes in. Calling it means "run the rest of the app for this request and give me its response".
- Everything above `await call_next(request)` — the "on the way in" half: the `print`, and starting the stopwatch.
- `response = await call_next(request)` — routing, dependencies and the route itself all happen inside this one line. It comes back with the finished response.
- Everything below it — the "on the way out" half: working out the duration and adding a header to the response.
- `response.headers["X-Process-Time-Ms"] = ...` — headers can still be changed here, because the response hasn't been sent yet.
- `return response` — the middleware must return the response, or the client gets nothing.

**2. The real output**

```
[middleware] before: GET /accounts
[route]      list_accounts is running
[middleware] after:  status 200
status: 200 | X-Process-Time-Ms header: True | body: [{'id': 1, 'holder': 'Ravi Kumar', 'balance': 5000.0}]
---- a path that doesn't exist ----
[middleware] before: GET /nope
[middleware] after:  status 404
status: 404 | header present: True | body: {'detail': 'Not Found'}
```

What the output shows:

- The order is exactly before → route → after.
- `/nope` has no route at all, yet the middleware still ran both halves and still added its header to the `404`. Routing happens *inside* `call_next`, so middleware sees requests that no route will ever handle.

### Connecting back

`call_next` is the guard waving you through to the lifts. The guard logs you on the way in and on the way out — and logs you even if you were looking for a floor that turned out not to exist.

---

## 3. The class way: `BaseHTTPMiddleware`, with its own settings

### Simple version

The same middleware can also be written as a class. The class style is useful when one middleware needs settings (a name, a limit, a list of allowed values), or when you want to reuse it in more than one app. You put the work in a method called `dispatch`, which looks exactly like the function from [section 2](#2-the-short-way-appmiddlewarehttp).

### Real-life example

One guard is a person you hire once. A security *company* has a training manual (the class) and can send several guards, each told something different on their first day ("you watch the front door", "you watch the loading bay") — that's passing settings when the middleware is added.

### Real-world use case

Doc 08's `RequestTimingMiddleware` was written this way. Real projects often do this so the middleware lives in its own file (`app/middleware.py`) and can be configured from settings, for example a list of IP addresses to block.

### Technical deep dive — proven for real

**1. One class, added three times with different names**

The code:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.middleware.base import BaseHTTPMiddleware


class TagMiddleware(BaseHTTPMiddleware):
    '''
    one class, reused with a different name each time it is added
    '''

    def __init__(self, app, name: str):
        super().__init__(app)
        self.name = name

    async def dispatch(self, request, call_next):
        print(f"{self.name}: before")
        response = await call_next(request)
        print(f"{self.name}: after")
        response.headers[f"X-Seen-By-{self.name}"] = "yes"
        return response


app = FastAPI()
app.add_middleware(TagMiddleware, name="A")   # added first
app.add_middleware(TagMiddleware, name="B")   # added second
app.add_middleware(TagMiddleware, name="C")   # added third


@app.get("/ping")
def ping():
    print("route: running")
    return {"ok": True}


with TestClient(app) as client:
    r = client.get("/ping")
    print("headers added:", sorted(h for h in r.headers if h.startswith("x-seen-by")))
```

What each part does:

- `from starlette.middleware.base import BaseHTTPMiddleware` — the base class comes from Starlette, the library FastAPI is built on (doc 08 explains this relationship).
- `class TagMiddleware(BaseHTTPMiddleware):` — your middleware is a subclass; you only write the parts that differ.
- `def __init__(self, app, name: str):` — the first argument is always `app` (the rest of the app this middleware wraps). Anything after it is your own setting; here, `name`.
- `super().__init__(app)` — lets `BaseHTTPMiddleware` do its own setup with `app`.
- `async def dispatch(self, request, call_next):` — the actual work, exactly like the function in [section 2](#2-the-short-way-appmiddlewarehttp). `self.name` gives this copy its own setting.
- `app.add_middleware(TagMiddleware, name="A")` — you pass the **class itself**, not an object, followed by its settings. FastAPI builds the object for you when the app starts.

The output of this exact file is in [section 4](#4-more-than-one-middleware-the-order-they-run-in), because it's also the proof of how ordering works.

### Connecting back

`TagMiddleware` is the training manual; `name="A"`, `"B"`, `"C"` are three guards hired from it with different instructions. The `@app.middleware("http")` function from [section 2](#2-the-short-way-appmiddlewarehttp) is a shortcut that does the same job when you only ever need one guard with no settings.

---

## 4. More than one middleware: the order they run in

### Simple version

When an app has several middlewares, they wrap each other like layers. **The one added last is the outermost layer**: it runs first on the way in and last on the way out. The one added first sits closest to the route.

### Real-life example

A building with three checkpoints: the gate at the street, the lobby desk, and the receptionist on your floor. You pass gate → lobby → receptionist on the way in, and receptionist → lobby → gate on the way out. The checkpoint built most recently was put furthest out, at the street.

### Real-world use case

Order matters in real apps. A request-id middleware should usually be the outermost, so every other middleware's log lines can use the id. CORS needs to be outside anything that might reject a request early, so even error responses carry the CORS headers a browser needs to read them (CORS itself is [section 7](11%20fastapi%20middleware%20in%20depth_2.md#7-built-in-middleware-cors-the-one-your-react-frontend-needs), in part 2).

### Technical deep dive — proven for real

**1. The real output of [section 3](#3-the-class-way-basehttpmiddleware-with-its-own-settings)'s file (A added first, then B, then C)**

```
C: before
B: before
A: before
route: running
A: after
B: after
C: after
headers added: ['x-seen-by-a', 'x-seen-by-b', 'x-seen-by-c']
```

What the output shows:

- `C` was added last and ran first; `A` was added first and ran last on the way in, right next to the route.
- On the way out the order flips exactly: `A` after, `B` after, `C` after.
- All three still got to add their header, because each one handled the response on its way back out.

![Three nested boxes, C (added 3rd) outermost, B (added 2nd) inside it, A (added 1st) innermost around the route; a request enters on the left through C, B, then A (steps 1 to 3), the route runs (step 4), and the response leaves on the right through A, B, then C (steps 5 to 7), matching the real printed order C before, B before, A before, route, A after, B after, C after](../diagrams/doc11_middleware_order.png)

**2. `@app.middleware` counts as "adding" too**

The decorator from [section 2](#2-the-short-way-appmiddlewarehttp) is just another way of adding middleware, so the same rule applies to it: a decorated middleware written *lower down* in the file was added *later*, so it's *further out*. [Section 5](#5-stopping-a-request-early-and-passing-data-to-the-route)'s real output shows this rule having a real, visible effect.

### Connecting back

The gate at the street was built last but is the first thing you pass. "Last added = outermost" is the one rule to remember; everything about middleware order follows from it.

---

## 5. Stopping a request early, and passing data to the route

### Simple version

Middleware doesn't have to call `call_next`. It can build its own response and return it straight away — then the route never runs at all. Middleware can also leave information on the request, in `request.state`, for the route to read later.

### Real-life example

On a day the building is closed, the guard says "sorry, closed today" at the door and nobody goes upstairs — except the maintenance engineer checking the building is still standing. On a normal day the guard hands each visitor a badge with a number on it; whoever they meet upstairs can read that badge number.

### Real-world use case

- **Maintenance mode** — one switch that makes every route answer `503` while a database migration (doc 05) runs, while a `/health` check still answers so the load balancer knows the server is alive.
- **Blocking** — rejecting a banned IP address or a request with no API key before any route code is touched.
- **Request ids** — one id per request, created in middleware, read in the route and written into every log line.

### Technical deep dive — proven for real

**1. Two middlewares and two routes**

The code:

```python
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

app = FastAPI()
MAINTENANCE_MODE = {"on": False}


@app.middleware("http")
async def maintenance_gate(request: Request, call_next):
    '''
    if maintenance mode is on, answer right here
    call_next is never called, so the route never runs
    '''
    if MAINTENANCE_MODE["on"] and request.url.path != "/health":
        print("[gate] maintenance on - stopping the request here")
        return JSONResponse(status_code=503, content={"detail": "Down for maintenance, back soon"})
    return await call_next(request)


@app.middleware("http")
async def request_id(request: Request, call_next):
    '''
    gives every request an id the route can read
    '''
    request.state.request_id = str(uuid.uuid4())[:8]
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


@app.get("/accounts")
def list_accounts(request: Request):
    print(f"[route] running, request id = {request.state.request_id}")
    return {"request_id_seen_by_route": request.state.request_id}


@app.get("/health")
def health():
    return {"status": "ok"}


with TestClient(app) as client:
    r = client.get("/accounts")
    print("normal:", r.status_code, r.json(), "| header X-Request-ID:", r.headers["x-request-id"])
    MAINTENANCE_MODE["on"] = True
    r = client.get("/accounts")
    print("maintenance:", r.status_code, r.json(), "| X-Request-ID header:", r.headers.get("x-request-id"))
    r = client.get("/health")
    print("health during maintenance:", r.status_code, r.json())
```

What each part does:

- `MAINTENANCE_MODE = {"on": False}` — the switch. It's a dict so the test can flip it later without needing `global` (the same trick as doc 03's `call_count`).
- `if MAINTENANCE_MODE["on"] and request.url.path != "/health":` — maintenance is on, and this isn't the health check.
- `return JSONResponse(status_code=503, content={...})` — the short-circuit: the middleware builds and returns its own response. `call_next` is never called, so routing, dependencies and the route are all skipped.
- `return await call_next(request)` — the normal path, when the switch is off (or for `/health`).
- `request.state.request_id = ...` — `request.state` is an empty box attached to this one request. Anything put on it here can be read by everything later in the same request, including the route.
- `str(uuid.uuid4())[:8]` — a random id, shortened to 8 characters so it's easy to read in this demo.
- `list_accounts(request: Request)` — a route can ask for the `Request` object just by declaring it as a parameter, and then read `request.state.request_id`.

**2. The real output**

```
[route] running, request id = fc02d4d1
normal: 200 {'request_id_seen_by_route': 'fc02d4d1'} | header X-Request-ID: fc02d4d1
[gate] maintenance on - stopping the request here
maintenance: 503 {'detail': 'Down for maintenance, back soon'} | X-Request-ID header: 63363304
health during maintenance: 200 {'status': 'ok'}
```

What the output shows:

- Normal request — the id the route printed (`fc02d4d1`) is the same id that came back in the response header. Middleware and route shared it through `request.state`.
- Maintenance — `503`, and the route's `print` line never appeared: the route really didn't run.
- `/health` during maintenance — still `200`, because the gate lets that one path through.
- **Why the `503` still has an `X-Request-ID` header** — this is [section 4](#4-more-than-one-middleware-the-order-they-run-in)'s ordering rule in action. `request_id` is written *below* `maintenance_gate` in the file, so it was added later, so it's the *outer* layer. It ran first, gave the request an id, then called `call_next` — and *inside* that, the gate refused the request. On the way back out, `request_id` still added its header to the gate's `503`. If the two were written the other way round, the refused request would come back with no id at all.

### Connecting back

The "closed today" sign is a middleware returning its own response without calling `call_next`. The visitor badge is `request.state`. And because the badge desk sits outside the "closed today" desk, even turned-away visitors leave with a badge number — the order you add middleware decides things like that.

---

## 6. What middleware sees when something goes wrong

### Simple version

There are two kinds of "wrong":

- **A deliberate error**, like `raise HTTPException(status_code=404)`. FastAPI turns it into a normal `404` response *before* it reaches your middleware, so your middleware just sees a response with status `404`.
- **A real crash**, like dividing by zero. That one comes out of `call_next` as an exception. The code after `call_next` in your middleware never runs — no header, no "after" log line — unless you catch it yourself.

### Real-life example

If a meeting upstairs ends with "sorry, we can't help you" (a deliberate `404`), the visitor still walks back past the guard normally, and the guard logs them out. If the fire alarm goes off upstairs (a crash), everyone leaves by the emergency stairs, and the guard's "left at" entry for that visitor never gets written.

### Real-world use case

This is the hidden gap in doc 08's `RequestTimingMiddleware`: for a request that crashes, it never adds `X-Process-Time-Ms` and never prints its log line — exactly the requests you'd most want logged. Real apps catch the exception inside the middleware to log it, then let it continue (or return their own clean `500`).

### Technical deep dive — proven for real

**1. A middleware that reports what `call_next` gave it**

The code:

```python
from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient

app = FastAPI()


@app.middleware("http")
async def watcher(request: Request, call_next):
    print(f"[mw] before {request.url.path}")
    try:
        response = await call_next(request)
    except Exception as exc:
        print(f"[mw] call_next RAISED: {type(exc).__name__}: {exc}")
        raise
    print(f"[mw] after, got a normal response with status {response.status_code}")
    return response


@app.get("/missing")
def missing():
    raise HTTPException(status_code=404, detail="Account not found")


@app.get("/boom")
def boom():
    return 1 / 0


with TestClient(app, raise_server_exceptions=False) as client:
    r = client.get("/missing"); print("client got:", r.status_code, r.json())
    print("----")
    r = client.get("/boom"); print("client got:", r.status_code, r.text)
```

What each part does:

- `try: response = await call_next(request)` — catches anything that comes *out of* the rest of the app as an exception.
- `except Exception as exc:` / `print(...)` / `raise` — reports the exception, then `raise` sends it on unchanged, so the app's normal crash handling still happens.
- `/missing` — raises FastAPI's own `HTTPException(404)`, a deliberate error.
- `/boom` — `1 / 0`, a real crash (`ZeroDivisionError`), the same as doc 01's `/boom`.
- `raise_server_exceptions=False` — by default `TestClient` re-raises a server crash inside your test script; this makes it behave like a real client instead and just receive the `500`.

**2. The real output**

```
[mw] before /missing
[mw] after, got a normal response with status 404
client got: 404 {'detail': 'Account not found'}
----
[mw] before /boom
[mw] call_next RAISED: ZeroDivisionError: division by zero
client got: 500 Internal Server Error
```

What the output shows:

- `/missing` — the middleware's "after" line ran, with a normal response of status `404`. The `HTTPException` had already been turned into a response by FastAPI's exception handling, which sits *inside* your middleware.
- `/boom` — the "after" line never ran. `call_next` raised `ZeroDivisionError` straight into the middleware. Without this `try`/`except`, a middleware like [section 2](#2-the-short-way-appmiddlewarehttp)'s would simply have been skipped on the way out.
- `500 Internal Server Error` — produced by Starlette's own server-error handling, which sits *outside* every middleware you add, as the very last safety net.

### Connecting back

A deliberate `HTTPException` is the visitor leaving normally through the lobby; a crash is the fire alarm and the emergency stairs. If the guard must log every visitor, including the ones who left by the emergency stairs, the guard needs a `try`/`except` around `call_next`.

---

*Continued in part 2, `11 fastapi middleware in depth_2.md`: [section 7](11%20fastapi%20middleware%20in%20depth_2.md#7-built-in-middleware-cors-the-one-your-react-frontend-needs) (CORS) onward, plus the follow-up, interview and practice questions for all of doc 11.*
