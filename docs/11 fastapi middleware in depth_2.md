# 11 — Middleware in Depth, part 2 of 2: built-in middleware, pure ASGI, and choosing the right tool (FastAPI)

This is part 2 of doc 11. **Part 1**, `11 fastapi middleware in depth_1.md`, covers what middleware is and how to write your own, the order several middlewares run in, stopping a request early, `request.state`, and what middleware sees when something goes wrong (sections [1](11%20fastapi%20middleware%20in%20depth_1.md#1-what-middleware-actually-is)–[6](11%20fastapi%20middleware%20in%20depth_1.md#6-what-middleware-sees-when-something-goes-wrong)). This part picks up at [section 7](#7-built-in-middleware-cors-the-one-your-react-frontend-needs) — the section numbers carry on from part 1 — and ends with the follow-up, interview and practice questions for the whole of doc 11.

Everything below was run for real, with FastAPI `0.165.0` and Starlette `1.7.0`, using FastAPI's own `TestClient`. Every printed line and every response shown is the genuine output.

---

## 7. Built-in middleware: CORS (the one your React frontend needs)

### Simple version

Browsers have a safety rule: JavaScript on a page from one website isn't allowed to read answers from a *different* website unless that other website says it's okay. Your React app (`http://localhost:5173` during development) and your FastAPI app (`http://localhost:8000`) count as different websites, because the port is different. **CORS** (Cross-Origin Resource Sharing) is how the API says "it's okay": FastAPI's `CORSMiddleware` adds special `access-control-...` headers to the responses for the websites you allow.

### Real-life example

A school only gives a child's report card to a parent named on the child's form. The school (the browser) does the checking, using the list the child's file provides (the API's CORS headers). The report card still exists, and the office still prints it — but it's only handed over to someone on the list.

### Real-world use case

Your work stack is a React frontend talking to a FastAPI backend. Without `CORSMiddleware`, the React app's `fetch`/`axios` calls fail in the browser with a "blocked by CORS policy" error in the console, even though the same request works perfectly from `curl`, Postman or Swagger UI. That confusing difference is the single most common reason people go looking for FastAPI middleware.

### Technical deep dive — proven for real

**1. Two words first**

- **Origin** — the scheme, host and port a web page was loaded from: `http://localhost:5173` is one origin, `http://localhost:8000` is another. The browser sends it in an `Origin` header with every cross-site request.
- **Preflight** — before some requests (for example a `POST` with a JSON body, or one with an `Authorization` header), the browser first sends a small `OPTIONS` request asking "would you accept this?" and only sends the real request if the answer is yes.

**2. An app that allows only the React dev server**

The code:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/accounts")
def list_accounts():
    return [{"id": 1, "holder": "Ravi Kumar"}]


def cors_headers(r):
    return {k: v for k, v in r.headers.items() if k.startswith("access-control")}


with TestClient(app) as client:
    print("1. GET from the allowed origin")
    r = client.get("/accounts", headers={"Origin": "http://localhost:5173"})
    print("  ", r.status_code, cors_headers(r))
    print("2. GET from some other website")
    r = client.get("/accounts", headers={"Origin": "http://evil.example.com"})
    print("  ", r.status_code, cors_headers(r), "| body still sent:", r.json())
    print("3. preflight OPTIONS from the allowed origin, for a POST with a JSON body")
    r = client.options("/accounts", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
    print("  ", r.status_code, cors_headers(r))
    print("4. preflight OPTIONS from the other website")
    r = client.options("/accounts", headers={"Origin": "http://evil.example.com", "Access-Control-Request-Method": "POST"})
    print("  ", r.status_code, cors_headers(r), "| body:", r.text)
    print("5. preflight asking for DELETE, which isn't allowed")
    r = client.options("/accounts", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "DELETE"})
    print("  ", r.status_code, "| body:", r.text)
    print("6. no Origin header at all (curl, Postman, another server)")
    r = client.get("/accounts")
    print("  ", r.status_code, cors_headers(r))
```

What each part does:

- `from fastapi.middleware.cors import CORSMiddleware` — FastAPI's ready-made CORS middleware (a re-export of Starlette's).
- `allow_origins=["http://localhost:5173"]` — the only website whose JavaScript may read this API's answers. The value must match exactly: scheme, host and port.
- `allow_methods=["GET", "POST"]` — the methods a preflight may ask for.
- `allow_headers=["Content-Type", "Authorization"]` — request headers the page may send. `Authorization` matters for doc 07's bearer tokens; `Content-Type` for JSON bodies.
- `headers={"Origin": ...}` in the test — playing the part of the browser, which adds `Origin` automatically.
- `client.options(..., headers={"Access-Control-Request-Method": ...})` — playing the part of the browser's preflight question.

**3. The real output**

```
1. GET from the allowed origin
   200 {'access-control-allow-origin': 'http://localhost:5173'}
2. GET from some other website
   200 {} | body still sent: [{'id': 1, 'holder': 'Ravi Kumar'}]
3. preflight OPTIONS from the allowed origin, for a POST with a JSON body
   200 {'access-control-allow-methods': 'GET, POST', 'access-control-max-age': '600', 'access-control-allow-headers': 'Accept, Accept-Language, Authorization, Content-Language, Content-Type', 'access-control-allow-origin': 'http://localhost:5173'}
4. preflight OPTIONS from the other website
   400 {'access-control-allow-methods': 'GET, POST', 'access-control-max-age': '600', 'access-control-allow-headers': 'Accept, Accept-Language, Authorization, Content-Language, Content-Type'} | body: Disallowed CORS origin
5. preflight asking for DELETE, which isn't allowed
   400 | body: Disallowed CORS method
6. no Origin header at all (curl, Postman, another server)
   200 {}
```

What the output shows:

- Case 1 — the allowed origin gets `access-control-allow-origin: http://localhost:5173`. That one header is what lets the browser hand the answer to your React code.
- Case 2 — **the server still answered `200` and still sent the data.** It just didn't add the permission header. It's the *browser* that then refuses to let the other website's JavaScript read it. CORS is a browser rule; it does not stop anyone calling your API from outside a browser.
- Case 3 — a successful preflight: the allowed methods and headers, plus `access-control-max-age: 600`, meaning the browser may remember this "yes" for 600 seconds instead of asking before every request. Starlette also lists a few always-safe headers (`Accept`, `Accept-Language`, `Content-Language`) alongside the two allowed above.
- Cases 4 and 5 — a refused preflight is answered directly by the middleware with `400` and a plain-text reason, and the browser then never sends the real request.
- Case 6 — no `Origin` header (`curl`, Postman, Swagger UI on the same site, another server): no CORS headers at all, and nothing is blocked. That's why "it works in Postman but not in my React app" is the classic CORS symptom.

![CORS flow: a browser running the React app from http://localhost:5173 sends an OPTIONS preflight to a FastAPI app with CORSMiddleware allowing localhost:5173, gets 200 with access-control-allow-origin, sends the real POST, and gets 201 with the header so its JavaScript can read the answer; below, a page from a different website, http://evil.example.com, sends a GET and receives 200 with the data but no access-control-allow-origin header, so the browser blocks that page's JavaScript from reading the answer](../diagrams/doc11_cors_flow.png)

### Connecting back

The school (browser) checks the list; the child's file (`CORSMiddleware`'s headers) provides the list. The report card is still printed for everyone who asks (case 2's `200`) — the school just won't hand it to a stranger's JavaScript. That's why CORS is about which *web pages* can read your API, never a replacement for real authentication (doc 07).

---

## 8. Built-in middleware: GZip, TrustedHost, HTTPSRedirect

### Simple version

FastAPI ships three more ready-made middlewares that real apps commonly switch on with one line each:

- **GZip** — squeezes big responses so they travel faster.
- **TrustedHost** — refuses requests that were addressed to a host name that isn't yours.
- **HTTPSRedirect** — sends anyone using plain `http://` to the `https://` address instead.

### Real-life example

GZip is vacuum-packing a duvet before posting it: same duvet, much smaller parcel, unpacked at the other end. TrustedHost is the post room refusing letters addressed to a different company that happen to arrive at your building. HTTPSRedirect is a sign on the old side door saying "please use the main entrance".

### Real-world use case

A month-long transactions statement can be hundreds of rows of JSON — GZip shrinks it a lot. TrustedHost protects against requests that fake the `Host` header. HTTPSRedirect makes sure passwords and tokens (doc 07) are never sent unencrypted. (In many real deployments, a proxy or load balancer in front of the app does HTTPS and compression instead; the middleware versions are for when the app has to do it itself.)

### Technical deep dive — proven for real

**1. All three, in one file**

The code:

```python
from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.testclient import TestClient

gz = FastAPI()
gz.add_middleware(GZipMiddleware, minimum_size=1000)


@gz.get("/statement")
def statement():
    return [{"id": i, "holder": "Ravi Kumar", "amount": 100.0} for i in range(200)]


@gz.get("/small")
def small():
    return {"ok": True}


with TestClient(gz) as c:
    r = c.get("/statement", headers={"Accept-Encoding": "gzip"})
    print("GZip, big response :", r.status_code, "| content-encoding:", r.headers.get("content-encoding"),
          "| bytes on the wire:", r.headers.get("content-length"), "| bytes after unzipping:", len(r.content))
    r = c.get("/statement", headers={"Accept-Encoding": "identity"})
    print("GZip, client can't unzip:", r.headers.get("content-encoding"), "| bytes:", r.headers.get("content-length"))
    r = c.get("/small", headers={"Accept-Encoding": "gzip"})
    print("GZip, small response:", r.headers.get("content-encoding"), "| bytes:", r.headers.get("content-length"))

th = FastAPI()
th.add_middleware(TrustedHostMiddleware, allowed_hosts=["api.mybank.com", "localhost"])


@th.get("/ping")
def ping():
    return {"ok": True}


with TestClient(th, base_url="http://localhost") as c:
    print("TrustedHost, Host: localhost     ->", c.get("/ping").status_code, c.get("/ping").json())
    r = c.get("/ping", headers={"Host": "evil.example.com"})
    print("TrustedHost, Host: evil.example.com ->", r.status_code, r.text)

hr = FastAPI()
hr.add_middleware(HTTPSRedirectMiddleware)


@hr.get("/ping")
def ping2():
    return {"ok": True}


with TestClient(hr, base_url="http://api.mybank.com") as c:
    r = c.get("/ping", follow_redirects=False)
    print("HTTPSRedirect, plain http ->", r.status_code, "| Location:", r.headers.get("location"))
```

What each part does:

- `GZipMiddleware, minimum_size=1000` — compress responses of 1000 bytes or more. Smaller ones aren't worth the effort, so they're left alone.
- `headers={"Accept-Encoding": "gzip"}` — the client saying "I can unzip gzip". Browsers send this automatically.
- `/statement` — 200 rows, a deliberately big response.
- `TrustedHostMiddleware, allowed_hosts=[...]` — the only host names this app answers to.
- `headers={"Host": "evil.example.com"}` — a request addressed to a different host name.
- `HTTPSRedirectMiddleware` — no settings; any `http://` request is redirected to `https://`.
- `follow_redirects=False` — so the test shows the redirect itself instead of following it.

**2. The real output**

```
GZip, big response : 200 | content-encoding: gzip | bytes on the wire: 563 | bytes after unzipping: 9491
GZip, client can't unzip: None | bytes: 9491
GZip, small response: None | bytes: 11
TrustedHost, Host: localhost     -> 200 {'ok': True}
TrustedHost, Host: evil.example.com -> 400 Invalid host header
HTTPSRedirect, plain http -> 307 | Location: https://api.mybank.com/ping
```

What the output shows:

- GZip — 9491 bytes of JSON travelled as 563 bytes, about 17 times smaller, and arrived intact. A client that can't unzip (`Accept-Encoding: identity`) got the plain 9491 bytes, and the tiny 11-byte response wasn't compressed at all.
- TrustedHost — the right host gets `200`; the wrong one is refused with `400 Invalid host header` before any route runs.
- HTTPSRedirect — `307 Temporary Redirect`, with `Location` pointing at the same path on `https://`. A `307` tells the client to repeat the request with the same method and body at the new address.

### Connecting back

Vacuum-packed parcel, a post room that refuses wrongly addressed letters, a sign pointing to the main entrance — each is one `add_middleware(...)` line, and each works for every route at once, because it's middleware.

---

## 9. Pure ASGI middleware: what's underneath

### Simple version

`@app.middleware("http")` and `BaseHTTPMiddleware` are convenient wrappers. Underneath, FastAPI (through Starlette) talks a lower-level standard called **ASGI**: every middleware is really "a thing that receives the next app, and is called with three things: `scope`, `receive` and `send`". Writing middleware at that level is more work, but it sees *everything* — including WebSocket connections and app startup — which the convenient styles don't.

### Real-life example

The lobby guard (`BaseHTTPMiddleware`) only deals with people walking in through the front door. The building's control room (pure ASGI) sees the front door, the loading bay where deliveries arrive (WebSockets), and the moment the building's power is switched on in the morning (startup).

### Real-world use case

You'd reach for pure ASGI middleware when you need to touch WebSocket connections (doc 09), when you're handling streaming responses and want to avoid the wrapper's extra overhead, or when you're writing a reusable middleware library. Most app code never needs it — but it explains how all the other middleware actually works.

### Technical deep dive — proven for real

**1. A pure ASGI middleware that adds one header**

The code:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient


class AddServerNameMiddleware:
    '''
    a pure asgi middleware, no starlette base class
    it wraps the app and the send function
    '''

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        print(f"[asgi mw] called with scope type: {scope['type']}")
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_header(message):
            if message["type"] == "http.response.start":
                message["headers"].append((b"x-served-by", b"accounts-api-1"))
            await send(message)

        await self.app(scope, receive, send_with_header)


app = FastAPI()
app.add_middleware(AddServerNameMiddleware)


@app.get("/ping")
def ping():
    return {"ok": True}


print("== entering the TestClient (startup) ==")
with TestClient(app) as client:
    r = client.get("/ping")
    print("response:", r.status_code, r.json(), "| x-served-by:", r.headers.get("x-served-by"))
print("== left the TestClient (shutdown) ==")
```

What each part does:

- `class AddServerNameMiddleware:` — a plain class, no base class at all.
- `def __init__(self, app):` — receives the rest of the app, the same `app` argument `BaseHTTPMiddleware` takes.
- `async def __call__(self, scope, receive, send):` — makes the object callable the way ASGI requires. `scope` describes the connection; `receive` is how the request body is read; `send` is how the response goes out.
- `scope["type"]` — `"http"` for a normal request, `"websocket"` for a WebSocket, `"lifespan"` for startup/shutdown.
- `if scope["type"] != "http": await self.app(scope, receive, send)` — anything that isn't a normal request is passed straight through, untouched.
- `send_with_header(message)` — a wrapper around `send`. There's no ready-made response object at this level: the response goes out as messages, and the first one, `"http.response.start"`, carries the status and headers. Headers are raw bytes, as `(name, value)` pairs.
- `await self.app(scope, receive, send_with_header)` — runs the rest of the app, but with the wrapped `send`, so the header gets added on the way out.

**2. The real output**

```
== entering the TestClient (startup) ==
[asgi mw] called with scope type: lifespan
[asgi mw] called with scope type: http
response: 200 {'ok': True} | x-served-by: accounts-api-1
== left the TestClient (shutdown) ==
```

What the output shows:

- `lifespan` — the middleware was called at app startup, before any request: the same startup moment doc 04's `lifespan` function runs in. The convenient middleware styles never see this.
- `http` — then once for the `GET /ping`, and the header arrived.

**3. Proof that the convenient style skips WebSockets**

The code:

```python
from fastapi import FastAPI, Request, WebSocket
from fastapi.testclient import TestClient

app = FastAPI()


@app.middleware("http")
async def http_only(request: Request, call_next):
    print(f"[@app.middleware] ran for {request.url.path}")
    return await call_next(request)


@app.get("/ping")
def ping():
    return {"ok": True}


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    await websocket.send_text("hello")
    await websocket.close()


with TestClient(app) as c:
    c.get("/ping")
    with c.websocket_connect("/ws") as w:
        print("websocket received:", w.receive_text())
```

The real output:

```
[@app.middleware] ran for /ping
websocket received: hello
```

What the output shows:

- The middleware ran for `/ping`, but printed nothing for `/ws`. `@app.middleware("http")` — as its name says — only handles HTTP requests. Doc 09's WebSocket connections would never pass through doc 08's timing middleware; only a pure ASGI middleware checking `scope["type"] == "websocket"` could see them.

### Connecting back

`scope`, `receive` and `send` are the control room's view of every door. `BaseHTTPMiddleware` and `@app.middleware("http")` are the lobby guard: built on top of the same control room, much easier to work with, but only watching the front door.

---

## 10. Middleware or dependency? Choosing the right tool

### Simple version

Use **middleware** when something must happen for every single request, the same way. Use a **dependency** when something belongs to particular routes, or when the route needs a value from it (a database session, the current user).

### Real-life example

The lobby guard checks everyone (middleware). The key card reader on the server-room door only checks people going into the server room (a dependency on those routes).

### Real-world use case

In this series' app: request ids, timing and CORS are middleware; `get_db` (doc 04), `get_current_user` (doc 07) and `verify_api_key` on `transfers.router` (doc 03) are dependencies — they belong to specific routes, and the routes use what they return.

### Technical deep dive — proven for real

**1. A middleware and a router-level dependency, side by side**

The code:

```python
from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.testclient import TestClient

app = FastAPI()
seen = {"middleware": [], "dependency": []}


@app.middleware("http")
async def log_everything(request: Request, call_next):
    seen["middleware"].append(request.url.path)
    return await call_next(request)


def log_dependency(request: Request):
    seen["dependency"].append(request.url.path)


router = APIRouter(prefix="/accounts", dependencies=[Depends(log_dependency)])


@router.get("")
def list_accounts():
    return []


app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}


with TestClient(app) as c:
    for path in ["/accounts", "/health", "/docs", "/does-not-exist"]:
        print(f"GET {path:16} -> {c.get(path).status_code}")
print("middleware saw:", seen["middleware"])
print("dependency saw:", seen["dependency"])
```

What each part does:

- `log_everything` — a middleware that records every path it sees.
- `log_dependency` — a dependency that records every path it runs for.
- `APIRouter(prefix="/accounts", dependencies=[Depends(log_dependency)])` — the dependency is attached only to the `/accounts` router, the same router-level pattern as doc 03's `transfers.router`.
- The four requests — a route on that router, a route outside it, FastAPI's own `/docs` page, and a path that doesn't exist.

**2. The real output**

```
GET /accounts         -> 200
GET /health           -> 200
GET /docs             -> 200
GET /does-not-exist   -> 404
middleware saw: ['/accounts', '/health', '/docs', '/does-not-exist']
dependency saw: ['/accounts']
```

What the output shows:

- The middleware saw all four requests, including FastAPI's own `/docs` page and the `404`.
- The dependency ran only for `/accounts`, the one route it was attached to.

**3. Which one to use**

| Need | Use |
|---|---|
| Do something for every request (log, time, add an id, CORS, compress) | middleware |
| Reject a request before routing even happens (maintenance mode, banned IP) | middleware |
| Protect only some routes (login required on `/accounts`, API key on `/transfers`) | dependency |
| Give the route a value (database session, current user, pagination) | dependency |
| Turn one kind of exception into a specific response | exception handler (doc 08) |

### Connecting back

Everyone passes the lobby guard; only some people go through the server-room door. Ask "does this apply to every request, the same way?" — if yes, middleware; if it's "only these routes", or "the route needs the result", a dependency.

---

## Questions you might ask while reading this

**Follow-up question: "A route didn't exist, so why did my middleware still run for it?"**

Because routing — finding which route matches the method and path — happens *inside* `call_next`. The middleware runs before anyone knows whether a matching route exists. [Section 2](11%20fastapi%20middleware%20in%20depth_1.md#2-the-short-way-appmiddlewarehttp)'s `/nope` (in part 1) and [section 10](#10-middleware-or-dependency-choosing-the-right-tool)'s `/does-not-exist` both show the middleware running for a `404`.

**Follow-up question: "Does CORS protect my API from other people calling it?"**

No. [Section 7](#7-built-in-middleware-cors-the-one-your-react-frontend-needs)'s case 2 shows the server still answering `200`, with the data, to a request from another website; only the browser refuses to let that website's JavaScript read it. And `curl`, Postman, scripts and other servers don't apply CORS at all (case 6). To control *who* may use the API, you need authentication — doc 07's JWT login, or doc 03's API key.

**Follow-up question: "Doc 08 already had `RequestTimingMiddleware`. Is that a different kind of middleware?"**

No, it's exactly [section 3](11%20fastapi%20middleware%20in%20depth_1.md#3-the-class-way-basehttpmiddleware-with-its-own-settings)'s class style (in part 1) (`BaseHTTPMiddleware` with a `dispatch` method). [Section 6](11%20fastapi%20middleware%20in%20depth_1.md#6-what-middleware-sees-when-something-goes-wrong) (in part 1) shows its one weak spot: for a request that crashes, the code after `call_next` never runs, so that request gets no `X-Process-Time-Ms` header and no log line. Wrapping its `call_next` in `try`/`except` — practice question 3 below — fixes that.

---

## Interview questions

1. What is middleware in FastAPI, and where exactly does it run in a request's journey compared with routing, dependencies and the route function?
2. What does `call_next(request)` do, and what happens to a request if a middleware never calls it?
3. If three middlewares are added in the order A, B, C, which one runs first when a request comes in, and which one runs last when the response goes out? Why?
4. Why does a middleware run for a request to a URL that has no route?
5. How can a middleware pass information to a route, and how does the route read it?
6. When a route raises `HTTPException(status_code=404)`, what does a middleware see? And what does it see when a route crashes with `ZeroDivisionError`?
7. What problem does CORS solve, and why can a request work in Postman but fail from a React app running in the browser?
8. What is a CORS preflight request, and what does `access-control-max-age` change?
9. Does `CORSMiddleware` stop other programs from calling your API? Explain with the difference between the server's response and the browser's behaviour.
10. When would you choose middleware over a dependency, and when a dependency over middleware? When would you need pure ASGI middleware instead of `BaseHTTPMiddleware`?

## Practice questions

Attempt these yourself first — use the files from this doc as your starting point, and capture the real output each time.

1. **Request-id middleware, written both ways.** Write one middleware that gives every request an id in `request.state`, adds an `X-Request-ID` header, and prints one log line containing the id, method, path and status. Write it once with `@app.middleware("http")` and once as a `BaseHTTPMiddleware` class, and prove both produce the same result.
2. **Prove the ordering rule with your own example.** Add a request-id middleware and a maintenance-mode middleware to the same app in one order, send a request while maintenance is on, and check whether the `503` has an `X-Request-ID`. Then swap the order they're added in, run it again, and explain the difference in your own words.
3. **Fix doc 08's crash gap.** Take a timing middleware like doc 08's `RequestTimingMiddleware`, add a route that crashes, and show the crash response has no timing header. Then wrap `call_next` in `try`/`except` so the middleware logs the crash (with its duration) and still lets a `500` go back to the client. Capture both runs.
4. **CORS for two frontends.** Configure `CORSMiddleware` to allow both `http://localhost:5173` and `http://localhost:3000`, and show with real requests (using an `Origin` header) that both are allowed, a third origin is not, and a preflight for `PATCH` is refused unless you add it to `allow_methods`.
5. **A pure ASGI middleware that counts WebSocket connections.** Write a pure ASGI middleware that prints a line every time a WebSocket connection opens (`scope["type"] == "websocket"`), add it to an app with one WebSocket route and one normal route, and prove it sees the WebSocket connection that `@app.middleware("http")` doesn't.

### How to run the practice code and test

Every file in this doc runs on its own with plain Python — each one creates its app and drives it with `TestClient` at the bottom:

```
pip install fastapi httpx
python demo_file_name.py
```

To try a middleware against a real server instead (for example to see the CORS headers from a real browser), remove the `TestClient` part, put the app in `main.py`, and run:

```
uvicorn main:app --reload --port 8000
```

Then call it with `curl`, adding the headers by hand to play the browser's part:

```
curl -i http://127.0.0.1:8000/accounts -H "Origin: http://localhost:5173"
```

## How the output in this doc was actually captured

Every code block in this doc is a complete, standalone file that was actually run with `python3`, with FastAPI `0.165.0` and Starlette `1.7.0`, and every output block is that run's genuine printed output — nothing was written by hand or predicted. Requests were sent with FastAPI's in-process `TestClient`, which drives the full middleware stack exactly as a real server would; nothing in this doc depends on real network timing (the one kind of claim doc 08 found `TestClient` can't prove honestly). Browser behaviour in [section 7](#7-built-in-middleware-cors-the-one-your-react-frontend-needs) was played by setting the same `Origin` and `Access-Control-Request-*` headers a real browser sends; what the browser *does* with the response (blocking or allowing the page's JavaScript) is browser behaviour described from the response headers, not something `TestClient` itself enforces.

---

*Share feedback on this one whenever you get to it.*
