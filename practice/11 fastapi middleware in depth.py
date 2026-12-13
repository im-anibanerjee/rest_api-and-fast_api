import time
import uuid

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

# every question here gets its own small app, so each one can be run on its own:
#   uvicorn "11 fastapi middleware in depth:app_q1_decorator"   and so on


#1. Request-id middleware, written both ways.
app_q1_decorator = FastAPI(title="q1 - decorator style")


@app_q1_decorator.middleware("http")
async def request_id_decorator(request: Request, call_next):
    '''
    decorator style: one function, registered on this app only
    '''
    request.state.request_id = str(uuid.uuid4())[:8]
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    print(f"[{request.state.request_id}] {request.method} {request.url.path} -> {response.status_code}")
    return response


class RequestIdMiddleware(BaseHTTPMiddleware):
    '''
    class style: the same work in dispatch, can be added to any app
    '''

    async def dispatch(self, request, call_next):
        request.state.request_id = str(uuid.uuid4())[:8]
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        print(f"[{request.state.request_id}] {request.method} {request.url.path} -> {response.status_code}")
        return response


app_q1_class = FastAPI(title="q1 - class style")
app_q1_class.add_middleware(RequestIdMiddleware)


@app_q1_decorator.get("/accounts/{account_id}")
@app_q1_class.get("/accounts/{account_id}")
def get_account(account_id: int, request: Request):
    '''
    the route reads the id the middleware put in request.state
    '''
    return {"account_id": account_id, "request_id_seen_by_route": request.state.request_id}
'''
two apps with the same route, one uses the decorator middleware, the other the RequestIdMiddleware class
both: make an 8 character id, put it in request.state, call the route, add X-Request-ID, print one line

decorator style (uvicorn "11 fastapi middleware in depth:app_q1_decorator"):

try_it_out 1:
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1
    response body (200):
    {
        "account_id": 1,
        "request_id_seen_by_route": "9aac1510"
    }
    response header: x-request-id: 9aac1510

try_it_out 2:
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1
    response body (200):
    {
        "account_id": 1,
        "request_id_seen_by_route": "e64bedc5"
    }
    response header: x-request-id: e64bedc5

server log:
    [9aac1510] GET /accounts/1 -> 200
    [e64bedc5] GET /accounts/1 -> 200

class style (uvicorn "11 fastapi middleware in depth:app_q1_class"):

try_it_out 1:
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1
    response body (200):
    {
        "account_id": 1,
        "request_id_seen_by_route": "0fc97aa4"
    }
    response header: x-request-id: 0fc97aa4

try_it_out 2:
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1
    response body (200):
    {
        "account_id": 1,
        "request_id_seen_by_route": "e7083045"
    }
    response header: x-request-id: e7083045

server log:
    [0fc97aa4] GET /accounts/1 -> 200
    [e7083045] GET /accounts/1 -> 200

same result both ways: the id the route read from request.state, the X-Request-ID header and the log line are the same id, and every request gets a new one
the class style is the one to pick when it should be reused in other apps or needs settings; the decorator is shorter for one app
'''


#2. Prove the ordering rule with your own example.
MAINTENANCE_MODE = {"on": True}


class MaintenanceMiddleware(BaseHTTPMiddleware):
    '''
    maintenance on: answer 503 right here, call_next is never called
    '''

    async def dispatch(self, request, call_next):
        if MAINTENANCE_MODE["on"]:
            print("[maintenance] stopping the request here")
            return JSONResponse(status_code=503, content={"detail": "Down for maintenance, back soon"})
        return await call_next(request)


# order a: maintenance added first, request id added second -> request id is the outer layer
app_q2_a = FastAPI(title="q2 - request id outside")
app_q2_a.add_middleware(MaintenanceMiddleware)
app_q2_a.add_middleware(RequestIdMiddleware)

# order b: the other way round -> maintenance is the outer layer
app_q2_b = FastAPI(title="q2 - maintenance outside")
app_q2_b.add_middleware(RequestIdMiddleware)
app_q2_b.add_middleware(MaintenanceMiddleware)


