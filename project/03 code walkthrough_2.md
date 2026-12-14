# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 2 of 14)

This is part 2 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the pure rules and the tables: `domain/` and `models/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- **part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27** (this part)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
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

- What does each file in `backend/app/domain/` do, in one line? → [the `backend/app/domain/` file list](#folder-backendappdomain-6-files)
- What does `__init__.py` in `backend/app/domain/` do, line by line? → [section 12](#12-backendappdomain__init__py-the-package-marker)
- What does `money.py` in `backend/app/domain/` do, line by line? → [section 13](#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown)
- What does `roles.py` in `backend/app/domain/` do, line by line? → [section 14](#14-backendappdomainrolespy-the-three-roles)
- What does `splits.py` in `backend/app/domain/` do, line by line? → [section 15](#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up)
- What does `balances.py` in `backend/app/domain/` do, line by line? → [section 16](#16-backendappdomainbalancespy-who-owes-whom)
- What does `schedule.py` in `backend/app/domain/` do, line by line? → [section 17](#17-backendappdomainschedulepy-due-dates-of-recurring-bills)
- What does each file in `backend/app/models/` do, in one line? → [the `backend/app/models/` file list](#folder-backendappmodels-10-files)
- What does `__init__.py` in `backend/app/models/` do, line by line? → [section 18](#18-backendappmodels__init__py-loading-every-table)
- What does `base.py` in `backend/app/models/` do, line by line? → [section 19](#19-backendappmodelsbasepy-the-base-class-and-the-naming-rules)
- What does `user.py` in `backend/app/models/` do, line by line? → [section 20](#20-backendappmodelsuserpy-the-users-table)
- What does `wallet.py` in `backend/app/models/` do, line by line? → [section 21](#21-backendappmodelswalletpy-wallets-memberships-invites-and-categories)
- What does `expense.py` in `backend/app/models/` do, line by line? → [section 22](#22-backendappmodelsexpensepy-expenses-shares-and-settle-ups)
- What does `budget.py` in `backend/app/models/` do, line by line? → [section 23](#23-backendappmodelsbudgetpy-budgets-and-their-alerts)
- What does `recurring.py` in `backend/app/models/` do, line by line? → [section 24](#24-backendappmodelsrecurringpy-recurring-bills)
- What does `statement_import.py` in `backend/app/models/` do, line by line? → [section 25](#25-backendappmodelsstatement_importpy-statement-import-jobs)
- What does `activity.py` in `backend/app/models/` do, line by line? → [section 26](#26-backendappmodelsactivitypy-the-activity-history)
- What does `notification.py` in `backend/app/models/` do, line by line? → [section 27](#27-backendappmodelsnotificationpy-notifications)

---

## Folder: `backend/app/domain/` (6 files)

Pure rules: money, roles, splits, balances and due dates. No FastAPI and no database in this folder, so every file can be tested on its own.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#12-backendappdomain__init__py-the-package-marker) — marks `domain` as a package; its docstring says this folder has no FastAPI and no database.
- [`money.py`](#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown) — the largest allowed amount, and the functions that turn rupees into paise and back into text.
- [`roles.py`](#14-backendappdomainrolespy-the-three-roles) — the `Role` enum (owner, member, viewer) and the one rule about who handles money.
- [`splits.py`](#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) — the three split types and `compute_shares`, which always returns shares that sum to the total.
- [`balances.py`](#16-backendappdomainbalancespy-who-owes-whom) — `compute_balances` and `suggest_payments`: the arithmetic behind the Balances screen.
- [`schedule.py`](#17-backendappdomainschedulepy-due-dates-of-recurring-bills) — `Frequency` (monthly, weekly) and the two functions that work out due dates.

## 12. `backend/app/domain/__init__.py`: the package marker

### Simple version

A marker file with one docstring. It makes `app/domain/` importable and states the folder's one rule: **pure** code only.

### Real-life example

The drawer label "arithmetic and rules: no tools, no cupboards". Anything in the drawer can be used with just a pencil and paper.

### Real-world use case

Keeping the rules of the business free of frameworks is what lets you test them with plain function calls, reuse them in a script, and rewrite the web layer without touching them.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ pure business rules (money, splits, balances, schedules, roles): no fastapi and no database, so they are easy to test """
```

**What each line does:**

- Line 1 — the docstring: pure business rules (money, splits, balances, schedules, roles), no FastAPI and no database, so they are easy to test.

**Who uses this file:** nothing imports it; it is started or read directly (Python loads it the first time anything under `app.domain` is imported).

### Connecting back

