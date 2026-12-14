# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 3 of 14)

This is part 3 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the shapes of the data on the wire: `schemas/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- **part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35** (this part)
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

- What does each file in `backend/app/schemas/` do, in one line? → [the `backend/app/schemas/` file list](#folder-backendappschemas-8-files)
- What does `__init__.py` in `backend/app/schemas/` do, line by line? → [section 28](#28-backendappschemas__init__py-the-package-marker)
- What does `common.py` in `backend/app/schemas/` do, line by line? → [section 29](#29-backendappschemascommonpy-the-two-base-classes-of-every-answer)
- What does `auth.py` in `backend/app/schemas/` do, line by line? → [section 30](#30-backendappschemasauthpy-register-login-and-profile-shapes)
- What does `wallets.py` in `backend/app/schemas/` do, line by line? → [section 31](#31-backendappschemaswalletspy-wallets-members-invites-and-categories)
- What does `expenses.py` in `backend/app/schemas/` do, line by line? → [section 32](#32-backendappschemasexpensespy-expenses-balances-and-settle-ups)
- What does `budgets.py` in `backend/app/schemas/` do, line by line? → [section 33](#33-backendappschemasbudgetspy-budgets-and-the-dashboard)
- What does `recurring.py` in `backend/app/schemas/` do, line by line? → [section 34](#34-backendappschemasrecurringpy-recurring-bills)
- What does `misc.py` in `backend/app/schemas/` do, line by line? → [section 35](#35-backendappschemasmiscpy-imports-activity-notifications-and-the-report)

---

## Folder: `backend/app/schemas/` (8 files)

The shapes of everything that goes in and out of the API, as pydantic classes.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#28-backendappschemas__init__py-the-package-marker) — marks `schemas` as a package; its docstring says what the folder holds.
- [`common.py`](#29-backendappschemascommonpy-the-two-base-classes-of-every-answer) — `Schema` (can read database objects) and `Page[T]` (one page of a long list).
- [`auth.py`](#30-backendappschemasauthpy-register-login-and-profile-shapes) — `RegisterIn`, `UserOut`, `TokenOut`, `ProfileUpdate` and `PasswordChange`, with their rules.
- [`wallets.py`](#31-backendappschemaswalletspy-wallets-members-invites-and-categories) — the shapes for wallets, members, invites and categories, in and out.
- [`expenses.py`](#32-backendappschemasexpensespy-expenses-balances-and-settle-ups) — the shapes for adding and editing expenses, the balances screen and settle-up payments.
- [`budgets.py`](#33-backendappschemasbudgetspy-budgets-and-the-dashboard) — `BudgetIn`, `BudgetStatus`, `BudgetsOut` and `DashboardOut`.
- [`recurring.py`](#34-backendappschemasrecurringpy-recurring-bills) — `RecurringIn` (with a check that the day suits the frequency), `RecurringStatus` and `RecurringOut`.
- [`misc.py`](#35-backendappschemasmiscpy-imports-activity-notifications-and-the-report) — `ImportOut`, `ActivityOut`, `NotificationOut`, `NotificationsOut` and the three monthly-report shapes.

## 28. `backend/app/schemas/__init__.py`: the package marker

### Simple version

A marker file with one docstring. It makes `app/schemas/` importable and says these are pydantic classes describing what the API accepts and returns.

### Real-life example

The label on a drawer of printed forms: "what you must fill in, and what you will be handed back".

### Real-world use case

Keeping the shape of data on the wire (schemas) apart from the shape in the database (models) is standard practice: the database has a password-hash column, but no schema ever returns it.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ pydantic classes describing what the api accepts and returns """
```

**What each line does:**

- Line 1 — the docstring: pydantic classes describing what the API accepts and returns.

**Who uses this file:** nothing imports it; it is started or read directly (Python loads it the first time anything under `app.schemas` is imported).

### Connecting back

[Doc 02 (pydantic validation)](../docs/02%20fastapi%20pydantic%20validation.md) taught pydantic. The seven files after this one are the shapes themselves.

---

## 29. `backend/app/schemas/common.py`: the two base classes of every answer

### Simple version

`Schema` is the parent of every **response** shape: it can build itself straight from a database object. `Page[T]` is a ready-made envelope for any long list: the items, the total count, which page this is and how big a page is.

