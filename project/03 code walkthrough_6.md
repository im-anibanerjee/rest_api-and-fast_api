# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 6 of 14)

This is part 6 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the business rules, second half (1 of 2): expenses, balances, budgets in `services/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- **part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53** (this part)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- [part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102](03%20code%20walkthrough_11.md)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `backend/app/services/` do, in one line? → [the `backend/app/services/` file list](#folder-backendappservices-3-files)
- What does `expenses.py` in `backend/app/services/` do, line by line? → [section 51](#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses)
- What does `balances.py` in `backend/app/services/` do, line by line? → [section 52](#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments)
- What does `budgets.py` in `backend/app/services/` do, line by line? → [section 53](#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts)

---

## Folder: `backend/app/services/` (3 files)

The business rules, second half (1 of 2): expenses, balances and settle-ups, budgets and alerts.

**The files in this folder, in the order they are explained:**

- [`expenses.py`](#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) — the helpers `expenses_out`, `build_shares`, `announce_new_expense` and `_diff`, and `ExpenseService` with `create`, `search`, `get`, `update` and `delete`.
- [`balances.py`](#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) — `BalanceService`: `balances`, `settlements`, `record_payment` and `delete_payment`.
- [`budgets.py`](#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) — `budget_statuses`, `check_budget` (the alert logic) and `BudgetService`: `for_month`, `set` and `delete`.

## 51. `backend/app/services/expenses.py`: adding, listing, editing and deleting expenses

### Simple version

The heart of the app. Adding an expense checks who is allowed, checks the date, category and the people in the split, works out every share, saves the expense with its shares, writes the history line, notifies the other people in the split, checks the budget, and only then commits and announces. Editing adds a **version check** so two people cannot silently overwrite each other. Deleting only marks the row as deleted.

### Real-life example

The club's cashier. Before taking a bill the cashier checks your badge, checks the date on the bill is not tomorrow, checks the label exists, and checks that everybody you are splitting with is allowed to share costs. Then the bill and its split are stapled together and filed in one go.

### Real-world use case

**Optimistic locking** (a version number on the row) is how many real apps handle two people editing the same record: no one is blocked while reading, and the second saver is told "someone else changed this, reload". **Soft delete** keeps the record so old links still open and the history stays true.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from datetime import UTC, date, datetime
  2  
  3  from sqlalchemy.orm.exc import StaleDataError
  4  
  5  from app.core.deps import WalletAccess
  6  from app.core.errors import Conflict, NotFound, PermissionDenied, RuleBroken
  7  from app.domain.money import format_rupees
  8  from app.domain.roles import Role
  9  from app.domain.splits import ShareInput, SplitError, SplitType, compute_shares
 10  from app.models import Expense, ExpenseShare
 11  from app.repositories.categories import CategoryRepository
 12  from app.repositories.expenses import ExpenseFilters, ExpenseRepository
 13  from app.repositories.users import UserRepository
 14  from app.repositories.wallets import WalletRepository
 15  from app.schemas.common import Page
 16  from app.schemas.expenses import ExpenseIn, ExpenseOut, ExpenseUpdate, ShareOut
 17  from app.services.base import BaseService, ensure_open, require_money_role
 18  from app.services.budgets import check_budget
 19  
 20  PAGE_SIZE = 20
 21  
 22  
 23  async def expenses_out(db, expenses: list[Expense]) -> list[ExpenseOut]:
 24      """ turns expense rows into api objects, filling in people's and categories' names """
 25      user_ids = {e.paid_by_id for e in expenses} | {s.user_id for e in expenses for s in e.shares}
 26      names = await UserRepository(db).names(user_ids)
 27      categories = await CategoryRepository(db).names({e.category_id for e in expenses})
 28      return [
 29          ExpenseOut(
 30              id=e.id, wallet_id=e.wallet_id, description=e.description, amount_paise=e.amount_paise,
 31              expense_date=e.expense_date, category_id=e.category_id, category_name=categories.get(e.category_id, "?"),
 32              paid_by_id=e.paid_by_id, paid_by_name=names.get(e.paid_by_id, "?"), split_type=e.split_type,
 33              shares=[ShareOut(user_id=s.user_id, name=names.get(s.user_id, "?"), value=s.value, share_paise=s.share_paise) for s in e.shares],
 34              created_by_id=e.created_by_id, recurring_bill_id=e.recurring_bill_id, import_id=e.import_id,
 35              deleted=e.deleted, version=e.version, created_at=e.created_at,
 36          )
 37          for e in expenses
 38      ]
 39  
 40  
 41  async def build_shares(db, wallet_id: int, amount_paise: int, split_type: str, shares, paid_by_id: int) -> list[ExpenseShare]:
 42      """ checks the payer and the people in the split, then works out every share (used by expenses and recurring bills) """
 43      roles = await WalletRepository(db).roles(wallet_id)
 44      names = await UserRepository(db).names({paid_by_id} | {s.user_id for s in shares})
 45      if roles.get(paid_by_id) not in (Role.OWNER, Role.MEMBER):
 46          raise RuleBroken(f"{names.get(paid_by_id, 'That person')} can't pay: only owners and members can")
 47      for s in shares:
 48          if roles.get(s.user_id) not in (Role.OWNER, Role.MEMBER):
 49              raise RuleBroken(f"{names.get(s.user_id, 'That person')} can't be in a split: only owners and members can")
 50      try:
 51          result = compute_shares(amount_paise, SplitType(split_type), [ShareInput(s.user_id, s.value) for s in shares], paid_by_id)
 52      except SplitError as exc:
 53          raise RuleBroken(str(exc).capitalize())
 54      return [ExpenseShare(user_id=s.user_id, value=s.value, share_paise=result[s.user_id]) for s in shares]
 55  
 56  
 57  async def announce_new_expense(service: BaseService, expense: Expense, actor_id: int | None, actor_name: str) -> None:
 58      """ the history line, notifications and live message for a new expense (also used by recurring bills) """
 59      payer = (await UserRepository(service.db).names({expense.paid_by_id}))[expense.paid_by_id]
 60      summary = f'{actor_name} added "{expense.description}" {format_rupees(expense.amount_paise)}, paid by {payer}'
 61      service.record(expense.wallet_id, actor_id, "expense.added", "expense", expense.id, summary)
 62      others = {s.user_id for s in expense.shares} - {actor_id}
 63      service.notify(others, expense.wallet_id, "expense_added", summary, f"/wallets/{expense.wallet_id}/expenses/{expense.id}")
 64      service.broadcast(expense.wallet_id, {"type": "expense_added", "expense_id": expense.id})
 65  
 66  
 67  class ExpenseService(BaseService):
 68      """ adding, listing, editing and deleting expenses """
 69  
 70      def __init__(self, db):
 71          super().__init__(db)
 72          self.expenses = ExpenseRepository(db)
 73          self.categories = CategoryRepository(db)
 74  
 75      async def _check_fields(self, access: WalletAccess, data: ExpenseIn, today: date, current_category: int | None = None) -> str:
 76          """ the date and category rules; returns the category name """
 77          if data.expense_date > today:
 78              raise RuleBroken("The date can't be in the future")
 79          category = await self.categories.get(access.wallet.id, data.category_id)
 80          if category is None:
 81              raise RuleBroken("Pick one of this wallet's categories")
 82          # an old expense may keep a category that was hidden later
 83          if category.hidden and category.id != current_category:
 84              raise RuleBroken(f"The {category.name} category is hidden")
 85          return category.name
 86  
 87      async def _load(self, access: WalletAccess, expense_id: int) -> Expense:
 88          """ a live expense of this wallet, or 404 """
 89          expense = await self.expenses.get(access.wallet.id, expense_id)
 90          if expense is None or expense.deleted:
 91              raise NotFound("Expense not found")
 92          return expense
 93  
 94      def _require_author_or_owner(self, access: WalletAccess, expense: Expense, action: str) -> None:
 95          """ members can change only what they added; the owner can change anything """
 96          if access.role != Role.OWNER and expense.created_by_id != access.user.id:
 97              raise PermissionDenied(f"You can only {action} expenses you added")
 98  
 99      async def create(self, access: WalletAccess, data: ExpenseIn, today: date) -> ExpenseOut:
100          """ saves a new expense and its split, then checks the budget """
101          require_money_role(access, "add expenses")
102          ensure_open(access)
103          await self._check_fields(access, data, today)
104          shares = await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)
105          expense = Expense(wallet_id=access.wallet.id, description=data.description.strip(), amount_paise=data.amount_paise,
106                            expense_date=data.expense_date, category_id=data.category_id, paid_by_id=data.paid_by_id,
107                            split_type=data.split_type, created_by_id=access.user.id, shares=shares)
108          self.expenses.add(expense)
109          await self.db.flush()
110          await announce_new_expense(self, expense, access.user.id, access.user.display_name)
111          await check_budget(self, access.wallet.id, expense.category_id, expense.expense_date)
112          await self.commit()
113          return (await expenses_out(self.db, [expense]))[0]
114  
115      async def search(self, access: WalletAccess, filters: ExpenseFilters, page: int) -> Page[ExpenseOut]:
116          """ one filtered page, newest first """
117          items, total = await self.expenses.page(access.wallet.id, filters, page, PAGE_SIZE)
118          return Page[ExpenseOut](items=await expenses_out(self.db, items), total=total, page=page, page_size=PAGE_SIZE)
119  
120      async def get(self, access: WalletAccess, expense_id: int) -> ExpenseOut:
121          """ one expense (deleted ones too, so old links still open) """
122          expense = await self.expenses.get(access.wallet.id, expense_id)
123          if expense is None:
124              raise NotFound("Expense not found")
125          return (await expenses_out(self.db, [expense]))[0]
126  
127      async def update(self, access: WalletAccess, expense_id: int, data: ExpenseUpdate, today: date) -> ExpenseOut:
128          """ changes an expense and its split together; refuses if someone else saved it first """
129          require_money_role(access, "edit expenses")
130          ensure_open(access)
131          expense = await self._load(access, expense_id)
132          self._require_author_or_owner(access, expense, "edit")
133          if data.version != expense.version:
134              raise Conflict("This expense was changed by someone else, reload it")
135          await self._check_fields(access, data, today, current_category=expense.category_id)
136          shares = await build_shares(self.db, access.wallet.id, data.amount_paise, data.split_type, data.shares, data.paid_by_id)
137  
138          before = (await expenses_out(self.db, [expense]))[0]
139          old_category, old_date = expense.category_id, expense.expense_date
140          expense.description = data.description.strip()
141          expense.amount_paise = data.amount_paise
142          expense.expense_date = data.expense_date
143          expense.category_id = data.category_id
144          expense.paid_by_id = data.paid_by_id
145          expense.split_type = data.split_type
146          expense.shares = shares
147          # touching a column makes sure the row is updated, so its version goes up even if only the split changed
148          expense.updated_at = datetime.now(UTC)
149          try:
150              await self.db.flush()
151          except StaleDataError:
152              raise Conflict("This expense was changed by someone else, reload it")
153  
154          after = (await expenses_out(self.db, [expense]))[0]
155          changes = _diff(before, after)
156          self.record(access.wallet.id, access.user.id, "expense.edited", "expense", expense.id,
157                      f'{access.user.display_name} edited "{expense.description}"', changes)
158          self.broadcast(access.wallet.id, {"type": "expense_updated", "expense_id": expense.id})
159          await check_budget(self, access.wallet.id, expense.category_id, expense.expense_date)
160          if (old_category, old_date.replace(day=1)) != (expense.category_id, expense.expense_date.replace(day=1)):
161              self.broadcast(access.wallet.id, {"type": "budgets_changed"})
162          await self.commit()
163          return after
164  
165      async def delete(self, access: WalletAccess, expense_id: int) -> None:
166          """ soft delete: the row stays, marked deleted, and stops counting everywhere """
167          require_money_role(access, "delete expenses")
168          ensure_open(access)
169          expense = await self._load(access, expense_id)
170          self._require_author_or_owner(access, expense, "delete")
171          expense.deleted = True
172          self.record(access.wallet.id, access.user.id, "expense.deleted", "expense", expense.id,
173                      f'{access.user.display_name} deleted "{expense.description}" {format_rupees(expense.amount_paise)}',
174                      {"deleted": [False, True]})
175          self.broadcast(access.wallet.id, {"type": "expense_deleted", "expense_id": expense.id})
176          await self.commit()
177  
178  
179  def _diff(before: ExpenseOut, after: ExpenseOut) -> dict:
180      """ field -> [old, new] for every field the edit changed, in words a person can read """
181      def split_text(e: ExpenseOut) -> str:
182          return f"{e.split_type}: " + ", ".join(f"{s.name} {format_rupees(s.share_paise)}" for s in e.shares)
183  
184      pairs = {
185          "description": (before.description, after.description),
186          "amount": (format_rupees(before.amount_paise), format_rupees(after.amount_paise)),
187          "date": (before.expense_date.isoformat(), after.expense_date.isoformat()),
188          "category": (before.category_name, after.category_name),
189          "paid by": (before.paid_by_name, after.paid_by_name),
190          "split": (split_text(before), split_text(after)),
191      }
192      return {field: [old, new] for field, (old, new) in pairs.items() if old != new}
```