@app_q2_a.get("/accounts")
@app_q2_b.get("/accounts")
def list_accounts():
    return [{"id": 1, "holder": "Ravi Kumar"}]
'''
maintenance is switched on (MAINTENANCE_MODE["on"] = True) in both apps, only the add_middleware order differs
order a (app_q2_a): MaintenanceMiddleware added first, RequestIdMiddleware second

try_it_out (maintenance on):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts
    response body (503; Error: Service Unavailable):
    {
        "detail": "Down for maintenance, back soon"
    }
    response header: x-request-id: 531b6bbf

server log:
    [maintenance] stopping the request here
    [531b6bbf] GET /accounts -> 503

order b (app_q2_b): RequestIdMiddleware added first, MaintenanceMiddleware second

try_it_out (maintenance on):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts
    response body (503; Error: Service Unavailable):
    {
        "detail": "Down for maintenance, back soon"
    }

server log:
    [maintenance] stopping the request here

a: the 503 has an X-Request-ID, b: the same 503 has none, and no [id] line in the log
the rule: the middleware added last is the outer layer, it runs first on the way in and last on the way out
in a, request id is outer: it gave the request an id, called call_next, inside that the maintenance middleware said 503, and on the way back out request id still put its header on the 503
in b, maintenance is outer: it answered 503 before request id ever ran, so nothing could add the header
so a middleware that should see every request, even refused ones (ids, logging, timing), has to be added after the ones that can stop a request
'''


#3. Fix doc 08's crash gap.
class TimingMiddlewareBefore(BaseHTTPMiddleware):
    '''
    doc 08's shape: nothing protects call_next
    '''

    async def dispatch(self, request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        print(f"[timing] {request.method} {request.url.path} -> {response.status_code} ({duration_ms:.2f}ms)")
        return response


class TimingMiddlewareAfter(BaseHTTPMiddleware):
    '''
    the fix: if call_next raises, log it with its duration and send a 500 back ourselves
    '''

    async def dispatch(self, request, call_next):
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            print(f"[timing] {request.method} {request.url.path} -> CRASHED with {type(exc).__name__}: {exc} ({duration_ms:.2f}ms)")
            response = JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        print(f"[timing] {request.method} {request.url.path} -> {response.status_code} ({duration_ms:.2f}ms)")
        return response


app_q3_before = FastAPI(title="q3 - before the fix")
app_q3_before.add_middleware(TimingMiddlewareBefore)
app_q3_after = FastAPI(title="q3 - after the fix")
app_q3_after.add_middleware(TimingMiddlewareAfter)


@app_q3_before.get("/accounts/{account_id}/interest")
@app_q3_after.get("/accounts/{account_id}/interest")
def interest(account_id: int):
    '''
    crashes on purpose: a rate of zero accounts
    '''
    rates = {1: 0.05}
    return {"account_id": account_id, "years_to_double": round(0.72 / rates.get(account_id, 0), 1)}
'''
the route crashes for any account except 1 (0.72 / 0, ZeroDivisionError)
before the fix, TimingMiddlewareBefore (doc 08's shape) (uvicorn "11 fastapi middleware in depth:app_q3_before"):

try_it_out 1 (account 1, works):
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1/interest' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1/interest
    response body (200):
    {
        "account_id": 1,
        "years_to_double": 14.4
    }
    response header: x-process-time-ms: 2.05

try_it_out 2 (account 2, crashes):
    account_id: 2   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/2/interest' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/2/interest
    response body (500; Error: Internal Server Error):
    Internal Server Error

server log:
    [timing] GET /accounts/1/interest -> 200 (2.05ms)
    ERROR:    Exception in ASGI application
    ZeroDivisionError: float division by zero

the crash: plain text "Internal Server Error", no X-Process-Time-Ms header, and no [timing] line in the log at all
the exception jumped out of call_next, so every line after it in dispatch was skipped

after the fix, TimingMiddlewareAfter with try/except around call_next (app_q3_after):

try_it_out 1 (account 1, works):
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/1/interest' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1/interest
    response body (200):
    {
        "account_id": 1,
        "years_to_double": 14.4
    }
    response header: x-process-time-ms: 1.91

try_it_out 2 (account 2, crashes):
    account_id: 2   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/2/interest' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/2/interest
    response body (500; Error: Internal Server Error):
    {
        "detail": "Internal Server Error"
    }
    response header: x-process-time-ms: 0.97

server log:
    [timing] GET /accounts/1/interest -> 200 (1.91ms)
    [timing] GET /accounts/2/interest -> CRASHED with ZeroDivisionError: float division by zero (0.83ms)
    [timing] GET /accounts/2/interest -> 500 (0.97ms)

now the crash is logged with what went wrong and how long it took, the client still gets a 500, and it has the timing header like every other response
there is no "Exception in ASGI application" traceback any more, because the middleware caught it; in a real app i would also log the traceback here (logging.exception) so the error is not lost
'''


#4. CORS for two frontends.
def make_cors_app(methods: list[str]) -> FastAPI:
    '''
    same app twice, only allow_methods differs
    '''
    cors_app = FastAPI(title=f"q4 - cors {methods}")
    cors_app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000"],
        allow_methods=methods,
        allow_headers=["Content-Type"],
    )

    @cors_app.get("/accounts")
    def list_accounts():
        return [{"id": 1, "holder": "Ravi Kumar"}]

    @cors_app.patch("/accounts/{account_id}")
    def rename(account_id: int):
        return {"id": account_id, "holder": "renamed"}

    return cors_app