### Real-life example

`Schema` is a photocopier that can copy straight from the filing cabinet's cards. `Page` is a stamped cover sheet on each batch of 20 cards: "page 2, 134 cards in total".

### Real-world use case

A page envelope and "read from the ORM object" are the two things almost every API needs. Writing them once keeps every response consistent.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from pydantic import BaseModel, ConfigDict
 2  
 3  
 4  class Schema(BaseModel):
 5      """ parent of every response schema; from_attributes lets it read sqlalchemy objects """
 6  
 7      model_config = ConfigDict(from_attributes=True)
 8  
 9  
10  class Page[T](Schema):
11      """ one page of a long list, plus how many items there are in total """
12  
13      items: list[T]
14      total: int
15      page: int
16      page_size: int
```

**What each line does:**

- Line 1 — `BaseModel` (the pydantic parent class) and `ConfigDict` (its settings).
- Lines 4–5 — `Schema`, parent of every response schema, with a docstring saying why.
- Line 7 — `from_attributes=True` lets pydantic read values from an object's **attributes** (`expense.amount_paise`) instead of only from dictionaries. That is what allows a route to hand back a SQLAlchemy object and have it turned into the schema.
- Lines 10–11 — `Page[T]` is a **generic** class: `T` stands for "whatever the items are", so `Page[ExpenseOut]` is a page of expenses. (The `[T]` right after the name is the Python 3.12 way to declare a generic.)
- Line 13 — `items`: the list of things on this page.
- Line 14 — `total`: how many things match in all, not just on this page.
- Lines 15–16 — `page` (which page this is) and `page_size` (how many per page).

**Who uses this file:** [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), [`backend/app/schemas/auth.py`](03%20code%20walkthrough_3.md#30-backendappschemasauthpy-register-login-and-profile-shapes), [`backend/app/schemas/budgets.py`](03%20code%20walkthrough_3.md#33-backendappschemasbudgetspy-budgets-and-the-dashboard), [`backend/app/schemas/expenses.py`](03%20code%20walkthrough_3.md#32-backendappschemasexpensespy-expenses-balances-and-settle-ups), [`backend/app/schemas/misc.py`](03%20code%20walkthrough_3.md#35-backendappschemasmiscpy-imports-activity-notifications-and-the-report), [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills), [`backend/app/schemas/wallets.py`](03%20code%20walkthrough_3.md#31-backendappschemaswalletspy-wallets-members-invites-and-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell).

### Connecting back

The expenses and activity lists return `Page[...]`; the frontend has a matching `Page<T>` type in `src/api/types.ts` (part 11).

---

## 30. `backend/app/schemas/auth.py`: register, login and profile shapes

### Simple version

Five small classes: the sign-up form, the user as the API shows it (never with the password hash), the login answer, the profile form and the change-password form. The **rules** (length, allowed characters) are written here and checked by pydantic before any route code runs.

### Real-life example

The printed registration form at a club desk, with small print: "username: 3 to 30 letters, digits or underscores; password: at least 8 characters". A form that breaks the rules is bounced back before the clerk sees it.

### Real-world use case

Checking input at the edge keeps bad data out of the whole system, and separate "in" and "out" classes mean a response can never accidentally include a field (like the password hash) that was never listed.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from pydantic import BaseModel, EmailStr, Field
 2  
 3  from app.schemas.common import Schema
 4  
 5  
 6  class RegisterIn(BaseModel):
 7      """ the register form """
 8  
 9      username: str = Field(pattern=r"^[A-Za-z0-9_]{3,30}$")
10      display_name: str = Field(min_length=1, max_length=50)
11      email: EmailStr
12      password: str = Field(min_length=8, max_length=72)
13  
14  
15  class UserOut(Schema):
16      """ a user as the api shows it; never the password hash """
17  
18      id: int
19      username: str
20      display_name: str
21      email: str
22  
23  
24  class TokenOut(BaseModel):
25      """ the answer to a correct log in (fastapi doc 07) """
26  
27      access_token: str
28      token_type: str = "bearer"
29  
30  
31  class ProfileUpdate(BaseModel):
32      """ the profile form """
33  
34      display_name: str = Field(min_length=1, max_length=50)
35  
36  
37  class PasswordChange(BaseModel):
38      """ the change-password form; the old password must be typed again """
39  
40      old_password: str
41      new_password: str = Field(min_length=8, max_length=72)
```

