import asyncio
import os
from datetime import date
from types import SimpleNamespace

# these must be set before anything imports app.config, because settings are read once at import (fastapi doc 10)
os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:postgres@localhost/shared_wallet_test"
os.environ["TESTING"] = "true"
os.environ["RUN_SCHEDULER"] = "false"

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.core.deps import get_today
from app.main import app

# every test runs as if today were 15 january 2027, so dates and months never depend on the real clock
TODAY = date(2027, 1, 15)
TABLES = ("activity, budget_alerts, budgets, expense_shares, expenses, import_jobs, invites, memberships, "
          "notifications, recurring_bills, settlements, categories, wallets, users")


@pytest.fixture(scope="session", autouse=True)
def database():
    """ once per run: builds the test database with the real migration, so the migration is tested too """
    command.upgrade(Config("alembic.ini"), "head")


async def _truncate() -> None:
    """ empties every table and restarts ids at 1 """
    engine = create_async_engine(settings.database_url)
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE"))
    await engine.dispose()


@pytest.fixture
def client():
    """ a fresh, empty database and a test client with "today" pinned """
    asyncio.run(_truncate())
    app.dependency_overrides[get_today] = lambda: TODAY
    with TestClient(app) as test_client:
        yield test_client
    # without this, an override from one test leaks into the next (fastapi doc 10 section 7)
    app.dependency_overrides.clear()


class Api:
    """ makes tests read like steps: api.post("ravi", "/wallets", json={...}) sends as ravi """

    def __init__(self, client: TestClient):
        self.client = client
        self.tokens: dict[str, str] = {}
        self.ids: dict[str, int] = {}

    def register(self, username: str, password: str = "secret123") -> int:
        """ registers and logs in; remembers the token and id under the username """
        response = self.client.post("/auth/register", json={"username": username, "display_name": username.title(),
                                                             "email": f"{username}@example.com", "password": password})
        assert response.status_code == 201, response.text
        self.ids[username] = response.json()["id"]
        token = self.client.post("/auth/token", data={"username": username, "password": password}).json()["access_token"]
        self.tokens[username] = token
        return self.ids[username]

    def call(self, method: str, user: str | None, url: str, **kwargs):
        """ one request, with the user's bearer token if a user is given """
        headers = {"Authorization": f"Bearer {self.tokens[user]}"} if user else {}
        return self.client.request(method, url, headers=headers, **kwargs)

    def get(self, user, url, **kw):
        return self.call("GET", user, url, **kw)

    def post(self, user, url, **kw):
        return self.call("POST", user, url, **kw)

    def put(self, user, url, **kw):
        return self.call("PUT", user, url, **kw)

    def patch(self, user, url, **kw):
        return self.call("PATCH", user, url, **kw)

    def delete(self, user, url, **kw):
        return self.call("DELETE", user, url, **kw)


@pytest.fixture
def api(client) -> Api:
    """ the helper above, on a fresh database """
    return Api(client)


def join(api: Api, wallet_id: int, username: str, role: str = "member") -> None:
    """ the owner (ravi) invites someone and they accept """
    invite = api.post("ravi", f"/wallets/{wallet_id}/invites", json={"username": username, "role": role})
    assert invite.status_code == 201, invite.text
    assert api.post(username, f"/invites/{invite.json()['id']}/accept").status_code == 204


@pytest.fixture
def flat(api) -> SimpleNamespace:
    """ the doc 1 example: ravi owns "Flat 302", priya and arjun are members """
    for name in ("ravi", "priya", "arjun"):
        api.register(name)
    wallet_id = api.post("ravi", "/wallets", json={"name": "Flat 302"}).json()["id"]
    join(api, wallet_id, "priya")
    join(api, wallet_id, "arjun")
    categories = {c["name"]: c["id"] for c in api.get("ravi", f"/wallets/{wallet_id}/categories").json()}
    return SimpleNamespace(id=wallet_id, url=f"/wallets/{wallet_id}", cat=categories, ids=api.ids)


def add_expense(api: Api, flat, user: str, amount: int, paid_by: str, people: list[str], split_type: str = "equal",
                values: list[int] | None = None, category: str = "Groceries", day: date = TODAY, description: str = "Groceries"):
    """ posts an expense; amounts are paise, people are usernames """
    values = values or [0] * len(people)
    return api.post(user, f"{flat.url}/expenses", json={
        "description": description, "amount_paise": amount, "expense_date": day.isoformat(),
        "category_id": flat.cat[category], "paid_by_id": flat.ids[paid_by], "split_type": split_type,
        "shares": [{"user_id": flat.ids[p], "value": v} for p, v in zip(people, values)],
    })


def balances(api: Api, flat, user: str = "ravi") -> dict[str, int]:
    """ username -> balance in paise """
    names = {v: k for k, v in flat.ids.items()}
    return {names[b["user_id"]]: b["balance_paise"] for b in api.get(user, f"{flat.url}/balances").json()["balances"]}