app_q4 = make_cors_app(["GET", "POST"])
app_q4_with_patch = make_cors_app(["GET", "POST", "PATCH"])
'''
CORSMiddleware with allow_origins for both frontends, allow_methods GET and POST at first (app_q4)
a browser sends the Origin header by itself, curl needs -H 'Origin: ...' to act like one

try_it_out (Origin: http://localhost:5173):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json' \
        -H 'Origin: http://localhost:5173'

    request url: http://127.0.0.1:8000/accounts
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar"
        }
    ]
    response header: access-control-allow-origin: http://localhost:5173

try_it_out (Origin: http://localhost:3000):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json' \
        -H 'Origin: http://localhost:3000'

    request url: http://127.0.0.1:8000/accounts
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar"
        }
    ]
    response header: access-control-allow-origin: http://localhost:3000

try_it_out (Origin: http://evil.example.com):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json' \
        -H 'Origin: http://evil.example.com'

    request url: http://127.0.0.1:8000/accounts
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar"
        }
    ]

try_it_out (preflight for PATCH, from localhost:5173):
    (no parameters)   --> execute

    curl:
        curl -X 'OPTIONS' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json' \
        -H 'Origin: http://localhost:5173' \
        -H 'Access-Control-Request-Method: PATCH'

    request url: http://127.0.0.1:8000/accounts/1
    response body (400; Error: Bad Request):
    Disallowed CORS method
    response header: access-control-allow-origin: http://localhost:5173
    response header: access-control-allow-methods: GET, POST

then the same app with PATCH added to allow_methods (app_q4_with_patch):

try_it_out (preflight for PATCH, PATCH added to allow_methods):
    (no parameters)   --> execute

    curl:
        curl -X 'OPTIONS' \
        'http://127.0.0.1:8000/accounts/1' \
        -H 'accept: application/json' \
        -H 'Origin: http://localhost:5173' \
        -H 'Access-Control-Request-Method: PATCH'

    request url: http://127.0.0.1:8000/accounts/1
    response body (200):
    OK
    response header: access-control-allow-origin: http://localhost:5173
    response header: access-control-allow-methods: GET, POST, PATCH

5173 and 3000 both got access-control-allow-origin with their own origin, so the browser lets both pages read the answer
evil.example.com still got 200 and the data, but no access-control-allow-origin header, so a browser would block that page's javascript from reading it
the PATCH preflight (OPTIONS with Access-Control-Request-Method: PATCH) was refused with 400 "Disallowed CORS method" while allow_methods only had GET and POST
with PATCH added, the same preflight got 200 and allow-methods lists PATCH, so the browser would go on and send the real PATCH
'''