**What each line does:**

- Line 1 — `BaseModel`, `EmailStr` (a type that checks the text looks like an email address) and `Field` (adds rules to one field).
- Line 3 — the `Schema` base for the response classes.
- Lines 6–7 — `RegisterIn`: the sign-up form. It is a plain `BaseModel`: it is only ever read from the request, never built from a database object.
- Line 9 — `username` must match a **pattern** (a regular expression): `^[A-Za-z0-9_]{3,30}$` means "start, then 3 to 30 of letters, digits or underscore, then end". Real result for `"ra"`: `String should match pattern '^[A-Za-z0-9_]{3,30}$'`.
- Line 10 — `display_name`: 1 to 50 characters.
- Line 11 — `email: EmailStr`: must look like an address. Real result for `"notanemail"`: `value is not a valid email address: An email address must have an @-sign.`
- Line 12 — `password`: 8 to 72 characters. The upper limit is bcrypt's own: bcrypt only uses the first 72 bytes, so a longer password would be silently cut. Real results: `"short"` gives `String should have at least 8 characters`; a 73-character password gives `String should have at most 72 characters`.
- Lines 15–21 — `UserOut`: a user as the API shows it: id, username, display name and email. There is **no** hashed-password field, so it can never be returned. It inherits `Schema`, so it can be built from a `User` object.
- Lines 24–28 — `TokenOut`: the answer to a correct login: the token, and a `token_type` that defaults to `"bearer"`, which is what the OAuth2 standard and the `/docs` page expect.
- Lines 31–34 — `ProfileUpdate`: the profile form carries only the display name, 1 to 50 characters.
- Lines 37–41 — `PasswordChange`: the old password (any text, it is only compared against the stored hash) and the new one with the same 8 to 72 rule.

**Who uses this file:** [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password).

### Connecting back

[Doc 02](../docs/02%20fastapi%20pydantic%20validation.md) explained `Field` and its limits; [doc 07](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md) built the token answer. The real error messages below were produced by running these classes.

---

## 31. `backend/app/schemas/wallets.py`: wallets, members, invites and categories

### Simple version

Twelve small classes: the forms for creating or renaming a wallet, archiving it, changing a role, transferring ownership, inviting someone and managing categories; and the answers (one wallet, one card on the my-wallets screen, one member, one invite, one category) with names already filled in.

### Real-life example

The forms and receipts of the club office. Some are blank forms you fill in (`...Create`, `...Update`), some are printed slips handed back (`...Out`) that already show names rather than numbers.

### Real-world use case

"Create", "Update" and "Out" classes per resource is the usual REST layout. An **update** class has every field optional, so a partial edit can leave the rest alone.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from datetime import datetime
  2  from typing import Literal
  3  
  4  from pydantic import BaseModel, Field
  5  
  6  from app.schemas.common import Schema
  7  
  8  
  9  class WalletCreate(BaseModel):
 10      """ the new-wallet form """
 11  
 12      name: str = Field(min_length=1, max_length=50)
 13      description: str = Field(default="", max_length=200)
 14  
 15  
 16  class WalletUpdate(BaseModel):
 17      """ rename a wallet or change its description; leave a field out to keep it """
 18  
 19      name: str | None = Field(default=None, min_length=1, max_length=50)
 20      description: str | None = Field(default=None, max_length=200)
 21  
 22  
 23  class ArchiveIn(BaseModel):
 24      """ true archives the wallet, false opens it again """
 25  
 26      archived: bool
 27  
 28  
 29  class WalletOut(Schema):
 30      """ one wallet, plus the role of the person asking """
 31  
 32      id: int
 33      name: str
 34      description: str
 35      archived: bool
 36      created_at: datetime
 37      my_role: str
 38  
 39  
 40  class WalletCard(WalletOut):
 41      """ one card on the my-wallets screen """
 42  
 43      my_balance_paise: int
 44      member_count: int
 45  
 46  
 47  class MemberOut(Schema):
 48      """ one row on the members screen """
 49  
 50      user_id: int
 51      username: str
 52      display_name: str
 53      role: str
 54      balance_paise: int
 55  
 56  
 57  class RoleChange(BaseModel):
 58      """ the owner switches someone between member and viewer """
 59  
 60      role: Literal["member", "viewer"]
 61  
 62  
 63  class OwnershipTransfer(BaseModel):
 64      """ who becomes the new owner """
 65  
 66      user_id: int
 67  
 68  
 69  class InviteCreate(BaseModel):
 70      """ the invite form: a username and the role they'll get """
 71  
 72      username: str
 73      role: Literal["member", "viewer"]
 74  
 75  
 76  class InviteOut(Schema):
 77      """ one invite, with names filled in for the screen """
 78  
 79      id: int
 80      wallet_id: int
 81      wallet_name: str
 82      user_id: int
 83      username: str
 84      invited_by_name: str
 85      role: str
 86      status: str
 87      created_at: datetime
 88  
 89  
 90  class CategoryCreate(BaseModel):
 91      """ a new category name """
 92  
 93      name: str = Field(min_length=1, max_length=30)
 94  
 95  
 96  class CategoryUpdate(BaseModel):
 97      """ rename, hide or unhide a category """
 98  
 99      name: str | None = Field(default=None, min_length=1, max_length=30)
