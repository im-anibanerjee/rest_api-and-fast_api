from datetime import date

from tests.conftest import TODAY, add_expense, balances

EVERYONE = ["ravi", "priya", "arjun"]


def shares(response) -> dict[str, int]:
    """ name -> share in paise, from an expense response """
    return {s["name"].lower(): s["share_paise"] for s in response.json()["shares"]}


def test_equal_split_leftover_goes_to_payer(api, flat):
    """ ₹100 / 3 paid by Ravi: Ravi ₹33.34, the others ₹33.33 (doc 1 section 8) """
    response = add_expense(api, flat, "ravi", 10000, "ravi", EVERYONE)
    assert response.status_code == 201
    assert shares(response) == {"ravi": 3334, "priya": 3333, "arjun": 3333}


def test_leftover_goes_to_first_person_when_payer_not_in_split(api, flat):
    """ Ravi pays for Priya and Arjun only """
    assert shares(add_expense(api, flat, "ravi", 10001, "ravi", ["priya", "arjun"])) == {"priya": 5001, "arjun": 5000}


def test_exact_split_must_add_up(api, flat):
    """ exact amounts must equal the total to the paisa """
    wrong = add_expense(api, flat, "ravi", 90000, "ravi", ["ravi", "priya"], "exact", [50000, 30000])
    assert wrong.status_code == 422
    assert wrong.json() == {"error": "rule_broken", "detail": "Exact shares add up to ₹800.00, but the amount is ₹900.00"}
    right = add_expense(api, flat, "ravi", 90000, "ravi", ["ravi", "priya"], "exact", [60000, 30000])
    assert shares(right) == {"ravi": 60000, "priya": 30000}


def test_percent_split(api, flat):
    """ percentages are basis points (1% = 100) and must add up to 100% """
    assert add_expense(api, flat, "ravi", 100000, "ravi", EVERYONE, "percent", [2000, 4000, 3000]).json()["detail"] == "Percentages must add up to 100"
    right = add_expense(api, flat, "priya", 100000, "ravi", EVERYONE, "percent", [2000, 4000, 4000])
    assert shares(right) == {"ravi": 20000, "priya": 40000, "arjun": 40000}


def test_field_rules(api, flat):
    """ no future dates, amount above zero and at most ₹10,00,000 """
    assert add_expense(api, flat, "ravi", 100, "ravi", ["ravi"], day=date(2027, 1, 16)).json()["detail"] == "The date can't be in the future"
    assert add_expense(api, flat, "ravi", 0, "ravi", ["ravi"]).status_code == 422
    assert add_expense(api, flat, "ravi", 10_00_000 * 100 + 1, "ravi", ["ravi"]).status_code == 422
    assert add_expense(api, flat, "ravi", 10_00_000 * 100, "ravi", ["ravi"]).status_code == 201


def edit(api, flat, user, expense, **changes):
    """ PUT the expense back with some fields changed """
    body = {k: expense[k] for k in ("description", "amount_paise", "expense_date", "category_id", "paid_by_id", "split_type", "version")}
    body["shares"] = [{"user_id": s["user_id"], "value": s["value"]} for s in expense["shares"]]
    body.update(changes)
    return api.put(user, f"{flat.url}/expenses/{expense['id']}", json=body)


def test_who_can_edit(api, flat):
    """ members edit only what they added; the owner edits anything """
    priyas = add_expense(api, flat, "priya", 6000, "priya", EVERYONE).json()
    refused = edit(api, flat, "arjun", priyas, amount_paise=9000)
    assert refused.status_code == 403
    assert refused.json()["detail"] == "You can only edit expenses you added"
    assert edit(api, flat, "priya", priyas, amount_paise=9000).status_code == 200
    latest = api.get("ravi", f"{flat.url}/expenses/{priyas['id']}").json()
    assert edit(api, flat, "ravi", latest, description="Veg").json()["description"] == "Veg"


def test_two_people_saving_the_same_version(api, flat):
    """ the second save with the old version number is refused """
    expense = add_expense(api, flat, "ravi", 6000, "ravi", EVERYONE).json()
    assert edit(api, flat, "ravi", expense, amount_paise=9000).json()["version"] == 2
    clash = edit(api, flat, "ravi", expense, amount_paise=12000)
    assert clash.status_code == 409
    assert clash.json()["detail"] == "This expense was changed by someone else, reload it"


