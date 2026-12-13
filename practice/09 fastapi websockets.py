import datetime
import json
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, Header, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import Float, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from starlette.middleware.base import BaseHTTPMiddleware

# the parts of the doc 09 app these questions use, in one file:
# models, get_db, verify_api_key, InsufficientFundsError and its handler, the audit task, the timing middleware,
# the connection manager, the websocket route, the transfers route and the two account GET routes
# (register, login and the layered account service are left out, none of these questions touch them)

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
VALID_API_KEY = "topsecret123"
AUDIT_LOG_PATH = "transfer_audit.log"


class Base(DeclarativeBase):
    pass


class AccountModel(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


class InsufficientFundsError(Exception):
    def __init__(self, account_id: int, requested: float, available: float):
        self.account_id = account_id
        self.requested = requested
        self.available = available
        super().__init__(f"Account {account_id} has {available}, cannot cover a transfer of {requested}")


def write_audit_log(from_account_id: int, to_account_id: int, amount: float) -> None:
    time.sleep(1)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(AUDIT_LOG_PATH, "a") as f:
        f.write(f"{timestamp} transfer from={from_account_id} to={to_account_id} amount={amount}\n")


class RequestTimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = str(uuid.uuid4())
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        print(f"[{request_id}] {request.method} {request.url.path} -> {response.status_code} ({duration_ms:.2f}ms)")
        return response


# ws_manager.py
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

#2. Let a client switch which account it watches without reconnecting.
    def move(self, websocket: WebSocket, old_account_id: int, new_account_id: int) -> None:
        '''
        take the connection out of the old account's list and put it in the new one
        the connection itself stays open, nothing is accepted again
        '''
        self.disconnect(old_account_id, websocket)
        self._watchers.setdefault(new_account_id, []).append(websocket)

    def snapshot(self) -> dict[int, int]:
        '''
        how many connections watch each account, for printing
        '''
        return {account_id: len(sockets) for account_id, sockets in self._watchers.items()}
'''
added move() to ConnectionManager: disconnect from the old account's list, append to the new one, the connection stays open
the route reads a json message like {"watch": 3}, calls manager.move, changes its own account_id (so a later disconnect removes it from the right list) and answers {"now_watching": 3}
added snapshot() and a small GET /ws/_debug/watchers route to see the manager's memory from outside

    """
    q2: one connection, watching account 1, switches to account 3 without reconnecting
    """
    import asyncio
    import json

    import httpx
    import websockets

    API = httpx.AsyncClient(base_url="http://127.0.0.1:8000", headers={"X-API-Key": "topsecret123"})


    async def transfer(frm, to, amount):
        r = await API.post("/transfers", json={"from_account_id": frm, "to_account_id": to, "amount": amount})
        return r.status_code


    async def next_or_nothing(ws):
        try:
            return json.loads(await asyncio.wait_for(ws.recv(), timeout=1))
        except asyncio.TimeoutError:
            return "(nothing within 1 second)"


    async def main():
        async with websockets.connect("ws://127.0.0.1:8000/ws/accounts/1") as ws:
            print("connected to /ws/accounts/1, manager:", (await API.get("/ws/_debug/watchers")).json())
            print("transfer 2 -> 1:", await transfer(2, 1, 10), " received:", await next_or_nothing(ws))
            await ws.send(json.dumps({"watch": 3}))
            print('sent {"watch": 3}, received:', await next_or_nothing(ws), " manager:", (await API.get("/ws/_debug/watchers")).json())
            print("transfer 2 -> 1:", await transfer(2, 1, 10), " received:", await next_or_nothing(ws))
            print("transfer 2 -> 3:", await transfer(2, 3, 10), " received:", await next_or_nothing(ws))
        await asyncio.sleep(0.2)
        print("after closing, manager:", (await API.get("/ws/_debug/watchers")).json())

    asyncio.run(main())

    output:
        connected to /ws/accounts/1, manager: {'watchers': {'1': 1}}
        transfer 2 -> 1: 200  received: {'account_id': 1, 'balance': 5010.0}
        sent {"watch": 3}, received: {'now_watching': 3}  manager: {'watchers': {'3': 1}}
        transfer 2 -> 1: 200  received: (nothing within 1 second)
        transfer 2 -> 3: 200  received: {'account_id': 3, 'balance': 12510.0}
        after closing, manager: {'watchers': {}}

before the switch: the transfer into account 1 was pushed
after the switch: a transfer into account 1 is not pushed any more, a transfer into account 3 is, same connection, no reconnect
the manager moved it from {'1': 1} to {'3': 1}, and after closing it is empty, so disconnect found it in the right list
(the keys show as '1' and '3' because json turns dict keys into text)
'''


manager = ConnectionManager()


# routers/ws.py
router_ws = APIRouter(tags=["websockets"])


#1. Add a message the client can send back.
@router_ws.websocket("/ws/accounts/{account_id}")
async def watch_account_balance(websocket: WebSocket, account_id: int):
    '''
    "ping" gets "pong" back
    a json message {"watch": 7} moves this connection to account 7 (Q2)
    anything else is ignored, like before
    '''
    await manager.connect(account_id, websocket)
    try:
        while True:
            message = await websocket.receive_text()
            if message == "ping":
                await websocket.send_text("pong")
            elif message.startswith("{"):
                new_id = int(json.loads(message)["watch"])
                manager.move(websocket, account_id, new_id)
                account_id = new_id
                await websocket.send_json({"now_watching": account_id})
    except WebSocketDisconnect:
        manager.disconnect(account_id, websocket)
'''
the loop already called receive_text, it just ignored what came in
now: "ping" -> send_text("pong") on the same connection; anything that is not ping and not json is still ignored
tested with a real websocket client (the websockets library) against the running uvicorn:

    """
    q1: a real websocket client sends ping and reads the answer
    """
    import asyncio

    import websockets


    async def main():
        async with websockets.connect("ws://127.0.0.1:8000/ws/accounts/1") as ws:
            for _ in range(2):
                await ws.send("ping")
                print("sent: ping   received:", await ws.recv())
            await ws.send("hello")
            print("sent: hello  received: (nothing within 1 second)" if not await got_something(ws) else "sent: hello  received something")


    async def got_something(ws):
        try:
            await asyncio.wait_for(ws.recv(), timeout=1)
            return True
        except asyncio.TimeoutError:
            return False

    asyncio.run(main())

    output:
        sent: ping   received: pong
        sent: ping   received: pong
        sent: hello  received: (nothing within 1 second)

ping went client -> server, pong came back server -> client, on the same open connection, no new request
"hello" got no answer, the loop just went round and waited again
'''


# routers/accounts.py (only the two GET routes)
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


@router_accounts.get("", response_model=list[AccountOut])
async def list_accounts(db: AsyncSession = Depends(get_db)):
    return (await db.execute(select(AccountModel).order_by(AccountModel.id))).scalars().all()


@router_accounts.get("/{account_id}", response_model=AccountOut)
async def get_account(account_id: int, db: AsyncSession = Depends(get_db)):
    account = await db.get(AccountModel, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


# routers/transfers.py
router_transfers = APIRouter(prefix="/transfers", tags=["transfers"], dependencies=[Depends(verify_api_key)])


class TransferRequest(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: float = Field(gt=0)

    @model_validator(mode="after")
    def accounts_must_differ(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("from_account_id and to_account_id must be different")
        return self


@router_transfers.post("")
async def create_transfer(transfer: TransferRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    from_acc = await db.get(AccountModel, transfer.from_account_id)
    to_acc = await db.get(AccountModel, transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")
    if from_acc.balance < transfer.amount:
        raise InsufficientFundsError(from_acc.id, transfer.amount, from_acc.balance)
    from_acc.balance -= transfer.amount
    to_acc.balance += transfer.amount
    await db.commit()
    background_tasks.add_task(write_audit_log, transfer.from_account_id, transfer.to_account_id, transfer.amount)
    await manager.broadcast_balance_update(from_acc.id, from_acc.balance)
    await manager.broadcast_balance_update(to_acc.id, to_acc.balance)
    return {"status": "ok", "transfer": transfer.model_dump()}


# used by Q3: shows the manager's memory from outside
@router_ws.get("/ws/_debug/watchers")
async def show_watchers():
    return {"watchers": manager.snapshot()}


#3. Reproduce the disconnect-cleanup proof yourself, with three watchers.
'''
three real clients (a, b, c) on /ws/accounts/2, b closes, then a transfer into account 2

    """
    q3: three real clients watch account 2, one leaves, then a transfer
    """
    import asyncio
    import json

    import httpx
    import websockets

    API = httpx.AsyncClient(base_url="http://127.0.0.1:8000", headers={"X-API-Key": "topsecret123"})


    async def next_or_nothing(ws):
        try:
            return json.loads(await asyncio.wait_for(ws.recv(), timeout=1))
        except asyncio.TimeoutError:
            return "(nothing within 1 second)"


    async def main():
        a = await websockets.connect("ws://127.0.0.1:8000/ws/accounts/2")
        b = await websockets.connect("ws://127.0.0.1:8000/ws/accounts/2")
        c = await websockets.connect("ws://127.0.0.1:8000/ws/accounts/2")
        print("three connected, manager:", (await API.get("/ws/_debug/watchers")).json())
        await b.close()
        await asyncio.sleep(0.2)
        print("b closed, manager:       ", (await API.get("/ws/_debug/watchers")).json())
        r = await API.post("/transfers", json={"from_account_id": 1, "to_account_id": 2, "amount": 25})
        print("transfer 1 -> 2:", r.status_code)
        print("   a received:", await next_or_nothing(a))
        print("   c received:", await next_or_nothing(c))
        try:
            await b.recv()
        except websockets.ConnectionClosed as exc:
            print(f"   b: its connection is closed ({type(exc).__name__}), it gets nothing")
        await a.close()
        await c.close()

    asyncio.run(main())

    output:
        three connected, manager: {'watchers': {'2': 3}}
        b closed, manager:        {'watchers': {'2': 2}}
        transfer 1 -> 2: 200
           a received: {'account_id': 2, 'balance': 2995.0}
           c received: {'account_id': 2, 'balance': 2995.0}
           b: its connection is closed (ConnectionClosedOK), it gets nothing

3 connections, then 2 after b closed: b's closing raised WebSocketDisconnect in its own route and manager.disconnect removed it
a and c both got the new balance, nothing was sent towards b
the server log has no Error and no Traceback anywhere (grep -c -i "error|traceback" srv log -> 0), so the broadcast did not trip over the closed connection
'''


#4. Time how "live" this actually is.
'''
one websocket client on account 3, then five transfers into account 3, timing when the http answer arrives and when the push arrives

    """
    q4: when does the push arrive, compared with the http answer to the transfer?
    """
    import asyncio
    import json
    import time

    import httpx
    import websockets


    async def one_round(api, ws, n):
        received_at = {}

        async def listen():
            json.loads(await ws.recv())
            received_at["ws"] = time.perf_counter()

        listener = asyncio.create_task(listen())
        sent = time.perf_counter()
        r = await api.post("/transfers", json={"from_account_id": 1, "to_account_id": 3, "amount": 1})
        received_at["http"] = time.perf_counter()
        await listener
        gap_ms = (received_at["ws"] - received_at["http"]) * 1000
        print(f"round {n}: http {r.status_code} after {(received_at['http'] - sent) * 1000:6.2f} ms, "
              f"push after {(received_at['ws'] - sent) * 1000:6.2f} ms, push minus http = {gap_ms:+6.2f} ms")


    async def main():
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", headers={"X-API-Key": "topsecret123"}) as api:
            async with websockets.connect("ws://127.0.0.1:8000/ws/accounts/3") as ws:
                for n in range(1, 6):
                    await one_round(api, ws, n)

    asyncio.run(main())

    output:
        round 1: http 200 after  30.27 ms, push after  29.04 ms, push minus http =  -1.23 ms
        round 2: http 200 after   6.48 ms, push after   5.53 ms, push minus http =  -0.96 ms
        round 3: http 200 after   8.34 ms, push after   7.38 ms, push minus http =  -0.96 ms
        round 4: http 200 after   6.70 ms, push after   5.89 ms, push minus http =  -0.81 ms
        round 5: http 200 after   6.63 ms, push after   5.74 ms, push minus http =  -0.89 ms

the push arrived about 1 ms before the http answer, every time
that is because the route broadcasts first and returns after, so the push leaves the server a moment before the response
either way it is a few milliseconds after the transfer, there is no timer or interval anywhere, the push happens because the transfer happened
with polling every second it could have been up to a second late
'''


#5. Describe how you would make ConnectionManager work across two separate server processes.
'''
the problem: _watchers is a python dict inside one process
    with two processes behind a load balancer, a watcher of account 3 might be connected to process b
    while the transfer is handled by process a; process a looks in its own dict, finds nobody, and the watcher never hears about it

what i would add: redis, using its publish/subscribe feature (pub/sub), one redis server shared by all processes

what each process does:
    every process keeps its own ConnectionManager for the connections it holds, like now
    every process subscribes to a redis channel, for example "balance-updates", when it starts
    after a transfer commits, the process that handled it does not send to its own watchers directly
        it publishes one message to the channel: {"account_id": 3, "balance": 70.0}
    redis hands that message to every subscribed process, a and b both get it
    each process then looks in its own _watchers for account 3 and sends to the ones it has
        process a has none, does nothing; process b has the watcher, sends it the balance

so redis is the shared "notice board" between processes, and each manager still only talks to its own connections
other tools do the same job (a message broker like rabbitmq or kafka, or postgres listen/notify), redis pub/sub is the common simple choice
the rule from doc 09 still holds: publish only after the commit succeeded

(no code for this one, written answer as the question asks)
'''


# main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    added so this one file runs on its own: makes the table if it is missing
    '''
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Demo Accounts API - websockets", lifespan=lifespan)
app.add_middleware(RequestTimingMiddleware)
app.include_router(router_accounts)
app.include_router(router_transfers)
app.include_router(router_ws)


@app.exception_handler(InsufficientFundsError)
async def insufficient_funds_handler(request: Request, exc: InsufficientFundsError):
    return JSONResponse(status_code=422, content={"error": "insufficient_funds", "account_id": exc.account_id, "requested": exc.requested, "available": exc.available})

'''
to run the code and try the execution:
   needs postgres with the fastapi_layers database, and pip install websockets httpx for the client scripts
   PS D:\interview prep\fast_api\practice> uvicorn "09 fastapi websockets:app" --reload

   then, in a second terminal, run the client scripts from Q1 to Q4 (q1_ping.py, q2_switch.py, q3_three_watchers.py, q4_how_live.py), each saved as its own file
   swagger can not open a websocket, so these four are done with real clients instead of try_it_out

   every output above is from a real run against a real running uvicorn
'''
