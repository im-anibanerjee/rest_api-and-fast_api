# 09 — WebSockets, part 2 of 4: watchers, the shared manager, and who calls the route (FastAPI)

This is part 2 of doc 09, which has four parts. This part covers watchers and the manager ([section 5](#5-watchers-connections-and-the-manager)), why there is one shared manager ([section 6](#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), and who calls the WebSocket route ([section 7](#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)). The section numbers carry on from the earlier parts. **Part 1**, `09 fastapi websockets_1.md`: what doc 09 adds and the folder after it ([section 1](09%20fastapi%20websockets_1.md#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)), polling vs being told ([section 2](09%20fastapi%20websockets_1.md#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)), what travels on the wire — TCP, HTTP, the handshake and frames ([section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)), and the route's loop ([section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)). **Part 3**, `09 fastapi websockets_3.md`: reading the test ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)), `WebSocketDisconnect` vs `ExpiredSignatureError` ([section 9](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror)), and commit-then-broadcast ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)). **Part 4**, `09 fastapi websockets_4.md`: the doc's original sections, now numbered 11–15, and the interview and practice questions for the whole of doc 09.

Everything below was run for real, with FastAPI `0.165.0`, uvicorn `0.54.0` and the `websockets` library, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 5. Watchers, connections and the manager

### Simple version

**Are WebSockets "watchers"?** In this app, yes — each open WebSocket connection to `/ws/accounts/3` is someone *watching* account 3. (In general, a WebSocket is just a two-way connection; "watching" is what this app uses it for.) They don't watch "the code running"; they watch **an account**, and get told when its balance changes.

**Can one account have many watchers?** Yes. Your phone and your laptop can both watch account 3 at the same time; each is its own connection, and each gets every update. And one transfer can update two accounts, so the watchers of both get told (piece 1 proves both).

**"Connections" and "watchers" mean the same thing here.** `disconnect(...)` removes one *connection* (one watcher) from an account's list; `broadcast_balance_update(...)` sends to every *connection* (every watcher) in that account's list.

**Your understanding of the manager, checked — it's right:**

- Right: `ws_manager.py` is built first, with the `ConnectionManager` class and one shared `manager` object made from it.
- Right: the class's methods are its "tasks": `connect` (accept a new watcher and add it), `disconnect` (remove one), `broadcast_balance_update` (send to all watchers of one account).
- Right: the WebSocket route uses `manager.connect(...)` when someone starts watching and `manager.disconnect(...)` when they leave.
- One addition: the transfer route uses the **same** `manager` for the third task, `broadcast_balance_update(...)`. The manager is the only thing the two routes share ([section 7](#7-who-calls-the-websocket-route-and-why-its-a-route-at-all) shows why that's all they need).

### Real-life example

A WhatsApp group for each account. `_watchers` is the list of groups and who's in each: "account 3's group: your phone, your laptop; account 1's group: the teller". `connect` adds someone to a group, `disconnect` removes them (and deletes the group when it's empty), and `broadcast_balance_update` posts one message to one group — everyone in that group gets it, nobody else does.

### Real-world use case

The same manager pattern is behind chat rooms (room id → connections in that room), live documents (document id → people editing it), and order tracking (order id → the customer's open pages). Sending to "everyone in one group" is usually called a *broadcast* or *fan-out*.

### Technical deep dive — proven for real

**1. Three watchers, two accounts, one transfer.** "phone" and "laptop" watch account 3; "teller" watches account 1. The script prints the manager's memory at each stage:

```python
# many_watchers.py
import time

from fastapi.testclient import TestClient

from app.main import app
from app.ws_manager import manager


def watchers():
    '''
    shows the manager's memory: account id -> how many open connections watch it
    '''
    return {account: f"{len(conns)} connection(s)" for account, conns in manager._watchers.items()}


key = {"X-API-Key": "topsecret123"}
with TestClient(app) as client:
    print("0. nobody watching yet:", watchers())
    with client.websocket_connect("/ws/accounts/3") as phone, \
         client.websocket_connect("/ws/accounts/3") as laptop, \
         client.websocket_connect("/ws/accounts/1") as teller:
        print("1. phone and laptop watch account 3, teller watches account 1:", watchers())

        client.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 5}, headers=key)
        print("2. after one transfer 1 -> 3:")
        print("   phone  got:", phone.receive_json())
        print("   laptop got:", laptop.receive_json())
        print("   teller got:", teller.receive_json())

        laptop.close()
        time.sleep(0.3)
        print("3. laptop closed:", watchers())
    time.sleep(0.3)
    print("4. everyone closed:", watchers())
```

What each part does:

- `watchers()` — reads `manager._watchers` and shows how many open connections each account has.
- Three `client.websocket_connect(...)` — three separate connections, opened together.
- `client.post("/transfers", ...)` — one transfer, 1 → 3, amount 5.
- `phone.receive_json()` and friends — what each watcher was sent.
- `laptop.close()` — one watcher leaves; then everyone leaves at the end of the `with`.

Real output:

```
0. nobody watching yet: {}
1. phone and laptop watch account 3, teller watches account 1: {3: '2 connection(s)', 1: '1 connection(s)'}
2. after one transfer 1 -> 3:
   phone  got: {'account_id': 3, 'balance': 70.0}
   laptop got: {'account_id': 3, 'balance': 70.0}
   teller got: {'account_id': 1, 'balance': 4995.0}
3. laptop closed: {3: '1 connection(s)', 1: '1 connection(s)'}
4. everyone closed: {}
```

What it shows:

- Step 1 — account 3 has **2** connections, account 1 has **1**: several watchers per account work.
- Step 2 — one transfer reached all three: phone and laptop both got account 3's new balance; the teller got account 1's.
- Step 3 — when the laptop left, account 3 went down to 1 connection.
- Step 4 — when everyone left, the dict is empty again, because `disconnect` deletes an account's entry once nobody watches it.

**2. Step 1 and step 2 of that run, drawn.**

![manager._watchers, one list of open connections per account, from the real run in this section: on the left, the _watchers dict, whose key is the account_id and whose value is a list of open WebSocket connections, holds 3 -> [phone, laptop] and 1 -> [teller]; in the middle, TRANSFER 1 -> 3 calls broadcast(1, 4995.0) and broadcast(3, 70.0); arrows go from the transfer to three boxes on the right: phone (account 3) receives {account_id: 3, balance: 70.0}, laptop (account 3) receives {account_id: 3, balance: 70.0}, and teller (account 1) receives {account_id: 1, balance: 4995.0}; a note says connect() adds to a list and disconnect() removes from it, deleting the key when it's empty; the bottom line says one account can have many watchers, one transfer can reach the watchers of two accounts, and nobody else gets anything](../diagrams/doc09_watchers_manager.png)

**How to read this diagram:**

- **Left (purple box) — the manager's memory**, `_watchers`, exactly as it was at step 1 of the output. Read each line as "account → who is watching it": account 3 is watched by the phone and the laptop; account 1 by the teller. The small grey words remind you which part is the dict's key (the account id) and which is the value (a list of open connections).
- **Middle (green box) — the transfer** from step 2. After its commit, it calls `broadcast` twice: once for account 1, once for account 3, each with that account's new balance.
- **Right (grey boxes) — the three watchers.** Each purple arrow is one `send_json`. Under each watcher's name is the exact message it received in step 2: the two account-3 watchers got `70.0`, the account-1 watcher got `4995.0`.
- **Follow one arrow at a time:** the manager looks up the account in the left box, and sends to every connection in that account's list — and only to those. Nobody watching account 2 would get anything.
- The note under the transfer box is how the left box changes over time: `connect` adds a connection to a list, `disconnect` removes it (steps 3 and 4 of the output).

### Connecting back

- **The WhatsApp groups** are `_watchers` in steps 1, 3 and 4; **posting to one group** is step 2.
- **Connections = watchers**: each `websocket_connect` in piece 1 added exactly one entry to a list.

---

## 6. Why one shared manager: a recap of doc 06's lesson

### Simple version

**The lesson from doc 06 ([section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides)), in plain words.** In doc 06, a test swapped the real database for an in-memory one (a Python dict) using this line:

```python
app.dependency_overrides[get_account_repository] = lambda: InMemoryAccountRepository()
```

FastAPI calls that lambda **once per request**. So every request built a **brand-new, empty** repository. The `POST` request saved an account into *its* new dict; the next `GET` request got a *different*, empty dict, and answered `404 — Account 1 not found`. The data wasn't lost — it was in a dict nobody looked at again. The fix was to make the repository **once**, and hand out **that same one** every time:

```python
shared_repo = InMemoryAccountRepository()
app.dependency_overrides[get_account_repository] = lambda: shared_repo
```

**The same lesson, for the manager.** The WebSocket route writes "who is watching" into the manager; the transfer route reads it. That only works if they use **the very same manager object**. That's why `ws_manager.py` ends with one line, `manager = ConnectionManager()`, and both `routers/ws.py` and `routers/transfers.py` *import* that object instead of making their own. Python runs `ws_manager.py` once, so every `from app.ws_manager import manager` gets the same object.

If the transfer route made its own `ConnectionManager()`, its `_watchers` would be empty — it would broadcast to nobody, with no error (piece 1 proves it).

### Real-life example

Two receptionists, each with their own visitor book. Guests sign in at receptionist A's book. When a parcel arrives, receptionist B checks *her own* book — empty — and says "nobody here to deliver to". Nothing is broken; they're just not looking at the same book. One shared book fixes it.

### Real-world use case

This exact bug — "two copies of something that must be shared" — is very common: a cache created per request instead of once, a database connection pool created per request, a test that builds a new fake repository per request (doc 06). The rule: anything that must *remember* across requests is created once and shared. (And across several server processes, even one shared object isn't enough — the manager's honest limit, noted in [section 12](09%20fastapi%20websockets_4.md#12-a-connection-manager-whos-watching-which-account).)

### Technical deep dive — proven for real

**1. One manager vs two managers.** A copy of the app where `transfers.py` is given its **own** `ConnectionManager()`, while the WebSocket route still uses the original:

```python
# two_managers_app.py
from app.main import app
from app.routers import transfers, ws
from app.ws_manager import ConnectionManager

'''
the bug on purpose: transfers.py gets its own, separate manager
the websocket route still registers watchers in the original one
'''
transfers.manager = ConnectionManager()
print("ws route's manager id :", id(ws.manager), flush=True)
print("transfers' manager id :", id(transfers.manager), flush=True)
app = app
```

and a client that watches account 3, makes one transfer into account 3, and waits up to 2 seconds for a push:

```python
# watch_once.py
import asyncio
import json
import sys

import httpx
import websockets

PORT = sys.argv[1]


async def main():
    '''
    one watcher on account 3, then one transfer into account 3, then wait up to 2 seconds for a push
    '''
    async with websockets.connect(f"ws://127.0.0.1:{PORT}/ws/accounts/3") as ws:
        async with httpx.AsyncClient() as client:
            r = await client.post(f"http://127.0.0.1:{PORT}/transfers",
                                  json={"from_account_id": 1, "to_account_id": 3, "amount": 5},
                                  headers={"X-API-Key": "topsecret123"})
            print("   transfer:", r.status_code, r.text)
        try:
            print("   watcher received:", json.loads(await asyncio.wait_for(ws.recv(), timeout=2)))
        except TimeoutError:
            print("   watcher received: nothing in 2 seconds")


asyncio.run(main())
```

Both apps were started with uvicorn and sent the same thing (`run_managers.sh`):

```bash
# run_managers.sh
echo "=== one shared manager (the real app) ==="
uvicorn app.main:app --port 8015 > /dev/null 2>&1 &
SERVER=$!
sleep 3; python3 watch_once.py 8015; kill $SERVER; sleep 1
echo "=== two separate managers (the bug) ==="
uvicorn two_managers_app:app --port 8016 > two_managers.log 2>&1 &
SERVER=$!
sleep 3; python3 watch_once.py 8016; kill $SERVER; sleep 1
grep "manager id" two_managers.log
```

What each part does:

- `transfers.manager = ConnectionManager()` — replaces the transfer route's `manager` with a new, separate one. The WebSocket route still has the original.
- `id(...)` — prints each manager's object number, to show they're two different objects.
- `watch_once.py` — one watcher, one transfer, then `asyncio.wait_for(ws.recv(), timeout=2)`: wait at most 2 seconds for a message.

Real output:

```
=== one shared manager (the real app) ===
   transfer: 200 ok
   watcher received: {'account_id': 3, 'balance': 70.0}
=== two separate managers (the bug) ===
   transfer: 200 ok
   watcher received: nothing in 2 seconds
ws route's manager id : 140110661026544
transfers' manager id : 140110657796880
```

What it shows:

- **One shared manager** — the watcher got `{'account_id': 3, 'balance': 70.0}`.
- **Two managers** — the transfer still succeeded (`200`), but the watcher got **nothing**. The two managers have different ids: the WebSocket route registered the watcher in one; the transfer route broadcast from the other, empty one. No error anywhere — which is what makes this bug easy to miss.

### Connecting back

- **The two visitor books** are the two manager ids in the output; **one shared book** is `manager = ConnectionManager()` in `ws_manager.py`, imported by both routes.
- **Doc 06's `lambda: InMemoryAccountRepository()`** made a new dict per request; a manager per route would make a new `_watchers` per route. Same mistake, same fix: create it once, share it.

---

## 7. Who calls the WebSocket route, and why it's a route at all

### Simple version

**Why do watchers go through a route?** Because a WebSocket starts as an HTTP request ([section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)) — so the server needs an *address* that a client can open, and code to run when someone does. That's exactly what a route is: an address plus a function. `@router.websocket("/ws/accounts/{account_id}")` says "when a client opens a WebSocket to this address, run `watch_account_balance`".

**Who calls it?** **The client, on purpose, once** — never another route, and never automatically:

- In a web page, the JavaScript line `new WebSocket("ws://<server>/ws/accounts/3")` calls it when the page wants to start watching (piece 2 runs exactly that code).
- In Python, `websockets.connect("ws://.../ws/accounts/3")` ([section 2](09%20fastapi%20websockets_1.md#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)) or `client.websocket_connect(...)` in tests ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)).

**The transfer route never calls the WebSocket route.** They're two separate routes, called by two separate clients:

1. A page opens `/ws/accounts/3` → the WebSocket route runs → `manager.connect(...)` saves that open connection in `_watchers` → the route waits in its loop ([section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)).
2. Later, someone else calls `POST /transfers` → the transfer route commits → calls `manager.broadcast_balance_update(3, ...)` → the manager finds the page's connection in `_watchers` and sends the frame down it.

The only thing connecting them is the shared manager ([section 6](#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), holding the open connections.

### Real-life example

A radio station. Listeners tune in themselves (the page opening the WebSocket route) — the station doesn't call them. The newsroom (the transfer route) never phones any listener; it hands the news to the broadcast desk (the manager), which sends it out on the frequency everyone tuned to is already listening on.

### Real-world use case

In a real banking web app, the page's JavaScript opens the WebSocket when the account page loads, and closes it when the user leaves the page. The mobile app does the same with its own WebSocket library. The backend's other routes (transfers, deposits, salary credits from a scheduled job) just call the manager — they never need to know whether anyone is watching.

### Technical deep dive — proven for real

![Who calls what: 1. a browser page runs new WebSocket("ws://.../ws/accounts/3"), which opens the WebSocket route (routers/ws.py, watch_account_balance: connect, then loop); 2. its connect() adds the page's connection to the one shared manager (ws_manager.py: manager, _watchers = {3: [page's connection]}); 3. another client (curl or a teller app) sends POST /transfers to the transfer route (routers/transfers.py: commit, then manager.broadcast...); 4. broadcast() looks up _watchers[3]; 5. send_json goes down the page's open connection; the transfer route never calls the WebSocket route — they only share the manager, which holds the open connections](../diagrams/doc09_who_calls_what.png)

**How to read this diagram:**

- **Follow the numbers 1 → 5.** Each number sits on an arrow, and each arrow is one call.
- **Grey boxes on the left are the callers** — programs outside your app: a browser page (top) and another client such as curl or a teller app (bottom).
- **The coloured boxes are your app's code:** the blue box is the WebSocket route (`routers/ws.py`), the green box is the transfer route (`routers/transfers.py`), and the purple box on the right is the one shared `manager` (`ws_manager.py`).
- **Top path (1, 2) — someone starts watching.** 1: the page's `new WebSocket(...)` opens the WebSocket route. 2: the route's `connect()` puts the page's connection into `_watchers` in the manager. After that, the route just waits in its loop.
- **Bottom path (3, 4) — something changes.** 3: another client sends `POST /transfers`. 4: after committing, the transfer route calls `broadcast...` on the manager, which looks up `_watchers[3]`.
- **Purple arrow (5) — the push.** The manager sends the new balance straight down the page's already-open connection, back to the browser page.
- **What's missing is the point:** there is no arrow between the green box and the blue box. The transfer route never calls the WebSocket route; the only thing they share is the manager (the sentence at the bottom).

**1. The WebSocket route is listed with the app's other routes.**

```python
# list_routes09.py
from app.main import app
from app.routers import accounts, auth, transfers, ws

'''
every route in the app: normal http ones, and the websocket one
'''
for module in (auth, accounts, transfers, ws):
    for route in module.router.routes:
        kind = "WebSocket" if type(route).__name__ == "APIWebSocketRoute" else ",".join(sorted(route.methods))
        print(f"{kind:10} {route.path:32} -> {route.endpoint.__name__}()  in app/routers/{module.__name__.split('.')[-1]}.py")
```

What each part does:

- Goes through every router file and prints each route: its kind (HTTP method, or `WebSocket`), its path, and the function behind it.

Real output:

```
POST       /register                        -> register()  in app/routers/auth.py
POST       /token                           -> login()  in app/routers/auth.py
GET        /accounts                        -> list_accounts()  in app/routers/accounts.py
GET        /accounts/{account_id}           -> get_account()  in app/routers/accounts.py
POST       /accounts                        -> create_account()  in app/routers/accounts.py
POST       /accounts/{account_id}/withdraw  -> withdraw()  in app/routers/accounts.py
POST       /transfers                       -> create_transfer()  in app/routers/transfers.py
WebSocket  /ws/accounts/{account_id}        -> watch_account_balance()  in app/routers/ws.py
```

It's one more route in the same app, in its own file — the only one whose kind is `WebSocket` instead of `GET`/`POST`.

**2. A browser page's code, calling the route.** This is the JavaScript a web page would run — the browser's own `WebSocket` and `fetch` — run here with Node.js 22, which has the same `WebSocket` built in:

```javascript
// browser_like_client.mjs
// the same code a web page would run in the browser: open the websocket, wait for pushes
const ws = new WebSocket("ws://127.0.0.1:8017/ws/accounts/3");

ws.onopen = async () => {
  console.log("page: connected, now watching account 3");
  // some other user makes a transfer (here: from the same script, with fetch)
  const r = await fetch("http://127.0.0.1:8017/transfers", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-API-Key": "topsecret123" },
    body: JSON.stringify({ from_account_id: 1, to_account_id: 3, amount: 5 }),
  });
  console.log("someone's transfer:", r.status);
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`page: update the balance on screen -> account ${data.account_id} now has ${data.balance}`);
  ws.close();
};

ws.onclose = () => console.log("page: connection closed");
```

What each part does:

- `new WebSocket("ws://127.0.0.1:8017/ws/accounts/3")` — **this line is what calls the WebSocket route**: it sends the handshake from [section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames).
- `ws.onopen` — runs once the `101` arrives; here it also plays "someone else" and sends a transfer with `fetch`.
- `ws.onmessage` — runs whenever the server pushes a frame; a real page would update the number on screen.
- `ws.close()` — leaves; on the server, this ends the route's loop ([section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)).

Real output, from the page and from the server's log (app started with uvicorn on port 8017):

```
page: connected, now watching account 3
someone's transfer: 200
page: update the balance on screen -> account 3 now has 70
page: connection closed
```

```
INFO:     127.0.0.1:37196 - "WebSocket /ws/accounts/3" [accepted]
INFO:     connection open
[ed7cb3bb-7d76-46f8-8761-6568d18728e5] POST /transfers -> 200 (39.63ms)
INFO:     127.0.0.1:37204 - "POST /transfers HTTP/1.1" 200 OK
```

What it shows:

- The server log's first line, `"WebSocket /ws/accounts/3" [accepted]`, appeared because the page's `new WebSocket(...)` opened it — nothing else called the route.
- The transfer was a separate `POST /transfers`, and the page received the new balance (`70`) through its already-open connection.

### Connecting back

- **Listeners tuning in themselves** is `new WebSocket(...)` in piece 2 and the `[accepted]` log line; **the newsroom handing news to the broadcast desk** is the transfer route calling `manager.broadcast_balance_update(...)`.

---

*Continued in part 3, `09 fastapi websockets_3.md`: reading the test ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)), `WebSocketDisconnect` vs `ExpiredSignatureError` ([section 9](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror)), and commit-then-broadcast ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).*