def test_edit_history_has_old_and_new_values(api, flat):
    """ the activity line for an edit lists what changed """
    expense = add_expense(api, flat, "ravi", 90000, "ravi", EVERYONE).json()
    edit(api, flat, "ravi", expense, amount_paise=95000)
    entry = api.get("arjun", f"{flat.url}/activity").json()["items"][0]
    assert entry["action"] == "expense.edited"
    assert entry["changes"] == {
        "amount": ["₹900.00", "₹950.00"],
        "split": ["equal: Ravi ₹300.00, Priya ₹300.00, Arjun ₹300.00", "equal: Ravi ₹316.68, Priya ₹316.66, Arjun ₹316.66"],
    }


def test_delete_is_soft(api, flat):
    """ a deleted expense stops counting but stays findable and in the history """
    expense = add_expense(api, flat, "ravi", 30000, "ravi", EVERYONE).json()
    assert balances(api, flat)["ravi"] == 20000
    assert api.delete("arjun", f"{flat.url}/expenses/{expense['id']}").status_code == 403
    assert api.delete("ravi", f"{flat.url}/expenses/{expense['id']}").status_code == 204
    assert balances(api, flat) == {"ravi": 0, "priya": 0, "arjun": 0}
    assert api.get("ravi", f"{flat.url}/expenses").json()["total"] == 0
    assert api.get("ravi", f"{flat.url}/expenses?include_deleted=true").json()["items"][0]["deleted"] is True
    assert api.delete("ravi", f"{flat.url}/expenses/{expense['id']}").status_code == 404
    assert api.get("ravi", f"{flat.url}/activity").json()["items"][0]["action"] == "expense.deleted"


def test_filters_and_pages(api, flat):
    """ 20 per page, newest first, and every filter """
    for n in range(1, 26):
        add_expense(api, flat, "ravi", n * 100, "ravi" if n % 2 else "priya", EVERYONE, day=date(2027, 1, 1 + n % 15),
                    description=f"Item {n}", category="Groceries" if n <= 20 else "Rent")
    page1 = api.get("ravi", f"{flat.url}/expenses").json()
    page2 = api.get("ravi", f"{flat.url}/expenses?page=2").json()
    assert (page1["total"], len(page1["items"]), len(page2["items"])) == (25, 20, 5)
    dates = [e["expense_date"] for e in page1["items"] + page2["items"]]
    assert dates == sorted(dates, reverse=True)
    def count(query):
        return api.get("ravi", f"{flat.url}/expenses?{query}").json()["total"]
    assert count(f"category_id={flat.cat['Rent']}") == 5
    assert count(f"paid_by_id={flat.ids['priya']}") == 12
    assert count("amount_min=1000&amount_max=1500") == 6
    assert count("q=item 2") == 7
    assert count("date_from=2027-01-10&date_to=2027-01-12") == 5


def test_balances_add_up_to_zero_and_suggestions_clear_them(api, flat):
    """ doc 1 section 9's example (arjun plays ani): ₹3,000 electricity paid by ravi, ₹1,200 groceries paid by priya """
    add_expense(api, flat, "ravi", 300000, "ravi", EVERYONE, category="Electricity", description="Electricity")
    add_expense(api, flat, "priya", 120000, "priya", EVERYONE)
    before = balances(api, flat)
    assert before == {"arjun": -140000, "ravi": 160000, "priya": -20000}
    assert sum(before.values()) == 0
    suggestions = api.get("ravi", f"{flat.url}/balances").json()["suggestions"]
    assert [(s["from_name"], s["to_name"], s["amount_paise"]) for s in suggestions] == [("Arjun", "Ravi", 140000), ("Priya", "Ravi", 20000)]
    for s in suggestions:
        assert api.post("ravi", f"{flat.url}/settlements", json={"from_user_id": s["from_user_id"], "to_user_id": s["to_user_id"],
                                                                "amount_paise": s["amount_paise"], "settled_on": TODAY.isoformat()}).status_code == 201
    assert balances(api, flat) == {"ravi": 0, "priya": 0, "arjun": 0}


def test_settle_up_rules(api, flat):
    """ members only record payments they're in; the owner records any; two different people """
    body = {"from_user_id": flat.ids["arjun"], "to_user_id": flat.ids["ravi"], "amount_paise": 500, "settled_on": "2027-01-15"}
    assert api.post("priya", f"{flat.url}/settlements", json=body).json()["detail"] == "You can only record payments you're part of"
    same = {**body, "to_user_id": flat.ids["arjun"]}
    assert api.post("arjun", f"{flat.url}/settlements", json=same).json()["detail"] == "A payment needs two different people"
    made = api.post("arjun", f"{flat.url}/settlements", json=body).json()
    assert (made["from_name"], made["to_name"]) == ("Arjun", "Ravi")
    assert api.delete("priya", f"{flat.url}/settlements/{made['id']}").status_code == 403
    assert api.delete("ravi", f"{flat.url}/settlements/{made['id']}").status_code == 204
    assert balances(api, flat)["arjun"] == 0
