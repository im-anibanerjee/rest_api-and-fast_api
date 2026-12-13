import asyncio
from datetime import date

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.core.scheduler import run_jobs_once
from tests.conftest import add_expense

EVERYONE = ["ravi", "priya", "arjun"]


def test_activity_pages_and_filters(api, flat):
    """ newest first, 30 per page, filter by person or kind of change """
    for n in range(30):
        add_expense(api, flat, "priya" if n % 3 == 0 else "ravi", 100, "ravi", ["ravi"], description=f"Item {n}")
    first = api.get("arjun", f"{flat.url}/activity").json()
    assert (first["total"], len(first["items"]), first["page_size"]) == (35, 30, 30)
    assert first["items"][0]["summary"] == 'Ravi added "Item 29" ₹1.00, paid by Ravi'
    last = api.get("arjun", f"{flat.url}/activity?page=2").json()["items"]
    assert [e["action"] for e in last] == ["invite.accepted", "invite.sent", "invite.accepted", "invite.sent", "wallet.created"]
    assert api.get("arjun", f"{flat.url}/activity?actor_id={flat.ids['priya']}").json()["total"] == 11
    assert api.get("arjun", f"{flat.url}/activity?action=invite").json()["total"] == 4


def test_activity_cannot_be_changed(api, flat):
    """ append-only: there is no route to edit or delete a history line """
    assert api.put("ravi", f"{flat.url}/activity", json={}).status_code == 405
    assert api.delete("ravi", f"{flat.url}/activity").status_code == 405


def test_notifications_read_and_unread(api, flat):
    """ the bell's count, one read, all read; someone else's notification is 404 """
    add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
    add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
    bell = api.get("priya", "/notifications").json()
    # her invite plus the two expenses
    assert [n["kind"] for n in bell["items"]] == ["expense_added", "expense_added", "invite"]
    assert (bell["unread"], bell["items"][0]["link"]) == (3, f"{flat.url}/expenses/2")
    assert api.post("arjun", f"/notifications/{bell['items'][0]['id']}/read").status_code == 404
    api.post("priya", f"/notifications/{bell['items'][0]['id']}/read")
    assert api.get("priya", "/notifications").json()["unread"] == 2
    api.post("priya", "/notifications/read-all")
    assert api.get("priya", "/notifications").json()["unread"] == 0


async def _age_notifications(days: int) -> None:
    """ makes every notification look this many days old """
    engine = create_async_engine(settings.database_url)
    async with engine.begin() as conn:
        await conn.execute(text(f"UPDATE notifications SET created_at = now() - interval '{days} days'"))
    await engine.dispose()


def test_old_notifications_are_cleaned_up(api, flat):
    """ the scheduled job deletes notifications older than 90 days (2 invites, 2 joins, 2 expenses = 6) """
    add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
    asyncio.run(_age_notifications(89))
    assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 0
    asyncio.run(_age_notifications(91))
    assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 6
    assert api.get("priya", "/notifications").json() == {"items": [], "unread": 0}


def test_monthly_report(api, flat):
    """ totals by category with budget use, and by person: paid, share, difference """
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 200000})
    add_expense(api, flat, "ravi", 300000, "ravi", EVERYONE, category="Electricity", description="Electricity")
    add_expense(api, flat, "priya", 120000, "priya", EVERYONE)
    add_expense(api, flat, "priya", 99999, "priya", ["priya"], day=date(2026, 12, 31), description="December")
    report = api.get("arjun", f"{flat.url}/reports/monthly?month=2027-01").json()
    assert (report["total_paise"], report["expense_count"]) == (420000, 2)
    assert [(c["name"], c["spent_paise"], c["limit_paise"], c["percent"]) for c in report["by_category"]] == [
        ("Electricity", 300000, None, None), ("Groceries", 120000, 200000, 60)]
    assert [(p["name"], p["paid_paise"], p["share_paise"], p["difference_paise"]) for p in report["by_person"]] == [
        ("Arjun", 0, 140000, -140000), ("Priya", 120000, 140000, -20000), ("Ravi", 300000, 140000, 160000)]
    assert api.get("arjun", f"{flat.url}/reports/monthly?month=2027-13").json()["detail"] == "Month must look like 2027-01"
