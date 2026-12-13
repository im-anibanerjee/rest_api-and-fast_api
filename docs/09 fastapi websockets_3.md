# 09 — WebSockets, part 3 of 4: the test, `WebSocketDisconnect`, and commit-then-broadcast (FastAPI)

This is part 3 of doc 09, which has four parts. This part covers reading the test ([section 8](#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)), `WebSocketDisconnect` vs `ExpiredSignatureError` ([section 9](#9-websocketdisconnect-compared-with-expiredsignatureerror)), and commit-then-broadcast ([section 10](#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)). The section numbers carry on from the earlier parts. **Part 1**, `09 fastapi websockets_1.md`: what doc 09 adds and the folder after it ([section 1](09%20fastapi%20websockets_1.md#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)), polling vs being told ([section 2](09%20fastapi%20websockets_1.md#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)), what travels on the wire — TCP, HTTP, the handshake and frames ([section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)), and the route's loop ([section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)). **Part 2**, `09 fastapi websockets_2.md`: watchers and the manager ([section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)), why there is one shared manager ([section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), and who calls the WebSocket route ([section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)). **Part 4**, `09 fastapi websockets_4.md`: the doc's original sections, now numbered 11–15, and the interview and practice questions for the whole of doc 09.

Everything below was run for real, with FastAPI `0.165.0`, uvicorn `0.54.0` and the `websockets` library, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 8. Reading the test: `app`, `TestClient`, `websocket_connect`, `receive_json` and `client.post`

### Simple version

The test from [section 13](09%20fastapi%20websockets_4.md#13-the-websocket-route-itself), line by line:

```python
with TestClient(app) as client:
    with client.websocket_connect("/ws/accounts/3") as ws:
        r = client.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 15},
                        headers={"X-API-Key": "topsecret123"})
        msg = ws.receive_json()
```

- **`app`** — the FastAPI application object created in `app/main.py` (`app = FastAPI()`), with all its routers, middleware and handlers plugged in. It's the same `app` uvicorn runs with `uvicorn app.main:app`.
- **`TestClient`** — a fake client from FastAPI (built on Starlette's) that talks to `app` **directly inside the same Python program**, with no real network and no uvicorn. It acts like a browser or `curl`, so tests can call routes without starting a server.
- **`with TestClient(app) as client:`** — creates that client and names it `client`. Using `with` also runs the app's start-up and shut-down steps (`lifespan`, [doc 04 section 3](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#3-the-testclient-gotcha-this-doc-surfaced-for-real)) at the start and end of the block.
- **`client.websocket_connect("/ws/accounts/3")`** — opens a WebSocket to that route, like `new WebSocket(...)` in a browser. The handshake happens in-process. `as ws` names the open connection `ws`.
- **`client.post(...)`** — `client` can also send normal HTTP requests: `get`, `post`, `patch`, ... This is a transfer, the same request `curl` sent in doc 08. It comes from the same `client` object as `websocket_connect`; it's just a different kind of request.
- **`r`** — the HTTP response to that `POST` (`r.status_code`, `r.json()`).
- **`ws.receive_json()`** — waits for the next message on the WebSocket and turns its JSON text into a Python `dict`. If nothing has been sent yet, it waits.

So the test is: start watching account 3 → make a transfer into account 3 → check the watcher was told.

### Real-life example

`TestClient` is a flight simulator. Real flying (uvicorn + the network) and the simulator use the same controls (`get`, `post`, `websocket_connect`), but the simulator runs right there in the room, quickly and safely, so pilots (tests) can practise every situation without leaving the ground.

### Real-world use case

Almost every FastAPI project's test suite is written with `TestClient` (doc 10), because it's fast and needs no running server. For things that depend on real network timing — background tasks (doc 08) and the two-separate-clients proof ([section 15](09%20fastapi%20websockets_4.md#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket)) — teams also run some tests against a real server.

### Technical deep dive — proven for real

**1. What each name actually is.** The same test, printing the type of everything:

```python
# testclient_demo.py
from fastapi.testclient import TestClient

from app.main import app

print("app                 :", type(app).__module__ + "." + type(app).__name__, "(made in app/main.py)")
with TestClient(app) as client:
    print("client              :", type(client).__module__ + "." + type(client).__name__)
    with client.websocket_connect("/ws/accounts/3") as ws:
        print("ws                  :", type(ws).__module__ + "." + type(ws).__name__)
        r = client.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 15},
                        headers={"X-API-Key": "topsecret123"})
        print("r                   :", type(r).__module__ + "." + type(r).__name__, "| r.status_code =", r.status_code)
        msg = ws.receive_json()
        print("msg                 :", type(msg).__name__, msg)
```

What each part does:

- `type(x).__module__ + "." + type(x).__name__` — the full name of each object's class: which library it comes from, and what it is.

Real output:

```
app                 : fastapi.applications.FastAPI (made in app/main.py)
client              : starlette.testclient.TestClient
ws                  : starlette.testclient.WebSocketTestSession
r                   : httpx2.Response | r.status_code = 200
msg                 : dict {'account_id': 3, 'balance': 80.0}
```

What it shows:

- `app` is a `FastAPI` application. `client` is Starlette's `TestClient` (FastAPI's `TestClient` is the same class). `ws` is a `WebSocketTestSession`: one open test WebSocket.
- `r` is a `Response` from the `httpx` library that `TestClient` is built on (in this environment the package is installed under the name `httpx2`).
- `msg` is a plain Python `dict`: `receive_json()` already turned the frame's JSON text into one.

### Connecting back

- **The flight simulator** is `TestClient(app)`: the same controls as real clients, in-process. [Section 15](09%20fastapi%20websockets_4.md#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket) is the real flight: uvicorn, real sockets, two separate clients.

---

## 9. `WebSocketDisconnect`, compared with `ExpiredSignatureError`

### Simple version

**`WebSocketDisconnect`** is the exception `receive_text()` raises when the client has closed the connection. It isn't a bug — closing the page is completely normal. It's the framework's way of saying "this connection is over", so your code can clean up.

**The comparison with doc 07.** In doc 07, `get_current_user` ([section 9 of doc 07](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token)) had:

```python
try:
    payload = decode_access_token(token)
except jwt.ExpiredSignatureError:
    raise HTTPException(status_code=401, detail="Token has expired", ...)
except jwt.InvalidTokenError:
    raise credentials_error
```

`jwt.ExpiredSignatureError` is raised by the PyJWT library for one specific, expected situation: "this token is fine but too old". Doc 07 catches it **on its own**, before the general `InvalidTokenError`, so that one situation gets its own, clear handling ("Token has expired").

`WebSocketDisconnect` plays the same role in doc 09: an exception from the framework (Starlette) for one specific, expected situation — "the client left" — caught on its own with `except WebSocketDisconnect:`, so that situation gets its own handling (`manager.disconnect(...)`). In both cases, the library uses an exception to tell your code about something normal that happened, and your code catches exactly that exception type.

**What if it weren't caught?** Two problems (piece 2 proves both):

1. The route crashes with an error in the server log every time someone simply closes the page.
2. Worse, `manager.disconnect(...)` never runs, so the closed connection **stays in `_watchers`**. The next transfer tries to `send_json` to a connection that's gone, which raises another error — and the transfer request returns `500`, even though its money was already moved and committed.

### Real-life example

A hotel phone. When a guest hangs up, the receptionist hears the dial tone (`WebSocketDisconnect`) and crosses the guest off the "waiting for a call back" list. If the receptionist ignored the dial tone, the guest would stay on the list, and later someone would try to call them back on a dead line — and report "the call failed" to whoever asked for it.

### Real-world use case

Every WebSocket handler in production catches the disconnect, and removes the connection from wherever it was registered — a manager, a chat room, a presence list ("who's online"). Forgetting it is a classic source of slowly growing memory and of errors on broadcast.

### Technical deep dive — proven for real

**1. The two exceptions, side by side.**

```python
# exception_family.py
import jwt
from fastapi import WebSocketDisconnect

'''
two "expected situation" exceptions, from two different libraries, side by side
'''
for exc_type in (WebSocketDisconnect, jwt.ExpiredSignatureError):
    family = " -> ".join(c.__name__ for c in exc_type.__mro__ if c is not object)
    print(f"{exc_type.__module__}.{exc_type.__name__}")
    print(f"   family: {family}")

closed = WebSocketDisconnect(code=1000)
print("WebSocketDisconnect(code=1000).code:", closed.code, "(1000 = the client closed normally)")
```

What each part does:

- `exc_type.__mro__` — the class's "family tree": which classes it's built on.
- `WebSocketDisconnect(code=1000).code` — the close code it carries (1000 = normal close, [section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)).

Real output:

```
starlette.websockets.WebSocketDisconnect
   family: WebSocketDisconnect -> Exception -> BaseException
jwt.exceptions.ExpiredSignatureError
   family: ExpiredSignatureError -> InvalidTokenError -> PyJWTError -> Exception -> BaseException
WebSocketDisconnect(code=1000).code: 1000 (1000 = the client closed normally)
```

Both are ordinary Python exception classes from a library: `WebSocketDisconnect` from Starlette (FastAPI re-exports it, which is why the route imports it from `fastapi`), and `ExpiredSignatureError` from PyJWT. Both exist to signal one normal situation, which your code catches by name.

**2. Without the `except`: a watcher leaves, then a transfer happens.** A copy of the app whose WebSocket route has no `try`/`except`:

```python
# no_except_app.py
from fastapi import FastAPI, WebSocket

from app.routers import accounts, auth, transfers
from app.ws_manager import manager

'''
the same app, but the websocket route has no try/except WebSocketDisconnect
'''
app = FastAPI()
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transfers.router)


@app.websocket("/ws/accounts/{account_id}")
async def watch_account_balance(websocket: WebSocket, account_id: int):
    await manager.connect(account_id, websocket)
    while True:
        await websocket.receive_text()
```

```python
# close_then_transfer.py
import asyncio
import sys

import httpx
import websockets

PORT = sys.argv[1]


async def main():
    '''
    a watcher connects to account 3 and leaves; then a transfer into account 3 is made
    '''
    async with websockets.connect(f"ws://127.0.0.1:{PORT}/ws/accounts/3"):
        print("   watcher connected, then closes")
    await asyncio.sleep(0.5)
    async with httpx.AsyncClient() as client:
        r = await client.post(f"http://127.0.0.1:{PORT}/transfers",
                              json={"from_account_id": 1, "to_account_id": 3, "amount": 5},
                              headers={"X-API-Key": "topsecret123"})
        print("   transfer after the watcher left:", r.status_code, r.text)


asyncio.run(main())
```

```bash
# run_disconnect.sh
for variant in app.main no_except_app; do
  python3 setup_db.py
  echo "=== $variant ==="
  uvicorn $variant:app --port 8018 > disconnect_$variant.log 2>&1 &
  SERVER=$!
  sleep 3; python3 close_then_transfer.py 8018; kill $SERVER; sleep 1
  echo "   account 3 in PostgreSQL afterwards: $(PGPASSWORD=postgres psql -h localhost -U postgres -d fastapi_layers -tAc 'SELECT balance FROM accounts WHERE id = 3')"
  echo "   server log: errors (the last line of each traceback, and where the second one came from):"
  grep -E "^ERROR|^starlette\.websockets\.WebSocketDisconnect|ws_manager.py\", line" disconnect_$variant.log | sed -E 's@^ *File ".*/app/(.*)", line (.*)@app/\1, line \2@; s/^/      /' || true
done
```

What each part does:

- `no_except_app.py` — the same routers, but `watch_account_balance` just loops, with no `except WebSocketDisconnect`.
- `close_then_transfer.py` — a watcher connects to account 3 and leaves; half a second later, a transfer into account 3 is made.
- `run_disconnect.sh` — runs that against the real app and against `no_except_app`, then shows account 3's balance in PostgreSQL and the errors in each server's log.

Real output:

```
=== app.main ===
   watcher connected, then closes
   transfer after the watcher left: 200 {"status":"ok","transfer":{"from_account_id":1,"to_account_id":3,"amount":5.0}}
   account 3 in PostgreSQL afterwards: 70
   server log: errors (the last line of each traceback, and where the second one came from):
=== no_except_app ===
   watcher connected, then closes
   transfer after the watcher left: 500 Internal Server Error
   account 3 in PostgreSQL afterwards: 70
   server log: errors (the last line of each traceback, and where the second one came from):
      ERROR:    Exception in ASGI application
      starlette.websockets.WebSocketDisconnect: (1000, '')
      ERROR:    Exception in ASGI application
      app/ws_manager.py, line 21, in broadcast_balance_update
      starlette.websockets.WebSocketDisconnect
```

What it shows:

- **The real app** — transfer `200`, balance `70`, no errors.
- **Without the `except`** — first error: `WebSocketDisconnect: (1000, '')`, the route crashing when the watcher simply left. Second error: from `app/ws_manager.py, line 21, in broadcast_balance_update` — the stale connection was still in `_watchers`, and `send_json` to it raised `WebSocketDisconnect`. The transfer answered **`500`**, yet account 3 is **`70`**: the money moved and was committed, but the caller was told it failed.

### Connecting back

- **The dial tone** is `WebSocketDisconnect` (code 1000); **crossing the guest off the list** is `manager.disconnect(...)` in the `except`. **Calling back on a dead line** is the second error in piece 2.
- Doc 07's `except jwt.ExpiredSignatureError:` and doc 09's `except WebSocketDisconnect:` are the same idea: catch the one expected situation by its exception type, and handle it on purpose.

---

## 10. Commit first, then broadcast: a recap of doc 04's commit

### Simple version

**The recap from doc 04** ([section 2](04%20fastapi%20async%20endpoints%20and%20sqlalchemy.md#2-the-extended-demo-app), piece 8, and the explanation of what a session is):

- A **session** is a workspace for one request's database work. You change things in it, then either **commit** (save everything, permanently) or **roll back** (throw everything away).
- Changing a Python object, like `from_acc.balance -= 15`, only changes it **in Python's memory**. PostgreSQL still has the old number.
- `await db.commit()` is the line that actually sends the `UPDATE` to PostgreSQL and makes it permanent. If the commit fails (the database is down, a rule in the database rejects it), it raises an error and nothing is saved.

**Why the broadcast comes after the commit** (lines 42 and 49–50 of `transfers.py`): Python runs lines in order, and if a line raises an error, the lines after it never run. So:

- **Commit, then broadcast (what the app does):** if the commit fails, the error stops the function at line 42; the broadcast lines never run; watchers hear nothing — correct, because nothing changed.
- **Broadcast, then commit (the wrong order):** the watchers are told the new balance first; then the commit fails; the database still has the old balance — the watchers were told something that **never happened**.

That's what the doc's sentence means: "a watcher is never told about a balance change that didn't really happen".

### Real-life example

A bank clerk and a customer on the phone. The right way: the clerk saves the transfer in the system, sees "saved", and *then* tells the customer "done, your new balance is 75". The wrong way: the clerk says "done, your new balance is 75", then clicks save — and the system says "error, not saved". The customer now believes something that isn't true.

### Real-world use case

The same rule applies to everything that tells the outside world about a change — WebSocket pushes, emails ("your payment was received"), messages to other services, cache updates: do them only **after** the change is safely committed. Bigger systems formalise this with patterns like the *transactional outbox*, but the core idea is this exact ordering.

### Technical deep dive — proven for real

**1. A transfer, with a watcher connected, line by line.** `python ws_trace.py transfer` (the script from [section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)): a watcher on account 3 is already connected; then `POST /transfers` 1 → 3, amount 15:

```
  0. a watcher is already connected to /ws/accounts/3; CLIENT sends POST /transfers 1 -> 3, amount 15
  1. CALL   RequestTimingMiddleware.dispatch(request=<Request POST /transfers>, call_next=<function call_next>)   [app/middleware.py:14]
  2.     line 15  request_id = str(uuid.uuid4())
  3.     line 16  start = time.perf_counter()
  4.     line 18  response = await call_next(request)
  5.     CALL   verify_api_key(x_api_key='topsecret123')   [app/dependencies.py:29]
  6.         line 30  if x_api_key is None:
  7.         line 32  if x_api_key != VALID_API_KEY:
  8.         line 34  return x_api_key
  9.     RETURN verify_api_key -> 'topsecret123'
 10.     CALL   get_db()   [app/dependencies.py:37]
 11.         line 38  async with SessionLocal() as session:
 12.         line 39  yield session
 13.     YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
 14.     CALL   TransferRequest.accounts_must_differ()   [app/routers/transfers.py:19]
 15.         line 21  if self.from_account_id == self.to_account_id:
 16.         line 23  return self
 17.     RETURN TransferRequest.accounts_must_differ -> TransferRequest(from_account_id=1, to_account_id=3, amount=15.0)
 18.     CALL   create_transfer(transfer=TransferRequest(from_account_id=1, to_account_id=3, amount=15.0), background_tasks=<BackgroundTasks: 0 task(s) queued>, db=<AsyncSession object>)   [app/routers/transfers.py:26]
 19.         line 32  from_acc = await db.get(Account, transfer.from_account_id)
 20.           SQL -> PostgreSQL: BEGIN (implicit)
 21.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 22.           SQL values: [cached since 0.0173s ago] (1,)
 23.         line 33  to_acc = await db.get(Account, transfer.to_account_id)
 24.           SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 25.           SQL values: [cached since 0.02027s ago] (3,)
 26.         line 34  if from_acc is None or to_acc is None:
 27.         line 37  if from_acc.balance < transfer.amount:
 28.         line 40  from_acc.balance -= transfer.amount
 29.         line 41  to_acc.balance += transfer.amount
 30.         line 42  await db.commit()
 31.           SQL -> PostgreSQL: UPDATE accounts SET balance=$1::FLOAT WHERE accounts.id = $2::INTEGER
 32.           SQL values: [generated in 0.00026s] [(4985.0, 1), (80.0, 3)]
 33.           SQL -> PostgreSQL: COMMIT
 34.         line 43  background_tasks.add_task(
 35.         line 44  write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
 36.         line 43  background_tasks.add_task(
 37.         line 49  await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
 38.         CALL   ConnectionManager.broadcast_balance_update(account_id=1, new_balance=4985.0)   [app/ws_manager.py:19]
 39.             line 20  for websocket in self._watchers.get(account_id, []):
 40.         RETURN ConnectionManager.broadcast_balance_update -> None
 41.         line 50  await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
 42.         CALL   ConnectionManager.broadcast_balance_update(account_id=3, new_balance=80.0)   [app/ws_manager.py:19]
 43.             line 20  for websocket in self._watchers.get(account_id, []):
 44.             line 21  await websocket.send_json({"account_id": account_id, "balance": new_balance})
 45.             line 20  for websocket in self._watchers.get(account_id, []):
 46.         RETURN ConnectionManager.broadcast_balance_update -> None
 47.         line 52  return {"status": "ok", "transfer": transfer.model_dump()}
 48.     RETURN create_transfer -> {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 3, 'amount': 15.0}}
 49.     line 20  duration_ms = (time.perf_counter() - start) * 1000
 50.     line 21  response.headers["X-Request-ID"] = request_id
 51.     line 22  response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
 52.     line 23  print(
 53.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 54.     line 25  f"-> {response.status_code} ({duration_ms:.2f}ms)"
 55.     line 24  f"[{request_id}] {request.method} {request.url.path} "
 56.     line 23  print(
[97397a58-7168-4ebd-95ce-d768eaa3ea8b] POST /transfers -> 200 (17.72ms)
 57.     line 27  return response
 58. RETURN RequestTimingMiddleware.dispatch -> <_StreamingResponse object>
 59. CALL   write_audit_log(from_account_id=1, to_account_id=3, amount=15.0)   [app/audit.py:7]
 60.     line 11  time.sleep(1)
 61.     line 12  timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
 62.     line 13  with open(AUDIT_LOG_PATH, "a") as f:
 63.     line 14  f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")
 64.     line 13  with open(AUDIT_LOG_PATH, "a") as f:
 65. RETURN write_audit_log -> None
 66. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 67.     line 38  async with SessionLocal() as session:
 68. RETURN get_db -> None
  => HTTP CLIENT receives 200 {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 3, 'amount': 15.0}}
  => WATCHER receives {'account_id': 3, 'balance': 80.0}
```

Reading it (line numbers from `transfers.py` and `ws_manager.py` in [section 1](09%20fastapi%20websockets_1.md#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)):

- **Steps 1–17** — doc 08's middleware, the API key check, the session, and the request body check.
- **Steps 18–29** — the route reads both accounts (`SELECT`s), and lines 40–41 change the two balances **in Python only** — no SQL is sent for those lines.
- **Steps 30–33** — line 42 `await db.commit()`: now SQLAlchemy sends one `UPDATE` with both rows, `[(4985.0, 1), (80.0, 3)]`, then `COMMIT`. From here on, the transfer is saved.
- **Steps 34–36** — doc 08's audit job is queued (it runs later, steps 59–65).
- **Steps 37–40** — only now, line 49: broadcast account 1's new balance. `_watchers` has nobody for account 1, so the loop at line 20 finds nothing and returns.
- **Steps 41–46** — line 50: broadcast account 3's new balance. Line 21 runs once: `send_json` to the one watcher.
- **Step 47** — the route returns its JSON.
- **The last two lines** — the HTTP client got `200`, and the watcher got `{'account_id': 3, 'balance': 80.0}` — the balance that was committed at step 33.

**2. What happens when the commit fails, in each order.** Two more copies of the app, each with a `commit` that always fails ("the database refused the commit"): one keeps the real order (commit, then broadcast), the other broadcasts first:

```python
# commit_fails_app.py
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app

'''
the real app, but every commit fails, as if the database refused it
'''


async def failing_commit(self):
    raise RuntimeError("the database refused the commit")


AsyncSession.commit = failing_commit
app = app
```

```python
# broadcast_first_app.py
from fastapi import BackgroundTasks, Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models import Account
from app.routers import ws
from app.routers.transfers import TransferRequest
from app.ws_manager import manager

'''
the wrong order on purpose: tell the watchers first, commit after
and every commit fails, as if the database refused it
'''


async def failing_commit(self):
    raise RuntimeError("the database refused the commit")


AsyncSession.commit = failing_commit
app = FastAPI()
app.include_router(ws.router)


@app.post("/transfers")
async def create_transfer(transfer: TransferRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    from_acc = await db.get(Account, transfer.from_account_id)
    to_acc = await db.get(Account, transfer.to_account_id)
    from_acc.balance -= transfer.amount
    to_acc.balance += transfer.amount
    await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
    await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
    await db.commit()
    return {"status": "ok"}
```

```bash
# run_commit_order.sh
for variant in app.main commit_fails_app broadcast_first_app; do
  python3 setup_db.py
  echo "=== $variant ==="
  uvicorn $variant:app --port 8019 > commit_$variant.log 2>&1 &
  SERVER=$!
  sleep 3; python3 watch_once.py 8019; kill $SERVER; sleep 1
  echo "   account 3 in PostgreSQL afterwards: $(PGPASSWORD=postgres psql -h localhost -U postgres -d fastapi_layers -tAc 'SELECT balance FROM accounts WHERE id = 3')"
  grep -E "^RuntimeError" commit_$variant.log | sed 's/^/   server log: /' || true
done
```

What each part does:

- `AsyncSession.commit = failing_commit` — replaces SQLAlchemy's `commit` for that server with one that always raises `RuntimeError`, as if the database refused.
- `commit_fails_app.py` — the real routes, in the real order, with the failing commit.
- `broadcast_first_app.py` — a transfer route that changes the balances, broadcasts, and **then** commits.
- `run_commit_order.sh` — for each version: start it, run `watch_once.py` (one watcher on account 3, one transfer into it), then read account 3 from PostgreSQL. Account 3 starts at 65 each time.

Real output:

```
=== app.main ===
   transfer: 200 {"status":"ok","transfer":{"from_account_id":1,"to_account_id":3,"amount":5.0}}
   watcher received: {'account_id': 3, 'balance': 70.0}
   account 3 in PostgreSQL afterwards: 70
=== commit_fails_app ===
   transfer: 500 Internal Server Error
   watcher received: nothing in 2 seconds
   account 3 in PostgreSQL afterwards: 65
   server log: RuntimeError: the database refused the commit
=== broadcast_first_app ===
   transfer: 500 Internal Server Error
   watcher received: {'account_id': 3, 'balance': 70.0}
   account 3 in PostgreSQL afterwards: 65
   server log: RuntimeError: the database refused the commit
```

What it shows:

- **The real app** — saved (`70` in PostgreSQL), and the watcher was told `70`. Truth.
- **Commit fails, real order** — the request failed (`500`), the watcher was told **nothing**, and PostgreSQL still says `65`. The error stopped the function at the commit, so the broadcast never ran. Truth.
- **Commit fails, broadcast first** — the watcher was told **`70`**, but PostgreSQL still says **`65`**. The watcher's screen now shows a balance that never existed.

**3. The two failing runs, side by side.**

![When the commit fails: commit-then-broadcast tells the truth, broadcast-then-commit doesn't; the left column, the app's real order (commit, then broadcast), runs top to bottom: balances changed in Python only, await db.commit() raises RuntimeError, the broadcast lines never run, the client gets 500, so the watcher is told nothing and the database says 65, which is the truth; the right column, the wrong order (broadcast, then commit), runs: balances changed in Python only, broadcast tells the watcher 70.0, await db.commit() raises RuntimeError, the client gets 500, so the watcher was told 70 but the database says 65, which is wrong; the bottom line says a line that raises stops the function there and everything below it is skipped, from the real runs in this section with account 3 starting at 65](../diagrams/doc09_commit_order.png)

**How to read this diagram:**

- **Two columns, two versions of the transfer route**, both with a commit that fails. Left (green border) = the app's real order. Right (red border) = the wrong order.
- **Each column runs top to bottom**, one box per step, in the order the code runs them.
- **The red box in each column is the step that raises** `RuntimeError` (the failed commit). A raise stops the function on that line, so look at what is **above** the red box — that already happened — and what is **below** it.
- **Left column:** the broadcast is *below* the failing commit, so it's a grey "NEVER RUN" box. The watcher hears nothing.
- **Right column:** the broadcast is *above* the failing commit, so it already ran: the watcher was told `70.0` before the save failed.
- **The bold line at the bottom of each column is the result** from the real output above: what the watcher was told vs what PostgreSQL actually holds. Left: nothing vs `65` — they agree. Right: `70` vs `65` — the watcher was told something that isn't true.

### Connecting back

- **The clerk saying "done" only after "saved"** is steps 30–33 coming before steps 37–46 in piece 1; **the clerk saying "done" before clicking save** is `broadcast_first_app` in piece 2, whose watcher saw `70` while the database had `65`.
- Doc 04's rule — nothing is saved until `commit` — is why piece 2's failing commit left `65` in PostgreSQL every time.

---

*Continued in part 4, `09 fastapi websockets_4.md`: the doc's original sections, now numbered 11–15, and the interview and practice questions for the whole of doc 09.*