100      hidden: bool | None = None
101  
102  
103  class CategoryOut(Schema):
104      """ one category """
105  
106      id: int
107      name: str
108      hidden: bool
```

**What each line does:**

- Line 1 — `datetime`, used by the two output classes that carry a creation time.
- Line 2 — `Literal`, a type that allows only the listed values.
- Line 4 — `BaseModel` and `Field`.
- Line 6 — the `Schema` base.
- Lines 9–13 — `WalletCreate`: a name of 1 to 50 characters and an optional description of at most 200 (default: empty text).
- Lines 16–20 — `WalletUpdate`: rename a wallet or change its description. `str | None` with `default=None` means "leave the field out to keep it". Real result: `WalletUpdate()` is valid and carries `{'name': None, 'description': None}`; the service only changes the fields that are not `None`.
- Lines 23–26 — `ArchiveIn`: one true/false field: true archives the wallet, false opens it again.
- Lines 29–37 — `WalletOut`: one wallet plus `my_role`, the role of the person asking (the same wallet is `owner` for one person and `viewer` for another).
- Lines 40–44 — `WalletCard`: a `WalletOut` plus `my_balance_paise` and `member_count`: one card on the my-wallets screen. Inheriting from `WalletOut` means all its fields come along.
- Lines 47–54 — `MemberOut`: one row on the members screen: ids, names, role and that person's balance.
- Lines 57–60 — `RoleChange`: the owner moves someone between `member` and `viewer`. `Literal["member", "viewer"]` means `"owner"` is refused by pydantic; ownership moves only through `OwnershipTransfer`. Real result for `"owner"`: `Input should be 'member' or 'viewer'`.
- Lines 63–66 — `OwnershipTransfer`: the user id of the person who becomes the new owner.
- Lines 69–73 — `InviteCreate`: a username and the role they would get (`member` or `viewer`).
- Lines 76–87 — `InviteOut`: one invite with the wallet's name, the invitee's username and the inviter's name already filled in, so the screen needs no extra lookups.
- Lines 90–93 — `CategoryCreate`: a name of 1 to 30 characters.
- Lines 96–100 — `CategoryUpdate`: rename or hide/unhide; both fields optional. Real result: `CategoryUpdate(hidden=True)` carries `{'name': None, 'hidden': True}`.
- Lines 103–108 — `CategoryOut`: id, name and whether it is hidden.

**Who uses this file:** [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 6](01%20app%20overview.md#6-wallets-and-invites) and [section 7](01%20app%20overview.md#7-categories) describe these features. The routes that use them are in `api/wallets.py`, `api/members.py` and `api/categories.py` (part 8).

---

## 32. `backend/app/schemas/expenses.py`: expenses, balances and settle-ups

### Simple version

The money shapes. `ExpenseIn` is the add-expense form (with the split); `ExpenseUpdate` adds the version number for edits; `ExpenseOut` is a saved expense with names filled in. The rest are the balances screen (`BalancesOut`) and the payments between people (`SettlementIn`, `SettlementOut`).

### Real-life example

The bill and its receipt. The bill form has strict rules (an amount above zero and at most ten lakh rupees, a split with at least one person); the receipt shows everything with names, the version stamp and the "deleted" mark.

### Real-world use case

Every limit written here is **a rule enforced for free**: the service layer can assume an amount is a positive integer below the maximum, a split type is one of three words, and a split has at least one person.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from datetime import date, datetime
  2  from typing import Literal
  3  
  4  from pydantic import BaseModel, Field
  5  
  6  from app.domain.money import MAX_AMOUNT_PAISE
  7  from app.schemas.common import Schema
  8  
  9  
 10  class ShareIn(BaseModel):
 11      """ one person in a split; value is paise for exact, basis points (1% = 100) for percent, 0 for equal """
 12  
 13      user_id: int
 14      value: int = 0
 15  
 16  
 17  class ExpenseIn(BaseModel):
 18      """ the add-expense form; the frontend turns rupees into paise before sending """
 19  
 20      description: str = Field(min_length=1, max_length=100)
 21      amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
 22      expense_date: date
 23      category_id: int
 24      paid_by_id: int
 25      split_type: Literal["equal", "exact", "percent"]
 26      shares: list[ShareIn] = Field(min_length=1)
 27  
 28  
 29  class ExpenseUpdate(ExpenseIn):
 30      """ the edit form also sends the version it loaded, so a clash with someone else's save is caught """
 31  
 32      version: int
 33  
 34  
 35  class ShareOut(Schema):
 36      """ one person's part of a saved expense """
 37  
 38      user_id: int
 39      name: str
 40      value: int
 41      share_paise: int
 42  
 43  
 44  class ExpenseOut(Schema):
 45      """ one expense with names filled in """
 46  
 47      id: int
 48      wallet_id: int
 49      description: str
 50      amount_paise: int
 51      expense_date: date
 52      category_id: int
 53      category_name: str
 54      paid_by_id: int
 55      paid_by_name: str
 56      split_type: str
 57      shares: list[ShareOut]
 58      created_by_id: int | None
 59      recurring_bill_id: int | None
 60      import_id: int | None
 61      deleted: bool
 62      version: int
 63      created_at: datetime
 64  
 65  
 66  class BalanceOut(Schema):
 67      """ one person's balance; positive means the others owe them """
 68  
 69      user_id: int
 70      name: str
 71      role: str | None
 72      balance_paise: int
 73  
 74  
 75  class PaymentSuggestion(Schema):
 76      """ one suggested settle-up payment """
 77  
 78      from_user_id: int
 79      from_name: str
 80      to_user_id: int
 81      to_name: str
 82      amount_paise: int
 83  
 84  
 85  class BalancesOut(Schema):
 86      """ the balances screen """
 87  
 88      balances: list[BalanceOut]
 89      suggestions: list[PaymentSuggestion]
 90  
 91  
 92  class SettlementIn(BaseModel):
 93      """ the record-a-payment form """
 94  
 95      from_user_id: int
 96      to_user_id: int
 97      amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
 98      settled_on: date
 99      note: str = Field(default="", max_length=100)
100  
101  
102  class SettlementOut(Schema):
103      """ one recorded payment """
104  
105      id: int
106      from_user_id: int
107      from_name: str
108      to_user_id: int
109      to_name: str
110      amount_paise: int
111      settled_on: date
112      note: str
113      created_by_id: int
114      deleted: bool
115      created_at: datetime
```