Doc 2 [section 2](02%20architecture.md#2-the-backend-in-layers-and-why) explained why `domain` imports nothing from the rest of the app; the import matrix there proves it. The five files after this one are the rules themselves.

---

## 13. `backend/app/domain/money.py`: money in paise, and how it is shown

### Simple version

Money is stored as a whole number of **paise** (₹900.50 is 90050), because whole numbers add up exactly. This file has the largest amount allowed and three small functions: typed text into paise, paise into plain text, and paise into the friendly Indian format `₹1,00,000.00`.

### Real-life example

A shopkeeper who keeps all prices in coins, never in "rupee-and-a-bit", so the till never ends up a fraction short. Only the receipt shows the amount in rupees.

### Real-world use case

Floating-point numbers cannot store `0.1` exactly (`0.1 + 0.2` is `0.30000000000000004`), which is why serious money code uses integers (cents, paise) or a decimal type. The display format is a separate, last step.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from decimal import ROUND_HALF_UP, Decimal
 2  
 3  # the largest single expense allowed: ten lakh rupees, in paise
 4  MAX_AMOUNT_PAISE = 10_00_000 * 100
 5  
 6  
 7  def rupees_to_paise(text: str) -> int:
 8      """ turns "900", "900.5" or "900.50" into 90050 paise; raises ValueError for anything else """
 9      value = Decimal(text.strip().replace(",", ""))
10      if value != value.quantize(Decimal("0.01")):
11          raise ValueError(f"{text!r} has more than 2 decimal places")
12      return int((value * 100).to_integral_value(rounding=ROUND_HALF_UP))
13  
14  
15  def paise_to_text(paise: int) -> str:
16      """ 90050 -> "900.50", used in messages and the activity history """
17      sign = "-" if paise < 0 else ""
18      return f"{sign}{abs(paise) // 100}.{abs(paise) % 100:02d}"
19  
20  
21  def format_rupees(paise: int) -> str:
22      """ 10000000 -> "₹1,00,000.00", -3666 -> "-₹36.66": indian grouping, for messages people read """
23      rupees, rest = divmod(abs(paise), 100)
24      digits = str(rupees)
25      # the last three digits stay together, then commas every two digits (lakh, crore)
26      head, tail = digits[:-3], digits[-3:]
27      while len(head) > 2:
28          tail = head[-2:] + "," + tail
29          head = head[:-2]
30      grouped = f"{head},{tail}" if head else tail
31      return f"{'-' if paise < 0 else ''}₹{grouped}.{rest:02d}"
```

**What each line does:**

- Line 1 — `Decimal` is Python's exact decimal number type; `ROUND_HALF_UP` is the school rule for rounding (0.5 goes up).
- Lines 3–4 — `MAX_AMOUNT_PAISE`: the largest single expense, **ten lakh rupees** (10,00,000), written in paise: `10_00_000 * 100` is 100,000,000. The underscores are only for reading. `schemas/expenses.py` uses this constant, so the limit exists in one place.
- Lines 7–8 — `rupees_to_paise` turns typed text into paise. Real results: `"900"` gives 90000, `"900.5"` and `"900.50"` both give 90050, and `"1,000"` gives 100000.
- Line 9 — `text.strip().replace(",", "")` removes spaces and thousands commas, then `Decimal(...)` reads the number exactly. Text that is not a number raises an error here.
- Lines 10–11 — `value.quantize(Decimal("0.01"))` rounds to two decimal places; if that changes the value, the person typed more than 2 decimals, and a `ValueError` says so. Real result: `"900.555"` raises `'900.555' has more than 2 decimal places`.
- Line 12 — multiplies by 100 and converts to a whole number with `ROUND_HALF_UP`; `int(...)` makes it a normal integer. (After line 10 the rounding never actually changes anything, but it makes the intent explicit.)
- Lines 15–18 — `paise_to_text` is the plain version used in activity history lines. Line 17 remembers a minus sign; line 18 prints the rupees (`// 100`, whole-number division) and the paise (`% 100`, the remainder) padded to two digits (`:02d`). Real results: 90050 gives `900.50`, -3666 gives `-36.66`, 5 gives `0.05`.
- Lines 21–22 — `format_rupees` is the friendly version used in messages people read, with the **Indian grouping**: the last three digits together, then a comma every two digits (lakh and crore).
- Line 23 — `divmod(abs(paise), 100)` gives the rupees and the leftover paise in one step.
- Lines 24–26 — turns the rupees into text and splits it into the last three digits (`tail`) and everything before them (`head`).
- Lines 27–29 — while more than two digits remain in `head`, move the last two of them into `tail` behind a comma. For 1234567 the head `1234` becomes `12` and the tail becomes `34,567`.
- Line 30 — puts the rest together: `head,tail` or just `tail` for small numbers.
- Line 31 — adds `-` for negatives, the ₹ sign, the grouped rupees and the 2-digit paise. Real results: 10000000 gives `₹1,00,000.00`, 123456789 gives `₹12,34,567.89`, -3666 gives `-₹36.66`.

**Who uses this file:** [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up), [`backend/app/schemas/budgets.py`](03%20code%20walkthrough_3.md#33-backendappschemasbudgetspy-budgets-and-the-dashboard), [`backend/app/schemas/expenses.py`](03%20code%20walkthrough_3.md#32-backendappschemasexpensespy-expenses-balances-and-settle-ups), [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job).

### Connecting back

Doc 2 [section 4](02%20architecture.md#4-the-data-tables-and-how-they-connect) lists "money as integer paise" as a design choice. The frontend has the same idea in `src/lib/money.ts` (part 12).

---

## 14. `backend/app/domain/roles.py`: the three roles

### Simple version

A person has one of three roles in a wallet: **owner**, **member** or **viewer**. This file defines them as an enum, so the code can never mistype `"memebr"`, and says that owners and members can handle money while viewers can only look.

### Real-life example

Badge colours at a club: gold (owner), blue (member), grey (viewer). Everyone can walk in and see the notice board, but only gold and blue badges may put money in the tin.

### Real-world use case

Role-based access control (RBAC) is the standard way to say who may do what. Keeping the roles in one enum, and the "can handle money" decision in one function, means a change of policy is one edit.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from enum import StrEnum
 2  
 3  
 4  class Role(StrEnum):
 5      """ a person's role inside one wallet """
 6  
 7      OWNER = "owner"
 8      MEMBER = "member"
 9      VIEWER = "viewer"
10  
11  
12  def can_handle_money(role: Role) -> bool:
13      """ only owners and members can pay, owe or be owed; viewers only look """
14      return role in (Role.OWNER, Role.MEMBER)
```

**What each line does:**

- Line 1 — `StrEnum` is an enum whose members are also plain strings, so `Role.OWNER == "owner"` is true and a role can be stored in the database column as text and compared directly.
- Lines 4–5 — the `Role` class and its docstring.
- Lines 7–9 — the three members: `OWNER = "owner"`, `MEMBER = "member"`, `VIEWER = "viewer"`. Real result: `list(Role)` is `[Role.OWNER, Role.MEMBER, Role.VIEWER]`, and `Role("owner")` turns the stored text back into the enum.
- Lines 12–14 — `can_handle_money(role)`: true for owner and member, false for viewer. It is used by `require_money_role` in `services/base.py`, which is why a viewer's attempt to add an expense answers 403.

**Who uses this file:** [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) is the table of what each role can do; the code mostly checks this file's function and `Role.OWNER`. The frontend has a matching helper in `src/lib/roles.ts` (part 12).

---

## 15. `backend/app/domain/splits.py`: splitting an expense so the paise add up

### Simple version

When an expense is split, someone has to decide how many paise each person owes. `compute_shares` does that for three kinds of split (equal, exact, percent) and guarantees that the shares add up to **exactly** the total, handing out the leftover paise from rounding.

### Real-life example

Cutting ₹100 (10,000 paise) three ways: 3,333 each leaves 1 paisa over. Someone has to take it. This function gives the extra paisa to whoever paid, so nobody disputes the bill and the till balances to the paisa.

### Real-world use case

Splitting a bill, a salary or a tax is a classic **rounding** problem. Any financial system must decide where the odd paisa goes and test that totals always match. Because this is a pure function it can be tested with hundreds of inputs without a database.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from dataclasses import dataclass
 2  from enum import StrEnum
 3  
 4  from app.domain.money import format_rupees
 5  
 6  
 7  class SplitType(StrEnum):
 8      """ the three ways an expense can be divided """
 9  
10      EQUAL = "equal"
11      EXACT = "exact"
12      PERCENT = "percent"
13  
14  
15  @dataclass
16  class ShareInput:
17      """ one person in a split; value is paise for exact, basis points (1% = 100) for percent, unused for equal """
18  
19      user_id: int
20      value: int = 0
21  
22  
23  class SplitError(ValueError):
24      """ a split that does not add up or is otherwise impossible """
25  
26  
27  def compute_shares(total_paise: int, split_type: SplitType, people: list[ShareInput], payer_id: int) -> dict[int, int]:
28      """ returns user_id -> share in paise; the shares always add up to total_paise exactly """
29      if total_paise <= 0:
30          raise SplitError("amount must be more than zero")
31      if not people:
32          raise SplitError("split between at least one person")
33      ids = [p.user_id for p in people]
34      if len(set(ids)) != len(ids):
35          raise SplitError("each person can appear only once in a split")
36  
37      if split_type == SplitType.EXACT:
38          if any(p.value <= 0 for p in people):
39              raise SplitError("every exact share must be more than zero")
40          given = sum(p.value for p in people)
41          if given != total_paise:
42              raise SplitError(f"exact shares add up to {format_rupees(given)}, but the amount is {format_rupees(total_paise)}")
43          return {p.user_id: p.value for p in people}
44  
45      if split_type == SplitType.PERCENT:
46          if any(p.value <= 0 for p in people):
47              raise SplitError("every percentage must be more than zero")
48          if sum(p.value for p in people) != 100_00:
49              raise SplitError("percentages must add up to 100")
50          shares = {p.user_id: total_paise * p.value // 100_00 for p in people}
51      else:
52          shares = {uid: total_paise // len(ids) for uid in ids}
53  
54      # the paise lost to rounding go to the payer if they are in the split, otherwise to the first person
55      leftover = total_paise - sum(shares.values())
56      shares[payer_id if payer_id in shares else ids[0]] += leftover
57      return shares
```

**What each line does:**

- Lines 1–2 — `dataclass` (a class that is just fields) and `StrEnum`.
- Line 4 — `format_rupees`, used in one error message.
- Lines 7–12 — `SplitType`: `equal`, `exact` and `percent`; the text values are what the API and the database use.
- Lines 15–20 — `ShareInput` is one person in a split: a `user_id` and a `value`. What `value` means depends on the split type: **paise** for exact, **basis points** for percent (1% = 100, so 33.34% is 3334), and unused for equal.
- Lines 23–24 — `SplitError`, a `ValueError` for any split that cannot work. The service layer catches it and turns it into the 422 `rule_broken` answer.
- Lines 27–28 — `compute_shares(total_paise, split_type, people, payer_id)` returns a dictionary from user id to that person's share in paise.
- Lines 29–32 — two basic checks: the amount must be above zero and at least one person must be in the split.
- Lines 33–35 — each person may appear only once: the list of ids is turned into a set; if it is shorter, someone is listed twice.
- Lines 37–39 — the **exact** split: every person's typed amount must be above zero, otherwise `every exact share must be more than zero`.
- Lines 40–42 — the exact amounts must add up to the total, otherwise the error names both sums in rupees. Real result for ₹100 split as 60 + 30: `exact shares add up to ₹90.00, but the amount is ₹100.00`.
- Line 43 — when it adds up, the typed amounts **are** the shares: `{1: 6000, 2: 4000}` for 10000 paise as 60 + 40.
- Lines 45–47 — the **percent** split: every percentage must be above zero.
- Lines 48–49 — the basis points must add up to `100_00` (10,000 = 100%), otherwise `percentages must add up to 100`.
- Line 50 — each share is `total * value // 10000`: whole-number division, which rounds **down**, so the shares can add up to a few paise too little.
- Lines 51–52 — the **equal** split: everyone gets `total // number of people`, again rounded down.
- Lines 54–56 — the leftover. Line 55 computes how many paise were lost to rounding (total minus the sum of the shares); line 56 adds all of them to the payer if the payer is in the split, otherwise to the first person listed. Real results for ₹100 between persons 1, 2 and 3: with payer 2, `{1: 3333, 2: 3334, 3: 3333}`; with a payer who is not in the split (9), `{1: 3334, 2: 3333, 3: 3333}`. Percent 33.34% / 33.33% / 33.33% gives `{1: 3334, 2: 3333, 3: 3333}`.
- Line 57 — returns the shares; by construction they sum to `total_paise`.

**Who uses this file:** [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background).

### Connecting back

[Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) describes the three split types for users. In the trace in doc 2 [section 3](02%20architecture.md#3-one-request-through-every-layer) this function returned `{1: 30000, 2: 30000, 3: 30000}` for ₹900 between three people.

---

## 16. `backend/app/domain/balances.py`: who owes whom

### Simple version

Two functions. `compute_balances` works out each person's net position: positive means others owe them, negative means they owe others. `suggest_payments` then proposes the smallest sensible list of "X pays Y" payments that would bring everybody to zero.

### Real-life example

After a trip, one friend has paid for most things and two have paid little. First you total what each person paid and what each person's share of everything was, and the difference is each person's balance. Then, instead of everyone paying everyone, the biggest debtor pays the biggest creditor, and so on, until all are even.

### Real-world use case

This is what every expense-sharing app does (Splitwise and its competitors). The "greedy" suggestion does not always give the absolute fewest payments, but it is simple, deterministic and never gives a wrong total.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from dataclasses import dataclass
 2  
 3  
 4  @dataclass
 5  class SuggestedPayment:
 6      """ one payment that helps settle the wallet: from_user pays to_user """
 7  
 8      from_user_id: int
 9      to_user_id: int
10      amount_paise: int
11  
12  
13  def compute_balances(paid: dict[int, int], owed: dict[int, int], sent: dict[int, int], received: dict[int, int], people: list[int]) -> dict[int, int]:
14      """ balance = paid - own shares + settle-ups sent - settle-ups received; positive means others owe you """
15      return {uid: paid.get(uid, 0) - owed.get(uid, 0) + sent.get(uid, 0) - received.get(uid, 0) for uid in people}
16  
17  
18  def suggest_payments(balances: dict[int, int]) -> list[SuggestedPayment]:
19      """ greedy: the person who owes most pays the person owed most, until everyone is at zero """
20      debtors = sorted(((-b, uid) for uid, b in balances.items() if b < 0), reverse=True)
21      creditors = sorted(((b, uid) for uid, b in balances.items() if b > 0), reverse=True)
22      payments: list[SuggestedPayment] = []
23      i = j = 0
24      while i < len(debtors) and j < len(creditors):
25          owe, debtor = debtors[i]
26          due, creditor = creditors[j]
27          amount = min(owe, due)
28          payments.append(SuggestedPayment(debtor, creditor, amount))
29          debtors[i] = (owe - amount, debtor)
30          creditors[j] = (due - amount, creditor)
31          if debtors[i][0] == 0:
32              i += 1
33          if creditors[j][0] == 0:
34              j += 1
35      return payments
```

**What each line does:**

- Line 1 — `dataclass`.
- Lines 4–10 — `SuggestedPayment`: one suggested payment: who pays (`from_user_id`), who receives (`to_user_id`) and how many paise.
- Line 13 — `compute_balances(paid, owed, sent, received, people)`: four dictionaries from user id to paise, plus the list of people to report on.
- Lines 14–15 — the formula, in the docstring and in one line: **balance = paid − own shares + settle-ups sent − settle-ups received**. `.get(uid, 0)` treats someone who is missing from a dictionary as zero. Real example: Ravi paid ₹900 and each of three people owes ₹300 of it; Arjun has already sent ₹100 to Priya. Result `{1: 60000, 2: -40000, 3: -20000}`: Ravi is owed ₹600, Priya owes ₹400, Arjun owes ₹200.
- Lines 18–19 — `suggest_payments(balances)` and its docstring: a **greedy** method.
- Line 20 — `debtors`: everyone with a negative balance, as `(amount owed, user id)` pairs, sorted so the biggest debt is first. The minus sign makes the amounts positive.
- Line 21 — `creditors`: everyone with a positive balance, biggest first.
- Lines 22–23 — an empty list for the answer and two pointers, `i` for the debtors and `j` for the creditors.
- Lines 24–26 — while both lists still have someone, take the current biggest debtor and the current biggest creditor.
- Lines 27–28 — the payment is the smaller of "what the debtor still owes" and "what the creditor is still owed", from debtor to creditor.
- Lines 29–30 — subtract that payment from both.
- Lines 31–34 — whoever reached zero is done, so move that pointer on to the next person.
- Line 35 — returns the payments. For the example above: Priya pays Ravi ₹400 and Arjun pays Ravi ₹200: `[SuggestedPayment(from_user_id=2, to_user_id=1, amount_paise=40000), SuggestedPayment(from_user_id=3, to_user_id=1, amount_paise=20000)]`.

**Who uses this file:** [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers).

### Connecting back

[Doc 1 section 9](01%20app%20overview.md#9-balances-and-settling-up) explains balances to users. `load_balances` in `services/base.py` (part 5) collects the totals from the database and calls `compute_balances`; nothing in the database stores a balance.

---

## 17. `backend/app/domain/schedule.py`: due dates of recurring bills

### Simple version

A recurring bill is due on a fixed day of the month (1 to 28) or on a weekday (Monday = 0 to Sunday = 6). This file has the two frequencies and two functions: the first due date on or after a day, and the next due date after one.

### Real-life example

"Rent is due on the 5th" or "the cleaner comes every Monday". Given today's date, which is the next one? Each month has a different length, so the calendar must be consulted.

### Real-world use case

Anything that repeats (subscriptions, payroll, reminders) needs date arithmetic that handles month ends, year changes and weekdays. It is usually written once, as pure functions, and heavily tested, because date bugs are subtle.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import calendar
 2  from datetime import date, timedelta
 3  from enum import StrEnum
 4  
 5  
 6  class Frequency(StrEnum):
 7      """ how often a recurring bill repeats """
 8  
 9      MONTHLY = "monthly"
10      WEEKLY = "weekly"
11  
12  
13  def first_due_on_or_after(start: date, frequency: Frequency, day: int) -> date:
14      """ the first date on or after start that matches the rule; day is 1-28 for monthly, 0-6 (monday=0) for weekly """
15      if frequency == Frequency.WEEKLY:
16          return start + timedelta(days=(day - start.weekday()) % 7)
17      candidate = start.replace(day=day)
18      return candidate if candidate >= start else next_due(candidate, frequency, day)
19  
20  
21  def next_due(current: date, frequency: Frequency, day: int) -> date:
22      """ the due date after current """
23      if frequency == Frequency.WEEKLY:
24          return current + timedelta(days=7)
25      year, month = (current.year + 1, 1) if current.month == 12 else (current.year, current.month + 1)
26      return date(year, month, min(day, calendar.monthrange(year, month)[1]))
```

**What each line does:**

- Lines 1–3 — `calendar` (for month lengths), `date` and `timedelta`, and `StrEnum`.
- Lines 6–10 — `Frequency`: `monthly` or `weekly`.
- Lines 13–14 — `first_due_on_or_after(start, frequency, day)` and its docstring: the first date on or after `start` that matches the rule. `day` is 1-28 for monthly (28 so every month has it) and 0-6 for weekly, with Monday = 0.
- Lines 15–16 — weekly: `(day - start.weekday()) % 7` is how many days until the next such weekday (0 if today is that weekday). Real result: from Friday 2027-01-15, asking for Monday (0) gives 2027-01-18.
- Line 17 — monthly: put `start` into the chosen day of its own month; for 2027-01-15 and day 1 that is 2027-01-01.
- Line 18 — if that date is not earlier than `start`, use it; otherwise the day has already passed this month, so ask `next_due` for next month. Real results: from 2027-01-15 with day 1 gives 2027-02-01; from 2027-01-01 with day 1 gives 2027-01-01 itself.
- Lines 21–22 — `next_due(current, frequency, day)`: the due date **after** `current`.
- Lines 23–24 — weekly: simply 7 days later (2027-01-15 gives 2027-01-22).
- Line 25 — monthly: works out the next month and year; December rolls over to January of the next year (2027-12-05 gives 2028-01-05).
- Line 26 — builds the date. `calendar.monthrange(year, month)[1]` is the number of days in that month, and `min(day, ...)` clamps the day so that a bill on day 31 would not break February (the app only allows 1-28, but the function is safe anyway: 2027-01-31 with day 31 gives 2027-02-28).

**Who uses this file:** [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the feature. `services/recurring.py` (part 7) uses both functions when a bill is created and when the scheduled job adds missed occurrences.

---

## Folder: `backend/app/models/` (10 files)

The 14 tables as Python classes.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#18-backendappmodels__init__py-loading-every-table) — imports all the model classes so `Base.metadata` knows every table.
- [`base.py`](#19-backendappmodelsbasepy-the-base-class-and-the-naming-rules) — `Base` (the parent of every table), constraint naming rules, and the `created_at` mixin.
- [`user.py`](#20-backendappmodelsuserpy-the-users-table) — `User`: one account, with a unique username and email.
- [`wallet.py`](#21-backendappmodelswalletpy-wallets-memberships-invites-and-categories) — four tables: `Wallet`, `Membership`, `Invite` and `Category`.
- [`expense.py`](#22-backendappmodelsexpensepy-expenses-shares-and-settle-ups) — three tables: `Expense` (with a version number), `ExpenseShare` and `Settlement`.
- [`budget.py`](#23-backendappmodelsbudgetpy-budgets-and-their-alerts) — two tables: `Budget` (a monthly limit) and `BudgetAlert` (remembers which alerts were sent).
- [`recurring.py`](#24-backendappmodelsrecurringpy-recurring-bills) — `RecurringBill`: a bill the scheduler turns into an expense on every due date.
- [`statement_import.py`](#25-backendappmodelsstatement_importpy-statement-import-jobs) — `ImportJob`: an uploaded statement and what happened to it.
- [`activity.py`](#26-backendappmodelsactivitypy-the-activity-history) — `Activity`: one line of a wallet's permanent history, only ever added.
- [`notification.py`](#27-backendappmodelsnotificationpy-notifications) — `Notification`: a message for one person, shown under the bell.

## 18. `backend/app/models/__init__.py`: loading every table

### Simple version

This file imports every model class and lists them. The reason is subtle: SQLAlchemy only knows about a table once its class has been **imported**, so Alembic (which compares the tables to the database) and the tests (which create and empty them) need one place that loads them all.

### Real-life example

A register at the school gate: every class teacher must sign it, or that class does not exist as far as the fire drill is concerned.

### Real-world use case

In SQLAlchemy projects this "import everything in `__init__`" file is the usual way to make sure `metadata` is complete before `create_all`, `drop_all` or migrations run. A missing import means a missing table, and a confusing bug.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  """ importing this package loads every table into Base.metadata, which alembic and the tests need """
 2  
 3  from app.models.activity import Activity
 4  from app.models.base import Base
 5  from app.models.budget import Budget, BudgetAlert
 6  from app.models.expense import Expense, ExpenseShare, Settlement
 7  from app.models.notification import Notification
 8  from app.models.recurring import RecurringBill
 9  from app.models.statement_import import ImportJob
10  from app.models.user import User
11  from app.models.wallet import Category, Invite, Membership, Wallet
12  
13  __all__ = ["Activity", "Base", "Budget", "BudgetAlert", "Category", "Expense", "ExpenseShare", "ImportJob",
14             "Invite", "Membership", "Notification", "RecurringBill", "Settlement", "User", "Wallet"]
```

**What each line does:**

- Line 1 — the docstring: importing this package loads every table into `Base.metadata`, which Alembic and the tests need.
- Lines 3–11 — nine imports, one per model file, bringing in 15 classes: `Activity`, `Base`, `Budget` and `BudgetAlert`, `Expense`, `ExpenseShare` and `Settlement`, `Notification`, `RecurringBill`, `ImportJob`, `User`, and `Category`, `Invite`, `Membership` and `Wallet`. They are in alphabetical order by file, which is only a tidy habit.
- Lines 13–14 — `__all__` lists the public names. It lets other files write `from app.models import User, Wallet` and tells tools these names are intentional.

**Who uses this file:** [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

`alembic/env.py` (part 9) and `tests/conftest.py` (part 10) both import `Base` from here. The classes themselves are explained in the next nine sections.

---

## 19. `backend/app/models/base.py`: the base class and the naming rules

### Simple version

Two shared building blocks for all tables: `Base`, which every table class inherits from, and `CreatedAtMixin`, which gives a table a `created_at` column that the database fills in by itself. Also a rule for naming indexes and constraints predictably.

### Real-life example

A company form template: every department's form starts from the same sheet with the same "date filed" box already printed, and a numbering scheme (`FK-sales-customer`) so any form can be found by its code.

### Real-world use case

Predictable constraint names matter in real projects: when a migration has to drop or change a foreign key, it needs the name. Without a naming rule the database invents a name, and it is different on every machine.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import datetime
 2  
 3  from sqlalchemy import DateTime, MetaData, func
 4  from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
 5  
 6  # gives every index and constraint a predictable name, so later migrations can find them by name
 7  NAMING = {
 8      "ix": "ix_%(column_0_label)s",
 9      "uq": "uq_%(table_name)s_%(column_0_name)s",
10      "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
11      "pk": "pk_%(table_name)s",
12  }
13  
14  
15  class Base(DeclarativeBase):
16      """ parent of every table; Base.metadata is what alembic reads """
17  
18      metadata = MetaData(naming_convention=NAMING)
19  
20  
21  class CreatedAtMixin:
22      """ adds a created_at column that the database fills in itself """
23  
24      created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
```

**What each line does:**

- Line 1 — `datetime`, the Python type for a date and time.
- Lines 3–4 — the SQLAlchemy pieces: column types and helpers (`DateTime`, `MetaData`, `func`) and the ORM tools (`DeclarativeBase`, `Mapped`, `mapped_column`).
- Lines 6–12 — `NAMING`, a dictionary of **naming conventions**: `ix` for indexes, `uq` for unique constraints, `fk` for foreign keys and `pk` for primary keys, each with a pattern built from the table and column names. For example the foreign key from `expense_shares.expense_id` to `expenses` is named `fk_expense_shares_expense_id_expenses`.
- Lines 15–18 — `Base` is the parent class of every table. Setting its `metadata` to a `MetaData` that carries the naming rules makes every table created from it follow them. `Base.metadata` is the full description of the schema that Alembic reads.
- Lines 21–22 — `CreatedAtMixin`: a **mixin**, a small class meant to be inherited **together with** `Base`, to add one feature to a table.
- Line 24 — the `created_at` column: a timezone-aware timestamp. `server_default=func.now()` means the **database** fills in the current time when a row is inserted, so Python code never has to remember to set it.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table), [`backend/app/models/activity.py`](03%20code%20walkthrough_2.md#26-backendappmodelsactivitypy-the-activity-history), [`backend/app/models/budget.py`](03%20code%20walkthrough_2.md#23-backendappmodelsbudgetpy-budgets-and-their-alerts), [`backend/app/models/expense.py`](03%20code%20walkthrough_2.md#22-backendappmodelsexpensepy-expenses-shares-and-settle-ups), [`backend/app/models/notification.py`](03%20code%20walkthrough_2.md#27-backendappmodelsnotificationpy-notifications), [`backend/app/models/recurring.py`](03%20code%20walkthrough_2.md#24-backendappmodelsrecurringpy-recurring-bills), [`backend/app/models/statement_import.py`](03%20code%20walkthrough_2.md#25-backendappmodelsstatement_importpy-statement-import-jobs), [`backend/app/models/user.py`](03%20code%20walkthrough_2.md#20-backendappmodelsuserpy-the-users-table), [`backend/app/models/wallet.py`](03%20code%20walkthrough_2.md#21-backendappmodelswalletpy-wallets-memberships-invites-and-categories).

### Connecting back

[Doc 05](../docs/05%20fastapi%20alembic%20migrations_1.md#1-the-problem-create_all-doesnt-solve) explained why migrations need stable names. The migration file (part 9) shows these names in action, for example `fk_expense_shares_expense_id_expenses`.

---

## 20. `backend/app/models/user.py`: the users table

### Simple version

The `users` table: one row per person who can log in. It keeps the username, a display name, the email and the **hash** of the password.

### Real-life example

The membership card file of a library: one card per person, with a name, an address, and a code that proves who they are, but never the secret itself.

### Real-world use case

Every application has a users table, and every other table points to it. Making `username` and `email` unique at the database level is what stops two people from registering the same one, even if two sign-ups arrive in the same millisecond.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import String
 2  from sqlalchemy.orm import Mapped, mapped_column
 3  
 4  from app.models.base import Base, CreatedAtMixin
 5  
 6  
 7  class User(CreatedAtMixin, Base):
 8      """ one account: a person who can log in """
 9  
10      __tablename__ = "users"
11  
12      id: Mapped[int] = mapped_column(primary_key=True)
13      username: Mapped[str] = mapped_column(String(30), unique=True)
14      display_name: Mapped[str] = mapped_column(String(50))
15      email: Mapped[str] = mapped_column(String(254), unique=True)
16      hashed_password: Mapped[str] = mapped_column(String(100))
```

**What each line does:**

- Lines 1–2 — imports `String` (a text column with a length limit) and the ORM helpers.
- Line 4 — imports `Base` and the `created_at` mixin from `base.py`.
- Lines 7–8 — `class User(CreatedAtMixin, Base)`: a table class. Inheriting from both gives it table behaviour and `created_at`.
- Line 10 — `__tablename__ = "users"` is the table's name in PostgreSQL.
- Line 12 — `id`: the primary key. `Mapped[int]` is the Python type; `primary_key=True` makes the database number the rows 1, 2, 3...
- Line 13 — `username`: up to 30 characters, `unique=True` (the database refuses a duplicate).
- Line 14 — `display_name`: up to 50 characters; what other people see.
- Line 15 — `email`: up to 254 characters (the longest valid email address), also unique.
- Line 16 — `hashed_password`: up to 100 characters. A bcrypt hash is 60 characters long, so there is room to spare. The real password is never stored.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

`services/auth.py` (part 5) creates and reads users; the login test and the duplicate-name test are in `tests/test_auth.py` (part 10). The table has 6 columns (id, created_at and the four below), as doc 2 [section 4](02%20architecture.md#4-the-data-tables-and-how-they-connect) lists.

---

## 21. `backend/app/models/wallet.py`: wallets, memberships, invites and categories

### Simple version

The group-related tables. `Wallet` is the shared pot. `Membership` says "this user is in this wallet with this role". `Invite` is an invitation waiting for an answer. `Category` is a label such as Groceries, belonging to one wallet.

### Real-life example

A club: the club itself (wallet), the membership register (membership), the invitation letters out in the post (invites) and the labelled boxes in the clubhouse (categories).

### Real-world use case

A **many-to-many** link (a person can be in many wallets; a wallet has many people) is always a third table, here `memberships`, with one row per pair. The `UniqueConstraint` on `(wallet_id, user_id)` makes "the same person twice in the same wallet" impossible.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
 2  from sqlalchemy.orm import Mapped, mapped_column
 3  
 4  from app.models.base import Base, CreatedAtMixin
 5  
 6  
 7  class Wallet(CreatedAtMixin, Base):
 8      """ one group of people sharing money """
 9  
10      __tablename__ = "wallets"
11  
12      id: Mapped[int] = mapped_column(primary_key=True)
13      name: Mapped[str] = mapped_column(String(50))
14      description: Mapped[str] = mapped_column(String(200), default="")
15      archived: Mapped[bool] = mapped_column(Boolean, default=False)
16  
17  
18  class Membership(CreatedAtMixin, Base):
19      """ "this user is in this wallet with this role"; one row per person per wallet """
20  
21      __tablename__ = "memberships"
22      __table_args__ = (UniqueConstraint("wallet_id", "user_id"),)
23  
24      id: Mapped[int] = mapped_column(primary_key=True)
25      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
26      user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
27      role: Mapped[str] = mapped_column(String(10))
28  
29  
30  class Invite(CreatedAtMixin, Base):
31      """ an invitation waiting for an answer: pending, accepted, declined or cancelled """
32  
33      __tablename__ = "invites"
34  
35      id: Mapped[int] = mapped_column(primary_key=True)
36      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
37      user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
38      invited_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
39      role: Mapped[str] = mapped_column(String(10))
40      status: Mapped[str] = mapped_column(String(10), default="pending")
41  
42  
43  class Category(CreatedAtMixin, Base):
44      """ a label for expenses inside one wallet, like groceries or rent """
45  
46      __tablename__ = "categories"
47      __table_args__ = (UniqueConstraint("wallet_id", "name"),)
48  
49      id: Mapped[int] = mapped_column(primary_key=True)
50      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
51      name: Mapped[str] = mapped_column(String(30))
52      hidden: Mapped[bool] = mapped_column(Boolean, default=False)
```

**What each line does:**

- Line 1 — the column types and helpers used below, including `UniqueConstraint` and `ForeignKey`.
- Line 2 — the ORM helpers.
- Line 4 — the base class and mixin.
- Lines 7–8 — `class Wallet`: one group of people sharing money.
- Line 10 — table name `wallets`.
- Lines 12–15 — columns: `id`; `name` (up to 50 characters); `description` (up to 200, default empty text); `archived` (true or false, default false: an archived wallet is read-only).
- Lines 18–19 — `class Membership`: "this user is in this wallet with this role", one row per person per wallet.
- Lines 21–22 — table name `memberships`, and the **unique constraint** on the pair `(wallet_id, user_id)`.
- Lines 24–27 — `id`; `wallet_id` and `user_id` are **foreign keys**: `ForeignKey("wallets.id")` means "this column holds an id that must exist in the `wallets` table"; `role` is 10 characters of text holding `owner`, `member` or `viewer` (the `Role` enum's values).
- Lines 30–31 — `class Invite`: an invitation, whose status is pending, accepted, declined or cancelled.
- Line 33 — table name `invites`.
- Lines 35–40 — `id`; `wallet_id` (which wallet), `user_id` (who is invited), `invited_by_id` (who sent it; a second foreign key to `users`); `role` (the role they would get); `status`, default `"pending"`.
- Lines 43–44 — `class Category`: a label for expenses inside one wallet.
- Lines 46–47 — table name `categories` and a unique constraint on `(wallet_id, name)`: a wallet cannot have two categories with the same name, although two different wallets can both have "Groceries".
- Lines 49–52 — `id`; `wallet_id` (the wallet it belongs to); `name` (up to 30 characters); `hidden` (default false: hiding a category keeps old expenses intact but removes it from the pick-lists).

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

Doc 2 [section 4](02%20architecture.md#4-the-data-tables-and-how-they-connect) drew these tables. The rules about roles and invites are in `services/members.py` (part 5); the queries are in `repositories/wallets.py` and `repositories/invites.py` (part 5).

---

## 22. `backend/app/models/expense.py`: expenses, shares and settle-ups

### Simple version

The money tables. An `Expense` is one thing someone paid for. An `ExpenseShare` is one person's part of it. A `Settlement` records "A paid B back". Expenses have a **version** counter so that two people editing at once cannot silently overwrite each other.

### Real-life example

A restaurant bill (the expense) with a line for each friend's part (the shares). When Priya hands Ravi cash later, someone writes "Priya paid Ravi ₹400" in the notebook (the settlement); the notebook records it, but no real money moves through the app.

### Real-world use case

Splitting a record into a header (`expenses`) and its detail lines (`expense_shares`) is the standard one-to-many design. **Optimistic locking** (the `version` column) is how real systems stop "lost updates" without locking rows while a person looks at an edit form.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date, datetime
 2  
 3  from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
 4  from sqlalchemy.orm import Mapped, mapped_column, relationship
 5  
 6  from app.models.base import Base, CreatedAtMixin
 7  
 8  
 9  class Expense(CreatedAtMixin, Base):
10      """ one thing someone paid for; amounts are whole paise """
11  
12      __tablename__ = "expenses"
13      # a recurring bill can add only one expense per due date, even if the job runs twice
14      __table_args__ = (UniqueConstraint("recurring_bill_id", "occurrence_date"),)
15  
16      id: Mapped[int] = mapped_column(primary_key=True)
17      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
18      description: Mapped[str] = mapped_column(String(100))
19      amount_paise: Mapped[int] = mapped_column(BigInteger)
20      expense_date: Mapped[date] = mapped_column(Date, index=True)
21      category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
22      paid_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
23      split_type: Mapped[str] = mapped_column(String(10))
24      created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
25      recurring_bill_id: Mapped[int | None] = mapped_column(ForeignKey("recurring_bills.id"))
26      occurrence_date: Mapped[date | None] = mapped_column(Date)
27      import_id: Mapped[int | None] = mapped_column(ForeignKey("import_jobs.id"))
28      deleted: Mapped[bool] = mapped_column(Boolean, default=False)
29      updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
30      # sqlalchemy adds "where version = n" to every update, so two people saving at once cannot both win
31      version: Mapped[int] = mapped_column(Integer, default=1)
32      __mapper_args__ = {"version_id_col": version}
33  
34      shares: Mapped[list["ExpenseShare"]] = relationship(cascade="all, delete-orphan", lazy="selectin", order_by="ExpenseShare.id")
35  
36  
37  class ExpenseShare(Base):
38      """ one person's part of one expense; value is what was typed (paise or basis points), share_paise is the result """
39  
40      __tablename__ = "expense_shares"
41  
42      id: Mapped[int] = mapped_column(primary_key=True)
43      expense_id: Mapped[int] = mapped_column(ForeignKey("expenses.id", ondelete="CASCADE"), index=True)
44      user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
45      value: Mapped[int] = mapped_column(BigInteger, default=0)
46      share_paise: Mapped[int] = mapped_column(BigInteger)
47  
48  
49  class Settlement(CreatedAtMixin, Base):
50      """ "from_user paid to_user back" - recorded only, no real money moves """
51  
52      __tablename__ = "settlements"
53  
54      id: Mapped[int] = mapped_column(primary_key=True)
55      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
56      from_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
57      to_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
58      amount_paise: Mapped[int] = mapped_column(BigInteger)
59      settled_on: Mapped[date] = mapped_column(Date)
60      note: Mapped[str] = mapped_column(String(100), default="")
61      created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
62      deleted: Mapped[bool] = mapped_column(Boolean, default=False)
```

**What each line does:**

- Line 1 — `date` and `datetime`.
- Line 3 — many column types; `BigInteger` is used for money columns (a bigger whole number than the default), `func` for the database clock.
- Line 4 — the ORM helpers, now including `relationship`, which links two classes.
- Line 6 — the base class and mixin.
- Lines 9–10 — `class Expense`: one thing someone paid for, in whole paise.
- Line 12 — table name `expenses`.
- Lines 13–14 — the unique constraint on `(recurring_bill_id, occurrence_date)`: a recurring bill can add only one expense per due date, **even if the job runs twice**, because the database itself refuses the second row. (Two ordinary expenses have no recurring bill, so `NULL` values never clash.)
- Line 16 — `id`.
- Line 17 — `wallet_id`: foreign key to the wallet, with an **index** so that "all expenses of wallet 3" is fast.
- Lines 18–19 — `description` (up to 100 characters) and `amount_paise` (a `BigInteger`).
- Line 20 — `expense_date`: the day it happened, also indexed because lists are filtered and sorted by it.
- Lines 21–22 — `category_id` and `paid_by_id`: foreign keys to the category and to the user who paid.
- Line 23 — `split_type`: `equal`, `exact` or `percent`.
- Line 24 — `created_by_id`: who entered it; `int | None` means it **can be empty**: expenses added by the scheduler for a recurring bill have no human creator.
- Lines 25–27 — three optional links: `recurring_bill_id` (set if a recurring bill made it), `occurrence_date` (which due date), `import_id` (set if a statement import made it).
- Line 28 — `deleted`: the **soft-delete** flag; a deleted expense is hidden but kept.
- Line 29 — `updated_at`: filled by the database on insert and refreshed (`onupdate`) on every update.
- Lines 30–32 — the **version** column and a comment explaining it. `__mapper_args__ = {"version_id_col": version}` tells SQLAlchemy to add `WHERE version = n` to every UPDATE and then increase it; if another request saved first, no row matches and SQLAlchemy raises an error, which the service turns into the 409 "changed by someone else".
- Line 34 — `shares`: a **relationship** to `ExpenseShare`. `cascade="all, delete-orphan"` means shares live and die with their expense (removing one from the list deletes its row); `lazy="selectin"` loads all the shares together with the expenses in one extra query (so reading `expense.shares` later never needs a surprise query); `order_by` keeps them in a stable order.
- Lines 37–38 — `class ExpenseShare`: one person's part of one expense. `value` is what was typed, `share_paise` is the result.
- Line 40 — table name `expense_shares`.
- Line 42 — `id`.
- Line 43 — `expense_id`: foreign key with `ondelete="CASCADE"`, which makes **the database itself** delete a share when its expense is deleted, plus an index.
- Lines 44–46 — `user_id` (whose share); `value` (paise for exact, basis points for percent, 0 for equal); `share_paise` (the computed result).
- Lines 49–50 — `class Settlement`: "from_user paid to_user back"; recorded only.
- Line 52 — table name `settlements`.
- Lines 54–55 — `id` and `wallet_id` (indexed).
- Lines 56–58 — `from_user_id`, `to_user_id` (two foreign keys to `users`) and `amount_paise`.
- Lines 59–60 — `settled_on` (the date) and `note` (up to 100 characters, default empty).
- Lines 61–62 — `created_by_id` (who recorded it) and `deleted` (settlements can be undone by soft delete).

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

[Doc 1 section 17](01%20app%20overview.md#17-rules-for-tricky-situations) lists the tricky cases this protects. The 409 answer when two people save the same version is in doc 2 [section 7](02%20architecture.md#7-errors-security-and-the-outermost-layers), and `test_two_people_saving_the_same_version` checks it (part 10).

---

## 23. `backend/app/models/budget.py`: budgets and their alerts

### Simple version

A `Budget` says "Groceries in this wallet: at most ₹10,000 a month". A `BudgetAlert` is a note that says "we already warned about Groceries at 80% in 2027-01", so the warning is sent **once**, not on every later expense.

### Real-life example

A smoke alarm with a "silence" memory: it beeps once when the limit is crossed, and writes in a logbook that it did, so it does not beep again for the same month and level.

### Real-world use case

"Notify only once per event" is a common requirement (billing alerts, low-stock warnings). Storing the fact that an alert was sent, with a **unique key**, is a robust way: even two requests racing cannot both send it, because the database refuses the second row.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import BigInteger, ForeignKey, Integer, String, UniqueConstraint
 2  from sqlalchemy.orm import Mapped, mapped_column
 3  
 4  from app.models.base import Base, CreatedAtMixin
 5  
 6  
 7  class Budget(CreatedAtMixin, Base):
 8      """ a monthly limit for one category of one wallet """
 9  
10      __tablename__ = "budgets"
11      __table_args__ = (UniqueConstraint("wallet_id", "category_id"),)
12  
13      id: Mapped[int] = mapped_column(primary_key=True)
14      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
15      category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
16      limit_paise: Mapped[int] = mapped_column(BigInteger)
17  
18  
19  class BudgetAlert(CreatedAtMixin, Base):
20      """ remembers that an alert was sent, so each level fires only once per category per month """
21  
22      __tablename__ = "budget_alerts"
23      __table_args__ = (UniqueConstraint("wallet_id", "category_id", "month", "level"),)
24  
25      id: Mapped[int] = mapped_column(primary_key=True)
26      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"))
27      category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
28      month: Mapped[str] = mapped_column(String(7))
29      level: Mapped[int] = mapped_column(Integer)
```

**What each line does:**

- Lines 1–2 — imports (`BigInteger`, `ForeignKey`, `Integer`, `String`, `UniqueConstraint` and the ORM helpers).
- Line 4 — the base class and mixin.
- Lines 7–8 — `class Budget`: a monthly limit for one category of one wallet.
- Lines 10–11 — table name `budgets`; unique on `(wallet_id, category_id)`: one budget per category per wallet (setting it again edits it).
- Lines 13–16 — `id`; `wallet_id`; `category_id`; `limit_paise` (the monthly limit in paise).
- Lines 19–20 — `class BudgetAlert`: remembers an alert was sent.
- Lines 22–23 — table name `budget_alerts`; unique on `(wallet_id, category_id, month, level)`: this is the key that makes each alert fire at most once.
- Lines 25–29 — `id`; `wallet_id`; `category_id`; `month` (text like `2027-01`, 7 characters); `level` (a number: 80 or 100, the percentage reached).

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) explains alerts for users. `check_budget` in `services/budgets.py` (part 6) is the code that decides, and `test_alerts_fire_once_at_80_and_once_at_100` checks it (part 10).

---

## 24. `backend/app/models/recurring.py`: recurring bills

### Simple version

The `recurring_bills` table holds a **template**: description, amount, category, who pays, how it is split, how often, which day, and when it is next due. The scheduled job reads these rows and creates a real expense for each due one.

### Real-life example

A standing order at a bank, or a note on the fridge: "rent, ₹15,000, on the 1st, paid by Ravi, split equally". Each month someone follows the note and writes it in the ledger.

### Real-world use case

Subscriptions, rent and utility bills all work this way: store the *rule*, generate the *instances*. Keeping the generated expense separate (with a link back via `recurring_bill_id`) lets each month's expense be edited or deleted on its own.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from sqlalchemy import JSON, BigInteger, Date, ForeignKey, Integer, String
 4  from sqlalchemy.orm import Mapped, mapped_column
 5  
 6  from app.models.base import Base, CreatedAtMixin
 7  
 8  
 9  class RecurringBill(CreatedAtMixin, Base):
10      """ an expense the scheduled job adds by itself on every due date """
11  
12      __tablename__ = "recurring_bills"
13  
14      id: Mapped[int] = mapped_column(primary_key=True)
15      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
16      description: Mapped[str] = mapped_column(String(100))
17      amount_paise: Mapped[int] = mapped_column(BigInteger)
18      category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
19      paid_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
20      split_type: Mapped[str] = mapped_column(String(10))
21      # the split to copy every time, as [{"user_id": 1, "value": 0}, ...]
22      split: Mapped[list[dict]] = mapped_column(JSON)
23      frequency: Mapped[str] = mapped_column(String(10))
24      day: Mapped[int] = mapped_column(Integer)
25      next_due_date: Mapped[date] = mapped_column(Date)
26      status: Mapped[str] = mapped_column(String(10), default="active")
27      created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — column types, including `JSON`, which stores a Python list or dictionary as JSON in PostgreSQL.
- Lines 4–6 — ORM helpers and the base classes.
- Lines 9–10 — `class RecurringBill`: an expense the scheduled job adds by itself on every due date.
- Line 12 — table name `recurring_bills`.
- Lines 14–15 — `id` and `wallet_id` (indexed).
- Lines 16–19 — `description`, `amount_paise`, `category_id` and `paid_by_id`: what the generated expenses will say.
- Line 20 — `split_type`: `equal`, `exact` or `percent`.
- Lines 21–22 — `split`: the people and values to copy every time, stored as JSON like `[{"user_id": 1, "value": 0}, ...]` (the comment shows the shape). JSON is used here because the list is only ever copied as a whole, never queried person by person.
- Lines 23–24 — `frequency` (`monthly` or `weekly`) and `day` (1-28 or 0-6).
- Line 25 — `next_due_date`: the date the scheduled job compares with today.
- Line 26 — `status`: `active`, `paused` or `stopped`; default `active`. A bill is paused automatically if its payer leaves the wallet.
- Line 27 — `created_by_id`: the owner who created it.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the feature; `domain/schedule.py` (above) works out the dates; `services/recurring.py` (part 7) does the work.

---

## 25. `backend/app/models/statement_import.py`: statement import jobs

### Simple version

When someone uploads a bank statement, one `import_jobs` row is created that holds the **file itself**, its status (pending, running, done, failed) and the result: how many rows were added, how many skipped, and why each skipped row was skipped.

### Real-life example

A tray at a post room: the parcel (the file) is dropped in with a slip stuck on it. As the clerk works, the slip is updated: "opened", "12 items filed, 2 returned: wrong address".

### Real-world use case

Any long-running job (imports, exports, video processing) is tracked as a **job record** with a status, so the user can leave the screen and come back, and so there is something to show when it fails.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import datetime
 2  
 3  from sqlalchemy import JSON, DateTime, ForeignKey, Integer, LargeBinary, String
 4  from sqlalchemy.orm import Mapped, mapped_column
 5  
 6  from app.models.base import Base, CreatedAtMixin
 7  
 8  
 9  class ImportJob(CreatedAtMixin, Base):
10      """ one uploaded bank statement and what happened when it was processed """
11  
12      __tablename__ = "import_jobs"
13  
14      id: Mapped[int] = mapped_column(primary_key=True)
15      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
16      uploaded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
17      filename: Mapped[str] = mapped_column(String(200))
18      content: Mapped[bytes] = mapped_column(LargeBinary)
19      status: Mapped[str] = mapped_column(String(10), default="pending")
20      total_rows: Mapped[int] = mapped_column(Integer, default=0)
21      added: Mapped[int] = mapped_column(Integer, default=0)
22      skipped: Mapped[int] = mapped_column(Integer, default=0)
23      # one entry per skipped row: {"row": 4, "reason": "duplicate"}
24      problems: Mapped[list[dict]] = mapped_column(JSON, default=list)
25      finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
```

**What each line does:**

- Line 1 — `datetime`.
- Line 3 — column types, including `LargeBinary` (raw bytes) and `JSON`.
- Lines 4–6 — ORM helpers and the base classes.
- Lines 9–10 — `class ImportJob`: one uploaded bank statement and what happened to it.
- Line 12 — table name `import_jobs`.
- Lines 14–17 — `id`; `wallet_id` (indexed); `uploaded_by_id`; `filename` (up to 200 characters).
- Line 18 — `content`: the whole uploaded file as bytes (the size limit in `config.py` keeps this small), so the background job can read it after the request has ended.
- Line 19 — `status`: default `pending`; later `running`, `done` or `failed`.
- Lines 20–22 — `total_rows`, `added` and `skipped`, all default 0.
- Lines 23–24 — `problems`: a JSON list with one entry per skipped row, such as `{"row": 4, "reason": "duplicate"}` (the comment shows it); `default=list` makes each new job start with its own empty list.
- Line 25 — `finished_at`: when processing ended; empty until then.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

Doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) shows the job's life. The file is named `statement_import.py` rather than `import.py` because `import` is a reserved word in Python. `services/imports.py` (part 7) fills these columns in.

---

## 26. `backend/app/models/activity.py`: the activity history

### Simple version

Every important change (an expense added, a role changed, a budget set) adds one row here, saying who did what and when. Rows are **never edited or deleted**, so the history is a trustworthy record.

### Real-life example

A ship's logbook: entries are written in ink, in order, and never torn out. If a number was changed, the log says "amount changed from 900.00 to 950.00 by Priya".

### Real-world use case

An **audit trail** is required in finance, health and admin software. Making the table append-only (no UPDATE or DELETE code exists for it) is the simplest way to make it believable.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import JSON, ForeignKey, Integer, String
 2  from sqlalchemy.orm import Mapped, mapped_column
 3  
 4  from app.models.base import Base, CreatedAtMixin
 5  
 6  
 7  class Activity(CreatedAtMixin, Base):
 8      """ one line of a wallet's permanent history; rows are only ever added, never changed """
 9  
10      __tablename__ = "activity"
11  
12      id: Mapped[int] = mapped_column(primary_key=True)
13      wallet_id: Mapped[int] = mapped_column(ForeignKey("wallets.id"), index=True)
14      # empty when the app itself did it (a recurring bill, for example)
15      actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
16      action: Mapped[str] = mapped_column(String(40))
17      entity_type: Mapped[str] = mapped_column(String(20))
18      entity_id: Mapped[int | None] = mapped_column(Integer)
19      summary: Mapped[str] = mapped_column(String(300))
20      # for edits: {"amount": ["900.00", "950.00"]}
21      changes: Mapped[dict] = mapped_column(JSON, default=dict)
```

**What each line does:**

- Lines 1–2 — imports (`JSON`, `ForeignKey`, `Integer`, `String` and the ORM helpers).
- Line 4 — the base classes.
- Lines 7–8 — `class Activity`: one line of a wallet's permanent history.
- Line 10 — table name `activity` (the name of the log itself).
- Lines 12–13 — `id` and `wallet_id` (indexed, because history is always read per wallet).
- Lines 14–15 — `actor_id`: who did it; **empty** when the app itself did it (a recurring bill); the comment says so.
- Lines 16–18 — `action` (a code such as `expense.added`), `entity_type` (such as `expense`) and `entity_id` (which one; the column may be empty).
- Line 19 — `summary`: the sentence people read, up to 300 characters, such as `Priya added "Groceries" ₹900.00, paid by Priya`.
- Lines 20–21 — `changes`: for edits, a JSON dictionary of old and new values like `{"amount": ["900.00", "950.00"]}`; default an empty dictionary.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

[Doc 1 section 14](01%20app%20overview.md#14-activity-history) describes the screen; `BaseService.record` writes the rows (part 5), and `test_activity_cannot_be_changed` checks that a PUT or DELETE on the activity address answers 405, "method not allowed" (part 10).

---

## 27. `backend/app/models/notification.py`: notifications

### Simple version

One row per person per message: "Priya added Groceries ₹900.00". The bell in the top bar counts the rows whose `read` is false.

### Real-life example

A pigeonhole at a hotel desk: each guest has their own, and the clerk slips a note into it. The guest clears their notes when they read them.

### Real-world use case

In-app notifications are a table per user, plus a live push to tell an open browser to look again. The row is the truth; the push is only a hint.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import Boolean, ForeignKey, String
 2  from sqlalchemy.orm import Mapped, mapped_column
 3  
 4  from app.models.base import Base, CreatedAtMixin
 5  
 6  
 7  class Notification(CreatedAtMixin, Base):
 8      """ a message for one person, shown under the bell """
 9  
10      __tablename__ = "notifications"
11  
12      id: Mapped[int] = mapped_column(primary_key=True)
13      user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
14      wallet_id: Mapped[int | None] = mapped_column(ForeignKey("wallets.id"))
15      kind: Mapped[str] = mapped_column(String(30))
16      message: Mapped[str] = mapped_column(String(300))
17      # the frontend address to open when it is clicked, like "/wallets/1/budgets"
18      link: Mapped[str] = mapped_column(String(200), default="")
19      read: Mapped[bool] = mapped_column(Boolean, default=False)
```

**What each line does:**

- Lines 1–2 — imports.
- Line 4 — the base classes.
- Lines 7–8 — `class Notification`: a message for one person.
- Line 10 — table name `notifications`.
- Lines 12–13 — `id` and `user_id` (whose bell; indexed because the bell reads "my notifications").
- Line 14 — `wallet_id`: which wallet it is about. The column may be empty, but every notification the app creates today (even an invite) names a wallet.
- Lines 15–16 — `kind` (a code such as `expense_added` or `budget_alert`) and `message` (the sentence, up to 300 characters).
- Lines 17–18 — `link`: the frontend address to open when it is clicked, such as `/wallets/1/budgets`; default empty.
- Line 19 — `read`: false until the person opens or clears it.

**Who uses this file:** [`backend/app/models/__init__.py`](03%20code%20walkthrough_2.md#18-backendappmodels__init__py-loading-every-table).

### Connecting back

[Doc 1 section 15](01%20app%20overview.md#15-notifications) describes the screen. `BaseService.notify` creates the rows and queues the live message (part 5); the scheduler deletes notifications older than 90 days.

---
