# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 7 of 14)

This is part 7 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- **part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57** (this part)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `backend/app/services/` do, in one line? → [the `backend/app/services/` file list](#folder-backendappservices-4-files)
- What does `recurring.py` in `backend/app/services/` do, line by line? → [section 54](#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job)
- What does `imports.py` in `backend/app/services/` do, line by line? → [section 55](#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background)
- What does `history.py` in `backend/app/services/` do, line by line? → [section 56](#56-backendappserviceshistorypy-the-activity-history-and-the-bell)
- What does `reports.py` in `backend/app/services/` do, line by line? → [section 57](#57-backendappservicesreportspy-the-monthly-report)

---

## Folder: `backend/app/services/` (4 files)

The business rules, second half (2 of 2): recurring bills, statement imports, history and notifications, reports.

**The files in this folder, in the order they are explained:**

- [`recurring.py`](#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) — `schedule_text`, `RecurringService` (create, update, pause/resume/stop, `run_due` and `_catch_up`) and `_diff`.
- [`imports.py`](#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) — `read_rows`, `parse_date`, `parse_amount`, `ImportService` (`start`, `process`, `_process`) and `run_import`.
- [`history.py`](#56-backendappserviceshistorypy-the-activity-history-and-the-bell) — `ActivityService.page` and `NotificationService` (`mine`, `mark_read`, `mark_all_read`, `cleanup`).
- [`reports.py`](#57-backendappservicesreportspy-the-monthly-report) — `ReportService.monthly`: totals by category (with budget use) and by person.

## 54. `backend/app/services/recurring.py`: recurring bills and the scheduled job

### Simple version

A recurring bill is an expense template with a schedule ("rent, monthly on day 5"). The owner manages the bills. A **scheduled job** (`run_due`) wakes up regularly, finds the bills that are due, and turns each missed due date into a real expense, exactly once. If the payer or someone in the split has left the wallet, the bill is paused instead and the owner is told.

### Real-life example

A standing order at a bank, with a clerk who checks the list every morning. If the machine was off for two months, the clerk adds both missed payments, one for each due date, never twice. If the person who pays has left the club, the clerk pins a note to the standing order: "paused, tell the owner".

### Real-world use case

Work that happens **without a request** needs three safeguards, and all three appear here: a **lock** so two workers do not take the same bill, a **unique occurrence** so a due date can never be added twice, and **catch-up** so a downtime does not lose payments.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import logging
  2  from datetime import date
  3  
  4  from app.core.deps import WalletAccess
  5  from app.core.errors import Conflict, NotFound, RuleBroken
  6  from app.domain.money import format_rupees
  7  from app.domain.roles import Role
  8  from app.domain.schedule import Frequency, first_due_on_or_after, next_due
  9  from app.models import Expense, RecurringBill, Wallet
 10  from app.repositories.categories import CategoryRepository
 11  from app.repositories.expenses import ExpenseRepository
 12  from app.repositories.recurring import RecurringRepository
 13  from app.repositories.users import UserRepository
 14  from app.repositories.wallets import WalletRepository
 15  from app.schemas.expenses import ShareIn
 16  from app.schemas.recurring import RecurringIn, RecurringOut
 17  from app.services.base import BaseService, ensure_open, require_owner
 18  from app.services.budgets import check_budget
 19  from app.services.expenses import announce_new_expense, build_shares
 20  
 21  log = logging.getLogger("shared_wallet")
 22  WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 23  
 24  
 25  def schedule_text(bill: RecurringBill) -> str:
 26      """ "monthly on day 1" or "weekly on Friday", for history lines """
 27      return f"monthly on day {bill.day}" if bill.frequency == Frequency.MONTHLY else f"weekly on {WEEKDAYS[bill.day]}"
 28  
 29  
 30  class RecurringService(BaseService):
 31      """ recurring bills, and the scheduled job that turns due bills into expenses """
 32  
 33      def __init__(self, db):
 34          super().__init__(db)
 35          self.bills = RecurringRepository(db)
 36  
 37      async def _validate(self, access: WalletAccess, data: RecurringIn) -> None:
 38          """ the same checks as an expense: a visible category, money people, a split that adds up """
 39          category = await CategoryRepository(self.db).get(access.wallet.id, data.category_id)
 40          if category is None or category.hidden:
 41              raise RuleBroken("Pick one of this wallet's visible categories")
 42          await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)
 43  
 44      async def _out(self, bills: list[RecurringBill]) -> list[RecurringOut]:
 45          """ bill rows -> api objects with names """
 46          names = await UserRepository(self.db).names({b.paid_by_id for b in bills})
 47          categories = await CategoryRepository(self.db).names({b.category_id for b in bills})
 48          return [RecurringOut(id=b.id, description=b.description, amount_paise=b.amount_paise, category_id=b.category_id,
 49                               category_name=categories[b.category_id], paid_by_id=b.paid_by_id, paid_by_name=names[b.paid_by_id],
 50                               split_type=b.split_type, shares=[ShareIn(**s) for s in b.split], frequency=b.frequency, day=b.day,
 51                               next_due_date=b.next_due_date, status=b.status) for b in bills]
 52  
 53      async def for_wallet(self, access: WalletAccess) -> list[RecurringOut]:
 54          """ every bill of the wallet """
 55          return await self._out(await self.bills.for_wallet(access.wallet.id))
 56  
 57      async def create(self, access: WalletAccess, data: RecurringIn, today: date) -> RecurringOut:
 58          """ the owner adds a bill; its first due date is worked out from the start date """
 59          require_owner(access, "add recurring bills")
 60          ensure_open(access)
 61          start = data.start_date or today
 62          if start < today:
 63              raise RuleBroken("The start date can't be in the past")
 64          await self._validate(access, data)
 65          bill = RecurringBill(wallet_id=access.wallet.id, description=data.description.strip(), amount_paise=data.amount_paise,
 66                               category_id=data.category_id, paid_by_id=data.paid_by_id, split_type=data.split_type,
 67                               split=[s.model_dump() for s in data.shares], frequency=data.frequency, day=data.day,
 68                               next_due_date=first_due_on_or_after(start, Frequency(data.frequency), data.day), created_by_id=access.user.id)
 69          self.bills.add(bill)
 70          await self.db.flush()
 71          self.record(access.wallet.id, access.user.id, "recurring.added", "recurring", bill.id,
 72                      f'{access.user.display_name} added the recurring bill "{bill.description}" {format_rupees(bill.amount_paise)}, {schedule_text(bill)}')
 73          self.broadcast(access.wallet.id, {"type": "recurring_changed"})
 74          await self.commit()
 75          return (await self._out([bill]))[0]
 76  
 77      async def _load_changeable(self, access: WalletAccess, bill_id: int) -> RecurringBill:
 78          """ an owner-only, not-stopped bill of this wallet """
 79          require_owner(access, "change recurring bills")
 80          ensure_open(access)
 81          bill = await self.bills.get(access.wallet.id, bill_id)
 82          if bill is None:
 83              raise NotFound("Recurring bill not found")
 84          if bill.status == "stopped":
 85              raise Conflict("A stopped bill can't be changed")
 86          return bill
 87  
 88      async def update(self, access: WalletAccess, bill_id: int, data: RecurringIn, today: date) -> RecurringOut:
 89          """ edits a bill; already-added expenses are not touched """
 90          bill = await self._load_changeable(access, bill_id)
 91          await self._validate(access, data)
 92          before = (await self._out([bill]))[0]
 93          schedule_changed = (bill.frequency, bill.day) != (data.frequency, data.day)
 94          for field in ("amount_paise", "category_id", "paid_by_id", "split_type", "frequency", "day"):
 95              setattr(bill, field, getattr(data, field))
 96          bill.description = data.description.strip()
 97          bill.split = [s.model_dump() for s in data.shares]
 98          if schedule_changed:
 99              bill.next_due_date = first_due_on_or_after(today, Frequency(bill.frequency), bill.day)
100          await self.db.flush()
101          after = (await self._out([bill]))[0]
102          names = await UserRepository(self.db).names({x.user_id for x in before.shares + after.shares})
103          changes = _diff(before, after, names)
104          self.record(access.wallet.id, access.user.id, "recurring.edited", "recurring", bill.id,
105                      f'{access.user.display_name} edited the recurring bill "{bill.description}"', changes)
106          self.broadcast(access.wallet.id, {"type": "recurring_changed"})
107          await self.commit()
108          return after
109  
110      async def set_status(self, access: WalletAccess, bill_id: int, status: str, today: date) -> RecurringOut:
111          """ pause, resume or stop; resuming skips the dates missed while paused """
112          bill = await self._load_changeable(access, bill_id)
113          if status == bill.status:
114              return (await self._out([bill]))[0]
115          if status == "active":
116              await build_shares(self.db, access.wallet.id, bill.amount_paise, bill.split_type, [ShareIn(**s) for s in bill.split], bill.paid_by_id)
117              if bill.next_due_date < today:
118                  bill.next_due_date = first_due_on_or_after(today, Frequency(bill.frequency), bill.day)
119          old, bill.status = bill.status, status
120          word = {"active": "resumed", "paused": "paused", "stopped": "stopped"}[status]
121          self.record(access.wallet.id, access.user.id, f"recurring.{word}", "recurring", bill.id,
122                      f'{access.user.display_name} {word} the recurring bill "{bill.description}"', {"status": [old, status]})
123          self.broadcast(access.wallet.id, {"type": "recurring_changed"})
124          await self.commit()
125          return (await self._out([bill]))[0]
126  
127      async def run_due(self, today: date) -> int:
128          """ the scheduled job: adds every due bill as an expense, exactly once per due date; returns how many were added """
129          added = 0
130          for bill_id in await self.bills.due_ids(today):
131              bill = await self.bills.lock(bill_id)
132              if bill is None or bill.status != "active" or bill.next_due_date > today:
133                  # another worker has it, or it changed since the list was read
134                  await self.db.rollback()
135                  continue
136              added += await self._catch_up(bill, today)
137              await self.commit()
138          return added
139  
140      async def _catch_up(self, bill: RecurringBill, today: date) -> int:
141          """ adds every missed due date up to today (after a server outage there may be several) """
142          wallet = await self.db.get(Wallet, bill.wallet_id)
143          if wallet.archived:
144              return 0
145          roles = await WalletRepository(self.db).roles(bill.wallet_id)
146          people = {bill.paid_by_id} | {s["user_id"] for s in bill.split}
147          gone = [uid for uid in people if roles.get(uid) not in (Role.OWNER, Role.MEMBER)]
148          if gone:
149              await self._pause_for_missing(bill, gone)
150              return 0
151          added = 0
152          expenses = ExpenseRepository(self.db)
153          while bill.next_due_date <= today:
154              due = bill.next_due_date
155              if not await expenses.recurring_occurrence_exists(bill.id, due):
156                  shares = await build_shares(self.db, bill.wallet_id, bill.amount_paise, bill.split_type,
157                                              [ShareIn(**s) for s in bill.split], bill.paid_by_id)
158                  expense = Expense(wallet_id=bill.wallet_id, description=bill.description, amount_paise=bill.amount_paise,
159                                    expense_date=due, category_id=bill.category_id, paid_by_id=bill.paid_by_id, split_type=bill.split_type,
160                                    created_by_id=None, recurring_bill_id=bill.id, occurrence_date=due, shares=shares)
161                  expenses.add(expense)
162                  await self.db.flush()
163                  await announce_new_expense(self, expense, None, "Recurring bill")
164                  await check_budget(self, bill.wallet_id, bill.category_id, due)
165                  added += 1
166              bill.next_due_date = next_due(due, Frequency(bill.frequency), bill.day)
167          log.info("recurring bill %s: added %s, next due %s", bill.id, added, bill.next_due_date)
168          return added
169  
170      async def _pause_for_missing(self, bill: RecurringBill, gone: list[int]) -> None:
171          """ the payer or someone in the split can no longer pay or owe: pause and tell the owner """
172          names = await UserRepository(self.db).names(set(gone))
173          who = ", ".join(names[uid] for uid in gone)
174          bill.status = "paused"
175          message = f'The recurring bill "{bill.description}" was paused: {who} is no longer a member'
176          self.record(bill.wallet_id, None, "recurring.paused", "recurring", bill.id, message, {"status": ["active", "paused"]})
177          owner_id = await WalletRepository(self.db).owner_id(bill.wallet_id)
178          self.notify([owner_id], bill.wallet_id, "recurring_paused", message, f"/wallets/{bill.wallet_id}/recurring")
179          self.broadcast(bill.wallet_id, {"type": "recurring_changed"})
180  
181  
182  def _diff(before: RecurringOut, after: RecurringOut, names: dict[int, str]) -> dict:
183      """ field -> [old, new] for every field an edit changed, in words a person can read """
184      def schedule(b: RecurringOut) -> str:
185          return f"monthly on day {b.day}" if b.frequency == Frequency.MONTHLY else f"weekly on {WEEKDAYS[b.day]}"
186  
187      def split(b: RecurringOut) -> str:
188          return f"{b.split_type}: " + ", ".join(names.get(s.user_id, "?") + (f" ({s.value})" if s.value else "") for s in b.shares)
189  
190      pairs = {
191          "description": (before.description, after.description),
192          "amount": (format_rupees(before.amount_paise), format_rupees(after.amount_paise)),
193          "category": (before.category_name, after.category_name),
194          "paid by": (before.paid_by_name, after.paid_by_name),
195          "split": (split(before), split(after)),
196          "schedule": (schedule(before), schedule(after)),
197          "next due": (before.next_due_date.isoformat(), after.next_due_date.isoformat()),
198      }
199      return {field: [old, new] for field, (old, new) in pairs.items() if old != new}
```

**What each line does:**

- Line 1 — `logging`, for the log line at the end of a catch-up.
- Line 2 — `date`.
- Line 4 — `WalletAccess`.
- Line 5 — `Conflict`, `NotFound` and `RuleBroken`.
- Line 6 — `format_rupees`.
- Line 7 — `Role`.
- Line 8 — `Frequency` and the two date functions from `domain/schedule.py`.
- Line 9 — the `Expense`, `RecurringBill` and `Wallet` models.
- Lines 10–14 — the five repositories used.
- Line 15 — `ShareIn`, because a bill's stored split has that shape.
- Line 16 — the recurring forms and answers.
- Line 17 — the shared helpers.
- Line 18 — `check_budget`.
- Line 19 — `announce_new_expense` and `build_shares` from `services/expenses.py`, reused here so a recurring expense is announced and split exactly like a typed one.
- Line 21 — `log`, the app's logger.
- Line 22 — `WEEKDAYS`, so a weekday number 0 to 6 can be shown as a name.
- Lines 25–26 — `schedule_text` and its docstring.
- Line 27 — monthly bills read "monthly on day 5"; weekly ones use the weekday name. Real results: day 5 monthly gives `monthly on day 5`; day 4 weekly gives `weekly on Friday`.
- Lines 30–31 — `RecurringService` and its docstring.
- Lines 33–35 — `__init__` calls the parent and adds a `RecurringRepository`.
- Lines 37–38 — `_validate` and its docstring.
- Line 39 — the category, in this wallet.
- Lines 40–41 — missing or hidden: `RuleBroken`.
- Line 42 — runs `build_shares` only to **check** the payer, the people and the split; its result is thrown away. A bill that could never produce a valid expense is refused when it is made.
- Lines 44–45 — `_out` and its docstring.
- Line 46 — payer names for all the bills.
- Line 47 — category names.
- Lines 48–51 — one `RecurringOut` per bill. `b.split` is the stored JSON list of `{"user_id": ..., "value": ...}`, turned back into `ShareIn` objects with `ShareIn(**s)`.
- Lines 53–55 — `for_wallet`: all of a wallet's bills.
- Lines 57–58 — `create` and its docstring.
- Lines 59–60 — owner only; wallet open.
- Line 61 — the start date, or today if none was sent.
- Lines 62–63 — the start cannot be in the past.
- Line 64 — validates the template.
- Lines 65–68 — builds the `RecurringBill`: the template fields, the split saved as plain dictionaries (`model_dump()`), the schedule, and `next_due_date`, the first due date on or after the start. Real example: start 2027-01-15, monthly on day 5, gives 2027-02-05.
- Line 69 — stages it.
- Line 70 — `flush` for the id.
- Lines 71–72 — history line with the schedule text.
- Line 73 — live `recurring_changed` message.
- Line 74 — commit.
- Line 75 — returns the bill.
- Lines 77–78 — `_load_changeable` and its docstring: shared by edit and status changes.
- Lines 79–80 — owner only; wallet open.
- Line 81 — the bill in this wallet.
- Lines 82–83 — missing: `NotFound`.
- Lines 84–85 — a stopped bill cannot be changed.
- Line 86 — returns it.
- Lines 88–89 — `update` and its docstring: expenses already added are not touched.
- Line 90 — the checked bill.
- Line 91 — validates the new template.
- Line 92 — the bill as it was.
- Line 93 — whether the frequency or the day changed.
- Lines 94–95 — copies the plain fields from the form onto the bill.
- Line 96 — the description, stripped.
- Line 97 — the new split, as dictionaries.
- Lines 98–99 — if the schedule changed, the next due date is recalculated from **today**, not from the old date.
- Line 100 — `flush`.
- Line 101 — the bill after.
- Line 102 — names for everyone in either split.
- Line 103 — `_diff` of the two.
- Lines 104–105 — history line with the changes.
- Line 106 — live message.
- Line 107 — commit.
- Line 108 — returns the new version.
- Lines 110–111 — `set_status` and its docstring.
- Line 112 — the checked bill.
- Lines 113–114 — asking for the status it already has: do nothing and return it.
- Line 115 — resuming (`active`):
- Line 116 — re-checks that the payer and the split people are still valid.
- Lines 117–118 — if the stored due date is in the past, move it to the first due date from today; the dates missed while paused are skipped, not back-filled.
- Line 119 — remembers the old status and sets the new one.
- Line 120 — the word for the history: resumed, paused or stopped.
- Lines 121–122 — history line with `{"status": [old, new]}`.
- Line 123 — live message.
- Line 124 — commit.
- Line 125 — returns the bill.
- Lines 127–128 — `run_due` and its docstring: the scheduled job; it returns how many expenses were added.
- Line 129 — a counter.
- Line 130 — loops over the ids of the bills that are due today or earlier.
- Line 131 — `lock` loads **one** bill and locks its row (`FOR UPDATE SKIP LOCKED`).
- Line 132 — skip it if another worker holds the lock (`None`), if it is no longer active, or if it is no longer due.
- Line 133 — a comment explaining why.
- Line 134 — `rollback` ends the transaction, which releases the lock.
- Line 135 — next bill.
- Line 136 — adds this bill's expenses.
- Line 137 — commit: saves the new expenses, the moved due date, and sends the queued live messages. Each bill has its **own** transaction, so one failing bill does not undo the others.
- Line 138 — returns the total.
- Lines 140–141 — `_catch_up` and its docstring.
- Line 142 — the wallet.
- Lines 143–144 — an archived wallet adds nothing.
- Line 145 — the current roles.
- Line 146 — everyone the bill involves: the payer plus everyone in the split.
- Line 147 — the people who are no longer an owner or member.
- Lines 148–150 — if anyone is gone, pause the bill and add nothing.
- Line 151 — a counter.
- Line 152 — an `ExpenseRepository`.
- Line 153 — loops while the next due date is today or earlier.
- Line 154 — the due date being handled.
- Line 155 — only if no expense exists yet for this bill and this due date (a second safeguard behind the table's unique key):
- Lines 156–157 — works out the shares.
- Lines 158–160 — builds the expense dated on the **due date** (not today), with no creator (`created_by_id=None`), linked to the bill and the occurrence date.
- Line 161 — stages it.
- Line 162 — `flush` for the id.
- Line 163 — history, notifications and live message, with the actor shown as "Recurring bill".
- Line 164 — checks the budget for that category and month.
- Line 165 — counts it.
- Line 166 — moves the due date forward one period; this happens whether or not an expense was added, so the loop always ends. Real example: a monthly bill on day 5 last due 2027-01-05, with today 2027-03-10, adds expenses for 2027-01-05, 2027-02-05 and 2027-03-05 and leaves the next due date at 2027-04-05.
- Line 167 — a log line.
- Line 168 — returns the count.
- Lines 170–171 — `_pause_for_missing` and its docstring.
- Line 172 — names of the people who are gone.
- Line 173 — joins them into one text.
- Line 174 — sets the status to `paused`.
- Line 175 — the message.
- Line 176 — history line with no actor (`None`).
- Line 177 — the owner's id.
- Line 178 — notifies the owner.
- Line 179 — live message.
- Lines 182–183 — `_diff` and its docstring: the same idea as the expense diff.
- Lines 184–185 — `schedule`, a small function that writes a bill's schedule in words.
- Lines 187–188 — `split`, which writes the split: the type and each person's name, with their value in brackets when there is one.
- Lines 190–198 — the seven things that can change, as `(before, after)` pairs.
- Line 199 — keeps only the pairs that differ.

**Who uses this file:** [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the rules; doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) draws the scheduler. `RecurringRepository.lock` (part 4) is `FOR UPDATE SKIP LOCKED`; `core/scheduler.py` (part 1) calls `run_due` every hour; the date arithmetic is `domain/schedule.py` (part 2). The tests are in `tests/test_recurring.py` (part 10).

---

## 55. `backend/app/services/imports.py`: statement imports, saved at once and processed in the background

### Simple version

The owner or a member uploads a bank statement (`.csv` or `.xlsx`). `start` checks the file and answers immediately with the job in the `pending` state; the real work runs **after the response**, in a background task: read every row, add the good ones as expenses (split equally between everyone who handles money, paid by the uploader), list the bad ones with a reason, send a progress message every 10 rows, and finish with one summary. The whole file is one transaction, so a crash adds nothing.

### Real-life example

Handing a big envelope of receipts to the clerk. The clerk says "got it, I'll work through them" straight away, then sorts the receipts at the back desk, tells the front desk "10 done, 20 done...", and at the end hands you a note: "37 added, 3 skipped, here is why".

### Real-world use case

**Slow work does not belong inside a request.** The response returns in milliseconds and the work continues on its own (FastAPI's background tasks), with the browser kept informed over the websocket.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import csv
  2  import io
  3  import logging
  4  from datetime import UTC, date, datetime
  5  
  6  import openpyxl
  7  
  8  from app.config import settings
  9  from app.core.deps import WalletAccess
 10  from app.core.errors import RuleBroken
 11  from app.core.realtime import manager
 12  from app.database import SessionLocal
 13  from app.domain.money import MAX_AMOUNT_PAISE, rupees_to_paise
 14  from app.domain.roles import Role
 15  from app.domain.splits import ShareInput, SplitType, compute_shares
 16  from app.models import Expense, ExpenseShare, ImportJob
 17  from app.repositories.categories import CategoryRepository
 18  from app.repositories.expenses import ExpenseRepository
 19  from app.repositories.history import ImportRepository
 20  from app.repositories.users import UserRepository
 21  from app.repositories.wallets import WalletRepository
 22  from app.schemas.misc import ImportOut
 23  from app.services.base import BaseService, ensure_open, require_money_role
 24  from app.services.budgets import check_budget
 25  
 26  log = logging.getLogger("shared_wallet")
 27  REQUIRED = {"date", "description", "amount"}
 28  DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")
 29  
 30  
 31  class BadFile(Exception):
 32      """ the whole file can't be used (wrong columns, too many rows, unreadable) """
 33  
 34  
 35  def read_rows(filename: str, content: bytes) -> list[dict]:
 36      """ csv or xlsx -> a list of {column name in lower case: value}, empty rows dropped """
 37      if filename.lower().endswith(".csv"):
 38          try:
 39              text = content.decode("utf-8-sig")
 40          except UnicodeDecodeError:
 41              raise BadFile("the file is not UTF-8 text")
 42          reader = csv.reader(io.StringIO(text))
 43          table = [row for row in reader]
 44      else:
 45          try:
 46              sheet = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True).active
 47          except Exception:
 48              raise BadFile("the file is not a readable Excel workbook")
 49          table = [list(row) for row in sheet.iter_rows(values_only=True)]
 50      if not table:
 51          raise BadFile("the file is empty")
 52      header = [str(h).strip().lower() if h is not None else "" for h in table[0]]
 53      missing = REQUIRED - set(header)
 54      if missing:
 55          raise BadFile("missing columns: " + ", ".join(sorted(missing)))
 56      rows = [dict(zip(header, row)) for row in table[1:] if any(v not in (None, "") for v in row)]
 57      if len(rows) > settings.max_import_rows:
 58          raise BadFile(f"more than {settings.max_import_rows} rows")
 59      return rows
 60  
 61  
 62  def parse_date(value) -> date:
 63      """ an excel date, or text as 2027-01-31, 31/01/2027 or 31-01-2027 """
 64      if isinstance(value, datetime):
 65          return value.date()
 66      if isinstance(value, date):
 67          return value
 68      for fmt in DATE_FORMATS:
 69          try:
 70              return datetime.strptime(str(value).strip(), fmt).date()
 71          except ValueError:
 72              pass
 73      raise ValueError("unreadable date")
 74  
 75  
 76  def parse_amount(value) -> int:
 77      """ an excel number or text like "1,250.50" -> paise; must be positive """
 78      try:
 79          paise = rupees_to_paise(str(value))
 80      except Exception:
 81          raise ValueError("amount is not a number")
 82      if paise <= 0:
 83          raise ValueError("amount is not a positive number")
 84      if paise > MAX_AMOUNT_PAISE:
 85          raise ValueError("amount is more than ₹10,00,000")
 86      return paise
 87  
 88  
 89  class ImportService(BaseService):
 90      """ bank statement uploads: saved at once, processed in the background """
 91  
 92      def __init__(self, db):
 93          super().__init__(db)
 94          self.imports = ImportRepository(db)
 95  
 96      async def for_wallet(self, access: WalletAccess) -> list[ImportOut]:
 97          """ past imports with their results """
 98          return [ImportOut.model_validate(job) for job in await self.imports.for_wallet(access.wallet.id)]
 99  
100      async def start(self, access: WalletAccess, filename: str, content: bytes) -> ImportOut:
101          """ checks the file type and size, saves it, and answers straight away; processing happens after the response """
102          require_money_role(access, "import statements")
103          ensure_open(access)
104          if not filename.lower().endswith((".csv", ".xlsx")):
105              raise RuleBroken("Only .csv and .xlsx files can be imported")
106          if not content:
107              raise RuleBroken("The file is empty")
108          if len(content) > settings.max_import_bytes:
109              raise RuleBroken("The file is larger than 1 MB")
110          job = ImportJob(wallet_id=access.wallet.id, uploaded_by_id=access.user.id, filename=filename, content=content)
111          self.imports.add(job)
112          await self.db.flush()
113          self.record(access.wallet.id, access.user.id, "import.started", "import", job.id, f"{access.user.display_name} started importing {filename}")
114          await self.commit()
115          return ImportOut.model_validate(job)
116  
117      async def process(self, job_id: int, today: date) -> None:
118          """ turns each good row into an expense; one transaction, so a crash adds nothing """
119          job = await self.imports.get(job_id)
120          try:
121              await self._process(job, today)
122          except Exception as exc:
123              log.exception("import %s failed", job_id)
124              await self.db.rollback()
125              self._outbox.clear()
126              job = await self.imports.get(job_id)
127              job.status, job.problems, job.finished_at = "failed", [{"row": 0, "reason": str(exc) if isinstance(exc, BadFile) else "unexpected error"}], datetime.now(UTC)
128              self.notify([job.uploaded_by_id], job.wallet_id, "import_failed", f"Import of {job.filename} failed: {job.problems[0]['reason']}",
129                          f"/wallets/{job.wallet_id}/import")
130              self.broadcast(job.wallet_id, {"type": "import_finished", "import_id": job.id, "status": "failed"})
131              await self.commit()
132  
133      async def _process(self, job: ImportJob, today: date) -> None:
134          """ the row loop; raises BadFile for a file that can't be used at all """
135          job.status = "running"
136          rows = read_rows(job.filename, job.content)
137          job.total_rows = len(rows)
138          wallet_id, payer = job.wallet_id, job.uploaded_by_id
139          roles = await WalletRepository(self.db).roles(wallet_id)
140          if roles.get(payer) not in (Role.OWNER, Role.MEMBER):
141              raise BadFile("the uploader is no longer an owner or member")
142          people = await WalletRepository(self.db).money_member_ids(wallet_id)
143          categories = {c.name.lower(): c for c in await CategoryRepository(self.db).for_wallet(wallet_id) if not c.hidden}
144          fallback = categories.get("other") or next(iter(categories.values()), None)
145          if fallback is None:
146              raise BadFile("the wallet has no visible category")
147          expenses = ExpenseRepository(self.db)
148          seen: set[tuple] = set()
149          problems: list[dict] = []
150          touched: set[tuple[int, date]] = set()
151  
152          for number, row in enumerate(rows, start=2):
153              try:
154                  when = parse_date(row.get("date"))
155                  if when > today:
156                      raise ValueError("date is in the future")
157                  description = str(row.get("description") or "").strip()
158                  if not description:
159                      raise ValueError("empty description")
160                  if len(description) > 100:
161                      raise ValueError("description is longer than 100 characters")
162                  amount = parse_amount(row.get("amount"))
163                  key = (when, amount, description.lower())
164                  if key in seen or await expenses.is_duplicate(wallet_id, when, amount, description):
165                      raise ValueError("duplicate")
166              except ValueError as exc:
167                  problems.append({"row": number, "reason": str(exc)})
168              else:
169                  seen.add(key)
170                  category = categories.get(str(row.get("category") or "").strip().lower(), fallback)
171                  split = compute_shares(amount, SplitType.EQUAL, [ShareInput(uid) for uid in people], payer)
172                  expenses.add(Expense(wallet_id=wallet_id, description=description, amount_paise=amount, expense_date=when,
173                                       category_id=category.id, paid_by_id=payer, split_type=SplitType.EQUAL, created_by_id=payer,
174                                       import_id=job.id, shares=[ExpenseShare(user_id=uid, value=0, share_paise=split[uid]) for uid in people]))
175                  touched.add((category.id, when.replace(day=1)))
176                  # flushing lets the duplicate check see rows added earlier in this same file
177                  await self.db.flush()
178              if (number - 1) % 10 == 0 or number - 1 == len(rows):
179                  # progress is not saved data, so it goes out at once rather than after commit
180                  await manager.to_wallet(wallet_id, {"type": "import_progress", "import_id": job.id, "row": number - 1, "total": len(rows)})
181  
182          job.added = len(rows) - len(problems)
183          job.skipped = len(problems)
184          job.problems = problems
185          job.status = "done"
186          job.finished_at = datetime.now(UTC)
187          uploader = (await UserRepository(self.db).names({payer}))[payer]
188          summary = f"{uploader} imported {job.filename}: {job.added} added, {job.skipped} skipped"
189          self.record(wallet_id, payer, "import.finished", "import", job.id, summary)
190          for category_id, month in touched:
191              await check_budget(self, wallet_id, category_id, month)
192          self.notify([payer], wallet_id, "import_done", summary, f"/wallets/{wallet_id}/import")
193          self.broadcast(wallet_id, {"type": "import_finished", "import_id": job.id, "status": "done", "added": job.added})
194          await self.commit()
195          log.info("import %s: %s rows, %s added", job.id, len(rows), job.added)
196  
197  
198  async def run_import(job_id: int, today: date) -> None:
199      """ the background task: its own session, because the request's session is closed by now """
200      async with SessionLocal() as db:
201          await ImportService(db).process(job_id, today)
```

**What each line does:**

- Line 1 — `csv`, Python's reader for comma-separated files.
- Line 2 — `io`, to treat bytes and text as files in memory.
- Line 3 — `logging`.
- Line 4 — `UTC`, `date` and `datetime`.
- Line 6 — `openpyxl`, the library that reads Excel `.xlsx` files.
- Line 8 — `settings`, for the size limits.
- Line 9 — `WalletAccess`.
- Line 10 — `RuleBroken`.
- Line 11 — `manager`, used directly for the progress messages.
- Line 12 — `SessionLocal`, the session factory, used by the background function.
- Line 13 — `MAX_AMOUNT_PAISE` and `rupees_to_paise`.
- Line 14 — `Role`.
- Line 15 — the split tools.
- Line 16 — the `Expense`, `ExpenseShare` and `ImportJob` models.
- Lines 17–21 — the repositories used.
- Line 22 — `ImportOut`.
- Line 23 — the shared helpers.
- Line 24 — `check_budget`.
- Line 26 — `log`, the app's logger.
- Line 27 — `REQUIRED`: the three columns every file must have.
- Line 28 — `DATE_FORMATS`: the three text date styles that are accepted.
- Lines 31–32 — `BadFile` and its docstring: an exception for "the whole file cannot be used", as opposed to one bad row.
- Lines 35–36 — `read_rows` and its docstring.
- Line 37 — a file name ending in `.csv`:
- Lines 38–41 — decode the bytes as UTF-8 text (`utf-8-sig` also removes the invisible marker Excel adds at the start of a file); text that is not UTF-8 raises `BadFile`.
- Line 42 — `csv.reader` over the text in memory.
- Line 43 — all rows as lists.
- Line 44 — anything else is treated as Excel:
- Lines 45–48 — open the workbook read-only and take its first sheet; any failure becomes `BadFile`. `data_only=True` means formulas are read as their values.
- Line 49 — all rows as lists of cell values.
- Lines 50–51 — no rows at all: `BadFile`.
- Line 52 — the header row, each name stripped and lower-cased (so `Date`, ` DATE` and `date` match).
- Line 53 — which required columns are missing.
- Lines 54–55 — if any: `BadFile` naming them, for example `missing columns: amount`.
- Line 56 — every row after the header becomes a dictionary `{column: value}`, and rows that are completely empty are dropped.
- Lines 57–58 — more rows than `max_import_rows` (1000): `BadFile`.
- Line 59 — returns the rows. Real result for a file with a header, two good rows and one empty row: `[{'date': '2027-01-05', 'description': 'Milk', 'amount': '45.50', 'category': 'Groceries'}, {'date': '05/01/2027', 'description': 'Rent', 'amount': '12000', 'category': 'Rent'}]`. Real `BadFile` messages: `the file is empty`, `the file is not UTF-8 text`, `the file is not a readable Excel workbook`.
- Lines 62–63 — `parse_date` and its docstring.
- Lines 64–65 — an Excel date-time becomes its date.
- Lines 66–67 — a plain date is returned as it is.
- Lines 68–72 — tries each text format in turn; `strptime` raises `ValueError` for a format that does not fit, which is swallowed (`pass`) so the next one is tried.
- Line 73 — none fitted: `ValueError("unreadable date")`. Real results: `2027-01-31`, `31/01/2027` and `31-01-2027` all give 2027-01-31; `31.01.2027` gives `unreadable date`.
- Lines 76–77 — `parse_amount` and its docstring.
- Lines 78–81 — `rupees_to_paise` on the value as text; any failure becomes "amount is not a number".
- Lines 82–83 — zero or negative: "amount is not a positive number".
- Lines 84–85 — above the limit: "amount is more than ₹10,00,000".
- Line 86 — returns paise. Real results: `"1,250.50"` gives 125050; the number `450.5` gives 45050; `"abc"` gives `amount is not a number`; `"0"` and `"-5"` give `amount is not a positive number`; `"10000000.01"` gives `amount is more than ₹10,00,000`.
- Lines 89–90 — `ImportService` and its docstring.
- Lines 92–94 — `__init__` calls the parent and adds an `ImportRepository`.
- Lines 96–98 — `for_wallet`: the past imports as `ImportOut`.
- Lines 100–101 — `start` and its docstring: this is what runs **inside** the request.
- Line 102 — money roles only.
- Line 103 — wallet open.
- Lines 104–105 — only `.csv` and `.xlsx` names.
- Lines 106–107 — an empty file.
- Lines 108–109 — larger than `max_import_bytes` (1,000,000, shown as 1 MB).
- Line 110 — builds the `ImportJob` row, **keeping the file's bytes in the row**, because the background task will run after the request and needs them.
- Line 111 — stages it.
- Line 112 — `flush` for the id.
- Line 113 — history line "started importing".
- Line 114 — commit.
- Line 115 — returns the job (status `pending`); the route then schedules `run_import` as a background task.
- Lines 117–118 — `process` and its docstring: the safety wrapper around the real work.
- Line 119 — loads the job.
- Lines 120–121 — runs `_process`.
- Line 122 — any exception:
- Line 123 — logs it with its traceback.
- Line 124 — `rollback`: **everything the failed run added is undone**; no half-imported file.
- Line 125 — throws away the queued live messages of the failed run.
- Line 126 — loads the job again (the rollback undid its changes).
- Line 127 — marks it `failed` with one problem: the message if it was a `BadFile`, otherwise a general "unexpected error", and the finish time.
- Lines 128–129 — notifies the uploader.
- Line 130 — queues the live `import_finished` message with status `failed`.
- Line 131 — a **new small transaction** commits only this failure record.
- Lines 133–134 — `_process` and its docstring.
- Line 135 — status `running`.
- Line 136 — reads the rows (may raise `BadFile`).
- Line 137 — the row count.
- Line 138 — the wallet and the uploader (who is the payer of every imported expense).
- Line 139 — the current roles.
- Lines 140–141 — if the uploader is no longer an owner or member: `BadFile`.
- Line 142 — everyone who handles money, in a stable order; the equal split is among them.
- Line 143 — the wallet's visible categories keyed by lower-cased name.
- Line 144 — the fallback category: `Other`, or the first visible one.
- Lines 145–146 — none at all: `BadFile`.
- Line 147 — an `ExpenseRepository`.
- Line 148 — `seen`, the keys of rows already accepted in this file.
- Line 149 — `problems`, the list of skipped rows with reasons.
- Line 150 — `touched`, the (category, month) pairs to recheck for budget alerts afterwards.
- Line 152 — loops over the rows; `enumerate(..., start=2)` numbers them like the spreadsheet, because row 1 is the header.
- Line 153 — `try`, so that one bad row does not stop the file.
- Line 154 — reads the date.
- Lines 155–156 — no future dates.
- Line 157 — the description, stripped.
- Lines 158–159 — empty description.
- Lines 160–161 — longer than 100 characters.
- Line 162 — the amount.
- Line 163 — the duplicate key: date, amount and lower-cased description.
- Lines 164–165 — a duplicate of an earlier row in this file **or** of an expense already in the wallet: `ValueError("duplicate")`.
- Lines 166–167 — any `ValueError` above is recorded as a problem with the row number and reason; the loop moves on.
- Line 168 — the row was fine, so:
- Line 169 — remember its key.
- Line 170 — the category named in the row (case-insensitive), or the fallback.
- Line 171 — an equal split between everyone, with the uploader as payer.
- Lines 172–174 — stages the expense with its shares and `import_id` set.
- Line 175 — remembers the category and month.
- Lines 176–177 — a comment, and `flush`: writing the row now lets the next row's duplicate check see it.
- Line 178 — after every 10th row and after the last row:
- Lines 179–180 — a comment, and the progress message sent **straight away** with `manager.to_wallet` (not through the outbox): progress is not saved data, so it does not wait for the commit.
- Line 182 — `added` is the number of rows minus the problems.
- Line 183 — `skipped`.
- Line 184 — the problems list.
- Line 185 — status `done`.
- Line 186 — finish time.
- Line 187 — the uploader's name.
- Line 188 — the summary sentence.
- Line 189 — history line.
- Lines 190–191 — rechecks the budget for each touched category and month, once each, not once per row.
- Line 192 — notifies the uploader.
- Line 193 — queues `import_finished` with the count.
- Line 194 — **one commit** for the whole file, then the queued messages go out.
- Line 195 — a log line.
- Lines 198–199 — `run_import` and its docstring: the function the route schedules.
- Lines 200–201 — opens a **new session of its own**, because the request's session is closed by the time a background task runs, and runs `process`.

**Who uses this file:** [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes).

### Connecting back

[Doc 1 section 13](01%20app%20overview.md#13-importing-a-bank-statement) describes the screen; [doc 08](../docs/08%20fastapi%20middleware%20exception%20handlers%20and%20background%20tasks_1.md) built background tasks. Doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) explains why the progress message is the one message that does not wait for the commit. The tests are in `tests/test_imports.py` (part 10).

---

## 56. `backend/app/services/history.py`: the activity history and the bell

### Simple version

Two small read-mostly services. The history service only **reads** the activity table, filtered by person or kind and in pages of 30; nothing here writes to it. The notification service serves the bell: the newest 50 with the unread count, marking one or all as read, and a clean-up job for old ones.

### Real-life example

The club's log book (read it, never alter it) and each person's pigeonhole of messages, with a cleaner who empties messages older than 90 days.

### Real-world use case

**Append-only history** is simple to trust: the only way to add a line is through the services that make changes, and the only thing this service can do is read.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import UTC, datetime, timedelta
 2  
 3  from app.config import settings
 4  from app.core.deps import WalletAccess
 5  from app.core.errors import NotFound
 6  from app.models import User
 7  from app.repositories.history import ActivityRepository, NotificationRepository
 8  from app.schemas.common import Page
 9  from app.schemas.misc import ActivityOut, NotificationOut, NotificationsOut
10  from app.services.base import BaseService
11  
12  ACTIVITY_PAGE_SIZE = 30
13  
14  
15  class ActivityService(BaseService):
16      """ reading the activity history (nothing here writes to it) """
17  
18      async def page(self, access: WalletAccess, actor_id: int | None, action: str | None, page: int) -> Page[ActivityOut]:
19          """ newest first, 30 per page, optionally for one person or one kind of change """
20          rows, total = await ActivityRepository(self.db).page(access.wallet.id, actor_id, action, page, ACTIVITY_PAGE_SIZE)
21          items = [ActivityOut(id=a.id, actor_id=a.actor_id, actor_name=name or "Shared Wallet", action=a.action, entity_type=a.entity_type,
22                               entity_id=a.entity_id, summary=a.summary, changes=a.changes, created_at=a.created_at) for a, name in rows]
23          return Page[ActivityOut](items=items, total=total, page=page, page_size=ACTIVITY_PAGE_SIZE)
24  
25  
26  class NotificationService(BaseService):
27      """ the bell """
28  
29      def __init__(self, db):
30          super().__init__(db)
31          self.notifications = NotificationRepository(db)
32  
33      async def mine(self, user: User) -> NotificationsOut:
34          """ the newest 50 and the unread count """
35          items = [NotificationOut.model_validate(n) for n in await self.notifications.latest(user.id)]
36          return NotificationsOut(items=items, unread=await self.notifications.unread_count(user.id))
37  
38      async def mark_read(self, user: User, notification_id: int) -> None:
39          """ one notification read """
40          notification = await self.notifications.get(user.id, notification_id)
41          if notification is None:
42              raise NotFound("Notification not found")
43          notification.read = True
44          await self.commit()
45  
46      async def mark_all_read(self, user: User) -> None:
47          """ every notification read """
48          await self.notifications.mark_all_read(user.id)
49          await self.commit()
50  
51      async def cleanup(self) -> int:
52          """ the scheduled job: deletes notifications older than 90 days """
53          removed = await self.notifications.delete_older_than(datetime.now(UTC) - timedelta(days=settings.notification_keep_days))
54          await self.commit()
55          return removed
```

**What each line does:**

- Line 1 — `UTC`, `datetime` and `timedelta`.
- Line 3 — `settings`, for the number of days to keep notifications.
- Line 4 — `WalletAccess`.
- Line 5 — `NotFound`.
- Line 6 — the `User` model.
- Line 7 — the history and notification repositories.
- Line 8 — `Page`.
- Line 9 — the history and notification answers.
- Line 10 — `BaseService`.
- Line 12 — `ACTIVITY_PAGE_SIZE = 30`.
- Lines 15–16 — `ActivityService` and its docstring; it needs no `__init__` of its own.
- Lines 18–19 — `page` and its docstring.
- Line 20 — the repository's page of `(activity, actor name)` pairs and the total.
- Lines 21–22 — builds an `ActivityOut` for each; a line with no actor shows the name "Shared Wallet" (`name or ...`).
- Line 23 — wraps them in the `Page` envelope.
- Lines 26–27 — `NotificationService` and its docstring.
- Lines 29–31 — `__init__` calls the parent and adds a `NotificationRepository`.
- Lines 33–34 — `mine` and its docstring.
- Line 35 — the newest notifications as answers.
- Line 36 — the list and the unread count.
- Lines 38–39 — `mark_read` and its docstring.
- Line 40 — the notification, **only if it belongs to this person**.
- Lines 41–42 — not found: `NotFound`.
- Line 43 — marks it read.
- Line 44 — commit.
- Lines 46–47 — `mark_all_read` and its docstring.
- Line 48 — one `UPDATE` for all of this person's unread notifications.
- Line 49 — commit.
- Lines 51–52 — `cleanup` and its docstring (it says 90 days; the number comes from the setting `notification_keep_days`, which is 90).
- Line 53 — deletes notifications older than "now minus that many days".
- Line 54 — commit.
- Line 55 — returns how many were removed.

**Who uses this file:** [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job).

### Connecting back

[Doc 1 section 14](01%20app%20overview.md#14-activity-history) and [section 15](01%20app%20overview.md#15-notifications) describe both. `core/scheduler.py` (part 1) calls `cleanup`; `BaseService.record` (part 5) is the only writer of history lines.

---

## 57. `backend/app/services/reports.py`: the monthly report

### Simple version

For one month, this answers "where did the money go?" in two tables: spending per category next to its budget, and for each person what they paid against their share of the costs.

### Real-life example

The month-end summary sheet pinned to the club wall: one table by bin, one table by person.

### Real-world use case

A report is **read-only aggregation**: all the adding up happens in database queries, and the service only arranges the results. It validates the month text itself because it arrives in the URL, not in a form.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import re
 2  from datetime import date
 3  
 4  from app.core.deps import WalletAccess
 5  from app.core.errors import RuleBroken
 6  from app.repositories.budgets import BudgetRepository
 7  from app.repositories.categories import CategoryRepository
 8  from app.repositories.expenses import ExpenseRepository
 9  from app.repositories.users import UserRepository
10  from app.schemas.misc import CategoryTotal, MonthlyReport, PersonTotal
11  from app.services.base import BaseService, month_bounds
12  
13  
14  class ReportService(BaseService):
15      """ the monthly report """
16  
17      async def monthly(self, access: WalletAccess, month: str) -> MonthlyReport:
18          """ totals by category (with budget use) and by person (paid vs share) for one month """
19          if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
20              raise RuleBroken("Month must look like 2027-01")
21          start, end, month = month_bounds(date.fromisoformat(month + "-01"))
22          wallet_id = access.wallet.id
23          expenses = ExpenseRepository(self.db)
24          spent = await expenses.spent_by_category(wallet_id, start, end)
25          limits = {b.category_id: b.limit_paise for b, _ in await BudgetRepository(self.db).list_with_categories(wallet_id)}
26          categories = await CategoryRepository(self.db).names(set(spent) | set(limits))
27          by_category = [
28              CategoryTotal(category_id=cid, name=categories[cid], spent_paise=spent.get(cid, 0), limit_paise=limits.get(cid),
29                            percent=spent.get(cid, 0) * 100 // limits[cid] if cid in limits else None)
30              for cid in sorted(categories, key=lambda c: (-spent.get(c, 0), categories[c]))
31          ]
32          paid = await expenses.paid_in(wallet_id, start, end)
33          shares = await expenses.shares_in(wallet_id, start, end)
34          names = await UserRepository(self.db).names(set(paid) | set(shares))
35          by_person = [
36              PersonTotal(user_id=uid, name=names[uid], paid_paise=paid.get(uid, 0), share_paise=shares.get(uid, 0),
37                          difference_paise=paid.get(uid, 0) - shares.get(uid, 0))
38              for uid in sorted(names, key=lambda u: names[u])
39          ]
40          return MonthlyReport(month=month, total_paise=sum(spent.values()), expense_count=await expenses.month_count(wallet_id, start, end),
41                               by_category=by_category, by_person=by_person)
```

**What each line does:**

- Line 1 — `re`, for the month check.
- Line 2 — `date`.
- Line 4 — `WalletAccess`.
- Line 5 — `RuleBroken`.
- Lines 6–9 — the four repositories used.
- Line 10 — the three report shapes.
- Line 11 — `BaseService` and `month_bounds`.
- Lines 14–15 — `ReportService` and its docstring.
- Lines 17–18 — `monthly` and its docstring.
- Lines 19–20 — the month must look like `2027-01`: four digits, a dash, `01` to `12`; otherwise `RuleBroken` "Month must look like 2027-01".
- Line 21 — turns the text into the first day of that month and asks `month_bounds` for the start, the end and the normalised month text.
- Line 22 — shortcut for the wallet id.
- Line 23 — an `ExpenseRepository`.
- Line 24 — spending per category in that month.
- Line 25 — the budget limit of each budgeted category.
- Line 26 — names for every category that has spending or a limit.
- Line 27 — builds the category rows:
- Lines 28–29 — one `CategoryTotal` per category: spent, limit, and `percent` (whole-number, or `None` when the category has no budget).
- Line 30 — sorted by spending, largest first, then by name.
- Line 31 — closes the list.
- Line 32 — what each person paid in the month.
- Line 33 — each person's share of the costs.
- Line 34 — names for everyone in either.
- Lines 35–37 — one `PersonTotal` each: paid, share and the difference between them.
- Line 38 — sorted by name.
- Line 39 — closes the list.
- Lines 40–41 — the finished `MonthlyReport`: the month, the total spent (the sum over categories), the expense count and the two tables.

**Who uses this file:** [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes).

### Connecting back

[Doc 1 section 16](01%20app%20overview.md#16-reports-and-search) describes the screen. The totals come from `ExpenseRepository.spent_by_category`, `paid_in`, `shares_in` and `month_count` (part 4).

---