**What each line does:**

- Line 1 — `date` and `datetime`.
- Line 2 — `Literal`.
- Line 4 — `BaseModel` and `Field`.
- Line 6 — the maximum amount from `domain/money.py`, so the limit is defined in one place.
- Line 7 — the `Schema` base.
- Lines 10–14 — `ShareIn`: one person in a split: a `user_id` and a `value`: paise for an exact split, **basis points** (1% is 100) for a percent split, and 0 (the default) for an equal split. It is also reused by the recurring-bill schemas.
- Lines 17–18 — `ExpenseIn` and its docstring: the frontend turns rupees into paise before sending, so the backend only ever sees whole numbers.
- Line 20 — `description`: 1 to 100 characters.
- Line 21 — `amount_paise`: **greater than 0** (`gt=0`) and **at most** the maximum (`le=...`). Real result for 100,000,001: `Input should be less than or equal to 100000000`.
- Line 22 — `expense_date`: a date; pydantic turns the text `"2027-01-15"` into a real `date`.
- Lines 23–24 — `category_id` and `paid_by_id`.
- Line 25 — `split_type`: only `equal`, `exact` or `percent`. Real result for `"weird"`: `Input should be 'equal', 'exact' or 'percent'`.
- Line 26 — `shares`: a list of `ShareIn` with **at least one** item. Real result for an empty list: `List should have at least 1 item after validation, not 0`.
- Lines 29–32 — `ExpenseUpdate` inherits everything from `ExpenseIn` and adds `version`: the version the edit form loaded. If someone else saved in between, the service sees a different version and answers 409.
- Lines 35–41 — `ShareOut`: one person's part of a saved expense: who, their name, the `value` that was typed and the `share_paise` that came out of the arithmetic.
- Lines 44–63 — `ExpenseOut`: one expense with names filled in (`category_name`, `paid_by_name`) and its shares. `created_by_id`, `recurring_bill_id` and `import_id` may be empty (`int | None`): an ordinary expense has no bill or import behind it, and one made by the scheduler has no creator. It also carries the `deleted` flag, the `version` and `created_at`.
- Lines 66–72 — `BalanceOut`: one person's balance; positive means the others owe them. `role` may be empty because someone who left the wallet can still have a balance.
- Lines 75–82 — `PaymentSuggestion`: one suggested payment, with both people's ids and names and the amount.
- Lines 85–89 — `BalancesOut`: the balances screen: the list of balances and the list of suggested payments.
- Lines 92–99 — `SettlementIn`: the record-a-payment form: who paid, who received, the amount (above zero, at most the maximum), the date and an optional note of at most 100 characters. Real result for an amount of 0: `Input should be greater than 0`.
- Lines 102–115 — `SettlementOut`: one recorded payment with both names, the creator, the `deleted` flag and the creation time.

