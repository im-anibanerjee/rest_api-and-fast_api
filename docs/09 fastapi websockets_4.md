# 09 — WebSockets, part 4 of 4: the original deep dive, and the interview and practice questions (FastAPI)

This is part 4 of doc 09, which has four parts. This part covers the doc's original sections, now numbered 11–15, and the interview and practice questions for the whole of doc 09. The section numbers carry on from the earlier parts. **Part 1**, `09 fastapi websockets_1.md`: what doc 09 adds and the folder after it ([section 1](09%20fastapi%20websockets_1.md#1-what-doc-09-adds-and-where-it-lives-the-folder-after-doc-09)), polling vs being told ([section 2](09%20fastapi%20websockets_1.md#2-what-doc-09-is-about-asking-again-and-again-vs-being-told)), what travels on the wire — TCP, HTTP, the handshake and frames ([section 3](09%20fastapi%20websockets_1.md#3-on-the-wire-an-http-request-the-handshake-and-websocket-frames)), and the route's loop ([section 4](09%20fastapi%20websockets_1.md#4-the-routes-loop-the-function-is-the-connection)). **Part 2**, `09 fastapi websockets_2.md`: watchers and the manager ([section 5](09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager)), why there is one shared manager ([section 6](09%20fastapi%20websockets_2.md#6-why-one-shared-manager-a-recap-of-doc-06s-lesson)), and who calls the WebSocket route ([section 7](09%20fastapi%20websockets_2.md#7-who-calls-the-websocket-route-and-why-its-a-route-at-all)). **Part 3**, `09 fastapi websockets_3.md`: reading the test ([section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost)), `WebSocketDisconnect` vs `ExpiredSignatureError` ([section 9](09%20fastapi%20websockets_3.md#9-websocketdisconnect-compared-with-expiredsignatureerror)), and commit-then-broadcast ([section 10](09%20fastapi%20websockets_3.md#10-commit-first-then-broadcast-a-recap-of-doc-04s-commit)).

Everything below was run for real, with FastAPI `0.165.0`, uvicorn `0.54.0` and the `websockets` library, against a real PostgreSQL database. Every printed line and every response shown is the genuine output.

---

## 11. Why a WebSocket here, instead of just polling

### Simple version

Without WebSockets, "watch this account live" would mean the client repeatedly calling `GET /accounts/{id}` every second or two, forever, just in case something changed. A WebSocket flips that: the client connects once, and the server decides when there's something worth sending.

### Real-life example

Polling is calling the pizza place every five minutes to ask "is it ready yet?" A WebSocket is giving them your phone number and waiting for them to text you the moment it's out of the oven.

### Real-world use case

A live balance display, a chat app, a stock ticker, a notification bell — anything where "the server knows before the client asks" is the whole point — is a natural fit. A report that's generated once a day is not; that's still a plain `GET`.

### Technical deep dive

A WebSocket connection starts as a normal HTTP request (`GET /ws/accounts/3` with an `Upgrade: websocket` header) and then the protocol switches — the same TCP connection stays open, but it stops looking like HTTP request/response and starts being a two-way message stream. The actual real response that performs that switch is a genuine, standard HTTP status code: `101 Switching Protocols` — not something FastAPI invented, a real entry in the HTTP spec reserved for exactly this. Captured directly, by sending the real handshake bytes over a raw socket and reading the real response, bypassing any WebSocket library entirely so there's no doubt FastAPI is really just answering an HTTP request:

```
GET /ws/accounts/3 HTTP/1.1
Host: 127.0.0.1:8009
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
```

```
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

After this one exchange, both sides agree the connection is no longer HTTP — `Sec-WebSocket-Accept` is a hash the server computes from the client's `Sec-WebSocket-Key`, proving the response is a genuine reply to *this* handshake and not a cached or forged one. From this point on, the exact same already-open TCP connection carries WebSocket frames instead of further HTTP requests — no new connection is opened, nothing is "upgraded" in the sense of replaced, the protocol spoken over the wire simply changes. FastAPI/Starlette handles that whole handshake for you; the route just gets a `WebSocket` object to read from and write to for as long as the connection lives.

### Connecting back

This is an entirely different connection lifecycle from every route in docs 03–08 — no `response_model`, no single return value, no request finishing when the function returns. The function *is* the connection's lifetime; it only ends when the loop inside it ends.

---

## 12. A connection manager: who's watching which account

### Simple version

Something needs to remember, in memory, which open WebSocket connections are currently watching which `account_id`, so that when a transfer changes an account's balance, the right connections (and only those) get a message.

### Real-life example

It's a building directory at a front desk — not "who lives here" in general, but "who should be notified if apartment 3's mailbox gets a delivery."

### Real-world use case

This is the same honest limitation doc 06's `InMemoryAccountRepository` had: it's real, in-process state, good for exactly one running server process. A production version watched by multiple server instances behind a load balancer would need something external (Redis pub/sub, for example) so a transfer handled by one instance can notify a watcher connected to a different instance. That's a real, important scaling note — not something this demo needed to build to prove the core mechanism.

### Technical deep dive — proven for real

```python
# app/ws_manager.py
from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self._watchers: dict[int, list[WebSocket]] = {}

    async def connect(self, account_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._watchers.setdefault(account_id, []).append(websocket)

    def disconnect(self, account_id: int, websocket: WebSocket) -> None:
        watchers = self._watchers.get(account_id, [])
        if websocket in watchers:
            watchers.remove(websocket)
        if not watchers and account_id in self._watchers:
            del self._watchers[account_id]

    async def broadcast_balance_update(self, account_id: int, new_balance: float) -> None:
        for websocket in self._watchers.get(account_id, []):
            await websocket.send_json({"account_id": account_id, "balance": new_balance})


manager = ConnectionManager()
```

What each part does:

- `self._watchers: dict[int, list[WebSocket]] = {}` — the manager's memory: for each account id, the list of open connections currently watching it.
- `connect(...)` — `await websocket.accept()` completes the connection (see "Connecting back" below), then `self._watchers.setdefault(account_id, []).append(websocket)` adds it to that account's list, creating an empty list first if this is the account's first watcher.
- `disconnect(...)` — removes that one connection from its account's list, and deletes the account's entry entirely once nobody is left watching it.
- `broadcast_balance_update(...)` — goes through every connection watching that account and sends each one `{"account_id": ..., "balance": ...}` as JSON, with `send_json`.
- `manager = ConnectionManager()` — a single module-level `manager` instance, imported both by the WebSocket route ([section 13](#13-the-websocket-route-itself)) and by `transfers.py` ([section 14](#14-wiring-the-push-into-transferspy)). It's the same "one shared instance" idea [doc 06 section 14](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#14-the-actual-proof-swapping-the-repository-with-appdependency_overrides) had to learn the hard way with `InMemoryAccountRepository`, except this time built correctly from the start, because that lesson was already learned.

### Connecting back

`websocket.accept()` is the one line that actually performs the HTTP-to-WebSocket protocol upgrade mentioned in [section 11](#11-why-a-websocket-here-instead-of-just-polling) — nothing is "connected" from the server's point of view until this runs.

---

## 13. The WebSocket route itself

### Simple version

The route accepts the connection, registers it with the manager, then just waits — it loops on `receive_text()` purely so it can detect when the client disconnects (`WebSocketDisconnect`), not because this demo needs the client to say anything.

### Real-life example

It's like a customer service phone line that's connected and silent on both ends until the agent (the server) actually has news — the phone being "still connected" is itself meaningful information (it's how the server would notice a hang-up).

### Real-world use case

A real app might actually use incoming messages here — a client telling the server "stop watching account 3, start watching account 7" over the same open connection, instead of closing and reopening. This demo keeps it one-way (server → client only) to keep the proof focused.

### Technical deep dive — proven for real

```python
# app/routers/ws.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ws_manager import manager

router = APIRouter(tags=["websockets"])


@router.websocket("/ws/accounts/{account_id}")
async def watch_account_balance(websocket: WebSocket, account_id: int):
    await manager.connect(account_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(account_id, websocket)
```

What each part does:

- `@router.websocket("/ws/accounts/{account_id}")` — like `@router.get`, but registers a WebSocket route instead of a normal HTTP one. `{account_id}` works the same way as in any other path.
- `websocket: WebSocket` — FastAPI hands in the connection object itself. That's what `accept`, `receive_text` and `send_json` are called on.
- `await manager.connect(account_id, websocket)` — accepts the connection and registers it as a watcher of that account.
- `while True: await websocket.receive_text()` — waits for messages forever. This demo ignores whatever arrives; the loop exists so the route notices when the client goes away (the "Simple version" above explains why).
- `except WebSocketDisconnect:` — raised by `receive_text()` the moment the client disconnects. `manager.disconnect(...)` then removes that connection, so no later broadcast tries to send to a closed connection.

A first, basic proof with `TestClient`'s own WebSocket support (useful for routine tests, though [section 15](#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket) finds its limits for the deeper proof):

```python
from fastapi.testclient import TestClient

from app.main import app

with TestClient(app) as client:
    with client.websocket_connect("/ws/accounts/3") as ws:
        r = client.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 15},
                         headers={"X-API-Key": "topsecret123"})
        msg = ws.receive_json()
```

Real output:

```
TRANSFER 200 {'status': 'ok', 'transfer': {'from_account_id': 1, 'to_account_id': 3, 'amount': 15.0}}
WS MESSAGE RECEIVED {'account_id': 3, 'balance': 80.0}
```

(The two `import` lines bring in `TestClient` and the app it drives; [section 8](09%20fastapi%20websockets_3.md#8-reading-the-test-app-testclient-websocket_connect-receive_json-and-clientpost) explains every line of this test.)

The message arrived with no polling — `ws.receive_json()` simply blocked until the server actually sent something, which it did the moment the transfer committed.

### Connecting back

`WebSocketDisconnect` plays the same role here that `jwt.ExpiredSignatureError` played in doc 07's `get_current_user` — a specific exception type the framework raises to signal one particular, expected condition, caught separately from "anything else going wrong."

---

## 14. Wiring the push into `transfers.py`

### Simple version

Right after a transfer actually commits, the route calls `manager.broadcast_balance_update(...)` for both accounts involved — a plain `await`, not a `BackgroundTasks.add_task(...)` like doc 08's audit log.

### Real-life example

The audit log (doc 08) is paperwork that can happen a little later with nobody waiting on it. Pushing the new balance to a live watcher *is* the thing a watcher is waiting for — delaying it until "after the response" the way a background task would defeats the entire purpose of a live connection.

### Real-world use case

Not every "thing that happens after an action" belongs in a `BackgroundTasks.add_task` — only the parts genuinely safe to delay. This route now demonstrates both choices side by side, deliberately.

### Technical deep dive — proven for real

```python
# app/routers/transfers.py (the whole file, with its imports and line numbers, is in section 1)
from app.audit import write_audit_log
from app.ws_manager import manager

from_acc.balance -= transfer.amount
to_acc.balance += transfer.amount
await db.commit()

background_tasks.add_task(
    write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount
)

# Cheap, no I/O to an external system - awaited directly, not deferred,
# because watchers should see the new balance as part of this same request.
await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
await manager.broadcast_balance_update(to_acc.id, to_acc.balance)

return {"status": "ok", "transfer": transfer.model_dump()}
```

### Connecting back

This is the same `AsyncSession`/commit sequence from doc 04 — the broadcast happens only after `await db.commit()` has actually succeeded, so a watcher is never told about a balance change that didn't really happen (if `db.commit()` raised, the broadcast lines would never execute at all).

---

## 15. The deeper proof: two real, independent connections, over a real socket

### Simple version

`TestClient`'s websocket support ([section 13](#13-the-websocket-route-itself)) is genuinely useful, but it's still the same in-process ASGI transport doc 08 found a timing quirk in. To prove this actually works the way a real deployed app would — two unrelated clients, a completely separate HTTP call triggering the push, a disconnect handled cleanly — this was run against a real `uvicorn` server instead.

### Real-life example

[Section 13](#13-the-websocket-route-itself)'s proof is like testing an intercom system by having one person both push the button and listen for the buzz. This section is like having two different people in two different rooms, and a third person at the front door pressing the button — a much more honest test of "does this actually reach someone else."

### Real-world use case

This is the scenario that actually matters: a transfer triggered by one client (perhaps a teller's HTTP request) needs to reach a completely different client (perhaps a customer's open banking app) that's merely watching, with no relationship between the two connections except the account they both care about.

### Technical deep dive — proven for real

```python
import asyncio, json, urllib.request, websockets

async def main():
    ws1 = await websockets.connect("ws://127.0.0.1:8009/ws/accounts/1")
    ws3 = await websockets.connect("ws://127.0.0.1:8009/ws/accounts/3")

    body = json.dumps({"from_account_id": 1, "to_account_id": 3, "amount": 20}).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8009/transfers", data=body, method="POST",
        headers={"Content-Type": "application/json", "X-API-Key": "topsecret123"},
    )
    with urllib.request.urlopen(req) as resp:
        print(resp.read().decode())

    print(json.loads(await ws1.recv()))
    print(json.loads(await ws3.recv()))
```

Real output — two genuinely separate WebSocket connections, a transfer triggered by a plain `urllib` HTTP client with no awareness of either one, and both watchers pushed their correct new balance:

```
both websocket clients connected
HTTP transfer response: {"status":"ok","transfer":{"from_account_id":1,"to_account_id":3,"amount":20.0}}
ws1 (watching account 1) received: {'account_id': 1, 'balance': 1700.0}
ws3 (watching account 3) received: {'account_id': 3, 'balance': 100.0}
```

Then, proving the disconnect path doesn't break anything: `ws1` was closed, and a second transfer touching account 1 was sent:

```
HTTP transfer AFTER ws1 disconnected: 200 {"status":"ok","transfer":{"from_account_id":3,"to_account_id":1,"amount":5.0}}
ws3 still connected, received: {'account_id': 3, 'balance': 95.0}
```

The server's own log confirms no error was raised broadcasting to the now-closed `ws1` connection — `manager.disconnect` had already removed it from `_watchers[1]` when `WebSocketDisconnect` fired, so `broadcast_balance_update` simply had nothing left to iterate for account 1:

```
INFO:     127.0.0.1:59104 - "WebSocket /ws/accounts/1" [accepted]
INFO:     connection open
INFO:     127.0.0.1:59116 - "WebSocket /ws/accounts/3" [accepted]
INFO:     connection open
[...] POST /transfers -> 200 (13.15ms)
INFO:     127.0.0.1:59126 - "POST /transfers HTTP/1.1" 200 OK
[...] POST /transfers -> 200 (8.34ms)
INFO:     127.0.0.1:59128 - "POST /transfers HTTP/1.1" 200 OK
```

No error, no traceback, for either transfer — including the one sent after `ws1` had already disconnected.

![Broadcast fan-out proven over a real socket, two rows: top row, transfer 1 (a plain urllib HTTP client moving 20 from account 1 to account 3, unaware of either socket) triggers manager.broadcast_balance_update, which fans out to both ws1 (watching account 1, receives {'account_id': 1, 'balance': 1700.0}) and ws3 (watching account 3, receives {'account_id': 3, 'balance': 100.0}) since _watchers = {1: [ws1], 3: [ws3]}; bottom row, after ws1 disconnects and manager.disconnect removes it from _watchers[1], transfer 2 (moving 5 from account 3 back to account 1) only reaches ws3 (receives {'account_id': 3, 'balance': 95.0}) - ws1 gets nothing and no error, because account 1 has no watchers left to iterate](../diagrams/doc09_broadcast_fanout.png)

**How to read this diagram:**

- **Two rows, one per transfer, top to bottom in time order.** The thin grey line in the middle separates them.
- **The bold text at the top of each row is the HTTP request** that caused it — sent by a plain `urllib` client that knows nothing about the WebSockets.
- **The yellow box on the left of each row** is `manager.broadcast_balance_update(...)`, called by the transfer route after its commit.
- **The boxes on the right are the two watchers.** Green = connected and pushed a message; the text inside is exactly what it received. Grey = disconnected.
- **Each green arrow is one `send_json`** from the manager to one watcher.
- **Top row (transfer 1, account 1 → 3):** both accounts changed, both are being watched, so there are two arrows: `ws1` got account 1's new balance (`1700.0`), `ws3` got account 3's (`100.0`).
- **Bottom row (transfer 2, account 3 → 1):** the red line says what happened in between — `ws1` closed, and `disconnect` removed it. So when transfer 2 broadcasts, account 1 has nobody in `_watchers` and there is **no arrow** to `ws1` — nothing sent, and no error. `ws3` still gets its new balance (`95.0`).
- **The italic grey text under each row** is what `_watchers` held at that moment — compare the two to see the effect of `disconnect`.

### Connecting back

This is the same "prove it against a real socket, not just `TestClient`" lesson [doc 08 section 9](08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_2.md#9-background-tasks-work-that-happens-after-the-response-is-already-gone) learned the hard way with background-task timing — applied here proactively instead of after a confusing result, precisely because that lesson had already been learned.

---

## Interview questions

1. What actually happens, at the protocol level, when a WebSocket connection is established — what does it start as, and what does it turn into?
2. Why does `watch_account_balance` need a loop calling `receive_text()` at all, if this demo never uses anything the client sends?
3. What does `WebSocketDisconnect` represent, and what would happen if it weren't caught?
4. Why is `ConnectionManager` a single shared module-level instance (`manager`) rather than something constructed fresh per connection?
5. Why does `broadcast_balance_update` get `await`ed directly in `transfers.py`, instead of being scheduled with `background_tasks.add_task(...)` the way the audit log is?
6. What's the actual limitation of `ConnectionManager`'s in-memory `_watchers` dict if this app were ever run as more than one server process at once?
7. In the [section 15](#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket) proof, why did `ws1` and `ws3` each only receive one message, not both transfers' updates?
8. What real error would you expect if `manager.disconnect` were never called when a client disconnects, and a later broadcast tried to send to that now-closed socket?
9. Why was `TestClient`'s websocket support good enough for [section 13](#13-the-websocket-route-itself)'s basic proof but not trusted alone for the deeper proof in [section 15](#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket)?
10. If two different browser tabs both opened a connection to `/ws/accounts/3` at the same time, what would `self._watchers[3]` actually contain, and what would both tabs receive on the next transfer?

## Practice questions

1. **Add a message the client can send back.** Let a connected client send a text message like `"ping"` over the WebSocket, and have the server respond with `"pong"` — prove it with a real connected client sending and receiving.
2. **Let a client switch which account it watches without reconnecting.** Accept a JSON message like `{"watch": 7}` over the same open connection, and update `ConnectionManager` to move that connection from its old `account_id` to the new one. Prove the client now gets pushes for the new account and not the old one.
3. **Reproduce the disconnect-cleanup proof yourself, with three watchers.** Connect three real WebSocket clients to the same `account_id`, disconnect one, and confirm (via a transfer and by inspecting what each client receives) that the other two are unaffected and nothing errors server-side.
4. **Time how "live" this actually is.** Measure, with real timestamps, the gap between the moment the HTTP transfer response is received and the moment a watching WebSocket client receives its pushed message — confirm it's small (milliseconds), not something that depends on any polling interval.
5. **Describe (in writing, no code needed) how you would make `ConnectionManager` work across two separate server processes** behind a load balancer, where a transfer handled by process A might need to notify a watcher connected to process B. Name the specific piece of real infrastructure you'd introduce and sketch, in plain language, what each process would publish to it and subscribe to from it.

### How to run the practice code and test

[Section 13](#13-the-websocket-route-itself)'s basic proof works fine with `TestClient`:

```python
from fastapi.testclient import TestClient

from app.main import app

with TestClient(app) as client:
    with client.websocket_connect("/ws/accounts/3") as ws:
        ...
```

[Section 15](#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket)'s deeper proof needs a real running server and a real WebSocket client library:

```
uvicorn app.main:app --host 127.0.0.1 --port 8009
```

```python
import asyncio, websockets

async def watch():
    async with websockets.connect("ws://127.0.0.1:8009/ws/accounts/3") as ws:
        print(await ws.recv())

asyncio.run(watch())
```

Then, from a second terminal/script, trigger a real transfer against that same account with `curl` or `urllib` and watch the message arrive in the first script.

## How the output in this doc was actually captured

[Section 13](#13-the-websocket-route-itself)'s proof ran with `TestClient`'s real `websocket_connect` support, in-process, against the same PostgreSQL database as every prior doc. [Section 15](#15-the-deeper-proof-two-real-independent-connections-over-a-real-socket)'s proof ran against a genuinely started `uvicorn` server on `127.0.0.1:8009`, with two real, separate WebSocket connections opened using the `websockets` library, and the triggering transfer sent by a completely independent `urllib` HTTP client — nothing here shares state or a thread with the WebSocket connections except through the actual running server process. The disconnect-safety check (closing `ws1` and confirming no server-side error on the next broadcast) was verified by reading the real `uvicorn` server log directly, not by assuming the `try`/`except` in `ws_manager.py` was sufficient.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 10 (testing with pytest & pydantic-settings), the last doc before the FastAPI standalone project, without waiting.*