#5. A pure ASGI middleware that counts WebSocket connections.
class WebSocketCounterMiddleware:
    '''
    pure asgi: a class with __call__(scope, receive, send), no fastapi request object
    it looks at every connection, http or websocket, and counts the websocket ones
    '''

    def __init__(self, app):
        self.app = app
        self.opened = 0

    async def __call__(self, scope, receive, send):
        if scope["type"] == "websocket":
            self.opened += 1
            print(f"[asgi counter] websocket opened on {scope['path']} - total so far: {self.opened}")
        await self.app(scope, receive, send)


app_q5 = FastAPI(title="q5 - pure asgi")
app_q5.add_middleware(WebSocketCounterMiddleware)


@app_q5.middleware("http")
async def http_only_logger(request: Request, call_next):
    '''
    for comparison: decorator middleware only ever sees http
    '''
    print(f"[http middleware] {request.method} {request.url.path}")
    return await call_next(request)


@app_q5.get("/ping")
def ping():
    return {"pong": True}


@app_q5.websocket("/ws")
async def ws_echo(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_text(f"echo: {await websocket.receive_text()}")
    except WebSocketDisconnect:
        pass
'''
WebSocketCounterMiddleware is pure asgi: __init__(self, app) and __call__(scope, receive, send), it sees every connection before fastapi does
it counts the ones where scope["type"] == "websocket" and passes everything on with await self.app(scope, receive, send)
the same app also has an @app.middleware("http") logger for comparison
ran uvicorn "11 fastapi middleware in depth:app_q5" and this client:

    """
    q5: one normal request and two websocket connections against the running app_q5
    """
    import asyncio

    import httpx
    import websockets


    async def main():
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
            print("GET /ping ->", (await client.get("/ping")).json())
        for i in (1, 2):
            async with websockets.connect("ws://127.0.0.1:8000/ws") as ws:
                await ws.send(f"hello {i}")
                print(f"websocket {i} ->", await ws.recv())

    asyncio.run(main())

    output:
        GET /ping -> {'pong': True}
        websocket 1 -> echo: hello 1
        websocket 2 -> echo: hello 2

server log:
    [http middleware] GET /ping
    INFO:     127.0.0.1:51056 - "GET /ping HTTP/1.1" 200 OK
    [asgi counter] websocket opened on /ws - total so far: 1
    INFO:     127.0.0.1:51070 - "WebSocket /ws" [accepted]
    INFO:     connection open
    [asgi counter] websocket opened on /ws - total so far: 2
    INFO:     127.0.0.1:51080 - "WebSocket /ws" [accepted]
    INFO:     connection open

the http middleware printed only GET /ping, nothing for the two websockets
the pure asgi middleware printed both websocket connections, total 1 then 2
@app.middleware("http") is only ever called for http; a websocket never goes through it, only a pure asgi middleware can see one
'''

'''
to run the code and try the execution:
   every question has its own small app in this file, run the one you want, for example:
   PS D:\interview prep\fast_api\practice> uvicorn "11 fastapi middleware in depth:app_q1_decorator" --reload
   the others are app_q1_class, app_q2_a, app_q2_b, app_q3_before, app_q3_after, app_q4, app_q4_with_patch, app_q5

   several requests needed extra headers (Origin, Access-Control-Request-Method) or methods swagger does not offer (OPTIONS), so the requests above were sent with curl (the same curl swagger would show, plus -H for the extra headers)
   q5_ws_counter.py is the client from Q5, saved as its own file

   every output above is from a real run against a real running uvicorn
'''