**What each line does:**

- Line 1 — `UTC`, `date` and `datetime`.
- Line 3 — `StaleDataError`, the error SQLAlchemy raises when an update finds the row's version changed.
- Line 5 — `WalletAccess`.
- Line 6 — the errors used: `Conflict` 409, `NotFound` 404, `PermissionDenied` 403 and `RuleBroken` 422.
- Line 7 — `format_rupees`, to write amounts in messages.
- Line 8 — `Role`.
- Line 9 — the split tools from `domain/splits.py`: `ShareInput`, `SplitError`, `SplitType` and `compute_shares`.
- Line 10 — the `Expense` and `ExpenseShare` models.
- Lines 11–14 — the four repositories used.
- Line 15 — `Page`, the list envelope.
- Line 16 — the expense forms and answers.
- Line 17 — the shared helpers.
- Line 18 — `check_budget` from `services/budgets.py`, called after spending changes.
- Line 20 — `PAGE_SIZE = 20`: how many expenses per page; the frontend relies on the same number coming back in `page_size`.
- Lines 23–24 — `expenses_out` and its docstring: names live in other tables, so one function fills them in for a whole list.
- Line 25 — the set of every user id that appears, as payer or in a share. `e.shares` is already loaded because the relationship is declared `lazy="selectin"` (the database fetches all shares in one extra query when the expenses are loaded; async code cannot load lazily later).
- Line 26 — one query for all those names.
- Line 27 — one query for all those category names.
- Lines 28–36 — builds one `ExpenseOut` per expense, field by field; a name that cannot be found shows as `?` rather than crashing.
- Lines 37–38 — the loop that produces them, `for e in expenses`.
- Lines 41–42 — `build_shares` and its docstring: shared by expenses and recurring bills.
- Line 43 — `{user_id: role}` for the wallet.
- Line 44 — names of the payer and everyone in the split, for error messages.
- Lines 45–46 — the payer must be an owner or a member, else `RuleBroken`: "Arjun can't pay: only owners and members can".
- Lines 47–49 — the same check for everyone in the split.
- Line 50 — `try` the arithmetic.
- Line 51 — `compute_shares` with the amount, the split type (turned into the enum), the people and the payer; it returns `{user_id: share_paise}` and guarantees the shares add up to the total exactly.
- Lines 52–53 — if the split is impossible, the `SplitError` text is capitalised and re-raised as `RuleBroken` (422). Real messages: `Exact shares add up to ₹0.90, but the amount is ₹1.00`; `Each person can appear only once in a split`; `Amount must be more than zero`.
- Line 54 — builds an `ExpenseShare` row for each person, with the typed `value` and the worked-out `share_paise`.
- Lines 57–58 — `announce_new_expense` and its docstring: shared with the recurring-bill and import code.
- Line 59 — the payer's name.
- Line 60 — the summary sentence: `Ravi added "Groceries" ₹900.00, paid by Ravi`.
- Line 61 — stages the history line.
- Line 62 — the people to notify: everyone in the split **except** the person who did it.
- Line 63 — stages their notifications and queues their live bell messages.
- Line 64 — queues the wallet-wide live message `expense_added`.
- Lines 67–68 — `ExpenseService` and its docstring.
- Lines 70–73 — `__init__` calls the parent and adds the expense and category repositories.
- Lines 75–76 — `_check_fields` and its docstring.
- Lines 77–78 — no future dates.
- Line 79 — the category, **in this wallet**.
- Lines 80–81 — not found: "Pick one of this wallet's categories".
- Line 82 — a comment about an edge case.
- Lines 83–84 — a hidden category is refused for new expenses, but an old expense keeps its own hidden category when edited (`current_category`).
- Line 85 — returns the category name.
- Lines 87–88 — `_load` and its docstring.
- Line 89 — the expense in this wallet.
- Lines 90–91 — missing or already deleted: `NotFound`.
- Line 92 — returns it.
- Lines 94–95 — `_require_author_or_owner` and its docstring.
- Lines 96–97 — the owner may change anything; anyone else only what they created, else `PermissionDenied`.
- Lines 99–100 — `create` and its docstring.
- Line 101 — viewers are refused (403).
- Line 102 — archived wallets are refused (409).
- Line 103 — the date and category rules.
- Line 104 — works out the shares (and checks the people).
- Lines 105–107 — builds the `Expense` with the shares attached; `created_by_id` is the asker.
- Line 108 — stages it.
- Line 109 — `flush` sends the INSERT so the expense has an id for the history line and the links.
- Line 110 — history, notifications and live message.
- Line 111 — checks the budget for that category and month; it may add alerts.
- Line 112 — commit: saves everything, **then** sends the queued live messages.
- Line 113 — returns the answer with names filled in.
- Lines 115–116 — `search` and its docstring.
- Line 117 — one page of results and the total.
- Line 118 — builds the `Page[ExpenseOut]` envelope.
- Lines 120–121 — `get` and its docstring: unlike `_load` it also returns deleted expenses, so a link in an old notification still opens.
- Line 122 — the expense in this wallet.
- Lines 123–124 — not found: `NotFound`.
- Line 125 — returns it with names.
- Lines 127–128 — `update` and its docstring.
- Lines 129–130 — money role; wallet open.
- Line 131 — the live expense, or 404.
- Line 132 — only the author or the owner.
- Lines 133–134 — the **version check**: the form sends the version it loaded; if the row has moved on, `Conflict` (409): "This expense was changed by someone else, reload it".
- Line 135 — the date and category rules, letting the expense keep its own hidden category.
- Line 136 — works out the new shares.
- Line 138 — the expense as it looks **before** any change, for the history diff.
- Line 139 — remembers the old category and date for the budget messages.
- Lines 140–146 — copies the form's values onto the expense. Replacing `expense.shares` makes SQLAlchemy delete the old share rows and insert the new ones (the `delete-orphan` setting).
- Lines 147–148 — a comment and a change to `updated_at`: if only the split changed, no column of the expense row would differ and no UPDATE would run, so the version would not go up; touching a column forces it.
- Lines 149–152 — `flush` sends the UPDATE `... WHERE id = ? AND version = ?`. If someone saved between the check and now, no row matches and `StaleDataError` is raised, turned into the same 409.
- Line 154 — the expense after the change.
- Line 155 — `_diff` compares before and after.
- Lines 156–157 — history line with the readable changes.
- Line 158 — live `expense_updated` message.
- Line 159 — rechecks the budget for the new category and month.
- Lines 160–161 — if the category or the month changed, the budget bars of the old place changed too, so a `budgets_changed` message is queued.
- Line 162 — commit.
- Line 163 — returns the updated expense.
- Lines 165–166 — `delete` and its docstring.
- Lines 167–168 — money role; wallet open.
- Line 169 — the live expense.
- Line 170 — author or owner.
- Line 171 — `expense.deleted = True`: the row stays; every total and list ignores it.
- Lines 172–174 — history line, with `{"deleted": [false, true]}`.
- Line 175 — live message.
- Line 176 — commit.
- Lines 179–180 — `_diff` and its docstring: a plain function, not a method.
- Lines 181–182 — `split_text` makes the split readable: the split type and each person's share.
- Lines 184–191 — the six things that can change, as `(before, after)` pairs, amounts shown with `format_rupees`.
- Line 192 — keeps only the pairs that differ. Real result for an edit from ₹900.00 Groceries to ₹1,200.00 Eating out: `{'amount': ['₹900.00', '₹1,200.00'], 'category': ['Groceries', 'Eating out'], 'split': ['equal: Ravi ₹450.00, Priya ₹450.00', 'equal: Ravi ₹600.00, Priya ₹600.00']}`.

