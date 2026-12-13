from datetime import date

from app.core.deps import get_today
from app.core.scheduler import run_jobs_once
from tests.conftest import add_expense

EVERYONE = ["ravi", "priya", "arjun"]


def bill(api, flat, user="ravi", frequency="monthly", day=1, paid_by="ravi", people=EVERYONE, **extra):
    """ posts a recurring rent bill of ₹30,000 """
    return api.post(user, f"{flat.url}/recurring", json={
        "description": "Rent", "amount_paise": 3000000, "category_id": flat.cat["Rent"], "paid_by_id": flat.ids[paid_by],
        "split_type": "equal", "shares": [{"user_id": flat.ids[p]} for p in people], "frequency": frequency, "day": day, **extra,
    })


def run(api, day: date) -> int:
    """ runs the scheduled job as if it were that day, inside the test client's event loop """
    return api.client.portal.call(run_jobs_once, day)["recurring_added"]


def rent_dates(api, flat) -> list[str]:
    """ the dates of every rent expense, oldest first """
    items = api.get("ravi", f"{flat.url}/expenses?category_id={flat.cat['Rent']}").json()["items"]
    return sorted(e["expense_date"] for e in items)


def test_only_the_owner_adds_bills_and_day_rules(api, flat):
    """ owner only; monthly day 1-28, weekly 0-6; no start date in the past """
    assert bill(api, flat, user="priya").status_code == 403
    assert bill(api, flat, day=29).status_code == 422
    assert bill(api, flat, frequency="weekly", day=7).status_code == 422
    assert bill(api, flat, start_date="2027-01-01").json()["detail"] == "The start date can't be in the past"
    created = bill(api, flat)
    assert (created.status_code, created.json()["next_due_date"], created.json()["status"]) == (201, "2027-02-01", "active")


def test_added_once_on_the_due_date_even_if_the_job_runs_twice(api, flat):
    """ "never twice": the second run that day finds nothing due """
    bill(api, flat)
    assert run(api, date(2027, 1, 31)) == 0
    assert run(api, date(2027, 2, 1)) == 1
    assert run(api, date(2027, 2, 1)) == 0
    assert rent_dates(api, flat) == ["2027-02-01"]
    entry = api.get("ravi", f"{flat.url}/activity").json()["items"][0]
    assert (entry["actor_name"], entry["summary"]) == ("Shared Wallet", 'Recurring bill added "Rent" ₹30,000.00, paid by Ravi')


def test_catch_up_after_the_server_was_off(api, flat):
    """ three missed months are added at the next run """
    bill(api, flat)
    assert run(api, date(2027, 4, 10)) == 3
    assert rent_dates(api, flat) == ["2027-02-01", "2027-03-01", "2027-04-01"]
    assert api.get("ravi", f"{flat.url}/recurring").json()[0]["next_due_date"] == "2027-05-01"


def test_weekly_bill(api, flat):
    """ 15 jan 2027 is a friday (day 4), so it's due today and then every 7 days """
    created = bill(api, flat, frequency="weekly", day=4).json()
    assert created["next_due_date"] == "2027-01-15"
    assert run(api, date(2027, 1, 29)) == 3


def test_payer_no_longer_a_member_pauses_the_bill(api, flat):
    """ the bill is paused and the owner is told; it can't resume until fixed """
    created = bill(api, flat, paid_by="priya").json()
    api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
    assert run(api, date(2027, 2, 1)) == 0
    bills = api.get("ravi", f"{flat.url}/recurring").json()
    assert bills[0]["status"] == "paused"
    note = api.get("ravi", "/notifications").json()["items"][0]
    assert (note["kind"], note["message"]) == ("recurring_paused", 'The recurring bill "Rent" was paused: Priya is no longer a member')
    resume = api.patch("ravi", f"{flat.url}/recurring/{created['id']}/status", json={"status": "active"})
    assert resume.json()["detail"] == "Priya can't pay: only owners and members can"


def test_pause_resume_and_stop(api, flat):
    """ resuming skips the dates missed while paused; a stopped bill can't change """
    created = bill(api, flat).json()
    url = f"{flat.url}/recurring/{created['id']}"
    api.patch("ravi", f"{url}/status", json={"status": "paused"})
    assert run(api, date(2027, 2, 1)) == 0
    # pretend the owner resumes it on 10 march; the conftest client fixture clears this override afterwards
    api.client.app.dependency_overrides[get_today] = lambda: date(2027, 3, 10)
    resumed = api.patch("ravi", f"{url}/status", json={"status": "active"}).json()
    assert (resumed["status"], resumed["next_due_date"]) == ("active", "2027-04-01")
    api.patch("ravi", f"{url}/status", json={"status": "stopped"})
    assert api.patch("ravi", f"{url}/status", json={"status": "active"}).json()["detail"] == "A stopped bill can't be changed"


def test_edit_applies_from_the_next_due_date(api, flat):
    """ already-added expenses keep the old amount """
    created = bill(api, flat).json()
    run(api, date(2027, 2, 1))
    body = {"description": "Rent", "amount_paise": 3300000, "category_id": flat.cat["Rent"], "paid_by_id": flat.ids["ravi"],
            "split_type": "equal", "shares": [{"user_id": flat.ids[p]} for p in EVERYONE], "frequency": "monthly", "day": 1}
    edited = api.put("ravi", f"{flat.url}/recurring/{created['id']}", json=body)
    assert edited.status_code == 200
    run(api, date(2027, 3, 1))
    amounts = [e["amount_paise"] for e in api.get("ravi", f"{flat.url}/expenses").json()["items"]]
    assert amounts == [3300000, 3000000]
    assert api.get("ravi", f"{flat.url}/activity?action=recurring.edited").json()["items"][0]["changes"] == {"amount": ["₹30,000.00", "₹33,000.00"]}


def test_recurring_expenses_count_towards_budgets(api, flat):
    """ a bill can trigger a budget alert like any expense """
    api.put("ravi", f"{flat.url}/budgets/{flat.cat['Rent']}", json={"limit_paise": 3000000})
    bill(api, flat)
    add_expense(api, flat, "ravi", 100, "ravi", ["ravi"], category="Rent")
    run(api, date(2027, 2, 1))
    items = api.get("arjun", "/notifications").json()["items"]
    messages = [n["message"] for n in reversed(items) if n["kind"] == "budget_alert"]
    assert messages == ["Rent has passed 80% of its 2027-02 budget: ₹30,000.00 of ₹30,000.00",
                        "Rent has reached its 2027-02 budget: ₹30,000.00 of ₹30,000.00"]
