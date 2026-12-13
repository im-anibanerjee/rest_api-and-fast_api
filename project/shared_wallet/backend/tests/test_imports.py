import io
from datetime import datetime

import openpyxl

STATEMENT = b"""date,description,amount,category
2027-01-02,Milk,60,Groceries
03/01/2027,Electricity bill,"1,500.50",electricity
2027-01-04,,100,
2027-13-01,Bad date,100,
2027-01-05,Refund,-50,
2027-01-02,Milk,60,Groceries
2027-01-06,Snacks,80,Snacks
2027-02-01,Next month,10,
"""


def upload(api, flat, user, name, content):
    """ posts a file to the import endpoint as multipart form data """
    return api.post(user, f"{flat.url}/imports", files={"file": (name, content)})


def test_csv_import_adds_good_rows_and_explains_the_rest(api, flat):
    """ 8 rows: 3 added, 5 skipped with reasons; each added row is paid by the uploader and split equally """
    started = upload(api, flat, "priya", "january.csv", STATEMENT)
    assert (started.status_code, started.json()["status"]) == (202, "pending")
    job = api.get("priya", f"{flat.url}/imports").json()[0]
    assert (job["status"], job["total_rows"], job["added"], job["skipped"]) == ("done", 8, 3, 5)
    assert job["problems"] == [
        {"row": 4, "reason": "empty description"},
        {"row": 5, "reason": "unreadable date"},
        {"row": 6, "reason": "amount is not a positive number"},
        {"row": 7, "reason": "duplicate"},
        {"row": 9, "reason": "date is in the future"},
    ]
    expenses = {e["description"]: e for e in api.get("ravi", f"{flat.url}/expenses").json()["items"]}
    assert {d: (e["amount_paise"], e["category_name"], e["paid_by_name"]) for d, e in expenses.items()} == {
        "Milk": (6000, "Groceries", "Priya"), "Electricity bill": (150050, "Electricity", "Priya"), "Snacks": (8000, "Other", "Priya"),
    }
    # ₹1,500.50 / 3 leaves 2 paise over; they go to the payer, priya (doc 1 section 8)
    assert {s["name"]: s["share_paise"] for s in expenses["Electricity bill"]["shares"]} == {"Ravi": 50016, "Priya": 50018, "Arjun": 50016}
    note = api.get("priya", "/notifications").json()["items"][0]
    assert note["message"] == "Priya imported january.csv: 3 added, 5 skipped"


def test_the_same_file_twice_adds_nothing(api, flat):
    """ every good row is now a duplicate """
    upload(api, flat, "priya", "january.csv", STATEMENT)
    upload(api, flat, "ravi", "january.csv", STATEMENT)
    second = api.get("ravi", f"{flat.url}/imports").json()[0]
    assert (second["added"], second["skipped"]) == (0, 8)
    assert api.get("ravi", f"{flat.url}/expenses").json()["total"] == 3


def test_excel_import(api, flat):
    """ real excel dates and numbers work too """
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["Date", "Description", "Amount"])
    sheet.append([datetime(2027, 1, 10), "Train tickets", 1234.5])
    sheet.append([datetime(2027, 1, 11), "Taxi", 300])
    data = io.BytesIO()
    book.save(data)
    upload(api, flat, "arjun", "jan.xlsx", data.getvalue())
    job = api.get("arjun", f"{flat.url}/imports").json()[0]
    assert (job["status"], job["added"]) == ("done", 2)
    amounts = sorted(e["amount_paise"] for e in api.get("arjun", f"{flat.url}/expenses").json()["items"])
    assert amounts == [30000, 123450]


def test_file_checks(api, flat):
    """ type, size and columns; viewers can't import """
    assert upload(api, flat, "ravi", "january.pdf", b"x").json()["detail"] == "Only .csv and .xlsx files can be imported"
    assert upload(api, flat, "ravi", "big.csv", b"x" * 1_000_001).json()["detail"] == "The file is larger than 1 MB"
    upload(api, flat, "ravi", "short.csv", b"date,amount\n2027-01-02,60\n")
    job = api.get("ravi", f"{flat.url}/imports").json()[0]
    assert (job["status"], job["problems"]) == ("failed", [{"row": 0, "reason": "missing columns: description"}])
    api.patch("ravi", f"{flat.url}/members/{flat.ids['arjun']}", json={"role": "viewer"})
    assert upload(api, flat, "arjun", "january.csv", STATEMENT).status_code == 403


def test_progress_is_sent_live(api, flat):
    """ the uploader's screen hears progress and the finish """
    with api.client.websocket_connect(f"/ws/wallets/{flat.id}?token={api.tokens['ravi']}") as socket:
        upload(api, flat, "priya", "january.csv", STATEMENT)
        messages = [socket.receive_json() for _ in range(2)]
    assert messages == [{"type": "import_progress", "import_id": 1, "row": 8, "total": 8},
                        {"type": "import_finished", "import_id": 1, "status": "done", "added": 3}]
