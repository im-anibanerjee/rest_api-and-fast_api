import asyncio
import time
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import Float, ForeignKey, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# the app from doc 04 section 2 (models.py, dependencies.py, both routers, main.py) put into one file

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_demo"

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

VALID_API_KEY = "topsecret123"


# models.py part
class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)


# dependencies.py part
class Pagination:
    def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
        self.skip = skip
        self.limit = limit


def verify_api_key(x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="X-API-Key header is required")
    if x_api_key != VALID_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def get_account_or_404(account_id: int, db: AsyncSession = Depends(get_db)):
    account = await db.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


# routers/accounts.py part
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


#4. Make list_accounts filter by a query parameter.
@router_accounts.get("", response_model=list[AccountOut])
async def list_accounts(holder: str | None = None, pagination: Pagination = Depends(), db: AsyncSession = Depends(get_db)):
    '''
    holder is optional
    when it is given, the where goes into the sql itself
    '''
    query = select(Account)
    if holder is not None:
        query = query.where(Account.holder == holder)
    result = await db.execute(query.offset(pagination.skip).limit(pagination.limit))
    return result.scalars().all()
'''
holder: str | None = None, so it is optional
when it is given, .where(Account.holder == holder) is added to the query, so postgres does the filtering

try_it_out 1:
    holder: (left empty)   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts
    response body (200):
    [
        {
            "id": 1,
            "holder": "Ravi Kumar",
            "balance": 5000.0
        },
        {
            "id": 2,
            "holder": "Priya Shah",
            "balance": 3000.0
        }
    ]

try_it_out 2:
    holder: Priya Shah   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts?holder=Priya+Shah' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts?holder=Priya+Shah
    response body (200):
    [
        {
            "id": 2,
            "holder": "Priya Shah",
            "balance": 3000.0
        }
    ]

try_it_out 3:
    holder: Nobody   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts?holder=Nobody' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts?holder=Nobody
    response body (200):
    []

the sql that goes to postgres for the filtered call:

    SELECT accounts.id, accounts.holder, accounts.balance 
    FROM accounts 
    WHERE accounts.holder = 'Priya Shah' 
     LIMIT 10 OFFSET 0

why filter in sql and not in python:
    with the where, postgres sends back only the matching rows; with a python filter it sends every row and python throws most away
    with a big table that is a lot of rows over the network and in memory for nothing
    if holder gets an index later, postgres can jump straight to the matching rows, python can only loop over all of them
    and limit/offset only make sense after filtering: filtering in python after limit 10 would only search the first 10 rows
'''


@router_accounts.get("/{account_id}", response_model=AccountOut)
async def get_account(account: Account = Depends(get_account_or_404)):
    return account


@router_accounts.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, db: AsyncSession = Depends(get_db)):
    account = Account(holder=account_in.holder, balance=account_in.balance)
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


@router_accounts.patch("/{account_id}/balance", response_model=AccountOut)
async def update_balance(new_balance: float, account: Account = Depends(get_account_or_404), db: AsyncSession = Depends(get_db)):
    account.balance = new_balance
    await db.commit()
    await db.refresh(account)
    return account


#1. Add a DELETE route.
@router_accounts.delete("/{account_id}", status_code=204)
async def delete_account(account: Account = Depends(get_account_or_404), db: AsyncSession = Depends(get_db)):
    '''
    get_account_or_404 gives the 404 for an unknown id
    delete then commit, nothing is saved until commit
    '''
    await db.delete(account)
    await db.commit()
'''
added DELETE /accounts/{account_id}, status_code=204 because there is nothing to send back
get_account_or_404 does the 404 part, same dependency as get and patch
started with three accounts in postgres:

     id |    holder    | balance 
    ----+--------------+---------
      1 | Ravi Kumar   |    5000
      2 | Priya Shah   |    3000
      3 | Anjali Mehta |   12500
    (3 rows)

try_it_out 1:
    account_id: 3   --> execute

    curl:
        curl -X 'DELETE' \
        'http://127.0.0.1:8000/accounts/3' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3
    response (204): no response body

try_it_out 2:
    account_id: 3   --> execute

    curl:
        curl -X 'GET' \
        'http://127.0.0.1:8000/accounts/3' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3
    response body (404; Error: Not Found):
    {
        "detail": "Account 3 not found"
    }

try_it_out 3:
    account_id: 3   --> execute

    curl:
        curl -X 'DELETE' \
        'http://127.0.0.1:8000/accounts/3' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3
    response body (404; Error: Not Found):
    {
        "detail": "Account 3 not found"
    }

checked postgres directly after the delete:
    psql -d fastapi_demo -c "SELECT * FROM accounts ORDER BY id"

     id |   holder   | balance 
    ----+------------+---------
      1 | Ravi Kumar |    5000
      2 | Priya Shah |    3000
    (2 rows)

204 with no body, then the get on 3 is a 404, and a second delete on 3 is also a 404
psql shows only ids 1 and 2, so the row is really gone from the database, not just hidden by the api
'''


