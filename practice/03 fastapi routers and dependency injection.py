from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field, model_validator

# the whole four-file app from doc 03 section 2, put into one file so it runs with one uvicorn command
# dependencies.py part

db_log: list[str] = []
VALID_API_KEY = "topsecret123"
call_count = {"n": 0}
request_log: list[str] = []   # used in Q2

accounts: dict[int, dict] = {
    1: {"id": 1, "holder": "Ravi Kumar", "balance": 5000.00},
    2: {"id": 2, "holder": "Priya Shah", "balance": 3000.00},
    3: {"id": 3, "holder": "Anjali Mehta", "balance": 12500.00},
}
next_id = 4
transactions: list[dict] = []   # used in Q1


def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


def get_account_or_404(account_id: int) -> dict:
    account = accounts.get(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


class Pagination:
    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


def count_call() -> int:
    call_count["n"] += 1
    return call_count["n"]


def get_db():
    db_log.append("OPEN session")
    session = {"log": db_log}
    try:
        yield session
    finally:
        db_log.append("CLOSE session")


# this dependency is used in Q2
def log_accounts_hit(account_id: int | None = None) -> None:
    '''
    runs for every route on the accounts router
    adds one line to request_log per request, whichever route it was
    '''
    request_log.append(f"accounts router hit (account_id={account_id}), log size now {len(request_log) + 1}")


# accounts.py part
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"], dependencies=[Depends(log_accounts_hit)])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    id: int
    holder: str
    balance: float


@router_accounts.get("", response_model=list[AccountOut])
def list_accounts(pagination: Pagination = Depends()):
    values = list(accounts.values())
    return values[pagination.skip : pagination.skip + pagination.limit]


@router_accounts.get("/_dependency_cache_demo")
def dependency_cache_demo(first: int = Depends(count_call), second: int = Depends(count_call)):
    return {"first": first, "second": second}


@router_accounts.get("/{account_id}", response_model=AccountOut)
def get_account(account: dict = Depends(get_account_or_404)):
    return account


@router_accounts.post("", status_code=201, response_model=AccountOut)
def create_account(account: AccountIn, db: dict = Depends(get_db)):
    global next_id
    new_account = {"id": next_id, "holder": account.holder, "balance": account.balance}
    accounts[next_id] = new_account
    db["log"].append(f"INSERT account id={next_id}")
    next_id += 1
    return new_account


@router_accounts.patch("/{account_id}/balance", response_model=AccountOut)
def update_balance(new_balance: float, account: dict = Depends(get_account_or_404), db: dict = Depends(get_db)):
    account["balance"] = new_balance
    db["log"].append(f"UPDATE account id={account['id']} balance={new_balance}")
    return account


# transfers.py part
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
def create_transfer(transfer: TransferRequest, db: dict = Depends(get_db)):
    from_acc = accounts.get(transfer.from_account_id)
    to_acc = accounts.get(transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")
    from_acc["balance"] -= transfer.amount
    to_acc["balance"] += transfer.amount
    db["log"].append(f"TRANSFER {transfer.amount} from={transfer.from_account_id} to={transfer.to_account_id}")
    # added for Q1: every transfer is also written into the history
    transactions.append({"account_id": transfer.from_account_id, "type": "debit", "amount": transfer.amount})
    transactions.append({"account_id": transfer.to_account_id, "type": "credit", "amount": transfer.amount})
    return {"status": "ok", "transfer": transfer.model_dump()}


#1. Add a new router from scratch.
router_transactions = APIRouter(prefix="/transactions", tags=["transactions"])


class TransactionOut(BaseModel):
    account_id: int
    type: str
    amount: float


@router_transactions.get("/{account_id}", response_model=list[TransactionOut])
def transaction_history(account: dict = Depends(get_account_or_404)):
    '''
    reuses get_account_or_404, so an unknown account is a 404 here too
    returns only this account's lines from the transactions list
    '''
    return [t for t in transactions if t["account_id"] == account["id"]]
'''
added a third router, router_transactions, prefix /transactions, tag transactions
it has one route, GET /transactions/{account_id}, which gives back the history of one account
the history is filled by create_transfer: every transfer now adds a debit line for the sender and a credit line for the receiver
reused get_account_or_404 as the dependency, so an unknown account gives the same 404 as the accounts router
wired it in at the bottom with app.include_router(router_transactions), same as the other two
in /docs the routes now show under three tags: accounts, transfers, transactions

try_it_out 1:
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 1,
        "to_account_id": 2,
        "amount": 250
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 1,
                "to_account_id": 2,
                "amount": 250
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (200):
    {
        "status": "ok",
        "transfer": {
            "from_account_id": 1,
            "to_account_id": 2,
            "amount": 250.0
        }
    }

try_it_out 2:
    account_id: 1   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/transactions/1' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/transactions/1
    response body (200):
    [
        {
            "account_id": 1,
            "type": "debit",
            "amount": 250.0
        }
    ]

try_it_out 3:
    account_id: 2   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/transactions/2' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/transactions/2
    response body (200):
    [
        {
            "account_id": 2,
            "type": "credit",
            "amount": 250.0
        }
    ]

try_it_out 4:
    account_id: 99   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/transactions/99' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/transactions/99
    response body (404; Error: Not Found):
    {
        "detail": "Account 99 not found"
    }

account 1 got the debit and account 2 got the credit, each only sees its own line
99 does not exist, so get_account_or_404 stopped it before the route ran
'''

#2. Give a router-level dependency a real side effect you can observe.
# log_accounts_hit is defined at the top (dependencies part) and added to router_accounts with dependencies=[...]
# this extra route only exists so the log can be read from outside
@router_accounts.get("/_debug/request_log")
def read_request_log():
    return {"request_log": request_log}
'''
added log_accounts_hit to router_accounts with dependencies=[Depends(log_accounts_hit)]
no route on the accounts router mentions it, it still runs for every one of them
it takes account_id: int | None = None, so for routes with {account_id} in the path it gets the id, for the others it is None
called three different account routes, then read the log through a small debug route on the same router

try_it_out 1:
    skip: 0
    limit: 2   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts?skip=0&limit=2' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts?skip=0&limit=2
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar",
            "balance": 4750.0
        },
        {
            "id": 2,
            "holder": "Priya Shah",
            "balance": 3250.0
        }
    ]

try_it_out 2:
    account_id: 3   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/3' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3
    response body (200):
    {
        "id": 3,
        "holder": "Anjali Mehta",
        "balance": 12500.0
    }

try_it_out 3:
    account_id: 2
    new_balance: 3500   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/2/balance?new_balance=3500' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/2/balance?new_balance=3500
    response body (200):
    {
        "id": 2,
        "holder": "Priya Shah",
        "balance": 3500.0
    }

try_it_out 4:
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/_debug/request_log' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/_debug/request_log
    response body (200):
    {
        "request_log": [
            "accounts router hit (account_id=None), log size now 1",
            "accounts router hit (account_id=3), log size now 2",
            "accounts router hit (account_id=2), log size now 3",
            "accounts router hit (account_id=None), log size now 4"
        ]
    }

three different routes (list, get one, patch balance), three lines in the log, one per request
the 4th line is the debug route itself, it is also on the accounts router, so it got logged too
the transfers in Q1 did not add anything here, the dependency only belongs to the accounts router
'''

#3. Deliberately trigger the route-ordering bug, then fix it.
'''
made a copy of this file with only one change: get_account ("/{account_id}") moved above dependency_cache_demo ("/_dependency_cache_demo")
ran the copy on port 8001, the real file stayed on port 8000

try_it_out 1 (wrong order: get_account defined first):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8001/accounts/_dependency_cache_demo' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8001/accounts/_dependency_cache_demo
    response body (422; Error: Unprocessable Content):
    {
        "detail": [
            {
                "type": "int_parsing",
                "loc": [
                    "path",
                    "account_id"
                ],
                "msg": "Input should be a valid integer, unable to parse string as an integer",
                "input": "_dependency_cache_demo"
            },
            {
                "type": "int_parsing",
                "loc": [
                    "path",
                    "account_id"
                ],
                "msg": "Input should be a valid integer, unable to parse string as an integer",
                "input": "_dependency_cache_demo"
            }
        ]
    }

try_it_out 2 (order fixed back):
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/_dependency_cache_demo' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/_dependency_cache_demo
    response body (200):
    {
        "first": 1,
        "second": 1
    }

wrong order: fastapi checks the routes top to bottom and takes the first one whose path pattern fits
"/{account_id}" fits any single word after /accounts/, including "_dependency_cache_demo", so that route won
then account_id had to be an int, "_dependency_cache_demo" is not one, so 422 int_parsing
the error shows up twice because two things read account_id from the path: get_account_or_404 and the router level log_accounts_hit from Q2
right order: the fixed path is checked first, it matches exactly, so the demo route runs and returns first 1, second 1
rule: fixed paths go above paths with {...} in them
'''

#4. Write your own yield dependency with a failure case.
audit_log: list[str] = []


def get_audit_session():
    '''
    same shape as get_db: setup before yield, teardown in finally
    '''
    audit_log.append("OPEN")
    try:
        yield audit_log
    finally:
        audit_log.append("CLOSE")


@router_accounts.post("/{account_id}/freeze")
def freeze_account(account: dict = Depends(get_account_or_404), audit: list = Depends(get_audit_session)):
    '''
    raises on purpose after the dependency already opened
    '''
    audit.append(f"freezing account {account['id']}")
    raise HTTPException(status_code=409, detail="freezing is not allowed yet")


@router_accounts.get("/_debug/audit_log")
def read_audit_log():
    return {"audit_log": audit_log}
'''
get_audit_session is a yield dependency, same shape as get_db: OPEN before yield, CLOSE inside finally
freeze_account uses it, writes one line, then raises HTTPException 409 on purpose, after the dependency already opened

try_it_out 1:
    account_id: 1   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/accounts/1/freeze' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/1/freeze
    response body (409; Error: Conflict):
    {
        "detail": "freezing is not allowed yet"
    }

try_it_out 2:
    (no parameters)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/_debug/audit_log' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/_debug/audit_log
    response body (200):
    {
        "audit_log": [
            "OPEN",
            "freezing account 1",
            "CLOSE"
        ]
    }

the route raised and the client got the 409, but the log still ends with CLOSE
the finally after yield runs even when the route raises, so whatever the dependency opened always gets closed
'''

#5. Override a dependency that returns real data, not just an auth gate.
'''
did this one with TestClient in a small script, no server needed

    """
    q5: override get_account_or_404 with a function that returns a fake account
    """
    import importlib

    from fastapi.testclient import TestClient

    m = importlib.import_module("03 fastapi routers and dependency injection")
    app, get_account_or_404 = m.app, m.get_account_or_404

    client = TestClient(app)

    app.dependency_overrides[get_account_or_404] = lambda: {"id": 999, "holder": "Fake Holder", "balance": 1.0}
    r = client.get("/accounts/999")
    print("with the override:   ", r.status_code, r.json())

    app.dependency_overrides.clear()
    r = client.get("/accounts/999")
    print("override cleared:    ", r.status_code, r.json())
    print("real accounts dict still has ids:", sorted(m.accounts))

    output:
        with the override:    200 {'id': 999, 'holder': 'Fake Holder', 'balance': 1.0}
        override cleared:     404 {'detail': 'Account 999 not found'}
        real accounts dict still has ids: [1, 2, 3]

the override replaced get_account_or_404 completely, so the real accounts dict was never checked and 999 came back as a fake 200
after dependency_overrides.clear() the real dependency is back and 999 is a real 404 again
the accounts dict was never touched, still only ids 1, 2, 3
the lambda takes no account_id at all, fastapi only asks for what the replacement function needs
'''

# main.py part
app = FastAPI(title="Demo Accounts API v3 - routers & dependency injection")
app.include_router(router_accounts)
app.include_router(router_transfers)
app.include_router(router_transactions)

'''
to run the code and try the execution:
   PS D:\interview prep\fast_api\practice> uvicorn "03 fastapi routers and dependency injection:app" --reload

   open http://127.0.0.1:8000/docs -> SwaggerUI, the routes show under accounts, transfers and transactions

   the q5 script runs without a server:
   PS D:\interview prep\fast_api\practice> python q5_override.py   (the script from Q5, saved as its own file)

   the outputs above were captured by sending the same curl commands swagger shows, to a real running uvicorn
'''
