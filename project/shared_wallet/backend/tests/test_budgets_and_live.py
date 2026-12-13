from datetime import date

import pytest
from starlette.websockets import WebSocketDisconnect

from tests.conftest import add_expense, join

EVERYONE = ["ravi", "priya", "arjun"]


def alerts(api, user: str) -> list[str]:
    """ the user's budget-alert notification messages, oldest first """
    items = api.get(user, "/notifications").json()["items"]
    return [n["message"] for n in reversed(items) if n["kind"] == "budget_alert"]


def test_alerts_fire_once_at_80_and_once_at_100(api, flat):
    """ ₹1,000 limit: ₹850 crosses 80%, ₹1,050 crosses 100%, more spending sends nothing new """
    assert api.put("priya", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000}).status_code == 403
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000})
    add_expense(api, flat, "ravi", 50000, "ravi", EVERYONE)
    assert alerts(api, "priya") == []
    add_expense(api, flat, "priya", 35000, "priya", EVERYONE)
    add_expense(api, flat, "arjun", 1000, "arjun", EVERYONE)
    add_expense(api, flat, "arjun", 19000, "arjun", EVERYONE)
    add_expense(api, flat, "arjun", 5000, "arjun", EVERYONE)
    assert alerts(api, "priya") == [
        "Groceries has passed 80% of its 2027-01 budget: ₹850.00 of ₹1,000.00",
        "Groceries has reached its 2027-01 budget: ₹1,050.00 of ₹1,000.00",
    ]
    status = api.get("arjun", f"{flat.url}/budgets").json()
    assert status == {"month": "2027-01", "items": [{"category_id": flat.cat["Groceries"], "category_name": "Groceries",
                                                     "limit_paise": 100000, "spent_paise": 110000, "percent": 110}]}


def test_a_new_month_can_alert_again(api, flat):
    """ the once-only rule is per category per month """
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Rent']}", json={"limit_paise": 1000})
    add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Rent", day=date(2026, 12, 5))
    add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Rent", day=date(2027, 1, 5))
    assert [m.split(" budget")[0] for m in alerts(api, "ravi")] == [
        "Rent has passed 80% of its 2026-12", "Rent has reached its 2026-12",
        "Rent has passed 80% of its 2027-01", "Rent has reached its 2027-01",
    ]


def test_dashboard(api, flat):
    """ my balance, this month's budget bars, the five newest expenses """
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000})
    for n in range(7):
        add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE, description=f"Item {n}")
    board = api.get("priya", f"{flat.url}/dashboard").json()
    assert (board["month"], board["my_balance_paise"], board["budgets"][0]["percent"]) == ("2027-01", -7000, 21)
    assert [e["description"] for e in board["latest_expenses"]] == ["Item 6", "Item 5", "Item 4", "Item 3", "Item 2"]


def test_live_messages_reach_people_with_the_wallet_open(api, flat):
    """ after the commit, everyone on the wallet's socket hears about the expense and the alert """
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 10000})
    with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['priya']}") as wallet_socket, \
         api.client.websocket_connect(f"/ws/me?token={api.tokens['priya']}") as bell:
        expense = add_expense(api, flat, "ravi", 9000, "ravi", EVERYONE).json()
        assert wallet_socket.receive_json() == {"type": "expense_added", "expense_id": expense["id"]}
        assert wallet_socket.receive_json() == {"type": "budget_alert", "category": "Groceries", "percent": 90, "level": 80}
        assert bell.receive_json()["kind"] == "expense_added"
        assert bell.receive_json()["kind"] == "budget_alert"


def test_sockets_need_a_good_token_and_membership(api, flat):
    """ a bad token or a stranger is turned away with code 1008 """
    api.register("stranger")
    for url in (f"/ws/wallets/{flat.id}?token=garbage", f"/ws/wallets/{flat.id}?token={api.tokens['stranger']}", "/ws/me"):
        with pytest.raises(WebSocketDisconnect) as refused:
            with api.client.websocket_connect(url):
                pass
        assert refused.value.code == 1008


def test_viewers_can_listen(api, flat):
    """ viewers can't change anything, but they see changes live """
    api.register("meera")
    join(api, flat.id, "meera", "viewer")
    with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['meera']}") as socket:
        api.post("ravi", f"{flat.url}/categories", json={"name": "Gas"})
        assert socket.receive_json() == {"type": "categories_changed"}
