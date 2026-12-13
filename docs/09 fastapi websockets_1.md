# 09 — WebSockets, part 1 of 4: polling vs being told, what travels on the wire, and the route's loop (FastAPI)

This is doc 9. Every route built so far is request/response: the client asks, the server answers, the connection is done. A WebSocket is different — the client opens one long-lived connection, and the server can push messages down it at any time, with no new request needed. This doc builds exactly one real feature with it: a client can connect and "watch" one account's balance live, and the instant a transfer actually changes that balance, every connected watcher gets pushed the new number — no polling, no refreshing.

Everything below was run for real: first a basic proof with `TestClient`'s websocket support, then — because background tasks in doc 08 showed `TestClient` can hide real timing behavior — a second, independent proof using a genuinely running `uvicorn` server, two real separate WebSocket connections, and an ordinary HTTP client triggering the transfer that pushes to both of them.

This is part 1 of doc 09, which has four parts. This part covers what doc 09 adds and the folder after it ([section 1](#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)), polling vs being told ([section 2](#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)), what travels on the wire — TCP, HTTP, the handshake and frames ([section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)), and the route's loop ([section 4](#4-the-routes-loop-the-function-is-the-connection)). **Part 2**, `09 fastapi websockets_2.md`: watchers and the manager ([section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)), why there is one shared manager ([section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), and who calls the WebSocket route ([section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)). **Part 3**, `09 fastapi websockets_3.md`: reading the test ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)), `WebSocketDisconnect` vs `ExpiredSignatureError` ([section 9](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror)), and commit-then-broadcast ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)). **Part 4**, `09 fastapi websockets_4.md`: the doc's original sections, now numbered 11–15, and the interview and practice questions for the whole of doc 09. Every diagram has a "How to read this diagram" note under it.

**Common questions about this doc, and where each one is answered:**

- Which files does doc 09 add or change, and what does the whole app folder look like now? → [section 1](#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)
- What do the doc's opening paragraphs mean, and what are polling and refreshing? → [section 2](#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)
- When is a WebSocket the right tool, and when is a normal `GET` enough (the "real-world use case" line)? → [section 2](#2-what-doc-09-is-about-asking-again-and-again-vs-being-told), [section 11 (part 4)](09%20fastapi%20websockets_4.md#11-why-a-websocket-here-instead-of-just-polling)
- How does a WebSocket start as a normal HTTP request? What is TCP, what do an HTTP request and response look like, how does the connection stop being HTTP, and what is one-way vs two-way? → [section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames), [section 11 (part 4)](09%20fastapi%20websockets_4.md#11-why-a-websocket-here-instead-of-just-polling)
- What does a WebSocket frame look like, and what is the handshake — and between whom does it happen? → [section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)
- What is "the loop" in the WebSocket route — is it the two-way messaging? → [section 4](#4-the-routes-loop-the-function-is-the-connection), [section 13 (part 4)](09%20fastapi%20websockets_4.md#13-the-websocket-route-itself)
- Are WebSockets "watchers" of the running code? Can one account have several watchers? Are "connections" the same as watchers? → [section 5 (part 2)](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)
- Is this right: the manager is built first in `ws_manager.py`, and its tasks are adding and removing watchers? → [section 5 (part 2)](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager), [section 12 (part 4)](09%20fastapi%20websockets_4.md#12-a-connection-manager-whos-watching-which-account)
- What was [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)'s "one shared instance" lesson, and why does it mean one shared `manager`? → [section 6 (part 2)](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson), [section 12 (part 4)](09%20fastapi%20websockets_4.md#12-a-connection-manager-whos-watching-which-account)
- Why do watchers connect through a route? Who calls that route, and what is it for? → [section 7 (part 2)](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)
- In the test, what are `app`, `TestClient`, `TestClient(app) as client`, `websocket_connect` and `receive_json`, and where does `client.post` come from? → [section 8 (part 3)](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost), [section 13 (part 4)](09%20fastapi%20websockets_4.md#13-the-websocket-route-itself)
- How is `WebSocketDisconnect` like doc 07's `jwt.ExpiredSignatureError`? → [section 9 (part 3)](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror), [section 13 (part 4)](09%20fastapi%20websockets_4.md#13-the-websocket-route-itself)
- Why is the broadcast sent only after the commit? (with a recap of doc 04's commit) → [section 10 (part 3)](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit), [section 14 (part 4)](09%20fastapi%20websockets_4.md#14-wiring-the-push-into-transferspy)

---

## 1. What doc 09 adds, and where it lives: the folder after doc 09

### Simple version

Doc 09 adds **two new files** to the app from doc 08 and changes **two**:

- **New: `app/ws_manager.py`** — the `ConnectionManager` class and the one shared `manager` object: it remembers which open WebSocket connections are watching which account (sections [5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager) and [6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)).
- **New: `app/routers/ws.py`** — the WebSocket route, `/ws/accounts/{account_id}`, that a page opens to start watching (sections [4](#4-the-routes-loop-the-function-is-the-connection) and [7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)).
- **Changed: `app/routers/transfers.py`** — after a transfer is committed, it tells the manager to push the new balances ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).
- **Changed: `app/main.py`** — plugs in the new `ws` router.

### Real-life example

Same office building again. Doc 09 adds an intercom system: a board at reception listing which rooms are listening to which announcement channel (`ws_manager.py`), and the wall sockets people plug their speakers into (`routers/ws.py`). The transfer desk now also presses the intercom button after it finishes its paperwork (`transfers.py`).

### Real-world use case

Real projects keep WebSocket code the same way: the connection bookkeeping in its own module (often called `ws_manager.py`, `connections.py` or `realtime.py`), the WebSocket routes in their own router file, and the places that *cause* updates (like transfers) only calling the manager.

### Technical deep dive — proven for real

**1. The folder after doc 09.** The tree, with what's new in doc 09:

```
fast_api/
    alembic.ini, alembic/           <- doc 05, unchanged
    transfer_audit.log              <- created at run time by audit.py (doc 08)
    app/
        __init__.py
        main.py                      <- changed: includes the ws router
        models.py                    <- doc 07, unchanged
        dependencies.py              <- doc 08, unchanged
        security.py                  <- doc 07, unchanged
        exceptions.py                <- doc 08, unchanged
        middleware.py                <- doc 08, unchanged
        audit.py                     <- doc 08, unchanged
        ws_manager.py                <- NEW: ConnectionManager + the shared manager
        domain/
            __init__.py
            account.py               <- doc 06, unchanged
        repositories/
            __init__.py
            base.py                  <- doc 06, unchanged
            sqlalchemy_repo.py       <- doc 06, unchanged
            in_memory.py             <- doc 06, unchanged
        services/
            __init__.py
            account_service.py       <- doc 06, unchanged
        routers/
            __init__.py
            accounts.py              <- doc 07, unchanged
            auth.py                  <- doc 07, unchanged
            transfers.py             <- changed: broadcasts the new balances after commit
            ws.py                    <- NEW: the WebSocket route
```

**2. Every new or changed file, in full, with line numbers.** The traces in sections [4](#4-the-routes-loop-the-function-is-the-connection) and [10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) point at these line numbers.

*`app/ws_manager.py`* (new):

```
 1  from fastapi import WebSocket
 2
 3
 4  class ConnectionManager:
 5      def __init__(self):
 6          self._watchers: dict[int, list[WebSocket]] = {}
 7
 8      async def connect(self, account_id: int, websocket: WebSocket) -> None:
 9          await websocket.accept()
10          self._watchers.setdefault(account_id, []).append(websocket)
11
12      def disconnect(self, account_id: int, websocket: WebSocket) -> None:
13          watchers = self._watchers.get(account_id, [])
14          if websocket in watchers:
15              watchers.remove(websocket)
16          if not watchers and account_id in self._watchers:
17              del self._watchers[account_id]
18
19      async def broadcast_balance_update(self, account_id: int, new_balance: float) -> None:
20          for websocket in self._watchers.get(account_id, []):
21              await websocket.send_json({"account_id": account_id, "balance": new_balance})
22
23
24  manager = ConnectionManager()
```

What each part does:

- Line 1 — `WebSocket` is FastAPI's class for one open WebSocket connection; it's only used here as a type.
- Line 6 `self._watchers` — the manager's memory: account id → list of open connections watching it.
- Lines 8–10 `connect` — finishes the handshake (`accept`, [section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)) and adds the connection to that account's list.
- Lines 12–17 `disconnect` — removes one connection, and the account's entry once its list is empty.
- Lines 19–21 `broadcast_balance_update` — sends `{"account_id": ..., "balance": ...}` to every connection watching that account.
- Line 24 `manager = ConnectionManager()` — the one object everyone imports ([section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)).

*`app/routers/ws.py`* (new):

```
 1  from fastapi import APIRouter, WebSocket, WebSocketDisconnect
 2
 3  from app.ws_manager import manager
 4
 5  router = APIRouter(tags=["websockets"])
 6
 7
 8  @router.websocket("/ws/accounts/{account_id}")
 9  async def watch_account_balance(websocket: WebSocket, account_id: int):
10      await manager.connect(account_id, websocket)
11      try:
12          while True:
13              await websocket.receive_text()
14      except WebSocketDisconnect:
15          manager.disconnect(account_id, websocket)
```

What each part does:

- Line 1 — `APIRouter` as usual; `WebSocket` and `WebSocketDisconnect` for WebSocket routes.
- Line 3 — imports the shared `manager`.
- Line 8 `@router.websocket(...)` — a WebSocket route instead of `@router.get`/`@router.post` ([section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)).
- Lines 10–15 — connect, loop until the client leaves, then disconnect ([section 4](#4-the-routes-loop-the-function-is-the-connection)).

*`app/routers/transfers.py`* (changed: lines 9 and 47–50 are new):

```
 1  from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
 2  from pydantic import BaseModel, Field, model_validator
 3  from sqlalchemy.ext.asyncio import AsyncSession
 4
 5  from app.audit import write_audit_log
 6  from app.dependencies import get_db, verify_api_key
 7  from app.exceptions import InsufficientFundsError
 8  from app.models import Account
 9  from app.ws_manager import manager
10
11  router = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])
12
13
14  class TransferRequest(BaseModel):
15      from_account_id: int
16      to_account_id: int
17      amount: float = Field(gt=0)
18
19      @model_validator(mode="after")
20      def accounts_must_differ(self):
21          if self.from_account_id == self.to_account_id:
22              raise ValueError("from_account_id and to_account_id must be different")
23          return self
24
25
26  @router.post("")
27  async def create_transfer(
28      transfer: TransferRequest,
29      background_tasks: BackgroundTasks,
30      db: AsyncSession = Depends(get_db),
31  ):
32      from_acc = await db.get(Account, transfer.from_account_id)
33      to_acc = await db.get(Account, transfer.to_account_id)
34      if from_acc is None or to_acc is None:
35          raise HTTPException(status_code=404, detail="One or both accounts not found")
36
37      if from_acc.balance < transfer.amount:
38          raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
39
40      from_acc.balance -= transfer.amount
41      to_acc.balance += transfer.amount
42      await db.commit()
43      background_tasks.add_task(
44          write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
45      )
46
47      # Cheap, no I/O to an external system - awaited directly, not deferred,
48      # because watchers should see the new balance as part of this same request.
49      await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
50      await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
51
52      return {"status": "ok", "transfer": transfer.model_dump()}
```

What each part does:

- Line 9 — imports the same shared `manager`.
- Line 42 — `await db.commit()`: the transfer is saved.
- Lines 49–50 — only then, push the new balance of each account to whoever is watching it ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).

*`app/main.py`* (changed: lines 6 and 13):

```
 1  from fastapi import FastAPI, Request
 2  from fastapi.responses import JSONResponse
 3
 4  from app.exceptions import InsufficientFundsError
 5  from app.middleware import RequestTimingMiddleware
 6  from app.routers import accounts, auth, transfers, ws
 7
 8  app = FastAPI()
 9  app.add_middleware(RequestTimingMiddleware)
10  app.include_router(auth.router)
11  app.include_router(accounts.router)
12  app.include_router(transfers.router)
13  app.include_router(ws.router)
14
15
16  @app.exception_handler(InsufficientFundsError)
17  async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
18      # This is the one place InsufficientFundsError ever gets turned into an
19      # actual HTTP response - wherever in the app it gets raised from, it
20      # always lands here, since FastAPI matches handlers by exception type,
21      # not by which route raised it.
22      return JSONResponse(
23          status_code=422,
24          content={
25              "error": "insufficient_funds",
26              "account_id": exc.account_id,
27              "requested": exc.requested,
28              "available": exc.available,
29          },
30      )
```

What each part does:

- Line 6 — imports `ws` next to the other router files.
- Line 13 `app.include_router(ws.router)` — plugs in the WebSocket route.

### Connecting back

- **The board at reception** is `ws_manager.py`; **the wall sockets** are `routers/ws.py`; **the transfer desk pressing the intercom button** is lines 49–50 of `transfers.py`.

---

## 2. What doc 09 is about: asking again and again, vs being told

### Simple version

**Every route before doc 09 works like a question and an answer.** The client asks (`GET /accounts/3`), the server answers (`{"balance": 65.0}`), and that conversation is over. If the client wants to know again later, it has to ask again. The server can never speak first.

That's a problem for "show me account 3's balance **live**". The client has two ways to keep the number fresh with normal routes:

- **Polling** — the program asks again and again on a timer: every second, `GET /accounts/3`, "has it changed? has it changed?". Most answers are "no change", and when it does change, the client only finds out at its next ask — up to a second late.
- **Refreshing** — the same thing done by a person: pressing the browser's reload button (or the page reloading itself every few seconds) to see if the number changed.

**A WebSocket fixes this.** The client opens **one connection and keeps it open**. Over that open connection the **server can send a message whenever it wants**, without being asked. So the page connects once to "watch account 3", and the moment a transfer changes account 3's balance, the server sends the new number down that connection. No asking again (no polling), no reload (no refreshing).

The doc's opening paragraphs, line by line:

- **"Every route built so far is request/response: the client asks, the server answers, the connection is done."** — the question-and-answer pattern above.
- **"the client opens one long-lived connection, and the server can push messages down it at any time"** — the WebSocket: one connection that stays open; "push" means the server sends without being asked.
- **"a client can connect and 'watch' one account's balance live … every connected watcher gets pushed the new number"** — the one feature doc 09 builds: anyone watching account 3 gets told its new balance the instant a transfer changes it.
- **"first a basic proof with `TestClient` … then … a genuinely running `uvicorn` server, two real separate WebSocket connections, and an ordinary HTTP client triggering the transfer"** — how it was tested: once with the in-process test client ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost) explains it), and once with a real server, two real watchers, and a separate program making the transfer, because doc 08 found that `TestClient` can hide how things behave on a real network.

**When to use a WebSocket, and when not** (the doc's "real-world use case" line):

- **Use one when the server finds out first and the client must hear about it right away**: a live balance, a chat (a new message from someone else), a stock price, a notification bell. The client can't know *when* to ask, so it's better for the server to tell it.
- **Don't use one when the client decides when it needs the data**: a report made once a day. The client simply asks for it with a normal `GET` when it wants it; nothing needs to be pushed.

### Real-life example

Waiting for a pizza:

- **Polling** is phoning the pizza shop every five minutes: "is it ready?" "No." "Is it ready?" "No." "Is it ready?" "Yes — it was ready three minutes ago."
- **Refreshing** is walking to the shop's window every five minutes to look.
- **A WebSocket** is the shop taking your number and texting you the moment it comes out of the oven. One setup, then you just wait.
- **A daily report** is like a newspaper: you pick it up when you want to read it. Nobody needs to text you about it.

### Real-world use case

Banking apps that show a balance changing instantly, WhatsApp-style chat, trading screens, live sports scores, Slack's "someone is typing…", and the notification bell on most websites all use WebSockets (or a similar push technique). Monthly statements, search results, and profile pages use normal request/response routes.

### Technical deep dive — proven for real

**1. Polling and a WebSocket, watching the same account at the same time.** The real app was started with `uvicorn app.main:app --port 8009`. This script runs three things together for 5 seconds: a polling client that asks `GET /accounts/3` every second, a WebSocket client that connects once and waits, and — at 2.5 seconds — someone else's transfer of 10 into account 3:

```python
# polling_vs_ws.py
import asyncio
import json
import time

import httpx
import websockets

BASE = "http://127.0.0.1:8009"
START = time.perf_counter()


def now():
    return time.perf_counter() - START


async def polling_client(results):
    '''
    polling: ask "what's the balance now?" every second, whether or not anything changed
    '''
    async with httpx.AsyncClient() as client:
        last = None
        while now() < 5.0:
            balance = (await client.get(f"{BASE}/accounts/3")).json()["balance"]
            note = "first look" if last is None else ("CHANGED" if balance != last else "no change")
            results.append(f"t={now():.2f}s  [polling]   GET /accounts/3 -> balance {balance}  ({note})")
            last = balance
            await asyncio.sleep(1.0)


async def websocket_client(results):
    '''
    websocket: connect once, then just wait for the server to send something
    '''
    async with websockets.connect("ws://127.0.0.1:8009/ws/accounts/3") as ws:
        results.append(f"t={now():.2f}s  [websocket] connected once, now waiting")
        message = json.loads(await ws.recv())
        results.append(f"t={now():.2f}s  [websocket] server pushed {message}")


async def make_transfer(results):
    await asyncio.sleep(2.5)
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{BASE}/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 10},
                              headers={"X-API-Key": "topsecret123"})
        results.append(f"t={now():.2f}s  [someone]   POST /transfers 1 -> 3, amount 10 -> {r.status_code}")


async def main():
    results = []
    await asyncio.gather(polling_client(results), websocket_client(results), make_transfer(results))
    print("\n".join(sorted(results, key=lambda line: float(line[2:line.index("s ")]))))
    polls = [line for line in results if "[polling]" in line]
    print(f"polling: {len(polls)} requests, {sum('no change' in p for p in polls)} of them found nothing new")
    print("websocket: 1 connection, 0 repeated requests")


asyncio.run(main())
```

What each part does:

- `polling_client` — **polling**: a loop that asks `GET /accounts/3` every second until 5 seconds have passed, noting whether the balance changed.
- `websocket_client` — **a WebSocket**: `websockets.connect(...)` opens one connection; `await ws.recv()` then just waits until the server sends something.
- `make_transfer` — after 2.5 seconds, a separate client sends `POST /transfers` (1 → 3, amount 10).
- `asyncio.gather(...)` — runs all three at the same time (doc 04).
- The end — prints everything in time order, and counts the polling requests.

Real output:

```
t=0.08s  [websocket] connected once, now waiting
t=0.12s  [polling]   GET /accounts/3 -> balance 65.0  (first look)
t=1.13s  [polling]   GET /accounts/3 -> balance 65.0  (no change)
t=2.14s  [polling]   GET /accounts/3 -> balance 65.0  (no change)
t=2.59s  [websocket] server pushed {'account_id': 3, 'balance': 75.0}
t=2.59s  [someone]   POST /transfers 1 -> 3, amount 10 -> 200
t=3.15s  [polling]   GET /accounts/3 -> balance 75.0  (CHANGED)
t=4.16s  [polling]   GET /accounts/3 -> balance 75.0  (no change)
polling: 5 requests, 3 of them found nothing new
websocket: 1 connection, 0 repeated requests
```

What it shows:

- **Polling** asked 5 times. Three answers were "no change" (wasted work for both sides), and it only saw the new balance at **3.15s** — about half a second after the transfer finished at 2.59s, because it had to wait for its next ask. With a 1-minute timer it could be up to a minute late.
- **The WebSocket** connected once at 0.08s, then sent nothing at all. The server pushed `{'account_id': 3, 'balance': 75.0}` at **2.59s** — the same moment the transfer finished.

![Polling vs a WebSocket on the wire: on the left, polling is a new HTTP conversation every second — GET /accounts/3 HTTP/1.1, then 200 OK {"balance": 65.0} no change, connection done, three times, and only the fourth answer shows 75.0, changed, up to a second late; on the right, a WebSocket is one handshake (GET /ws/accounts/3 with Upgrade: websocket, answered by 101 Switching Protocols), then silence, then a frame 81 1f {"account_id":3,"balance":75.0} pushed by the server the moment the transfer commits, a frame 81 8c with a mask and masked "hello server" sent by the client at any time, and a close frame 88 with opcode 8, all on the same TCP connection that stays open the whole time; in the real run, polling made 5 requests in 5 seconds and 3 found nothing new, while the WebSocket made 1 connection and got the push at the same moment the transfer finished](../diagrams/doc09_polling_vs_websocket_wire.png)

**How to read this diagram:**

- It has two halves. The **left half** is polling; the **right half** is a WebSocket. Both are watching account 3.
- In each half, the two grey boxes at the top are the two programs: **CLIENT** (your page) and **SERVER** (uvicorn + FastAPI). The thin vertical line under each box is that program's timeline: **time goes down the page**.
- Each horizontal **arrow is one message**. An arrow pointing right goes client → server; an arrow pointing left goes server → client. The text on the arrow is what's inside the message.
- **Left half:** read it in pairs. A black `GET` arrow (the question), a blue `200 OK` arrow (the answer), then "connection done": that's one whole HTTP conversation. It repeats four times. The first three answers say `65.0`, "no change" — wasted. Only the fourth says `75.0`, CHANGED, and it arrived late because it had to wait for its turn to ask.
- **Right half:** everything sits inside one purple box, which means **one TCP connection that stays open** (the note at the bottom of the box says so). First the handshake pair: `GET ... Upgrade: websocket` and `101 Switching Protocols`. Then a gap labelled "silence" — nobody sends anything, and that costs nothing. Then the purple arrow pointing **left**: the server sends a frame on its own, without being asked, the moment the transfer commits. Then a black arrow pointing **right**: the client can also send a frame whenever it likes. Last, the close frame.
- The one-line summary at the bottom is the real result of the script above.

### Connecting back

- **Phoning the pizza shop** is the five `[polling]` lines — three "no change", and the news arrived late. **Being texted** is the single `[websocket] server pushed ...` line, at the same moment as the transfer.
- [Section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames) shows what's actually travelling on the wire in both cases.

---

## 3. On the wire: an HTTP request, the handshake, and WebSocket frames

### Simple version

**A TCP connection** is the "phone line" between two programs. Before any HTTP is sent, the client dials the server's address and port (here `127.0.0.1:8009`); once connected, both sides can send bytes to each other over that line until one of them hangs up. Everything else — HTTP, WebSockets — is just *what is said* on that line.

**What an HTTP request looks like.** It's plain text: a first line (method, path, version), some header lines (`Name: value`), an empty line, and an optional body. For example:

```
GET /accounts/3 HTTP/1.1
Host: 127.0.0.1:8009
Connection: close

```

**What an HTTP response looks like.** Also plain text: a status line (`HTTP/1.1 200 OK`), header lines, an empty line, then the body (`{"id":3,...}`). That's one question, one answer.

**The handshake** is how a WebSocket starts: it begins *as a normal HTTP request*, with a few special headers that say "I'd like to switch this connection to the WebSocket language":

- `Upgrade: websocket` and `Connection: Upgrade` — "please switch protocols".
- `Sec-WebSocket-Key: <random text>` — a random value from the client.
- `Sec-WebSocket-Version: 13` — which version of WebSockets.

If the server agrees, it answers with a special status, **`101 Switching Protocols`**, and `Sec-WebSocket-Accept: <a value computed from the client's key>`, which proves the server really understood this handshake. The handshake is between **the client** (a browser page, the `websockets` library, `TestClient`) and **the server** (uvicorn + FastAPI); in your code, `await websocket.accept()` is the line that sends the `101`.

**After the `101`, the conversation stops being HTTP.** No more request lines, no more status lines. The *same* TCP connection stays open, and both sides now send **frames**: small binary packets. Each frame starts with 2 bytes describing it — "this is a complete text message, and it's 31 bytes long" — followed by the message itself. Either side can send a frame at any time:

- **One-way (request/response):** only the client can start; each request gets exactly one response; then it's over.
- **Two-way (WebSocket):** the server can send frames without being asked (the balance push), and the client can send frames too (a chat message), in any order, for as long as the connection is open.

### Real-life example

A phone call to a hotel:

- **The TCP connection** is the call itself — the line is open once someone picks up.
- **An HTTP request/response** is asking the receptionist one question, getting one answer, and both hanging up.
- **The handshake** is: "Hello, could you put me through to room service and keep the line open?" — "Connecting you now" (the `101`).
- **Frames** are what happens after: either side can speak whenever they have something to say, on the same call, until someone hangs up (a close frame).

### Real-world use case

When a WebSocket doesn't work at work, this is exactly what you look at. The browser's developer tools (Network tab → "WS") show the handshake request, the `101` response, and every frame sent and received. Proxies and load balancers have to be set up to allow the `Upgrade` — a very common reason a WebSocket works on a laptop and fails on a server is a proxy that answers the handshake with a normal response instead of `101`.

### Technical deep dive — proven for real

**1. Talking to the server by hand, byte by byte.** This script uses Python's plain `socket` module — no HTTP library, no WebSocket library — so you see exactly what travels on the connection. It sends one normal HTTP request, then does a WebSocket handshake by hand, then reads a frame the server pushes, then sends a frame of its own:

```python
# raw_wire.py
import base64
import hashlib
import json
import os
import socket
import urllib.request

HOST, PORT = "127.0.0.1", 8009


def show(title, raw: bytes):
    print(f"--- {title} ({len(raw)} bytes) ---")
    print(raw.decode(errors="replace").replace("\r\n", "\\r\\n\n").rstrip())


print("=============== A. a normal HTTP request and response ===============")
sock = socket.create_connection((HOST, PORT))
print("TCP connection opened: our side", sock.getsockname(), "-> server", sock.getpeername())
request = b"GET /accounts/3 HTTP/1.1\r\nHost: 127.0.0.1:8009\r\nConnection: close\r\n\r\n"
sock.sendall(request)
show("what we sent", request)
response = b""
while chunk := sock.recv(4096):
    response += chunk
show("what came back", response)
print("server closed the connection after one answer:", sock.recv(1) == b"")
sock.close()

print()
print("=============== B. the WebSocket handshake, by hand ===============")
sock = socket.create_connection((HOST, PORT))
print("TCP connection opened: our side", sock.getsockname(), "-> server", sock.getpeername())
key = base64.b64encode(os.urandom(16)).decode()
handshake = (
    "GET /ws/accounts/3 HTTP/1.1\r\n"
    "Host: 127.0.0.1:8009\r\n"
    "Upgrade: websocket\r\n"
    "Connection: Upgrade\r\n"
    f"Sec-WebSocket-Key: {key}\r\n"
    "Sec-WebSocket-Version: 13\r\n\r\n"
).encode()
sock.sendall(handshake)
show("what we sent", handshake)
reply = b""
while b"\r\n\r\n" not in reply:
    reply += sock.recv(1)
show("what came back", reply)
expected = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
print("Sec-WebSocket-Accept we expect:", expected, "| matches the server's:", expected.encode() in reply)

print()
print("=============== C. a frame pushed by the server, on the same connection ===============")
body = json.dumps({"from_account_id": 1, "to_account_id": 3, "amount": 5}).encode()
req = urllib.request.Request(f"http://{HOST}:{PORT}/transfers", data=body, method="POST",
                             headers={"Content-Type": "application/json", "X-API-Key": "topsecret123"})
print("a separate HTTP client sends a transfer:", urllib.request.urlopen(req).status)
header = sock.recv(2)
length = header[1] & 0x7F
payload = sock.recv(length)
frame = header + payload
print("still the same TCP connection: our side", sock.getsockname())
print("raw frame bytes (hex):", frame.hex(" "))
print(f"byte 1 = {header[0]:#04x} = {header[0]:08b}: FIN={header[0] >> 7} (complete message), opcode={header[0] & 0x0F} (1 = text)")
print(f"byte 2 = {header[1]:#04x} = {header[1]:08b}: MASK={header[1] >> 7} (server frames aren't masked), length={length}")
print("the remaining", length, "bytes are the message:", payload.decode())

print()
print("=============== D. a frame sent by the client, on the same connection ===============")
text = "hello server".encode()
mask = os.urandom(4)
masked = bytes(b ^ mask[i % 4] for i, b in enumerate(text))
client_frame = bytes([0x81, 0x80 | len(text)]) + mask + masked
sock.sendall(client_frame)
print("client frame (hex):", client_frame.hex(" "))
print(f"byte 1 = 0x81: FIN=1, opcode=1 (text); byte 2 = {0x80 | len(text):#04x}: MASK=1, length={len(text)}; then 4 mask bytes, then the masked text")
close_frame = bytes([0x88, 0x82]) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate((1000).to_bytes(2, "big")))
sock.sendall(close_frame)
answer = sock.recv(16)
print("we send a close frame (opcode 8, code 1000); the server answers:", answer.hex(" "), f"(opcode={answer[0] & 0x0F} = close)")
sock.close()
```

What each part does:

- `socket.create_connection((HOST, PORT))` — opens a TCP connection (dials the phone line). `getsockname()` shows our side's port, `getpeername()` the server's.
- Part A — sends a hand-written HTTP request, reads everything until the server hangs up, and shows it. `\r\n` is how each line ends in HTTP.
- Part B — a new TCP connection; sends the handshake with a random `Sec-WebSocket-Key`, reads the reply, and checks the `Sec-WebSocket-Accept` by computing it ourselves: SHA-1 of the key plus a fixed text from the WebSocket standard (`258EAFA5-...`), in base64.
- Part C — a separate HTTP client makes a transfer into account 3; then we read raw bytes from the *same* socket as Part B: 2 header bytes, then the message.
- Part D — builds a client frame by hand (`0x81` = complete text message; client frames must be "masked" with 4 random bytes), sends it, then sends a close frame (opcode 8) and reads the server's close frame.

Real output (with the server from [section 2](#2-what-doc-09-is-about-asking-again-and-again-vs-being-told) running):

```
=============== A. a normal HTTP request and response ===============
TCP connection opened: our side ('127.0.0.1', 46898) -> server ('127.0.0.1', 8009)
--- what we sent (69 bytes) ---
GET /accounts/3 HTTP/1.1\r\n
Host: 127.0.0.1:8009\r\n
Connection: close\r\n
\r\n
--- what came back (272 bytes) ---
HTTP/1.1 200 OK\r\n
date: Thu, 10 Dec 2026 18:12:09 GMT\r\n
server: uvicorn\r\n
content-length: 50\r\n
content-type: application/json\r\n
x-request-id: 49975bb9-a03b-4dad-8bd1-5b99e9cdf311\r\n
x-process-time-ms: 37.28\r\n
Connection: close\r\n
\r\n
{"id":3,"holder":"Still Valid Val","balance":65.0}
server closed the connection after one answer: True

=============== B. the WebSocket handshake, by hand ===============
TCP connection opened: our side ('127.0.0.1', 46908) -> server ('127.0.0.1', 8009)
--- what we sent (166 bytes) ---
GET /ws/accounts/3 HTTP/1.1\r\n
Host: 127.0.0.1:8009\r\n
Upgrade: websocket\r\n
Connection: Upgrade\r\n
Sec-WebSocket-Key: ZOLqvW4wZ/Yxe8CPKKA8rQ==\r\n
Sec-WebSocket-Version: 13\r\n
\r\n
--- what came back (183 bytes) ---
HTTP/1.1 101 Switching Protocols\r\n
Upgrade: websocket\r\n
Connection: Upgrade\r\n
Sec-WebSocket-Accept: yCZq1x6ES7IZUJntr7yZibpfr/E=\r\n
date: Thu, 10 Dec 2026 18:12:09 GMT\r\n
server: uvicorn\r\n
\r\n
Sec-WebSocket-Accept we expect: yCZq1x6ES7IZUJntr7yZibpfr/E= | matches the server's: True

=============== C. a frame pushed by the server, on the same connection ===============
a separate HTTP client sends a transfer: 200
still the same TCP connection: our side ('127.0.0.1', 46908)
raw frame bytes (hex): 81 1f 7b 22 61 63 63 6f 75 6e 74 5f 69 64 22 3a 33 2c 22 62 61 6c 61 6e 63 65 22 3a 37 30 2e 30 7d
byte 1 = 0x81 = 10000001: FIN=1 (complete message), opcode=1 (1 = text)
byte 2 = 0x1f = 00011111: MASK=0 (server frames aren't masked), length=31
the remaining 31 bytes are the message: {"account_id":3,"balance":70.0}

=============== D. a frame sent by the client, on the same connection ===============
client frame (hex): 81 8c 59 f5 a3 1e 31 90 cf 72 36 d5 d0 7b 2b 83 c6 6c
byte 1 = 0x81: FIN=1, opcode=1 (text); byte 2 = 0x8c: MASK=1, length=12; then 4 mask bytes, then the masked text
we send a close frame (opcode 8, code 1000); the server answers: 88 02 03 e8 (opcode=8 = close)
```

What it shows:

- **Part A — HTTP:** what we sent is four text lines; what came back is a status line, headers (including doc 08's `x-request-id` and `x-process-time-ms`), an empty line, and the JSON body. Then the server closed the connection: one question, one answer.
- **Part B — the handshake:** the request is a normal `GET` with the `Upgrade` headers. The reply is `HTTP/1.1 101 Switching Protocols`, and its `Sec-WebSocket-Accept` matches what we computed from our own key — so the server really did answer *this* handshake. After this, no more HTTP lines are sent on this connection.
- **Part C — a pushed frame:** the bytes `81 1f` then 31 bytes of text. `0x81` = `10000001`: the first bit (FIN = 1) means "this frame is a complete message", and the last four bits (opcode = 1) mean "text". `0x1f` = 31 = the message length. The 31 bytes are `{"account_id":3,"balance":70.0}`. Our port is still the same as in Part B: **the same TCP connection** carried the handshake and then this frame.
- **Part D — a client frame and closing:** the client's frame starts `81 8c`: complete text message, MASK bit set, 12 bytes long, then 4 mask bytes and the masked text. Our close frame got the server's close frame back, `88 02 03 e8`: opcode 8 = close, with the code `03 e8` = 1000 = "normal close".

**2. The pushed frame from Part C, drawn byte by byte.**

![One real WebSocket frame, byte by byte: the frame from Part C is 81 1f followed by {"account_id":3,"balance":70.0}; byte 1 = 0x81 = 1 000 0001, split into FIN (1: this frame is a complete message), three RSV bits (000) and the opcode (0001 = 1 = text; 2 = binary, 8 = close, 9 = ping, 10 = pong); byte 2 = 0x1f = 0 0011111, split into MASK (0: not masked, because server-to-client frames are never masked while client-to-server frames always are) and the length (31 bytes); bytes 3 to 33 are the message itself, the 31 bytes of plain UTF-8 JSON that send_json() wrote and that the browser's onmessage or receive_json turns back into an object; a whole HTTP response needs a status line and headers, this frame needs just 2 bytes before the message](../diagrams/doc09_frame_anatomy.png)

**How to read this diagram:**

- The title shows the exact bytes Part C received: `81 1f` and then the JSON text. The three coloured boxes cut those bytes into their three pieces, **left to right in the order they travel**.
- **Blue box — byte 1.** The big text `1 000 0001` is the byte `0x81` written as 8 bits. The small grey words under it say which bits are which: the first bit is **FIN**, the next three are **RSV** (reserved, always 0 here), the last four are the **opcode**. The blue note underneath explains the values: FIN = 1 means "this is a complete message", opcode = 1 means "text".
- **Green box — byte 2.** `0 0011111` is `0x1f`. The first bit is **MASK** (0 = not masked), and the other seven bits are the **length**: `0011111` = 31. The green note explains why it's 0 here: frames from the server are never masked; frames from the client (like Part D's `81 8c`) always are.
- **Purple box — bytes 3 to 33.** The message itself: exactly the 31 bytes byte 2 announced. This is what `send_json` wrote, and what the browser or `receive_json` turns back into a dict.
- The sentence at the bottom is the point of the picture: an HTTP response needs a status line and headers every time; a frame needs only these 2 bytes in front of the message.

### Connecting back

- **The phone line** is the TCP connection whose port stayed the same from Part B to Part C. **"One question, one answer, hang up"** is Part A. **"Put me through and keep the line open"** is Part B's `101`. **Speaking whenever there's something to say** is Part C (the server spoke first) and Part D (the client spoke).
- `await websocket.accept()` in `ws_manager.py` ([section 1](#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)) is the line that sends Part B's `101` reply.

---

## 4. The route's loop: the function *is* the connection

### Simple version

A normal route runs, returns a value, and it's finished — the response is built from what it returned. The WebSocket route is different: **it keeps running for as long as the connection is open**. Its job isn't to produce one answer; it's to keep the connection alive and notice when it ends.

The "loop" is this, in `routers/ws.py`:

```python
while True:
    await websocket.receive_text()
```

- `while True:` — repeat forever.
- `await websocket.receive_text()` — wait until the client sends a text message. While waiting, the route is paused (it costs nothing; doc 04's event loop serves other requests meanwhile).
- When a message arrives, the loop goes round and waits again. This demo doesn't use the messages.
- When the client **closes** the connection, `receive_text()` doesn't return a message — it raises `WebSocketDisconnect`. That jumps out of the loop into `except WebSocketDisconnect:`, which removes the connection from the manager. Then the function ends, and that's the end of the connection's life on the server.

So yes — the loop is where the two-way messaging is *received*. The pushes in the other direction (server → client) don't go through this loop at all: they're sent by `manager.broadcast_balance_update(...)` from the transfer route ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).

"No `response_model`, no single return value, no request finishing when the function returns" means: there's nothing to turn into JSON at the end, because the useful messages are sent *during* the connection, not returned at the end.

### Real-life example

A night guard's shift. A normal route is a courier: arrive, hand over one parcel, leave. The WebSocket route is a guard who arrives, signs in on the board (connect), then sits at the desk waiting for anything to happen (the loop), and only signs out and leaves when the building closes (disconnect). The guard's whole shift *is* the time the building is open.

### Real-world use case

In a chat app, this loop is where incoming messages are handled: each `receive_text()` gives the next message a user typed, and the server forwards it to the other people in the chat. In a live dashboard like this one, the loop is mostly there to notice when the user closes the page, so the server stops trying to send to them.

### Technical deep dive — proven for real

**1. One connection's whole life, line by line.** The tracing script from [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced), adapted for a WebSocket (`ws_trace.py`). A client opens `/ws/accounts/3`, sends two text messages, then closes:

```python
# ws_trace.py
import logging
import sys
import time

from fastapi.testclient import TestClient

import trace_route as t
from app.main import app

mon = sys.monitoring


def start():
    mon.use_tool_id(t.TOOL, "ws-trace")
    for event, fn in ((mon.events.PY_START, t.on_start), (mon.events.LINE, t.on_line), (mon.events.PY_RETURN, t.on_return),
                      (mon.events.PY_YIELD, t.on_yield), (mon.events.RAISE, t.on_raise), (mon.events.PY_UNWIND, t.on_unwind)):
        mon.register_callback(t.TOOL, event, fn)
    mon.set_events(t.TOOL, mon.events.PY_START | mon.events.LINE | mon.events.PY_RETURN | mon.events.PY_YIELD | mon.events.RAISE | mon.events.PY_UNWIND)


def stop():
    mon.set_events(t.TOOL, 0)
    mon.free_tool_id(t.TOOL)


mode = sys.argv[1]
sql = logging.getLogger("sqlalchemy.engine.Engine")
sql.propagate = False
with TestClient(app) as client:
    client.get("/accounts/1")
    sql.setLevel(logging.INFO)
    sql.addHandler(t.SqlToTrace())
    if mode == "lifecycle":
        start()
        print("  0. CLIENT opens a WebSocket to /ws/accounts/3")
        with client.websocket_connect("/ws/accounts/3") as ws:
            print("  -- CLIENT sends the text 'hello'")
            ws.send_text("hello")
            print("  -- CLIENT sends the text 'still here'")
            ws.send_text("still here")
            print("  -- CLIENT closes the connection")
        time.sleep(0.5)
        stop()
    else:
        with client.websocket_connect("/ws/accounts/3") as ws:
            start()
            print("  0. a watcher is already connected to /ws/accounts/3; CLIENT sends POST /transfers 1 -> 3, amount 15")
            r = client.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 15},
                            headers={"X-API-Key": "topsecret123"})
            stop()
            print(f"  => HTTP CLIENT receives {r.status_code} {r.json()}")
            print(f"  => WATCHER receives {ws.receive_json()}")
```

What each part does:

- `start()` / `stop()` — switch the line-by-line tracing on and off (the same callbacks as `trace_route.py`, imported as `t`).
- `client.websocket_connect("/ws/accounts/3")` — opens the WebSocket, in-process ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)).
- `ws.send_text("hello")`, `ws.send_text("still here")` — the client sends two messages.
- Leaving the `with` block — closes the connection.
- The `transfer` mode — used in [section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit).

Real output (`python ws_trace.py lifecycle`):

```
  0. CLIENT opens a WebSocket to /ws/accounts/3
  1. CALL   watch_account_balance(websocket=<WebSocket object>, account_id=3)   [app/routers/ws.py:8]
  2.     line 10  await manager.connect(account_id, websocket)
  3.     CALL   ConnectionManager.connect(account_id=3, websocket=<WebSocket object>)   [app/ws_manager.py:8]
  4.         line 9   await websocket.accept()
  5.         line 10  self._watchers.setdefault(account_id, []).append(websocket)
  6.     RETURN ConnectionManager.connect -> None
  7.     line 11  try:
  8.     line 12  while True:
  9.     line 13  await websocket.receive_text()
  -- CLIENT sends the text 'hello'
 10.     line 12  while True:
  -- CLIENT sends the text 'still here'
 11.     line 13  await websocket.receive_text()
 12.     line 12  while True:
 13.     line 13  await websocket.receive_text()
  -- CLIENT closes the connection
 14.     RAISE  WebSocketDisconnect: (1000, None)
 15.     line 14  except WebSocketDisconnect:
 16.     line 15  manager.disconnect(account_id, websocket)
 17.     CALL   ConnectionManager.disconnect(account_id=3, websocket=<WebSocket object>)   [app/ws_manager.py:12]
 18.         line 13  watchers = self._watchers.get(account_id, [])
 19.         line 14  if websocket in watchers:
 20.         line 15  watchers.remove(websocket)
 21.         line 16  if not watchers and account_id in self._watchers:
 22.         line 17  del self._watchers[account_id]
 23.     RETURN ConnectionManager.disconnect -> None
 24. RETURN watch_account_balance -> None
```

Reading it (line numbers from [section 1](#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)):

- **Steps 1–6** — the client opened the connection, so FastAPI started `watch_account_balance(account_id=3)`. Line 10 calls `manager.connect`: `accept()` (the `101` from [section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)) and add to `_watchers`.
- **Steps 7–9** — enter the loop and wait at line 13 `receive_text()`. The function is now paused, not finished.
- **Steps 10–11** — the client sent `'hello'`: `receive_text()` returned it, and the loop went round (line 12) and waited again.
- **Steps 12–13** — the same for `'still here'`.
- **Step 14** — the client closed: `receive_text()` raised `WebSocketDisconnect: (1000, None)` — 1000 is the "normal close" code from [section 3](#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames).
- **Steps 15–23** — `except WebSocketDisconnect:` (line 14) calls `manager.disconnect`: remove this connection (line 15 of `ws_manager.py`), and since account 3 has no watchers left, delete its entry (line 17).
- **Step 24** — only now does `watch_account_balance` return. Its whole run, steps 1–24, was the connection's lifetime.

**2. The same run, drawn as a timeline next to a normal route.**

![A normal route lives for one answer; the WebSocket route lives as long as the connection: the top row, a normal route GET /accounts/3, is two short boxes, run and return JSON, and then it's done, the function is over and the response is sent; the bottom row, the WebSocket route watch_account_balance, is a long chain of boxes from left to right: connect (accept, add), wait at receive_text, 'hello' arrives, wait at receive_text, 'still here' arrives, wait at receive_text, and finally client closes: WebSocketDisconnect, disconnect, return; a double-headed arrow under the whole chain says the function is still running for this whole stretch, which is the connection's lifetime; a note says that meanwhile, pushes to this client are sent by the transfer route through the manager, not by this loop; the steps are the real trace in this section: steps 1-6 connect, 7-13 the loop, 14-24 disconnect](../diagrams/doc09_route_lifetime.png)

**How to read this diagram:**

- **Time goes left to right.** Each row is one route function, from the moment FastAPI starts it to the moment it returns.
- **Top row (green) — a normal route.** Two short boxes: it runs, it returns JSON, and the grey note says it's done. The function's life is a few milliseconds.
- **Bottom row — the WebSocket route.** Read the boxes left to right; they are the trace above, in order:
    - blue `connect` = steps 1–6;
    - grey `wait at receive_text` boxes = the function paused, waiting (steps 7–9, and again after each message);
    - yellow boxes = a message from the client arrived (`'hello'` at steps 10–11, `'still here'` at steps 12–13);
    - red box at the end = the client closed, `WebSocketDisconnect` was raised, `disconnect` ran, and the function returned (steps 14–24).
- **The blue double-headed arrow** under the bottom row spans the whole chain: the function is still running for all of it. That stretch *is* the connection's lifetime.
- **The purple note** is a warning: the pushes the client receives don't appear in this row at all. They are sent by a different function (the transfer route), through the manager — [section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) traces that.

### Connecting back

- **The guard signing in** is steps 1–6; **sitting at the desk** is steps 7–13; **the building closing and signing out** is steps 14–24.
- The pushes the watcher receives don't come through this loop; [section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit) traces where they do come from.

---

*Continued in part 2, `09 fastapi websockets_2.md`: watchers and the manager ([section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)), why there is one shared manager ([section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), and who calls the WebSocket route ([section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)).*