**Who uses this file:** [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) describes the form; doc 2 [section 3](02%20architecture.md#3-one-request-through-every-layer) follows one real add-expense request through every layer, and `create` is the service step in that trace. The arithmetic is `compute_shares` in `domain/splits.py` (part 2); the version column is in `models/expense.py` (part 2).

---

## 52. `backend/app/services/balances.py`: balances, suggestions and settle-up payments

### Simple version

The "who owes whom" use cases. The balances screen lists each person's balance and the shortest list of payments that would clear everything. A **settlement** is a record that someone paid someone back outside the app; recording it moves the two balances towards zero. Deleting a payment is a soft delete.

### Real-life example

The tally at the end of a trip. Everyone's net position is written next to their name, and the treasurer says "Arjun pays Ravi 400, Priya pays Ravi 300" instead of everyone paying everyone.

### Real-world use case

Storing only **facts** (expenses and payments) and working out the **balance** every time keeps one source of truth. A stored balance could drift out of step the first time a rule changed.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from app.core.deps import WalletAccess
 4  from app.core.errors import NotFound, PermissionDenied, RuleBroken
 5  from app.domain.balances import suggest_payments
 6  from app.domain.money import format_rupees
 7  from app.domain.roles import Role
 8  from app.models import Settlement
 9  from app.repositories.expenses import ExpenseRepository
10  from app.repositories.users import UserRepository
11  from app.repositories.wallets import WalletRepository
12  from app.schemas.expenses import BalanceOut, BalancesOut, PaymentSuggestion, SettlementIn, SettlementOut
13  from app.services.base import BaseService, ensure_open, load_balances, require_money_role
14  
15  
16  class BalanceService(BaseService):
17      """ balances, suggestions and recorded settle-up payments """
18  
19      def __init__(self, db):
20          super().__init__(db)
21          self.expenses = ExpenseRepository(db)
22  
23      async def balances(self, access: WalletAccess) -> BalancesOut:
24          """ each person's balance and the fewest payments that clear them all """
25          balances = await load_balances(self.db, access.wallet.id)
26          roles = await WalletRepository(self.db).roles(access.wallet.id)
27          names = await UserRepository(self.db).names(set(balances))
28          # people who left only appear if they still have a balance, which the leave rule prevents
29          shown = [uid for uid in balances if roles.get(uid) in (Role.OWNER, Role.MEMBER) or balances[uid] != 0]
30          return BalancesOut(
31              balances=[BalanceOut(user_id=uid, name=names[uid], role=roles.get(uid), balance_paise=balances[uid])
32                        for uid in sorted(shown, key=lambda u: (-balances[u], names[u]))],
33              suggestions=[PaymentSuggestion(from_user_id=p.from_user_id, from_name=names[p.from_user_id], to_user_id=p.to_user_id,
34                                             to_name=names[p.to_user_id], amount_paise=p.amount_paise)
35                           for p in suggest_payments(balances)],
36          )
37  
38      async def _settlements_out(self, settlements: list[Settlement]) -> list[SettlementOut]:
39          """ settlement rows -> api objects with names """
40          names = await UserRepository(self.db).names({s.from_user_id for s in settlements} | {s.to_user_id for s in settlements})
41          return [SettlementOut(id=s.id, from_user_id=s.from_user_id, from_name=names[s.from_user_id], to_user_id=s.to_user_id,
42                                to_name=names[s.to_user_id], amount_paise=s.amount_paise, settled_on=s.settled_on, note=s.note,
43                                created_by_id=s.created_by_id, deleted=s.deleted, created_at=s.created_at) for s in settlements]
44  
45      async def settlements(self, access: WalletAccess) -> list[SettlementOut]:
46          """ every recorded payment, newest first """
47          return await self._settlements_out(await self.expenses.list_settlements(access.wallet.id))
48  
49      async def record_payment(self, access: WalletAccess, data: SettlementIn, today: date) -> SettlementOut:
50          """ records "from paid to" outside the app; balances move by that amount """
51          require_money_role(access, "record payments")
52          ensure_open(access)
53          if data.from_user_id == data.to_user_id:
54              raise RuleBroken("A payment needs two different people")
55          if data.settled_on > today:
56              raise RuleBroken("The date can't be in the future")
57          roles = await WalletRepository(self.db).roles(access.wallet.id)
58          if any(roles.get(uid) not in (Role.OWNER, Role.MEMBER) for uid in (data.from_user_id, data.to_user_id)):
59              raise RuleBroken("Both people must be owners or members of this wallet")
60          if access.role != Role.OWNER and access.user.id not in (data.from_user_id, data.to_user_id):
61              raise PermissionDenied("You can only record payments you're part of")
62          settlement = Settlement(wallet_id=access.wallet.id, from_user_id=data.from_user_id, to_user_id=data.to_user_id,
63                                  amount_paise=data.amount_paise, settled_on=data.settled_on, note=data.note.strip(), created_by_id=access.user.id)
64          self.expenses.add(settlement)
65          await self.db.flush()
66          out = (await self._settlements_out([settlement]))[0]
67          summary = f"{out.from_name} paid {out.to_name} {format_rupees(out.amount_paise)}"
68          self.record(access.wallet.id, access.user.id, "settlement.recorded", "settlement", settlement.id, summary)
69          self.notify({data.from_user_id, data.to_user_id} - {access.user.id}, access.wallet.id, "settlement", summary, f"/wallets/{access.wallet.id}/balances")
70          self.broadcast(access.wallet.id, {"type": "settlement_added", "settlement_id": settlement.id})
71          await self.commit()
72          return out
73  
74      async def delete_payment(self, access: WalletAccess, settlement_id: int) -> None:
75          """ soft delete, by whoever recorded it or the owner """
76          require_money_role(access, "delete payments")
77          ensure_open(access)
78          settlement = await self.expenses.get_settlement(access.wallet.id, settlement_id)
79          if settlement is None or settlement.deleted:
80              raise NotFound("Payment not found")
81          if access.role != Role.OWNER and settlement.created_by_id != access.user.id:
82              raise PermissionDenied("You can only delete payments you recorded")
83          settlement.deleted = True
84          out = (await self._settlements_out([settlement]))[0]
85          self.record(access.wallet.id, access.user.id, "settlement.deleted", "settlement", settlement.id,
86                      f"{access.user.display_name} deleted the payment {out.from_name} → {out.to_name} {format_rupees(out.amount_paise)}",
87                      {"deleted": [False, True]})
88          self.broadcast(access.wallet.id, {"type": "settlement_deleted", "settlement_id": settlement.id})
89          await self.commit()
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — `WalletAccess`.
- Line 4 — `NotFound`, `PermissionDenied` and `RuleBroken`.
- Line 5 — `suggest_payments` from `domain/balances.py`.
- Line 6 — `format_rupees`.
- Line 7 — `Role`.
- Line 8 — the `Settlement` model.
- Line 9 — `ExpenseRepository` (settlement queries live there).
- Line 10 — `UserRepository`.
- Line 11 — `WalletRepository`.
- Line 12 — the balance and settlement shapes.
- Line 13 — the shared helpers.
- Lines 16–17 — `BalanceService` and its docstring.
- Lines 19–21 — `__init__` calls the parent and adds an `ExpenseRepository`.
- Lines 23–24 — `balances` and its docstring.
- Line 25 — `{user_id: balance_paise}` worked out from expenses and payments.
- Line 26 — the wallet's current roles.
- Line 27 — names for everyone with a balance.
- Lines 28–29 — a comment and `shown`: the people to list: current owners and members, plus anyone else only if their balance is not zero.
- Line 30 — builds the `BalancesOut`.
- Lines 31–32 — the balance rows, sorted by balance from the largest down (`-balances[u]`) and then by name, so the person owed most is first.
- Lines 33–35 — one `PaymentSuggestion` for each payment that `suggest_payments` returns. Real example: balances Ravi +₹700.00, Priya -₹300.00, Arjun -₹400.00 give two payments, Arjun to Ravi ₹400.00 and Priya to Ravi ₹300.00.
- Line 36 — closes the answer.
- Lines 38–39 — `_settlements_out` and its docstring.
- Line 40 — names for both sides of every payment.
- Lines 41–43 — one `SettlementOut` per row.
- Lines 45–47 — `settlements`: every recorded payment, newest first.
- Lines 49–50 — `record_payment` and its docstring.
- Line 51 — viewers are refused.
- Line 52 — archived wallets are refused.
- Lines 53–54 — payer and receiver must differ.
- Lines 55–56 — no future dates.
- Line 57 — the wallet's roles.
- Lines 58–59 — both people must currently be an owner or a member.
- Lines 60–61 — a member may record only payments they are part of; the owner may record any.
- Lines 62–63 — builds the `Settlement` with the note stripped and the asker as the creator.
- Line 64 — stages it (a settlement goes through the expense repository).
- Line 65 — `flush` for the id.
- Line 66 — the answer with names.
- Line 67 — the summary sentence: "Arjun paid Ravi ₹400.00".
- Line 68 — history line.
- Line 69 — notification to the two people **other than the asker**.
- Line 70 — live `settlement_added` message.
- Line 71 — commit.
- Line 72 — returns the answer.
- Lines 74–75 — `delete_payment` and its docstring.
- Lines 76–77 — money role; wallet open.
- Line 78 — finds the payment in this wallet.
- Lines 79–80 — missing or already deleted: `NotFound`.
- Lines 81–82 — only the owner or the person who recorded it.
- Line 83 — marks it deleted.
- Line 84 — builds the answer, for the names in the history line.
- Lines 85–87 — history line with an arrow between the two names.
- Line 88 — live message.
- Line 89 — commit.

**Who uses this file:** [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes).

### Connecting back

[Doc 1 section 9](01%20app%20overview.md#9-balances-and-settling-up) describes it. The arithmetic is `compute_balances` and `suggest_payments` in `domain/balances.py` (part 2); `load_balances` in `services/base.py` (part 5) gathers the totals.

---

## 53. `backend/app/services/budgets.py`: budgets and the 80% and 100% alerts

### Simple version

A budget is a monthly limit for one category. This file works out how full each bar is, and **after any spending change** checks whether a bar has just crossed 80% or 100%. Each alert is sent **at most once per category per month**, and everyone in the wallet is told.

### Real-life example

A fuel gauge with two warning lights. The first comes on at 80%, the second at 100%. Each light can come on only once a month, however many times the needle wobbles.

### Real-world use case

**Idempotent alerts**: the database's unique key decides "was this already sent?", so even two requests at the same moment cannot send a duplicate. The alert rides in the same transaction as the expense that caused it.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from app.core.deps import WalletAccess
 4  from app.core.errors import NotFound
 5  from app.domain.money import format_rupees
 6  from app.models import Budget
 7  from app.repositories.budgets import BudgetRepository
 8  from app.repositories.categories import CategoryRepository
 9  from app.repositories.expenses import ExpenseRepository
10  from app.repositories.wallets import WalletRepository
11  from app.schemas.budgets import BudgetIn, BudgetsOut, BudgetStatus
12  from app.services.base import BaseService, ensure_open, month_bounds, require_owner
13  
14  ALERT_LEVELS = (80, 100)
15  
16  
17  async def budget_statuses(db, wallet_id: int, day: date) -> list[BudgetStatus]:
18      """ every budget of the wallet with what was spent in day's month """
19      start, end, _ = month_bounds(day)
20      spent = await ExpenseRepository(db).spent_by_category(wallet_id, start, end)
21      return [
22          BudgetStatus(category_id=c.id, category_name=c.name, limit_paise=b.limit_paise,
23                       spent_paise=spent.get(c.id, 0), percent=spent.get(c.id, 0) * 100 // b.limit_paise)
24          for b, c in await BudgetRepository(db).list_with_categories(wallet_id)
25      ]
26  
27  
28  async def check_budget(service: BaseService, wallet_id: int, category_id: int, day: date) -> None:
29      """ after spending changes: sends the 80% and 100% alerts, each at most once per category per month """
30      budgets = BudgetRepository(service.db)
31      budget = await budgets.for_category(wallet_id, category_id)
32      if budget is None:
33          return
34      start, end, month = month_bounds(day)
35      spent = (await ExpenseRepository(service.db).spent_by_category(wallet_id, start, end)).get(category_id, 0)
36      percent = spent * 100 // budget.limit_paise
37      category = await CategoryRepository(service.db).get(wallet_id, category_id)
38      for level in ALERT_LEVELS:
39          if percent >= level and await budgets.record_alert(wallet_id, category_id, month, level):
40              word = "reached" if level == 100 else "passed 80% of"
41              message = f"{category.name} has {word} its {month} budget: {format_rupees(spent)} of {format_rupees(budget.limit_paise)}"
42              people = (await WalletRepository(service.db).roles(wallet_id)).keys()
43              service.notify(people, wallet_id, "budget_alert", message, f"/wallets/{wallet_id}/budgets")
44              service.broadcast(wallet_id, {"type": "budget_alert", "category": category.name, "percent": percent, "level": level})
45  
46  
47  class BudgetService(BaseService):
48      """ the budgets screen """
49  
50      def __init__(self, db):
51          super().__init__(db)
52          self.budgets = BudgetRepository(db)
53  
54      async def for_month(self, access: WalletAccess, day: date) -> BudgetsOut:
55          """ every budget with this month's spending """
56          return BudgetsOut(month=month_bounds(day)[2], items=await budget_statuses(self.db, access.wallet.id, day))
57  
58      async def set(self, access: WalletAccess, category_id: int, data: BudgetIn, today: date) -> BudgetsOut:
59          """ creates or changes a category's limit, then rechecks alerts """
60          require_owner(access, "set budgets")
61          ensure_open(access)
62          wallet_id = access.wallet.id
63          category = await CategoryRepository(self.db).get(wallet_id, category_id)
64          if category is None:
65              raise NotFound("Category not found")
66          budget = await self.budgets.for_category(wallet_id, category_id)
67          old = budget.limit_paise if budget else None
68          if budget is None:
69              budget = Budget(wallet_id=wallet_id, category_id=category_id, limit_paise=data.limit_paise)
70              self.budgets.add(budget)
71          budget.limit_paise = data.limit_paise
72          await self.db.flush()
73          before = format_rupees(old) if old is not None else "none"
74          self.record(wallet_id, access.user.id, "budget.set", "budget", budget.id,
75                      f"{access.user.display_name} set the {category.name} budget to {format_rupees(data.limit_paise)}",
76                      {"limit": [before, format_rupees(data.limit_paise)]})
77          await check_budget(self, wallet_id, category_id, today)
78          self.broadcast(wallet_id, {"type": "budgets_changed"})
79          await self.commit()
80          return await self.for_month(access, today)
81  
82      async def delete(self, access: WalletAccess, category_id: int) -> None:
83          """ removes a category's limit """
84          require_owner(access, "remove budgets")
85          ensure_open(access)
86          budget = await self.budgets.for_category(access.wallet.id, category_id)
87          if budget is None:
88              raise NotFound("This category has no budget")
89          category = await CategoryRepository(self.db).get(access.wallet.id, category_id)
90          await self.budgets.delete(budget)
91          self.record(access.wallet.id, access.user.id, "budget.removed", "budget", budget.id,
92                      f"{access.user.display_name} removed the {category.name} budget",
93                      {"limit": [format_rupees(budget.limit_paise), "none"]})
94          self.broadcast(access.wallet.id, {"type": "budgets_changed"})
95          await self.commit()
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — `WalletAccess`.
- Line 4 — `NotFound`.
- Line 5 — `format_rupees`.
- Line 6 — the `Budget` model.
- Lines 7–10 — the four repositories.
- Line 11 — the budget forms and answers.
- Line 12 — the shared helpers.
- Line 14 — `ALERT_LEVELS = (80, 100)`: the two percentages that trigger alerts.
- Lines 17–18 — `budget_statuses` and its docstring.
- Line 19 — the month's first day and the first day after it.
- Line 20 — spending per category in that month.
- Line 21 — returns one `BudgetStatus` per budget.
- Lines 22–23 — for each budget `b` and category `c`: the limit, what was spent (0 if nothing) and `percent`, computed with **whole-number division** (`//`): `spent * 100 // limit`. Real examples with a limit of ₹1,000.00 (100000 paise): spent 90000 gives 90, spent 100000 gives 100 and spent 79999 gives 79. The limit is never 0 because `BudgetIn` requires it above 0.
- Line 24 — the loop over `list_with_categories`.
- Line 25 — closes the list.
- Lines 28–29 — `check_budget` and its docstring; it takes the **service** (not just the session) so it can use its `notify` and `broadcast`.
- Line 30 — a `BudgetRepository`.
- Line 31 — the budget of this category.
- Lines 32–33 — no budget on this category: nothing to check.
- Line 34 — the month's bounds and its `YYYY-MM` text.
- Line 35 — how much was spent in this category this month.
- Line 36 — the percentage.
- Line 37 — the category, for its name.
- Line 38 — loops over 80 and then 100.
- Line 39 — if the percentage has reached the level **and** `record_alert` returns true (this is the first time this level was recorded for this category and month), then send. Note that one big expense can jump from below 80 straight to 100 or more; both alerts then fire, each once.
- Line 40 — the wording for the message: "reached" for 100, "passed 80% of" for 80.
- Line 41 — the message, for example "Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00".
- Line 42 — everybody in the wallet, viewers included (the keys of the roles dictionary).
- Line 43 — stages a notification for each of them.
- Line 44 — queues the live `budget_alert` message (the open wallet screen shows a banner).
- Lines 47–48 — `BudgetService` and its docstring.
- Lines 50–52 — `__init__` calls the parent and adds a `BudgetRepository`.
- Lines 54–56 — `for_month` builds the `BudgetsOut` for a month.
- Lines 58–59 — `set` and its docstring.
- Lines 60–61 — owner only; wallet open.
- Line 62 — shortcut for the wallet id.
- Line 63 — the category, in this wallet.
- Lines 64–65 — not found: `NotFound`.
- Line 66 — the existing budget, if any.
- Line 67 — the old limit, for the history line.
- Lines 68–70 — if there is none, create and stage one.
- Line 71 — sets the limit (for a new budget this repeats the value; harmless).
- Line 72 — `flush` for the id.
- Line 73 — the "before" text: the old limit, or `none`.
- Lines 74–76 — history line with `{"limit": [before, after]}`.
- Line 77 — rechecks the alerts straight away: lowering a limit can cross 80% or 100% on its own.
- Line 78 — live `budgets_changed` message.
- Line 79 — commit.
- Line 80 — returns the screen's data.
- Lines 82–83 — `delete` and its docstring.
- Lines 84–85 — owner only; wallet open.
- Line 86 — the budget of the category.
- Lines 87–88 — none: `NotFound`.
- Line 89 — the category, for the name.
- Line 90 — stages the deletion.
- Lines 91–93 — history line with `[old limit, "none"]`.
- Line 94 — live message.
- Line 95 — commit.

**Who uses this file:** [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) describes the levels. `BudgetRepository.record_alert` (part 4) is the clever query; doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) shows the live message. The test `test_alerts_fire_once_at_80_and_once_at_100` is in part 10.

---
