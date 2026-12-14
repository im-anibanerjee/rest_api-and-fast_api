# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 5 of 14)

This is part 5 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the business rules, first half: `services/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- **part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50** (this part)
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

- What does each file in `backend/app/services/` do, in one line? → [the `backend/app/services/` file list](#folder-backendappservices-6-files)
- What does `__init__.py` in `backend/app/services/` do, line by line? → [section 45](#45-backendappservices__init__py-the-package-marker)
- What does `base.py` in `backend/app/services/` do, line by line? → [section 46](#46-backendappservicesbasepy-the-shared-base-class-and-helpers)
- What does `auth.py` in `backend/app/services/` do, line by line? → [section 47](#47-backendappservicesauthpy-sign-up-login-profile-and-password)
- What does `wallets.py` in `backend/app/services/` do, line by line? → [section 48](#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard)
- What does `members.py` in `backend/app/services/` do, line by line? → [section 49](#49-backendappservicesmemberspy-members-roles-and-invites)
- What does `categories.py` in `backend/app/services/` do, line by line? → [section 50](#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories)

---

## Folder: `backend/app/services/` (6 files)

The business rules, first half: the shared base class, then sign-up and login, wallets, members and invites, categories. The second half is in the next part.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#45-backendappservices__init__py-the-package-marker) — marks `services` as a package; its docstring states the rule that each service method is one use case.
- [`base.py`](#46-backendappservicesbasepy-the-shared-base-class-and-helpers) — `BaseService` (history lines, notifications, live messages after commit), the permission helpers, `month_bounds` and `load_balances`.
- [`auth.py`](#47-backendappservicesauthpy-sign-up-login-profile-and-password) — `AuthService`: `register`, `login`, `update_profile` and `change_password`.
- [`wallets.py`](#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard) — `wallet_out` and `WalletService`: `create`, `mine`, `update`, `set_archived` and `dashboard`.
- [`members.py`](#49-backendappservicesmemberspy-members-roles-and-invites) — `invite_out`, `MemberService` (list, change role, remove, leave, hand over ownership) and `InviteService` (send, list, cancel, accept, decline).
- [`categories.py`](#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories) — `CategoryService`: `for_wallet`, `create` and `update`, with the unique-name rule.

## 45. `backend/app/services/__init__.py`: the package marker

### Simple version

A marker file with one docstring. It says what a service is here: the **business rules and permission checks**, where each method is one use case ("add an expense", "remove a member") and **ends with a commit**.

### Real-life example

The manager's office in a club. The front desk (routes) takes the request, the filing clerks (repositories) fetch records, and the manager decides: "is this allowed? what else must happen?"

### Real-world use case

Putting the rules in one layer means a rule is written once, whether the request comes from a button, the scheduler or a test.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ the business rules and permission checks; each service method is one use case and ends with a commit """
```

**What each line does:**

- Line 1 — the docstring: business rules and permission checks; each method is one use case and ends with a commit.

**Who uses this file:** nothing imports it; it is started or read directly (Python loads it the first time anything under `app.services` is imported).

### Connecting back