**Who uses this file:** [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/schemas/budgets.py`](03%20code%20walkthrough_3.md#33-backendappschemasbudgetspy-budgets-and-the-dashboard), [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job).

### Connecting back

[Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) explains the form and [section 9](01%20app%20overview.md#9-balances-and-settling-up) the balances. `domain/splits.py` does the arithmetic and `services/expenses.py` (part 6) ties them together.

---

## 33. `backend/app/schemas/budgets.py`: budgets and the dashboard

### Simple version

The shapes for budgets: the limit you type in, one budget bar (limit, spent, percent), the budgets screen for a month, and the **dashboard**, which bundles a month's budgets, your balance and the latest expenses into one answer.

### Real-life example

The dashboard of a car: one glance gives speed, fuel and temperature, instead of asking three separate questions.

### Real-world use case

Backends often add an aggregate answer for a screen that would otherwise need many requests; it saves round trips and keeps the screen fast.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from pydantic import BaseModel, Field
 4  
 5  from app.domain.money import MAX_AMOUNT_PAISE
 6  from app.schemas.common import Schema
 7  from app.schemas.expenses import ExpenseOut
 8  
 9  
10  class BudgetIn(BaseModel):
11      """ a category's monthly limit """
12  
13      limit_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
14  
15  
16  class BudgetStatus(Schema):
17      """ one budget bar: limit, spent this month, and how full it is """
18  
19      category_id: int
20      category_name: str
21      limit_paise: int
22      spent_paise: int
23      percent: int
24  
25  
26  class BudgetsOut(Schema):
27      """ the budgets screen for one month """
28  
29      month: str
30      items: list[BudgetStatus]
31  
32  
33  class DashboardOut(Schema):
34      """ everything the wallet dashboard shows in one request """
35  
36      month: str
37      today: date
38      my_balance_paise: int
39      budgets: list[BudgetStatus]
40      latest_expenses: list[ExpenseOut]
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — `BaseModel` and `Field`.
- Line 5 — the maximum amount.
- Line 6 — the `Schema` base.
- Line 7 — `ExpenseOut`, because the dashboard lists the latest expenses.
- Lines 10–13 — `BudgetIn`: a category's monthly limit in paise, above 0 and at most the maximum.
- Lines 16–23 — `BudgetStatus`: one budget bar: the category, the limit, how much has been spent this month and `percent`, the whole-number percentage.
- Lines 26–30 — `BudgetsOut`: the budgets screen: the month (a text like `2027-01`) and the list of bars.
- Lines 33–40 — `DashboardOut`: everything the dashboard shows in one request: the month, today's date, your balance, the budget bars and the latest expenses.

**Who uses this file:** [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) explains budgets and [section 4](01%20app%20overview.md#4-the-screens) the dashboard screen. `services/budgets.py` and `services/wallets.py` (parts 5 and 6) build these answers.

---

## 34. `backend/app/schemas/recurring.py`: recurring bills

### Simple version

The recurring-bill form is an expense template plus a frequency and a day. One extra rule links two fields: the allowed `day` depends on the `frequency`, so a custom check runs after the fields are read.

### Real-life example

A standing-order form: "monthly on the 5th" is fine; "monthly on the 31st" is refused because not every month has one; "weekly on day 7" is refused because the week has days 0 to 6.

### Real-world use case

A **model validator** is how pydantic checks a rule that involves several fields at once. Field limits alone cannot say "the allowed range depends on another field".

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  from typing import Literal
 3  
 4  from pydantic import BaseModel, Field, model_validator
 5  
 6  from app.domain.money import MAX_AMOUNT_PAISE
 7  from app.schemas.common import Schema
 8  from app.schemas.expenses import ShareIn
 9  
10  
11  class RecurringIn(BaseModel):
12      """ the recurring-bill form: an expense template plus how often it repeats """
13  
14      description: str = Field(min_length=1, max_length=100)
15      amount_paise: int = Field(gt=0, le=MAX_AMOUNT_PAISE)
16      category_id: int
17      paid_by_id: int
18      split_type: Literal["equal", "exact", "percent"]
19      shares: list[ShareIn] = Field(min_length=1)
20      frequency: Literal["monthly", "weekly"]
21      # 1-28 for monthly (exists in every month), 0-6 for weekly (monday = 0)
22      day: int
23      start_date: date | None = None
24  
25      @model_validator(mode="after")
26      def check_day(self):
27          """ the allowed range of day depends on the frequency """
28          low, high = (1, 28) if self.frequency == "monthly" else (0, 6)
29          if not low <= self.day <= high:
30              raise ValueError(f"day must be {low}-{high} for a {self.frequency} bill")
31          return self
32  
33  
34  class RecurringStatus(BaseModel):
35      """ pause, resume (active) or stop a bill """
36  
37      status: Literal["active", "paused", "stopped"]
38  
39  
40  class RecurringOut(Schema):
41      """ one recurring bill """
42  
43      id: int
44      description: str
45      amount_paise: int
46      category_id: int
47      category_name: str
48      paid_by_id: int
49      paid_by_name: str
50      split_type: str
51      shares: list[ShareIn]
52      frequency: str
53      day: int
54      next_due_date: date
55      status: str
```

**What each line does:**

- Line 1 — `date`.
- Line 2 — `Literal`.
- Line 4 — `model_validator`, the decorator for whole-object checks, besides the usual pieces.
- Line 6 — the maximum amount.
- Line 7 — the `Schema` base.
- Line 8 — `ShareIn` from the expense schemas: a recurring bill's split has the same shape.
- Lines 11–12 — `RecurringIn`: the expense template plus how often it repeats.
- Lines 14–19 — the same description, amount, category, payer, split type and shares rules as an expense.
- Line 20 — `frequency`: `monthly` or `weekly`.
- Lines 21–22 — `day`, with a comment giving the ranges: 1 to 28 for monthly (28 so that every month has that day) and 0 to 6 for weekly (Monday is 0). The field itself is just an integer; the check below decides what is allowed.
- Line 23 — `start_date`: optional; when left out, the first due date is worked out from today.
- Lines 25–26 — `@model_validator(mode="after")` makes `check_day` run **after** all fields are read and valid, with the finished object as `self`.
- Line 27 — its docstring.
- Line 28 — picks the allowed range: 1 to 28 for a monthly bill, 0 to 6 otherwise.
- Lines 29–30 — if `day` is outside the range, raise a `ValueError`; pydantic turns that into a 422 answer. Real results: `Value error, day must be 1-28 for a monthly bill` for day 31, and `Value error, day must be 0-6 for a weekly bill` for day 7.
- Line 31 — returns `self`: a validator that runs "after" must hand back the object.
- Lines 34–37 — `RecurringStatus`: the new status: `active` (resume), `paused` or `stopped`.
- Lines 40–55 — `RecurringOut`: one bill with names filled in, the shares, the schedule, the next due date and the status.

**Who uses this file:** [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the rules; `domain/schedule.py` (part 2) uses `day` the same way.

---

## 35. `backend/app/schemas/misc.py`: imports, activity, notifications and the report

### Simple version

The "everything else" shapes, all answers only: an import job and its result, one history line, one notification and the bell's list with its unread count, and the three classes that make up the monthly report.

### Real-life example

The read-only screens of the club: the log book, the pigeonhole and the month-end summary sheet.

### Real-world use case

Read-only answers have no input rules to enforce, so they are plain lists of fields; their value is that they **name exactly** what the API returns, which becomes the documentation on the `/docs` page.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import datetime
 2  
 3  from app.schemas.common import Schema
 4  
 5  
 6  class ImportOut(Schema):
 7      """ one statement upload and its result """
 8  
 9      id: int
10      filename: str
11      status: str
12      total_rows: int
13      added: int
14      skipped: int
15      problems: list[dict]
16      uploaded_by_id: int
17      created_at: datetime
18      finished_at: datetime | None
19  
20  
21  class ActivityOut(Schema):
22      """ one line of the activity history """
23  
24      id: int
25      actor_id: int | None
26      actor_name: str
27      action: str
28      entity_type: str
29      entity_id: int | None
30      summary: str
31      changes: dict
32      created_at: datetime
33  
34  
35  class NotificationOut(Schema):
36      """ one notification under the bell """
37  
38      id: int
39      wallet_id: int | None
40      kind: str
41      message: str
42      link: str
43      read: bool
44      created_at: datetime
45  
46  
47  class NotificationsOut(Schema):
48      """ the bell's list plus the unread count """
49  
50      items: list[NotificationOut]
51      unread: int
52  
53  
54  class CategoryTotal(Schema):
55      """ one category in the monthly report """
56  
57      category_id: int
58      name: str
59      spent_paise: int
60      limit_paise: int | None
61      percent: int | None
62  
63  
64  class PersonTotal(Schema):
65      """ one person in the monthly report: what they paid vs their share """
66  
67      user_id: int
68      name: str
69      paid_paise: int
70      share_paise: int
71      difference_paise: int
72  
73  
74  class MonthlyReport(Schema):
75      """ the monthly report screen """
76  
77      month: str
78      total_paise: int
79      expense_count: int
80      by_category: list[CategoryTotal]
81      by_person: list[PersonTotal]
```

**What each line does:**

- Line 1 — `datetime`.
- Line 3 — the `Schema` base.
- Lines 6–18 — `ImportOut`: one statement upload: its status, the row counts (`total_rows`, `added`, `skipped`), the list of problems (each a small dictionary), who uploaded it and the times; `finished_at` is empty until the job ends.
- Lines 21–32 — `ActivityOut`: one history line with the actor's name (`actor_id` may be empty for actions done by the app itself), the action code, what kind of thing it was about (`entity_type`, `entity_id`), the summary sentence and the old/new values in `changes`.
- Lines 35–44 — `NotificationOut`: one notification: wallet (may be empty), kind, message, link, read flag and time.
- Lines 47–51 — `NotificationsOut`: the bell's list and the unread count.
- Lines 54–61 — `CategoryTotal`: one row of the report: what was spent in a category, and the budget limit and percent if the category has one (so those two may be empty).
- Lines 64–71 — `PersonTotal`: one person in the report: what they paid, their share and the difference.
- Lines 74–81 — `MonthlyReport`: the month, the total, the number of expenses, and the two lists above.

**Who uses this file:** [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report).

### Connecting back

[Doc 1 section 13](01%20app%20overview.md#13-importing-a-bank-statement) to [section 16](01%20app%20overview.md#16-reports-and-search) describe these screens. The matching TypeScript types are in `src/api/types.ts` (part 11).

---