#2. Prove the blocking gotcha yourself, a second way.
@router_accounts.get("/_slow/blocking")
async def slow_blocking():
    '''
    the bug: time.sleep inside async def freezes the event loop
    '''
    time.sleep(2)
    return {"route": "blocking"}


@router_accounts.get("/_slow/fixed")
async def slow_fixed():
    '''
    the fix: await asyncio.sleep lets the loop serve other requests meanwhile
    '''
    await asyncio.sleep(2)
    return {"route": "fixed"}
'''
two routes, same 2 second wait, only difference is time.sleep vs await asyncio.sleep
fired two requests at the same time with httpx and asyncio.gather and timed both together

    """
    q2: fire two requests at the same time and time the total
    """
    import asyncio
    import time

    import httpx


    async def fire_two(path):
        async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", timeout=30) as client:
            start = time.perf_counter()
            r1, r2 = await asyncio.gather(client.get(path), client.get(path))
            total = time.perf_counter() - start
        print(f"{path}: {r1.status_code} {r1.json()}, {r2.status_code} {r2.json()}, two requests together took {total:.2f}s")


    asyncio.run(fire_two("/accounts/_slow/blocking"))
    asyncio.run(fire_two("/accounts/_slow/fixed"))

    output:
        /accounts/_slow/blocking: 200 {'route': 'blocking'}, 200 {'route': 'blocking'}, two requests together took 4.03s
        /accounts/_slow/fixed: 200 {'route': 'fixed'}, 200 {'route': 'fixed'}, two requests together took 2.00s

blocking: 4.03s for two requests, they ran one after the other
time.sleep inside async def holds the event loop, so the second request could not even start until the first one finished
fixed: 2.00s for two requests, they ran side by side
await asyncio.sleep hands control back to the event loop while waiting, so the second request got served during the wait
'''


#3. Add a second table and a real foreign key.
class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    amount: Mapped[float] = mapped_column(Float)


class TransactionIn(BaseModel):
    account_id: int
    amount: float


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    amount: float


router_transactions = APIRouter(prefix="/transactions", tags=["transactions"])


@router_transactions.post("", status_code=201, response_model=TransactionOut)
async def create_transaction(body: TransactionIn, db: AsyncSession = Depends(get_db)):
    '''
    no python check for the account on purpose
    the foreign key in postgres is the only thing guarding account_id
    '''
    tx = Transaction(account_id=body.account_id, amount=body.amount)
    db.add(tx)
    await db.commit()
    await db.refresh(tx)
    return tx
'''
added a Transaction model with account_id = ForeignKey("accounts.id"), and POST /transactions
create_all in lifespan made the table on startup, with the foreign key constraint in postgres
the route does not check the account itself on purpose, so the database is the only guard

try_it_out 1:
    edit_value:
    {
        "account_id": 1,
        "amount": 250
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transactions' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "account_id": 1,
                "amount": 250
            }'

    request url: http://127.0.0.1:8000/transactions
    response body (201):
    {
        "id": 1,
        "account_id": 1,
        "amount": 250.0
    }

try_it_out 2:
    edit_value:
    {
        "account_id": 999,
        "amount": 250
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transactions' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{
                "account_id": 999,
                "amount": 250
            }'

    request url: http://127.0.0.1:8000/transactions
    response body (500; Error: Internal Server Error):
    Internal Server Error

server log for the second one:
    asyncpg.exceptions.ForeignKeyViolationError: insert or update on table "transactions" violates foreign key constraint "transactions_account_id_fkey"
    DETAIL:  Key (account_id)=(999) is not present in table "accounts".

the table in postgres:

     id | account_id | amount 
    ----+------------+--------
      1 |          1 |    250
    (1 row)

                                       Table "public.transactions"
       Column   |       Type       | Collation | Nullable |                 Default                  
    ------------+------------------+-----------+----------+------------------------------------------
     id         | integer          |           | not null | nextval('transactions_id_seq'::regclass)
     account_id | integer          |           | not null | 
     amount     | double precision |           | not null | 
    Indexes:
        "transactions_pkey" PRIMARY KEY, btree (id)
    Foreign-key constraints:
        "transactions_account_id_fkey" FOREIGN KEY (account_id) REFERENCES accounts(id)

account 1 exists, so it saved; 999 does not exist, so postgres refused it and the route crashed with 500
only the good row is in the table
to see the other case, made the same table without the foreign key in psql, inserted 999, then dropped it:

    CREATE TABLE
     id | account_id | amount 
    ----+------------+--------
      1 |        999 |    250
    (1 row)

    INSERT 0 1
    DROP TABLE

without the foreign key it saved a transaction for an account that does not exist, silently
for a finance app i want the foreign key: a transaction pointing at no account is money with no owner, it should never be saved
better still: check the account in the route first and return a clean 404, and keep the foreign key as the last guard, instead of a raw 500
'''