Doc 2 [section 2](02%20architecture.md#2-the-backend-in-layers-and-why) shows the services layer between the routes and the repositories. This is the first of the two parts on `services/`.

---

## 46. `backend/app/services/base.py`: the shared base class and helpers

### Simple version

Everything the other services share. Four small helper functions (the month's first and last day, "is the wallet archived?", "is this person the owner?", "is this person allowed to handle money?"), one function that works out everyone's balance, and the `BaseService` class that holds the database session and the **outbox** of live messages.

### Real-life example

The club office's shared stationery cupboard: the log book to write history lines in, the pigeonholes for notifications, and the loudspeaker, which the office only switches on **after** the paperwork is safely filed.

### Real-world use case

This is the **outbox pattern**: do not announce a change until it is saved. If the announcement went out first and the save then failed, people would see a change that never happened.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from sqlalchemy.ext.asyncio import AsyncSession
 4  
 5  from app.core.deps import WalletAccess
 6  from app.core.errors import Conflict, PermissionDenied
 7  from app.core.realtime import manager
 8  from app.domain.balances import compute_balances
 9  from app.domain.roles import Role, can_handle_money
10  from app.models import Activity, Notification
11  from app.repositories.expenses import ExpenseRepository
12  from app.repositories.wallets import WalletRepository
13  
14  
15  def month_bounds(day: date) -> tuple[date, date, str]:
16      """ first day of day's month, first day of the next month, and "YYYY-MM" """
17      start = day.replace(day=1)
18      end = date(start.year + 1, 1, 1) if start.month == 12 else date(start.year, start.month + 1, 1)
19      return start, end, start.strftime("%Y-%m")
20  
21  
22  def ensure_open(access: WalletAccess) -> None:
23      """ an archived wallet is read-only for everyone """
24      if access.wallet.archived:
25          raise Conflict("This wallet is archived")
26  
27  
28  def require_owner(access: WalletAccess, action: str) -> None:
29      """ 403 unless the person asking is the owner """
30      if access.role != Role.OWNER:
31          raise PermissionDenied(f"Only the owner can {action}")
32  
33  
34  def require_money_role(access: WalletAccess, action: str) -> None:
35      """ 403 for viewers """
36      if not can_handle_money(access.role):
37          raise PermissionDenied(f"Viewers can't {action}")
38  
39  
40  async def load_balances(db: AsyncSession, wallet_id: int) -> dict[int, int]:
41      """ every relevant person's balance, worked out from saved expenses and settle-ups (never stored) """
42      expenses = ExpenseRepository(db)
43      paid = await expenses.paid_totals(wallet_id)
44      owed = await expenses.share_totals(wallet_id)
45      sent, received = await expenses.settlement_totals(wallet_id)
46      people = set(await WalletRepository(db).money_member_ids(wallet_id)) | paid.keys() | owed.keys() | sent.keys() | received.keys()
47      return compute_balances(paid, owed, sent, received, sorted(people))
48  
49  
50  class BaseService:
51      """ shared plumbing: the session, history lines, notifications, and live messages sent only after commit """
52  
53      def __init__(self, db: AsyncSession):
54          self.db = db
55          self._outbox: list[tuple[str, int, dict]] = []
56  
57      def record(self, wallet_id: int, actor_id: int | None, action: str, entity_type: str, entity_id: int | None,
58                 summary: str, changes: dict | None = None) -> None:
59          """ adds one line to the wallet's activity history (same transaction as the change itself) """
60          self.db.add(Activity(wallet_id=wallet_id, actor_id=actor_id, action=action, entity_type=entity_type,
61                               entity_id=entity_id, summary=summary, changes=changes or {}))
62  
63      def notify(self, user_ids, wallet_id: int | None, kind: str, message: str, link: str = "") -> None:
64          """ a notification row per person, plus a live "your bell changed" message after commit """
65          for user_id in set(user_ids):
66              self.db.add(Notification(user_id=user_id, wallet_id=wallet_id, kind=kind, message=message, link=link))
67              self._outbox.append(("user", user_id, {"type": "notification", "kind": kind, "message": message}))
68  
69      def broadcast(self, wallet_id: int, message: dict) -> None:
70          """ queues a message for everyone with the wallet open """
71          self._outbox.append(("wallet", wallet_id, message))
72  
73      async def commit(self) -> None:
74          """ saves everything, then sends the queued messages; a rollback means nothing was announced (fastapi doc 09 section 10) """
75          await self.db.commit()
76          outbox, self._outbox = self._outbox, []
77          for target, target_id, message in outbox:
78              if target == "wallet":
79                  await manager.to_wallet(target_id, message)
80              else:
81                  await manager.to_user(target_id, message)
```

**What each line does:**

- Line 1 — `date`, used by `month_bounds`.
- Line 3 — `AsyncSession`, only for type hints.
- Line 5 — `WalletAccess`, the small object a wallet route receives (the wallet, who is asking and their role); `core/deps.py` (part 1) defines it.
- Line 6 — two of the five error classes: `Conflict` answers 409 and `PermissionDenied` answers 403 (`core/errors.py`, part 1).
- Line 7 — `manager`, the one object that knows which browsers are connected (`core/realtime.py`, part 1).
- Line 8 — `compute_balances`, the pure arithmetic that turns totals into balances (`domain/balances.py`, part 2).
- Line 9 — `Role` and `can_handle_money` (`domain/roles.py`, part 2).
- Line 10 — the `Activity` and `Notification` models.
- Lines 11–12 — the two repositories used by `load_balances`.
- Lines 15–16 — `month_bounds` and its docstring: it answers three things at once.
- Line 17 — `day.replace(day=1)` is the first day of the month.
- Line 18 — the first day of the **next** month: if this month is December (12), it is 1 January of the next year; otherwise the same year and month + 1. A half-open range `[start, end)` means no "last day of the month" arithmetic is ever needed. Real results: 2027-01-15 gives `(2027-01-01, 2027-02-01, '2027-01')`; 2027-12-31 gives `(2027-12-01, 2028-01-01, '2027-12')`; the leap day 2028-02-29 gives `(2028-02-01, 2028-03-01, '2028-02')`.
- Line 19 — returns the three values; `strftime("%Y-%m")` writes the month as text, like `2027-01`.
- Lines 22–23 — `ensure_open` and its docstring: an archived wallet is read-only.
- Lines 24–25 — if the wallet is archived, raise `Conflict` (409).
- Lines 28–29 — `require_owner` and its docstring.
- Lines 30–31 — if the asker's role is not owner, raise `PermissionDenied` (403) with a message built from the action: "Only the owner can change roles".
- Lines 34–35 — `require_money_role` and its docstring.
- Lines 36–37 — if the role cannot handle money (a viewer), raise `PermissionDenied`: "Viewers can't add expenses".
- Lines 40–41 — `load_balances` and its docstring: balances are **worked out every time, never stored**, so they can never drift away from the expenses.
- Line 42 — a `ExpenseRepository` over the same session.
- Line 43 — `paid`: what each person paid.
- Line 44 — `owed`: each person's total shares.
- Line 45 — `sent` and `received`: settle-up payments each way.
- Line 46 — the set of people who need a balance: the current money-handling members, **plus** anyone who appears in any of the four dictionaries. The `|` joins sets; a dictionary's `.keys()` can be joined with a set the same way. Including the dictionaries' people means a person who has left the wallet but still has expenses or payments is still counted, so the balances always add up to zero.
- Line 47 — calls `compute_balances` with the four dictionaries and the sorted list of people; the result is `{user_id: balance_paise}`.
- Lines 50–51 — `BaseService` and its docstring.
- Lines 53–55 — `__init__` keeps the session and creates `_outbox`, an empty list of `(target, id, message)` entries: the live messages waiting for the commit.
- Lines 57–59 — `record` and its docstring: one line of the activity history.
- Lines 60–61 — adds an `Activity` row to the session (`changes or {}` gives an empty dictionary when nothing was passed). It is only **staged**, so it is saved in the same transaction as the change it describes: either both exist or neither does.
- Lines 63–64 — `notify` and its docstring.
- Line 65 — `set(user_ids)` removes duplicates, so one person gets one notification even if listed twice.
- Line 66 — stages a `Notification` row for that person.
- Line 67 — queues a live message for the person's bell (`"user"`, the user id, the message); it is **not** sent yet.
- Lines 69–71 — `broadcast` queues a message for everyone who has the wallet open (`"wallet"`, the wallet id, the message); also not sent yet.
- Lines 73–74 — `commit` and its docstring.
- Line 75 — `await self.db.commit()` saves everything, the change, the history line and the notification rows.
- Line 76 — swaps the outbox for an empty list in one line and keeps the old one in `outbox`, so a second `commit` could never send the same messages again.
- Line 77 — loops over the queued messages.
- Lines 78–79 — a wallet message goes to everyone watching that wallet.
- Lines 80–81 — anything else goes to one person's own connection.

**Who uses this file:** [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

Doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) explains commit-first-then-tell with a diagram; [doc 09](../docs/09%20fastapi%20websockets_2.md#5-watchers-connections-and-the-manager) built the manager used on line 79 and line 81. Every other service file in parts 5 to 7 inherits `BaseService`.

---

## 47. `backend/app/services/auth.py`: sign-up, login, profile and password

### Simple version

The four account use cases. Sign-up refuses a taken username or email and saves a **hash** of the password; login answers with a token, and gives the same message for "no such user" and "wrong password"; the profile and password forms change the user row.

### Real-life example

The membership desk. It will not issue a second badge for the same name or email; it never keeps your password, only a scrambled version it can compare against; and if you ask for your badge with a wrong name or a wrong password, the desk says the same sentence either way.

### Real-world use case

Two security habits live here: **never store a password** (only its hash), and **never reveal which half was wrong** (an attacker could otherwise test which usernames exist). The dummy hash on line 9 also makes both failures take the same time.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from app.core.errors import Conflict, NotAuthenticated, RuleBroken
 2  from app.core.security import create_access_token, hash_password, verify_password
 3  from app.models import User
 4  from app.repositories.users import UserRepository
 5  from app.schemas.auth import PasswordChange, ProfileUpdate, RegisterIn
 6  from app.services.base import BaseService
 7  
 8  # checked when the username doesn't exist, so a wrong username takes as long as a wrong password
 9  _DUMMY_HASH = hash_password("not-a-real-password")
10  
11  
12  class AuthService(BaseService):
13      """ register, log in, profile and password """
14  
15      def __init__(self, db):
16          super().__init__(db)
17          self.users = UserRepository(db)
18  
19      async def register(self, data: RegisterIn) -> User:
20          """ creates an account; usernames and emails are unique, ignoring case """
21          if await self.users.get_by_username(data.username):
22              raise Conflict("That username is already taken")
23          if await self.users.get_by_email(data.email):
24              raise Conflict("That email is already registered")
25          user = User(username=data.username, display_name=data.display_name.strip(), email=data.email.lower(),
26                      hashed_password=hash_password(data.password))
27          self.users.add(user)
28          await self.commit()
29          return user
30  
31      async def login(self, username: str, password: str) -> str:
32          """ a token for a right username and password; one message for every kind of wrong """
33          user = await self.users.get_by_username(username)
34          if not verify_password(password, user.hashed_password if user else _DUMMY_HASH) or user is None:
35              raise NotAuthenticated("Incorrect username or password")
36          return create_access_token(user.id)
37  
38      async def update_profile(self, user: User, data: ProfileUpdate) -> User:
39          """ changes the display name """
40          user.display_name = data.display_name.strip()
41          await self.commit()
42          return user
43  
44      async def change_password(self, user: User, data: PasswordChange) -> None:
45          """ the old password must be right before the new one is saved """
46          if not verify_password(data.old_password, user.hashed_password):
47              raise RuleBroken("The old password is incorrect")
48          user.hashed_password = hash_password(data.new_password)
49          await self.commit()
```

**What each line does:**

- Line 1 — the errors used: `Conflict` (409), `NotAuthenticated` (401) and `RuleBroken` (422).
- Line 2 — the three security functions from `core/security.py`.
- Line 3 — the `User` model.
- Line 4 — `UserRepository`.
- Line 5 — the three forms from `schemas/auth.py`.
- Line 6 — `BaseService`, the parent class.
- Line 8 — a comment saying why the next line exists.
- Line 9 — `_DUMMY_HASH` is a real bcrypt hash of a throwaway text, made **once** when the file is first imported. `login` checks a wrong username against it, so that case costs the same time as a wrong password. Measured here: verifying against the dummy hash took 0.271 s and against a real hash 0.272 s.
- Lines 12–13 — `AuthService` and its docstring; it inherits `BaseService`.
- Lines 15–17 — `__init__` calls the parent's `__init__` (which keeps the session and creates the outbox) and adds a `UserRepository`.
- Lines 19–20 — `register` and its docstring.
- Lines 21–22 — if the username exists (the lookup ignores letter case), raise `Conflict`: "That username is already taken".
- Lines 23–24 — the same for the email.
- Lines 25–26 — builds the `User`: the username as typed, the display name without surrounding spaces, the email **lower-cased** and the password turned into a hash by `hash_password`. The plain password is never stored and is not kept anywhere after this line.
- Line 27 — stages the new user.
- Line 28 — `commit` saves it.
- Line 29 — returns the user; the route turns it into `UserOut`, which has no hash field.
- Lines 31–32 — `login` and its docstring: it returns a token as text.
- Line 33 — looks the user up (case-insensitively), or gets `None`.
- Line 34 — `verify_password` is called **first and always**, against the real hash or the dummy one. `not ... or user is None` then means: wrong password, **or** no such user, so the same single error. The `user is None` check is a second safety net, not the main logic.
- Line 35 — raises `NotAuthenticated` (401): "Incorrect username or password".
- Line 36 — `create_access_token(user.id)` builds the signed token holding the user's id and an expiry time.
- Lines 38–39 — `update_profile` and its docstring.
- Line 40 — changes the display name (the `user` object came from the request's own session, so changing it is staged automatically).
- Lines 41–42 — commits and returns the user.
- Lines 44–45 — `change_password` and its docstring: it returns nothing.
- Lines 46–47 — if the old password is wrong, raise `RuleBroken` (422): "The old password is incorrect". It is 422, not 401, because the person **is** logged in; it is the form content that is wrong.
- Line 48 — saves the hash of the new password.
- Line 49 — commits.

**Who uses this file:** [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes).

### Connecting back

[Doc 07](../docs/07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md) built the hash and token functions that `core/security.py` (part 1) holds. The routes in `api/auth.py` (part 8) call these methods; `schemas/auth.py` (part 3) holds the forms; `UserRepository` (part 4) does the lookups.

---

## 48. `backend/app/services/wallets.py`: creating wallets, the my-wallets screen and the dashboard

### Simple version

The wallet use cases. Creating a wallet makes three things in one go (the wallet, the creator as its owner, and eight default categories). The other methods list a person's wallets with their balances, rename or archive a wallet (owner only), and build the dashboard in one answer.

### Real-life example

Opening a new club: the secretary writes the club's name in the register, hands you the gold badge, and puts the eight standard bins in the room, all as one piece of paperwork. Either all of it is done or none of it.

### Real-world use case

One use case that changes several tables should be **one transaction**: a wallet with no owner, or an owner with no wallet, would be a broken state. The service builds all the rows first and commits once.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from app.core.deps import WalletAccess
 4  from app.domain.roles import Role
 5  from app.models import Membership, User, Wallet
 6  from app.repositories.categories import CategoryRepository
 7  from app.repositories.expenses import ExpenseFilters, ExpenseRepository
 8  from app.repositories.wallets import WalletRepository
 9  from app.schemas.budgets import DashboardOut
10  from app.schemas.wallets import ArchiveIn, WalletCard, WalletCreate, WalletOut, WalletUpdate
11  from app.services.base import BaseService, ensure_open, load_balances, month_bounds, require_owner
12  from app.services.budgets import budget_statuses
13  from app.services.expenses import expenses_out
14  
15  
16  def wallet_out(wallet: Wallet, role: str) -> WalletOut:
17      """ a wallet plus the asker's role """
18      return WalletOut(id=wallet.id, name=wallet.name, description=wallet.description, archived=wallet.archived,
19                       created_at=wallet.created_at, my_role=role)
20  
21  
22  class WalletService(BaseService):
23      """ creating wallets, the my-wallets screen, settings and the dashboard """
24  
25      def __init__(self, db):
26          super().__init__(db)
27          self.wallets = WalletRepository(db)
28  
29      async def create(self, user: User, data: WalletCreate) -> WalletOut:
30          """ the creator becomes the owner; the eight default categories are added """
31          wallet = Wallet(name=data.name.strip(), description=data.description.strip())
32          self.wallets.add(wallet)
33          await self.db.flush()
34          self.wallets.add(Membership(wallet_id=wallet.id, user_id=user.id, role=Role.OWNER))
35          CategoryRepository(self.db).add_defaults(wallet.id)
36          self.record(wallet.id, user.id, "wallet.created", "wallet", wallet.id, f'{user.display_name} created the wallet "{wallet.name}"')
37          await self.commit()
38          return wallet_out(wallet, Role.OWNER)
39  
40      async def mine(self, user: User) -> list[WalletCard]:
41          """ one card per wallet the user is in, with their balance there """
42          rows = await self.wallets.list_for_user(user.id)
43          counts = await self.wallets.member_counts([w.id for w, _ in rows])
44          cards = []
45          for wallet, role in rows:
46              balance = (await load_balances(self.db, wallet.id)).get(user.id, 0)
47              cards.append(WalletCard(**wallet_out(wallet, role).model_dump(), my_balance_paise=balance, member_count=counts.get(wallet.id, 0)))
48          return cards
49  
50      async def update(self, access: WalletAccess, data: WalletUpdate) -> WalletOut:
51          """ renames the wallet or changes its description """
52          require_owner(access, "change the wallet's details")
53          ensure_open(access)
54          wallet = access.wallet
55          changes = {}
56          for field in ("name", "description"):
57              new = getattr(data, field)
58              if new is not None and new.strip() != getattr(wallet, field):
59                  changes[field] = [getattr(wallet, field), new.strip()]
60                  setattr(wallet, field, new.strip())
61          if changes:
62              self.record(wallet.id, access.user.id, "wallet.edited", "wallet", wallet.id,
63                          f"{access.user.display_name} changed the wallet's details", changes)
64              self.broadcast(wallet.id, {"type": "wallet_updated"})
65              await self.commit()
66          return wallet_out(wallet, access.role)
67  
68      async def set_archived(self, access: WalletAccess, data: ArchiveIn) -> WalletOut:
69          """ archives the wallet (read-only for everyone) or opens it again """
70          require_owner(access, "archive the wallet")
71          wallet = access.wallet
72          if wallet.archived != data.archived:
73              wallet.archived = data.archived
74              word = "archived" if data.archived else "reopened"
75              self.record(wallet.id, access.user.id, f"wallet.{word}", "wallet", wallet.id, f"{access.user.display_name} {word} the wallet",
76                          {"archived": [not data.archived, data.archived]})
77              self.broadcast(wallet.id, {"type": "wallet_updated"})
78              await self.commit()
79          return wallet_out(wallet, access.role)
80  
81      async def dashboard(self, access: WalletAccess, today: date) -> DashboardOut:
82          """ the dashboard in one request: my balance, this month's budgets, the five newest expenses """
83          latest, _ = await ExpenseRepository(self.db).page(access.wallet.id, ExpenseFilters(), page=1, page_size=5)
84          return DashboardOut(
85              month=month_bounds(today)[2], today=today,
86              my_balance_paise=(await load_balances(self.db, access.wallet.id)).get(access.user.id, 0),
87              budgets=await budget_statuses(self.db, access.wallet.id, today),
88              latest_expenses=await expenses_out(self.db, latest),
89          )
```

**What each line does:**

- Line 1 — `date`, used by `dashboard`.
- Line 3 — `WalletAccess`.
- Line 4 — `Role`.
- Line 5 — the `Membership`, `User` and `Wallet` models.
- Line 6 — `CategoryRepository`, for the default categories.
- Line 7 — `ExpenseFilters` and `ExpenseRepository`, for the dashboard's latest expenses.
- Line 8 — `WalletRepository`.
- Line 9 — `DashboardOut`.
- Line 10 — the wallet forms and answers.
- Line 11 — the shared helpers from `services/base.py`.
- Line 12 — `budget_statuses` from `services/budgets.py` (part 6): the budget bars.
- Line 13 — `expenses_out` from `services/expenses.py` (part 6): turns expense rows into answers with names filled in.
- Lines 16–17 — `wallet_out` and its docstring: the same wallet looks different to each asker because of their role.
- Lines 18–19 — builds the `WalletOut` field by field, adding `my_role`.
- Lines 22–23 — `WalletService` and its docstring.
- Lines 25–27 — `__init__` calls the parent and adds a `WalletRepository`.
- Lines 29–30 — `create` and its docstring.
- Line 31 — builds the `Wallet` with the name and description stripped of surrounding spaces.
- Line 32 — stages it.
- Line 33 — `await self.db.flush()` sends the INSERT to the database **without committing**, so the new wallet gets its `id` now while the transaction stays open and can still be rolled back.
- Line 34 — stages the creator's `Membership` with the owner role, using that id.
- Line 35 — stages the eight default categories.
- Line 36 — stages the history line "Ravi created the wallet ...", with the display name of whoever is asking.
- Line 37 — `commit` saves all of it at once.
- Line 38 — returns the wallet as `WalletOut` with the role `owner`.
- Lines 40–41 — `mine` and its docstring.
- Line 42 — every wallet the user is in, with their role (`WalletRepository.list_for_user`).
- Line 43 — member counts for all those wallets in one query.
- Line 44 — an empty list for the cards.
- Line 45 — loops over the wallets.
- Line 46 — this person's balance in this wallet: `load_balances` for the wallet and then only this user's entry (0 if absent). Note that this runs a few queries per wallet; with a handful of wallets per person that is fine, and it keeps the code simple.
- Line 47 — builds the `WalletCard`: the fields of `wallet_out(...)` (`**dict` spreads a dictionary into keyword arguments) plus the balance and member count.
- Line 48 — returns the cards.
- Lines 50–51 — `update` and its docstring: it takes the `WalletAccess`, not just a user, so the service knows the wallet **and** the role.
- Line 52 — only the owner may change the details (403).
- Line 53 — not on an archived wallet (409).
- Line 54 — shortcut for the wallet object.
- Line 55 — an empty dictionary that will collect what changed.
- Line 56 — loops over the two editable fields by name.
- Line 57 — `getattr(data, field)` reads `data.name` or `data.description`.
- Line 58 — if the form sent that field (not `None`) and the stripped value differs from the current one, it is a real change.
- Line 59 — remembers `[old, new]` for the history line.
- Line 60 — `setattr(wallet, field, ...)` applies it.
- Line 61 — only if something changed:
- Lines 62–63 — stage the history line with the changes.
- Line 64 — queue a live `wallet_updated` message for everyone watching.
- Line 65 — commit (which then sends the message).
- Line 66 — returns the wallet; nothing was committed or announced when nothing changed.
- Lines 68–69 — `set_archived` and its docstring.
- Line 70 — only the owner may archive.
- Line 71 — shortcut for the wallet. There is no `ensure_open` here on purpose: archiving and re-opening must work on an archived wallet.
- Lines 72–73 — only act if the value really changes.
- Line 74 — the word for the history line: archived or reopened.
- Lines 75–76 — stage the history line; the action code is `wallet.archived` or `wallet.reopened`, with `[old, new]` of the archived flag.
- Line 77 — queue the live message.
- Line 78 — commit.
- Line 79 — returns the wallet.
- Lines 81–82 — `dashboard` and its docstring.
- Line 83 — the five newest expenses: an empty `ExpenseFilters()` (no filtering), page 1, page size 5; the total count (`_`) is ignored.
- Lines 84–89 — builds the `DashboardOut`: the month text, today's date, this person's balance, the budget bars for the month and the expense rows with names filled in.

**Who uses this file:** [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes).

### Connecting back

[Doc 1 section 6](01%20app%20overview.md#6-wallets-and-invites) and [section 4](01%20app%20overview.md#4-the-screens) describe these screens. `api/wallets.py` (part 8) calls these methods; the shapes are in `schemas/wallets.py` and `schemas/budgets.py` (part 3).

---

## 49. `backend/app/services/members.py`: members, roles and invites

### Simple version

Two services about who is in a wallet. `MemberService` handles the people already in: their roles, removing, leaving and handing over ownership. `InviteService` handles the way in: the owner sends an invite and the person accepts or declines. A shared rule runs through both: **nobody leaves, is removed or becomes a viewer while their balance is not zero.**

### Real-life example

The club's membership office. The gold-badge holder can invite people by name; the invited person decides. Nobody can hand back their badge while they still owe the club money or are owed money.

### Real-world use case

**State-machine rules** (an invite is `pending`, then `accepted`, `declined` or `cancelled`, and only a pending invite can change) and **business invariants** (always exactly one owner; no leaving with a balance) are the kind of rules that live in a service, not in a route or a table.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from app.core.deps import WalletAccess
  2  from app.core.errors import Conflict, NotFound, RuleBroken
  3  from app.domain.money import format_rupees
  4  from app.domain.roles import Role
  5  from app.models import Invite, Membership, User, Wallet
  6  from app.repositories.invites import InviteRepository
  7  from app.repositories.users import UserRepository
  8  from app.repositories.wallets import WalletRepository
  9  from app.schemas.wallets import InviteCreate, InviteOut, MemberOut
 10  from app.services.base import BaseService, ensure_open, load_balances, require_owner
 11  
 12  
 13  def invite_out(row: tuple) -> InviteOut:
 14      """ (invite, wallet name, invitee username, inviter name) -> api object """
 15      invite, wallet_name, username, inviter = row
 16      return InviteOut(id=invite.id, wallet_id=invite.wallet_id, wallet_name=wallet_name, user_id=invite.user_id, username=username,
 17                       invited_by_name=inviter, role=invite.role, status=invite.status, created_at=invite.created_at)
 18  
 19  
 20  class MemberService(BaseService):
 21      """ the members screen: roles, removing, leaving, handing over ownership """
 22  
 23      def __init__(self, db):
 24          super().__init__(db)
 25          self.wallets = WalletRepository(db)
 26  
 27      async def list_members(self, access: WalletAccess) -> list[MemberOut]:
 28          """ everyone in the wallet with their role and balance """
 29          balances = await load_balances(self.db, access.wallet.id)
 30          return [
 31              MemberOut(user_id=u.id, username=u.username, display_name=u.display_name, role=m.role, balance_paise=balances.get(u.id, 0))
 32              for m, u in await self.wallets.list_members(access.wallet.id)
 33          ]
 34  
 35      async def _other_member(self, access: WalletAccess, user_id: int) -> tuple[Membership, User]:
 36          """ someone else's membership in this wallet, or 404 """
 37          membership = await self.wallets.get_membership(access.wallet.id, user_id)
 38          if membership is None:
 39              raise NotFound("Member not found")
 40          return membership, await UserRepository(self.db).get(user_id)
 41  
 42      async def _require_zero_balance(self, wallet_id: int, user: User) -> None:
 43          """ nobody leaves or stops handling money while they still owe or are owed """
 44          balance = (await load_balances(self.db, wallet_id)).get(user.id, 0)
 45          if balance != 0:
 46              raise Conflict(f"Settle up first: {user.display_name}'s balance is {format_rupees(balance)}")
 47  
 48      async def change_role(self, access: WalletAccess, user_id: int, role: str) -> MemberOut:
 49          """ the owner switches someone between member and viewer """
 50          require_owner(access, "change roles")
 51          ensure_open(access)
 52          membership, user = await self._other_member(access, user_id)
 53          if membership.role == Role.OWNER:
 54              raise RuleBroken("Use hand over ownership to change the owner's role")
 55          if membership.role != role:
 56              if role == Role.VIEWER:
 57                  await self._require_zero_balance(access.wallet.id, user)
 58              old, membership.role = membership.role, role
 59              self.record(access.wallet.id, access.user.id, "member.role_changed", "member", user.id,
 60                          f"{access.user.display_name} made {user.display_name} a {role}", {"role": [old, role]})
 61              self.notify([user.id], access.wallet.id, "role_changed", f"You are now a {role} in {access.wallet.name}", f"/wallets/{access.wallet.id}")
 62              self.broadcast(access.wallet.id, {"type": "members_changed"})
 63              await self.commit()
 64          balance = (await load_balances(self.db, access.wallet.id)).get(user.id, 0)
 65          return MemberOut(user_id=user.id, username=user.username, display_name=user.display_name, role=membership.role, balance_paise=balance)
 66  
 67      async def remove(self, access: WalletAccess, user_id: int) -> None:
 68          """ the owner takes someone out, only at a zero balance """
 69          require_owner(access, "remove people")
 70          ensure_open(access)
 71          membership, user = await self._other_member(access, user_id)
 72          if membership.role == Role.OWNER:
 73              raise RuleBroken("The owner can't be removed; hand over ownership first")
 74          await self._require_zero_balance(access.wallet.id, user)
 75          await self.wallets.delete_membership(membership)
 76          self.record(access.wallet.id, access.user.id, "member.removed", "member", user.id,
 77                      f"{access.user.display_name} removed {user.display_name}")
 78          self.notify([user.id], access.wallet.id, "removed", f"You were removed from {access.wallet.name}", "/")
 79          self.broadcast(access.wallet.id, {"type": "members_changed"})
 80          await self.commit()
 81  
 82      async def leave(self, access: WalletAccess) -> None:
 83          """ anyone but the owner can leave, at a zero balance """
 84          ensure_open(access)
 85          if access.role == Role.OWNER:
 86              raise RuleBroken("Hand over ownership before leaving")
 87          await self._require_zero_balance(access.wallet.id, access.user)
 88          membership = await self.wallets.get_membership(access.wallet.id, access.user.id)
 89          await self.wallets.delete_membership(membership)
 90          self.record(access.wallet.id, access.user.id, "member.left", "member", access.user.id, f"{access.user.display_name} left the wallet")
 91          owner_id = await self.wallets.owner_id(access.wallet.id)
 92          self.notify([owner_id], access.wallet.id, "member_left", f"{access.user.display_name} left {access.wallet.name}", f"/wallets/{access.wallet.id}/members")
 93          self.broadcast(access.wallet.id, {"type": "members_changed"})
 94          await self.commit()
 95  
 96      async def transfer_ownership(self, access: WalletAccess, user_id: int) -> None:
 97          """ a member becomes the owner; the old owner becomes a member """
 98          require_owner(access, "hand over ownership")
 99          ensure_open(access)
100          if user_id == access.user.id:
101              raise RuleBroken("You are already the owner")
102          membership, user = await self._other_member(access, user_id)
103          if membership.role != Role.MEMBER:
104              raise RuleBroken("Only a member can become the owner; make them a member first")
105          mine = await self.wallets.get_membership(access.wallet.id, access.user.id)
106          mine.role, membership.role = Role.MEMBER, Role.OWNER
107          self.record(access.wallet.id, access.user.id, "member.ownership_transferred", "member", user.id,
108                      f"{access.user.display_name} handed ownership to {user.display_name}",
109                      {"owner": [access.user.display_name, user.display_name]})
110          self.notify([user.id], access.wallet.id, "ownership", f"You are now the owner of {access.wallet.name}", f"/wallets/{access.wallet.id}")
111          self.broadcast(access.wallet.id, {"type": "members_changed"})
112          await self.commit()
113  
114  
115  class InviteService(BaseService):
116      """ sending, cancelling, accepting and declining invites """
117  
118      def __init__(self, db):
119          super().__init__(db)
120          self.invites = InviteRepository(db)
121          self.wallets = WalletRepository(db)
122  
123      async def create(self, access: WalletAccess, data: InviteCreate) -> InviteOut:
124          """ the owner invites a username as member or viewer """
125          require_owner(access, "invite people")
126          ensure_open(access)
127          user = await UserRepository(self.db).get_by_username(data.username)
128          if user is None:
129              raise NotFound(f"No account with the username {data.username!r}")
130          if await self.wallets.get_membership(access.wallet.id, user.id):
131              raise Conflict(f"{user.display_name} is already in this wallet")
132          if await self.invites.pending(access.wallet.id, user.id):
133              raise Conflict(f"{user.display_name} already has a pending invite")
134          invite = Invite(wallet_id=access.wallet.id, user_id=user.id, invited_by_id=access.user.id, role=data.role)
135          self.invites.add(invite)
136          await self.db.flush()
137          self.record(access.wallet.id, access.user.id, "invite.sent", "invite", invite.id,
138                      f"{access.user.display_name} invited {user.display_name} as {data.role}")
139          self.notify([user.id], access.wallet.id, "invite", f"{access.user.display_name} invited you to {access.wallet.name}", "/")
140          self.broadcast(access.wallet.id, {"type": "members_changed"})
141          await self.commit()
142          return InviteOut(id=invite.id, wallet_id=access.wallet.id, wallet_name=access.wallet.name, user_id=user.id, username=user.username,
143                           invited_by_name=access.user.display_name, role=invite.role, status=invite.status, created_at=invite.created_at)
144  
145      async def for_wallet(self, access: WalletAccess) -> list[InviteOut]:
146          """ the wallet's invites still waiting for an answer """
147          return [invite_out(row) for row in await self.invites.pending_for_wallet(access.wallet.id)]
148  
149      async def cancel(self, access: WalletAccess, invite_id: int) -> None:
150          """ the owner takes back a pending invite """
151          require_owner(access, "cancel invites")
152          ensure_open(access)
153          invite = await self.invites.get(invite_id)
154          if invite is None or invite.wallet_id != access.wallet.id or invite.status != "pending":
155              raise NotFound("Invite not found")
156          invite.status = "cancelled"
157          self.record(access.wallet.id, access.user.id, "invite.cancelled", "invite", invite.id, f"{access.user.display_name} cancelled an invite")
158          self.broadcast(access.wallet.id, {"type": "members_changed"})
159          await self.commit()
160  
161      async def mine(self, user: User) -> list[InviteOut]:
162          """ invites waiting for this person's answer """
163          return [invite_out(row) for row in await self.invites.pending_for_user(user.id)]
164  
165      async def _my_pending(self, user: User, invite_id: int) -> Invite:
166          """ a pending invite addressed to this person, or 404 """
167          invite = await self.invites.get(invite_id)
168          if invite is None or invite.user_id != user.id or invite.status != "pending":
169              raise NotFound("Invite not found")
170          return invite
171  
172      async def accept(self, user: User, invite_id: int) -> None:
173          """ joins the wallet with the invited role """
174          invite = await self._my_pending(user, invite_id)
175          wallet = await self.db.get(Wallet, invite.wallet_id)
176          if wallet.archived:
177              raise Conflict("This wallet is archived")
178          invite.status = "accepted"
179          if await self.wallets.get_membership(wallet.id, user.id) is None:
180              self.wallets.add(Membership(wallet_id=wallet.id, user_id=user.id, role=invite.role))
181          self.record(wallet.id, user.id, "invite.accepted", "member", user.id, f"{user.display_name} joined as {invite.role}")
182          self.notify([invite.invited_by_id], wallet.id, "invite_accepted", f"{user.display_name} joined {wallet.name}", f"/wallets/{wallet.id}/members")
183          self.broadcast(wallet.id, {"type": "members_changed"})
184          await self.commit()
185  
186      async def decline(self, user: User, invite_id: int) -> None:
187          """ says no; the invite is closed """
188          invite = await self._my_pending(user, invite_id)
189          invite.status = "declined"
190          self.record(invite.wallet_id, user.id, "invite.declined", "invite", invite.id, f"{user.display_name} declined the invite")
191          self.broadcast(invite.wallet_id, {"type": "members_changed"})
192          await self.commit()
```

**What each line does:**

- Line 1 — `WalletAccess`.
- Line 2 — `Conflict` (409), `NotFound` (404) and `RuleBroken` (422).
- Line 3 — `format_rupees`, to show an amount in the error message.
- Line 4 — `Role`, a text enum, so `membership.role == Role.OWNER` compares correctly with the plain text stored in the database.
- Line 5 — the models used.
- Line 6 — `InviteRepository`.
- Line 7 — `UserRepository`.
- Line 8 — `WalletRepository`.
- Line 9 — the invite forms and answers.
- Line 10 — the shared helpers.
- Lines 13–14 — `invite_out` and its docstring: the repository returns tuples of `(invite, wallet name, invitee username, inviter name)`.
- Line 15 — unpacks the tuple into four names.
- Lines 16–17 — builds the `InviteOut`.
- Lines 20–21 — `MemberService` and its docstring.
- Lines 23–25 — `__init__` calls the parent and adds a `WalletRepository`.
- Lines 27–28 — `list_members` and its docstring.
- Line 29 — every balance in the wallet.
- Lines 30–33 — one `MemberOut` per `(membership, user)` pair, with that person's balance (0 if absent).
- Lines 35–36 — `_other_member` and its docstring; the leading underscore marks it as a helper for this class.
- Line 37 — the membership of that user in this wallet.
- Lines 38–39 — if there is none, raise `NotFound` (404) "Member not found". The wallet id comes from the access object, so a person cannot reach into another wallet.
- Line 40 — returns the membership and the user row.
- Lines 42–43 — `_require_zero_balance` and its docstring.
- Line 44 — this person's balance.
- Lines 45–46 — if it is not zero, raise `Conflict` (409), for example "Settle up first: Priya's balance is ₹1,000.00" (the amount text comes from `format_rupees`).
- Lines 48–49 — `change_role` and its docstring.
- Line 50 — owner only.
- Line 51 — wallet must be open.
- Line 52 — finds the other person's membership.
- Lines 53–54 — the owner's own role cannot be changed here: ownership moves only through `transfer_ownership`.
- Line 55 — only if the role really changes:
- Lines 56–57 — becoming a **viewer** requires a zero balance, because viewers cannot pay or owe.
- Line 58 — `old, membership.role = membership.role, role` remembers the old role and sets the new one in one line.
- Lines 59–60 — stages the history line with `{"role": [old, new]}`.
- Line 61 — stages a notification for the person: "You are now a viewer in Flat 302".
- Line 62 — queues the live `members_changed` message.
- Line 63 — commit.
- Line 64 — the person's balance, worked out again.
- Line 65 — returns the updated `MemberOut`.
- Lines 67–68 — `remove` and its docstring.
- Lines 69–70 — owner only; wallet open.
- Line 71 — finds the member.
- Lines 72–73 — the owner cannot be removed.
- Line 74 — zero balance required.
- Line 75 — stages the removal of the membership row.
- Lines 76–77 — history line.
- Line 78 — notification to the removed person: "You were removed from ...", with the link `/` (the home screen, since they can no longer open that wallet).
- Line 79 — live message.
- Line 80 — commit.
- Lines 82–83 — `leave` and its docstring: anyone can leave, so there is no `require_owner`.
- Line 84 — wallet open.
- Lines 85–86 — the owner cannot leave: hand over ownership first.
- Line 87 — zero balance.
- Lines 88–89 — finds this person's membership and stages its removal.
- Line 90 — history line.
- Line 91 — the owner's user id.
- Line 92 — notification to the owner: "Priya left Flat 302".
- Line 93 — live message.
- Line 94 — commit.
- Lines 96–97 — `transfer_ownership` and its docstring.
- Lines 98–99 — owner only; wallet open.
- Lines 100–101 — you cannot hand ownership to yourself.
- Line 102 — finds the target person.
- Lines 103–104 — only a **member** can become the owner; a viewer must first be made a member.
- Line 105 — the current owner's own membership row.
- Line 106 — swaps the two roles in one line: the old owner becomes a member and the target becomes the owner. Both changes are in the same transaction, so there is never a moment with no owner or two owners.
- Lines 107–109 — history line with the two names.
- Line 110 — notification to the new owner.
- Line 111 — live message.
- Line 112 — commit.
- Lines 115–116 — `InviteService` and its docstring.
- Lines 118–121 — `__init__` calls the parent and adds an `InviteRepository` and a `WalletRepository`.
- Lines 123–124 — `create` and its docstring.
- Lines 125–126 — owner only; wallet open.
- Line 127 — looks the username up (any letter case).
- Lines 128–129 — no such account: `NotFound` (404).
- Lines 130–131 — already a member: `Conflict`.
- Lines 132–133 — already invited and not yet answered: `Conflict`.
- Line 134 — builds the `Invite` with the wallet, the invited person, the inviter and the role.
- Line 135 — stages it.
- Line 136 — `flush` so the invite gets its `id`, needed for the history line and the answer.
- Lines 137–138 — history line.
- Line 139 — notification to the invited person with the link `/`.
- Line 140 — live message to the wallet's watchers.
- Line 141 — commit.
- Lines 142–143 — returns the `InviteOut`, built directly (no repository join needed because the names are already in hand).
- Lines 145–147 — `for_wallet`: the pending invites of the wallet, each row turned into an answer by `invite_out`.
- Lines 149–150 — `cancel` and its docstring.
- Lines 151–152 — owner only; wallet open.
- Line 153 — finds the invite by id.
- Lines 154–155 — if it does not exist, belongs to another wallet or is no longer pending, the answer is the same `NotFound`; this does not reveal that an invite with that id exists elsewhere.
- Line 156 — sets the status to `cancelled`; the session is tracking the object, so the commit saves it.
- Line 157 — history line.
- Line 158 — live message.
- Line 159 — commit.
- Lines 161–163 — `mine`: the pending invites addressed to this person.
- Lines 165–166 — `_my_pending` and its docstring.
- Line 167 — finds the invite.
- Lines 168–169 — it must exist, be addressed to **this** user and still be pending, otherwise `NotFound`.
- Line 170 — returns it.
- Lines 172–173 — `accept` and its docstring.
- Line 174 — the checked invite.
- Line 175 — loads the wallet by primary key.
- Lines 176–177 — an archived wallet cannot be joined.
- Line 178 — marks the invite `accepted`.
- Lines 179–180 — adds the membership with the invited role unless the person is somehow already in.
- Line 181 — history line "Arjun joined as member".
- Line 182 — notification to the person who sent the invite.
- Line 183 — live message so open member lists refresh.
- Line 184 — commit.
- Lines 186–187 — `decline` and its docstring.
- Line 188 — the checked invite.
- Line 189 — marks it `declined`.
- Line 190 — history line.
- Line 191 — live message.
- Line 192 — commit.

**Who uses this file:** [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes).

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer), [section 6](01%20app%20overview.md#6-wallets-and-invites) and [section 17](01%20app%20overview.md#17-rules-for-tricky-situations) describe these rules. `api/members.py` (part 8) calls the methods; the queries are in `repositories/wallets.py` and `repositories/invites.py` (part 4).

---

## 50. `backend/app/services/categories.py`: adding, renaming and hiding categories

### Simple version

The owner can add a category, rename it or hide it. Names are unique inside a wallet, ignoring letter case. Hiding is a switch, not a delete: old expenses keep the category.

### Real-life example

The labelled bins in the club room. The gold-badge holder can add a bin or change a label, or put a "not in use" sign on a bin; the old receipts inside stay where they are.

### Real-world use case

**Hide instead of delete** is how apps keep old data meaningful: an expense from last year still says "Internet" even after the category stops being offered.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from app.core.deps import WalletAccess
 2  from app.core.errors import Conflict, NotFound
 3  from app.models import Category
 4  from app.repositories.categories import CategoryRepository
 5  from app.schemas.wallets import CategoryCreate, CategoryOut, CategoryUpdate
 6  from app.services.base import BaseService, ensure_open, require_owner
 7  
 8  
 9  class CategoryService(BaseService):
10      """ adding, renaming and hiding categories """
11  
12      def __init__(self, db):
13          super().__init__(db)
14          self.categories = CategoryRepository(db)
15  
16      async def for_wallet(self, access: WalletAccess) -> list[CategoryOut]:
17          """ all categories; the screen greys out hidden ones """
18          return [CategoryOut.model_validate(c) for c in await self.categories.for_wallet(access.wallet.id)]
19  
20      async def _require_free_name(self, wallet_id: int, name: str, except_id: int | None = None) -> None:
21          """ names are unique inside a wallet, ignoring case """
22          existing = await self.categories.get_by_name(wallet_id, name)
23          if existing and existing.id != except_id:
24              raise Conflict(f"A category named {existing.name!r} already exists")
25  
26      async def create(self, access: WalletAccess, data: CategoryCreate) -> CategoryOut:
27          """ the owner adds a category """
28          require_owner(access, "add categories")
29          ensure_open(access)
30          await self._require_free_name(access.wallet.id, data.name)
31          category = Category(wallet_id=access.wallet.id, name=data.name.strip())
32          self.categories.add(category)
33          await self.db.flush()
34          self.record(access.wallet.id, access.user.id, "category.added", "category", category.id,
35                      f"{access.user.display_name} added the category {category.name}")
36          self.broadcast(access.wallet.id, {"type": "categories_changed"})
37          await self.commit()
38          return CategoryOut.model_validate(category)
39  
40      async def update(self, access: WalletAccess, category_id: int, data: CategoryUpdate) -> CategoryOut:
41          """ the owner renames, hides or unhides a category; old expenses keep it either way """
42          require_owner(access, "change categories")
43          ensure_open(access)
44          category = await self.categories.get(access.wallet.id, category_id)
45          if category is None:
46              raise NotFound("Category not found")
47          changes = {}
48          if data.name is not None and data.name.strip() != category.name:
49              await self._require_free_name(access.wallet.id, data.name, except_id=category.id)
50              changes["name"] = [category.name, data.name.strip()]
51              category.name = data.name.strip()
52          if data.hidden is not None and data.hidden != category.hidden:
53              changes["hidden"] = [category.hidden, data.hidden]
54              category.hidden = data.hidden
55          if changes:
56              self.record(access.wallet.id, access.user.id, "category.edited", "category", category.id,
57                          f"{access.user.display_name} changed the category {category.name}", changes)
58              self.broadcast(access.wallet.id, {"type": "categories_changed"})
59              await self.commit()
60          return CategoryOut.model_validate(category)
```

**What each line does:**

- Line 1 — `WalletAccess`.
- Line 2 — `Conflict` and `NotFound`.
- Line 3 — the `Category` model.
- Line 4 — `CategoryRepository`.
- Line 5 — the category forms and answer.
- Line 6 — the shared helpers.
- Lines 9–10 — `CategoryService` and its docstring.
- Lines 12–14 — `__init__` calls the parent and adds a `CategoryRepository`.
- Lines 16–18 — `for_wallet` returns every category, hidden ones included; `CategoryOut.model_validate(c)` builds the answer from the database object (this is `from_attributes` at work).
- Lines 20–21 — `_require_free_name` and its docstring; `except_id` lets a category keep its own name when it is being edited.
- Line 22 — looks for a category in this wallet with that name (ignoring case and spaces).
- Lines 23–24 — if one exists and it is not the category being edited, raise `Conflict` quoting the existing name.
- Lines 26–27 — `create` and its docstring.
- Lines 28–29 — owner only; wallet open.
- Line 30 — the name must be free.
- Line 31 — builds the `Category` with the stripped name.
- Line 32 — stages it.
- Line 33 — `flush` to get its id.
- Lines 34–35 — history line.
- Line 36 — live `categories_changed` message.
- Line 37 — commit.
- Line 38 — returns the category.
- Lines 40–41 — `update` and its docstring.
- Lines 42–43 — owner only; wallet open.
- Line 44 — finds the category **in this wallet**.
- Lines 45–46 — not found: `NotFound`.
- Line 47 — an empty dictionary for the changes.
- Line 48 — only if a name was sent and it differs after stripping:
- Line 49 — the new name must be free (the category itself is excepted).
- Line 50 — remembers `[old, new]`.
- Line 51 — applies the name.
- Line 52 — only if `hidden` was sent and it differs:
- Line 53 — remembers `[old, new]`.
- Line 54 — applies it.
- Line 55 — only if something changed:
- Lines 56–57 — history line with the changes.
- Line 58 — live message.
- Line 59 — commit.
- Line 60 — returns the category.

**Who uses this file:** [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes).

### Connecting back

[Doc 1 section 7](01%20app%20overview.md#7-categories) describes the behaviour. The routes are in `api/categories.py` (part 8); the queries in `repositories/categories.py` (part 4).

---
