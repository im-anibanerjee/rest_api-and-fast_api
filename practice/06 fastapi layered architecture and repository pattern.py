import json
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import Float, String, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# the doc 06 app (models, domain, repositories, service, dependencies, routers, main) put into one file
# the sections are marked with the file they come from

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
VALID_API_KEY = "topsecret123"


# models.py: the database table
class Base(DeclarativeBase):
    pass


class AccountModel(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    holder: Mapped[str] = mapped_column(String(50))
    balance: Mapped[float] = mapped_column(Float)


# domain/account.py: what an account is
@dataclass
class Account:
    id: int
    holder: str
    balance: float


# repositories/base.py: the contract
class AccountRepository(ABC):
    @abstractmethod
    async def get(self, account_id: int) -> Account | None: ...

    @abstractmethod
    async def list(self, skip: int, limit: int) -> list[Account]: ...

    @abstractmethod
    async def add(self, holder: str, balance: float) -> Account: ...

    @abstractmethod
    async def update_balance(self, account_id: int, new_balance: float) -> Account | None: ...


# repositories/sqlalchemy_repo.py
class SqlAlchemyAccountRepository(AccountRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_domain(self, row: AccountModel) -> Account:
        return Account(id=row.id, holder=row.holder, balance=row.balance)

    async def get(self, account_id: int) -> Account | None:
        row = await self._session.get(AccountModel, account_id)
        return self._to_domain(row) if row is not None else None

    async def list(self, skip: int, limit: int) -> list[Account]:
        result = await self._session.execute(select(AccountModel).order_by(AccountModel.id).offset(skip).limit(limit))
        return [self._to_domain(row) for row in result.scalars().all()]

    async def add(self, holder: str, balance: float) -> Account:
        row = AccountModel(holder=holder, balance=balance)
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return self._to_domain(row)

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        row = await self._session.get(AccountModel, account_id)
        if row is None:
            return None
        row.balance = new_balance
        await self._session.commit()
        await self._session.refresh(row)
        return self._to_domain(row)


# repositories/in_memory.py
class InMemoryAccountRepository(AccountRepository):
    def __init__(self):
        self._accounts: dict[int, Account] = {}
        self._next_id = 1

    async def get(self, account_id: int) -> Account | None:
        return self._accounts.get(account_id)

    async def list(self, skip: int, limit: int) -> list[Account]:
        return list(self._accounts.values())[skip : skip + limit]

    async def add(self, holder: str, balance: float) -> Account:
        account = Account(id=self._next_id, holder=holder, balance=balance)
        self._accounts[self._next_id] = account
        self._next_id += 1
        return account

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        account = self._accounts.get(account_id)
        if account is None:
            return None
        account.balance = new_balance
        return account


#3. Write your own second repository.
class JsonFileAccountRepository(AccountRepository):
    '''
    same contract, but the accounts live in a json file
    every method reads the file, and the writing ones save it back
    '''

    def __init__(self, path: str):
        self._path = Path(path)
        if not self._path.exists():
            self._path.write_text(json.dumps({"next_id": 1, "accounts": {}}))

    def _load(self) -> dict:
        return json.loads(self._path.read_text())

    def _save(self, data: dict) -> None:
        self._path.write_text(json.dumps(data, indent=2))

    async def get(self, account_id: int) -> Account | None:
        raw = self._load()["accounts"].get(str(account_id))
        return Account(**raw) if raw else None

    async def list(self, skip: int, limit: int) -> list[Account]:
        return [Account(**raw) for raw in self._load()["accounts"].values()][skip : skip + limit]

    async def add(self, holder: str, balance: float) -> Account:
        data = self._load()
        account = Account(id=data["next_id"], holder=holder, balance=balance)
        data["accounts"][str(account.id)] = account.__dict__
        data["next_id"] += 1
        self._save(data)
        return account

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        data = self._load()
        raw = data["accounts"].get(str(account_id))
        if raw is None:
            return None
        raw["balance"] = new_balance
        self._save(data)
        return Account(**raw)
'''
JsonFileAccountRepository keeps the same four methods as AccountRepository, it just reads and writes accounts.json
swapped it in with dependency_overrides, same way the doc swapped in the in-memory one, and used one shared object

    """
    q3: the same routes, with the json file repository swapped in
    """
    import importlib
    from pathlib import Path

    from fastapi.testclient import TestClient

    m = importlib.import_module("06 fastapi layered architecture and repository pattern")
    json_repo = m.JsonFileAccountRepository("accounts.json")
    m.app.dependency_overrides[m.get_account_repository] = lambda: json_repo

    with TestClient(m.app) as client:
        print("POST /accounts       ->", client.post("/accounts", json={"holder": "Json Jaya", "balance": 700}).json())
        print("POST /accounts       ->", client.post("/accounts", json={"holder": "File Farhan", "balance": 50}).json())
        print("PATCH balance of 2   ->", client.patch("/accounts/2/balance", params={"new_balance": -600}).json())
        print("PATCH balance of 2   ->", client.patch("/accounts/2/balance", params={"new_balance": 75}).json())
        print("GET /accounts        ->", client.get("/accounts").json())
        print("GET /accounts/9      ->", client.get("/accounts/9").status_code, client.get("/accounts/9").json())

        print("\naccounts.json on disk:")
        print(Path("accounts.json").read_text())

        json_repo_again = m.JsonFileAccountRepository("accounts.json")
        m.app.dependency_overrides[m.get_account_repository] = lambda: json_repo_again
        print("a brand new repository object on the same file, GET /accounts ->", client.get("/accounts").json())
    m.app.dependency_overrides.clear()

    output:
        POST /accounts       -> {'id': 1, 'holder': 'Json Jaya', 'balance': 700.0}
        POST /accounts       -> {'id': 2, 'holder': 'File Farhan', 'balance': 50.0}
        PATCH balance of 2   -> {'detail': 'balance cannot go below the overdraft limit of -500.0'}
        PATCH balance of 2   -> {'id': 2, 'holder': 'File Farhan', 'balance': 75.0}
        GET /accounts        -> [{'id': 1, 'holder': 'Json Jaya', 'balance': 700.0}, {'id': 2, 'holder': 'File Farhan', 'balance': 75.0}]
        GET /accounts/9      -> 404 {'detail': 'Account 9 not found'}

        accounts.json on disk:
        {
          "next_id": 3,
          "accounts": {
            "1": {
              "id": 1,
              "holder": "Json Jaya",
              "balance": 700.0
            },
            "2": {
              "id": 2,
              "holder": "File Farhan",
              "balance": 75.0
            }
          }
        }
        a brand new repository object on the same file, GET /accounts -> [{'id': 1, 'holder': 'Json Jaya', 'balance': 700.0}, {'id': 2, 'holder': 'File Farhan', 'balance': 75.0}]

same routes, same service, same overdraft rule from Q2 (the -600 was refused), only the storage changed
the data is really in the file, and a brand new repository object on the same file still sees both accounts
so it survives a restart, which the in-memory dict does not
'''


# services/account_service.py
class AccountService:
    def __init__(self, repo: AccountRepository):
        self._repo = repo

    async def get_account(self, account_id: int) -> Account | None:
        return await self._repo.get(account_id)

    async def list_accounts(self, skip: int, limit: int) -> list[Account]:
        return await self._repo.list(skip, limit)

    async def create_account(self, holder: str, balance: float) -> Account:
        if balance < 0:
            raise ValueError("balance cannot be negative")
        return await self._repo.add(holder, balance)

#2. Add a business rule that can only live in the service layer.
    OVERDRAFT_LIMIT = -500.0

    async def update_balance(self, account_id: int, new_balance: float) -> Account | None:
        '''
        the rule: a balance can go below zero, but never below the overdraft limit
        returns none when the account does not exist
        '''
        if new_balance < self.OVERDRAFT_LIMIT:
            raise ValueError(f"balance cannot go below the overdraft limit of {self.OVERDRAFT_LIMIT}")
        return await self._repo.update_balance(account_id, new_balance)
'''
the rule: a balance can go below zero, but never below -500 (OVERDRAFT_LIMIT on the service)
AccountService.update_balance checks it and raises ValueError, the PATCH route turns that into 400
the rule is only in the service, the route and the repository know nothing about it

try_it_out 1:
    account_id: 3
    new_balance: -800   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/3/balance?new_balance=-800' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3/balance?new_balance=-800
    response body (400; Error: Bad Request):
    {
        "detail": "balance cannot go below the overdraft limit of -500.0"
    }

try_it_out 2:
    account_id: 3
    new_balance: -300   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/3/balance?new_balance=-300' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/3/balance?new_balance=-300
    response body (200):
    {
        "id": 3,
        "holder": "Anjali Mehta",
        "balance": -300.0
    }

try_it_out 3:
    account_id: 77
    new_balance: 100   --> execute

    curl:
        curl -X 'PATCH' \
        'http://127.0.0.1:8000/accounts/77/balance?new_balance=100' \
        -H 'accept: application/json'

    request url: http://127.0.0.1:8000/accounts/77/balance?new_balance=100
    response body (404; Error: Not Found):
    {
        "detail": "Account 77 not found"
    }

     id |    holder    | balance 
    ----+--------------+---------
      3 | Anjali Mehta |    -300
    (1 row)

-800 is past the limit: 400, nothing saved; -300 is inside the limit: 200 and saved in postgres
unknown account: the service returns None, the route turns it into 404
why only the service: any route or script that changes a balance goes through the service, so all of them get the rule
the json repository in Q3 got the same rule for free, it is the same service
'''


#1. Add a TransferService behind a TransferRepository interface.
class TransferRepository(ABC):
    '''
    the contract for transfers: read two accounts, save both new balances together
    '''

    @abstractmethod
    async def get_pair(self, from_id: int, to_id: int) -> tuple[Account | None, Account | None]: ...

    @abstractmethod
    async def save_balances(self, new_balances: dict[int, float]) -> tuple[Account, ...]: ...


class SqlAlchemyTransferRepository(TransferRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_pair(self, from_id: int, to_id: int) -> tuple[Account | None, Account | None]:
        rows = [await self._session.get(AccountModel, i) for i in (from_id, to_id)]
        return tuple(Account(r.id, r.holder, r.balance) if r else None for r in rows)

    async def save_balances(self, new_balances: dict[int, float]) -> tuple[Account, ...]:
        '''
        both balances change, then one commit: both are saved or neither is
        '''
        rows = [await self._session.get(AccountModel, i) for i in new_balances]
        for row in rows:
            row.balance = new_balances[row.id]
        await self._session.commit()
        return tuple(Account(r.id, r.holder, r.balance) for r in rows)


class TransferService:
    def __init__(self, repo: TransferRepository):
        self._repo = repo

    async def transfer(self, from_id: int, to_id: int, amount: float) -> tuple[Account, ...] | None:
        '''
        none when an account is missing
        valueerror when the sender has too little
        '''
        from_acc, to_acc = await self._repo.get_pair(from_id, to_id)
        if from_acc is None or to_acc is None:
            return None
        if amount > from_acc.balance:
            raise ValueError(f"not enough money: balance is {from_acc.balance}, tried to send {amount}")
        return await self._repo.save_balances({from_id: from_acc.balance - amount, to_id: to_acc.balance + amount})
'''
same four-layer shape as accounts:
    TransferRepository is the contract (abstract class), two methods: get_pair and save_balances
    SqlAlchemyTransferRepository keeps the contract with postgres, save_balances changes both rows then does one commit
    TransferService has the rules: missing account -> None, not enough money -> ValueError
    get_transfer_service builds the service with the sqlalchemy repository, same idea as get_account_service
    the route only calls service.transfer and turns None into 404 and ValueError into 400, no sqlalchemy in the router any more
added "balances" to the response so the new balances are visible

before, in postgres:

     id |    holder    | balance 
    ----+--------------+---------
      1 | Ravi Kumar   |    5000
      2 | Priya Shah   |    3000
      3 | Anjali Mehta |   12500
    (3 rows)

try_it_out 1:
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 1,
        "to_account_id": 2,
        "amount": 500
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
                "amount": 500
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (200):
    {
        "status": "ok",
        "transfer": {
            "from_account_id": 1,
            "to_account_id": 2,
            "amount": 500.0
        },
        "balances": {
            "1": 4500.0,
            "2": 3500.0
        }
    }

try_it_out 2:
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 2,
        "to_account_id": 1,
        "amount": 99999
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 2,
                "to_account_id": 1,
                "amount": 99999
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (400; Error: Bad Request):
    {
        "detail": "not enough money: balance is 3500.0, tried to send 99999.0"
    }

try_it_out 3:
    X-API-Key: topsecret123
    edit_value:
    {
        "from_account_id": 1,
        "to_account_id": 42,
        "amount": 10
    }   --> execute

    curl:
        curl -X 'POST' \
        'http://127.0.0.1:8000/transfers' \
        -H 'accept: application/json' \
        -H 'X-API-Key: topsecret123' \
        -H 'Content-Type: application/json' \
        -d '{
                "from_account_id": 1,
                "to_account_id": 42,
                "amount": 10
            }'

    request url: http://127.0.0.1:8000/transfers
    response body (404; Error: Not Found):
    {
        "detail": "One or both accounts not found"
    }

after, in postgres:

     id |    holder    | balance 
    ----+--------------+---------
      1 | Ravi Kumar   |    4500
      2 | Priya Shah   |    3500
      3 | Anjali Mehta |   12500
    (3 rows)

the 500 went from 1 to 2 and both rows were saved by one commit
the too-big transfer was stopped by the service before anything was written (400), the missing account gave 404
note: the doc 04 route had no "not enough money" check at all, the service added it (doc 08 does this with InsufficientFundsError)
'''


# dependencies.py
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


def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
    return SqlAlchemyAccountRepository(db)


def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
    return AccountService(repo)


def get_transfer_service(db: AsyncSession = Depends(get_db)) -> TransferService:
    return TransferService(SqlAlchemyTransferRepository(db))


#4. Reproduce the "fresh instance" bug yourself, on purpose, in a new spot.
class NoteStore:
    '''
    a second in-memory store: notes per account, kept in a dict
    '''

    def __init__(self):
        self.notes: dict[int, list[str]] = {}


real_note_store = NoteStore()


def get_note_store() -> NoteStore:
    return real_note_store
'''
made a second in-memory store: NoteStore, notes per account in a dict, with the dependency get_note_store
the real get_note_store returns one module-level NoteStore, so it already works; the bug comes from the override

    """
    q4: the notes store, overridden two ways, inside one TestClient
    """
    import importlib

    from fastapi.testclient import TestClient

    m = importlib.import_module("06 fastapi layered architecture and repository pattern")

    with TestClient(m.app) as client:
        print("the bug: a lambda that builds a new NoteStore every time it is called")
        m.app.dependency_overrides[m.get_note_store] = lambda: m.NoteStore()
        print("   POST note ->", client.post("/accounts/1/notes", json={"text": "called about card"}).json())
        print("   POST note ->", client.post("/accounts/1/notes", json={"text": "card sent"}).json())
        print("   GET notes ->", client.get("/accounts/1/notes").json())

        print("the fix: build one NoteStore, the lambda returns that same one every time")
        shared_store = m.NoteStore()
        m.app.dependency_overrides[m.get_note_store] = lambda: shared_store
        print("   POST note ->", client.post("/accounts/1/notes", json={"text": "called about card"}).json())
        print("   POST note ->", client.post("/accounts/1/notes", json={"text": "card sent"}).json())
        print("   GET notes ->", client.get("/accounts/1/notes").json())
    m.app.dependency_overrides.clear()

    output:
        the bug: a lambda that builds a new NoteStore every time it is called
           POST note -> {'account_id': 1, 'notes': ['called about card']}
           POST note -> {'account_id': 1, 'notes': ['card sent']}
           GET notes -> {'account_id': 1, 'notes': []}
        the fix: build one NoteStore, the lambda returns that same one every time
           POST note -> {'account_id': 1, 'notes': ['called about card']}
           POST note -> {'account_id': 1, 'notes': ['called about card', 'card sent']}
           GET notes -> {'account_id': 1, 'notes': ['called about card', 'card sent']}

the bug: lambda: m.NoteStore() runs on every request, so every request gets a new empty store
the first note was saved into a store that was thrown away right after, the second post started from empty again, the get found nothing
the fix: build the store once outside the lambda, the lambda only returns it, so all requests share the same one
same thing doc 06 section 14 found with InMemoryAccountRepository
'''


# routers/accounts.py
router_accounts = APIRouter(prefix="/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    holder: str = Field(min_length=2, max_length=50)
    balance: float = Field(ge=0)


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    holder: str
    balance: float


class NoteIn(BaseModel):
    text: str


@router_accounts.get("", response_model=list[AccountOut])
async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
    return await service.list_accounts(pagination.skip, pagination.limit)


@router_accounts.get("/{account_id}", response_model=AccountOut)
async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
    account = await service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


@router_accounts.post("", status_code=201, response_model=AccountOut)
async def create_account(account_in: AccountIn, service: AccountService = Depends(get_account_service)):
    return await service.create_account(account_in.holder, account_in.balance)


# used in Q2
@router_accounts.patch("/{account_id}/balance", response_model=AccountOut)
async def update_balance(account_id: int, new_balance: float, service: AccountService = Depends(get_account_service)):
    '''
    http only: the overdraft rule is in the service, this turns its answer into http
    '''
    try:
        account = await service.update_balance(account_id, new_balance)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if account is None:
        raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
    return account


# used in Q4
@router_accounts.post("/{account_id}/notes", status_code=201)
async def add_note(account_id: int, note: NoteIn, store: NoteStore = Depends(get_note_store)):
    store.notes.setdefault(account_id, []).append(note.text)
    return {"account_id": account_id, "notes": store.notes[account_id]}


@router_accounts.get("/{account_id}/notes")
async def list_notes(account_id: int, store: NoteStore = Depends(get_note_store)):
    return {"account_id": account_id, "notes": store.notes.get(account_id, [])}


# routers/transfers.py, now through TransferService (Q1)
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
async def create_transfer(transfer: TransferRequest, service: TransferService = Depends(get_transfer_service)):
    '''
    no sqlalchemy here any more, only the service
    '''
    try:
        result = await service.transfer(transfer.from_account_id, transfer.to_account_id, transfer.amount)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if result is None:
        raise HTTPException(status_code=404, detail="One or both accounts not found")
    return {"status": "ok", "transfer": transfer.model_dump(), "balances": {a.id: a.balance for a in result}}


#5. Make get_account_service itself overridable instead of get_account_repository.
'''
    """
    q5: override get_account_service instead of get_account_repository, inside one TestClient
    """
    import importlib

    from fastapi.testclient import TestClient

    m = importlib.import_module("06 fastapi layered architecture and repository pattern")


    class AlwaysRefusesService(m.AccountService):
        """
        a fake service: same methods, but its business logic is replaced
        """
        async def create_account(self, holder, balance):
            raise ValueError("account opening is closed today")


    def run(client, label):
        created = client.post("/accounts", json={"holder": "Service Sam", "balance": 10}).json()
        listed = client.get("/accounts").json()
        print(f"{label}\n   POST /accounts -> {created}\n   GET /accounts  -> {listed}")
        m.app.dependency_overrides.clear()


    with TestClient(m.app, raise_server_exceptions=False) as client:
        m.app.dependency_overrides[m.get_account_service] = lambda: m.AccountService(m.InMemoryAccountRepository())
        run(client, "1. exactly as the question says: lambda: AccountService(InMemoryAccountRepository())")

        shared_service = m.AccountService(m.InMemoryAccountRepository())
        m.app.dependency_overrides[m.get_account_service] = lambda: shared_service
        run(client, "2. one shared service, built once")

        shared_repo = m.InMemoryAccountRepository()
        m.app.dependency_overrides[m.get_account_repository] = lambda: shared_repo
        run(client, "3. for comparison: one shared repository, overriding get_account_repository")

        m.app.dependency_overrides[m.get_account_service] = lambda: AlwaysRefusesService(m.InMemoryAccountRepository())
        r = client.post("/accounts", json={"holder": "Service Sam", "balance": 10})
        print(f"4. a fake service whose create_account always refuses\n   POST /accounts -> {r.status_code} {r.text}")
    m.app.dependency_overrides.clear()

    output:
        1. exactly as the question says: lambda: AccountService(InMemoryAccountRepository())
           POST /accounts -> {'id': 1, 'holder': 'Service Sam', 'balance': 10.0}
           GET /accounts  -> []
        2. one shared service, built once
           POST /accounts -> {'id': 1, 'holder': 'Service Sam', 'balance': 10.0}
           GET /accounts  -> [{'id': 1, 'holder': 'Service Sam', 'balance': 10.0}]
        3. for comparison: one shared repository, overriding get_account_repository
           POST /accounts -> {'id': 1, 'holder': 'Service Sam', 'balance': 10.0}
           GET /accounts  -> [{'id': 1, 'holder': 'Service Sam', 'balance': 10.0}]
        4. a fake service whose create_account always refuses
           POST /accounts -> 500 Internal Server Error

exactly as written in the question, lambda: AccountService(InMemoryAccountRepository()) has the Q4 bug:
    a new service with a new empty repository on every request, so the list after the post is empty
with one shared service (2) it works, and the result is exactly the same as overriding the repository (3)
why the same: get_account_service normally builds AccountService(repo); overriding it just skips that step,
    the service it returns still has the same code and an in-memory repository inside, so the route sees the same thing

when to override the service instead of the repository:
    when the business logic itself should be fake, not only the data, like 4: a service that refuses every new account
    or when the real service needs something slow or outside, like calling a payments api or sending an email, and the test should not do that
    overriding the repository only swaps where data is kept, the real rules still run
    in 4 the route does not catch ValueError on create, so it became a 500, the fake service really changed what the app does
'''


# main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    '''
    added so this one file runs on its own: makes the table if it is missing
    the real project makes tables with alembic (doc 05)
    '''
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Demo Accounts API - layered", lifespan=lifespan)
app.include_router(router_accounts)
app.include_router(router_transfers)

'''
to run the code and try the execution:
   needs postgres with the fastapi_layers database (the table is created on startup if missing)
   PS D:\interview prep\fast_api\practice> uvicorn "06 fastapi layered architecture and repository pattern:app" --reload

   open http://127.0.0.1:8000/docs -> SwaggerUI

   q3_json_repo.py, q4_fresh_instance.py and q5_override_service.py are the scripts in Q3, Q4 and Q5, saved as their own files, they need no server
   each script uses one TestClient block only: a second TestClient in the same script made the lifespan fail with "attached to a different loop", the same problem doc 10 explains

   the outputs above were captured by sending the same curl commands swagger shows, to a real running uvicorn
'''