#5. Reproduce the TestClient lifespan gotcha yourself.
'''
the tables already existed in my database, so to see the error the script drops them first and then calls the app
ran it twice, once without the with block and once with it

    """
    q5: start from a database with no tables, then call the app without or with the with block
    run it twice: python q5_lifespan.py without, then python q5_lifespan.py with
    """
    import asyncio
    import importlib
    import sys

    from fastapi.testclient import TestClient

    m = importlib.import_module("04 fastapi async endpoints and sqlalchemy")


    async def drop_everything():
        async with m.engine.begin() as conn:
            await conn.run_sync(m.Base.metadata.drop_all)
        await m.engine.dispose()

    asyncio.run(drop_everything())
    print("tables dropped, database is empty")

    if sys.argv[1] == "without":
        client = TestClient(m.app)
        try:
            client.post("/accounts", json={"holder": "Test", "balance": 100.0})
        except Exception as exc:
            print(f"TestClient(app), no with block -> {type(exc).__module__}.{type(exc).__name__}: {str(exc).splitlines()[0]}")
    else:
        with TestClient(m.app) as client:
            r = client.post("/accounts", json={"holder": "Test", "balance": 100.0})
            print("with TestClient(app) as client ->", r.status_code, r.json())

    output:
        $ python q5_lifespan.py without
        tables dropped, database is empty
        TestClient(app), no with block -> sqlalchemy.exc.ProgrammingError: (sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) relation "accounts" does not exist

        $ python q5_lifespan.py with
        tables dropped, database is empty
        with TestClient(app) as client -> 201 {'id': 1, 'holder': 'Test', 'balance': 100.0}

without with: relation "accounts" does not exist, on postgres it is a ProgrammingError
the doc got OperationalError because it was on sqlite, there the same problem is "no such table", same cause
with the with block: 201, the table was there

why only table creation breaks:
    create_all lives in lifespan, and lifespan only runs when the TestClient is entered with "with"
    TestClient(app) on its own sends requests to the app but never runs startup, so the tables never get made
    the routes, the dependencies and the engine are all normal python created at import, they do not need startup, so everything else still works
    the first thing that actually needs the table is the insert, so that is where it fails
'''


# routers/transfers.py part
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
async def create_transfer(transfer: TransferRequest, db: AsyncSession = Depends(get_db)):
    from_acc = await db.get(Account, transfer.from_account_id)
    to_acc = await db.get(Account, transfer.to_account_id)
    if from_acc is None or to_acc is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")
    from_acc.balance -= transfer.amount
    to_acc.balance += transfer.amount
    await db.commit()
    return {"status": "ok", "transfer": transfer.model_dump()}


# main.py part
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Demo Accounts API v4 - async endpoints & SQLAlchemy", lifespan=lifespan)
app.include_router(router_accounts)
app.include_router(router_transfers)
app.include_router(router_transactions)

'''
to run the code and try the execution:
   needs a running postgres with a database called fastapi_demo (createdb fastapi_demo), user postgres, password postgres
   PS D:\interview prep\fast_api\practice> uvicorn "04 fastapi async endpoints and sqlalchemy:app" --reload

   open http://127.0.0.1:8000/docs -> SwaggerUI, the tables are created on startup by lifespan

   q2_timing.py and q5_lifespan.py are the scripts shown in Q2 and Q5, saved as their own files (q2 needs the server running, q5 does not)

   the outputs above were captured by sending the same curl commands swagger shows, to a real running uvicorn
'''
