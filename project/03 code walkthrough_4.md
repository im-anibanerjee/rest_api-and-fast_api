# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 4 of 14)

This is part 4 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the SQL queries: `repositories/`**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- **part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44** (this part)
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

- What does each file in `backend/app/repositories/` do, in one line? → [the `backend/app/repositories/` file list](#folder-backendapprepositories-9-files)
- What does `__init__.py` in `backend/app/repositories/` do, line by line? → [section 36](#36-backendapprepositories__init__py-the-package-marker)
- What does `users.py` in `backend/app/repositories/` do, line by line? → [section 37](#37-backendapprepositoriesuserspy-queries-about-users)
- What does `wallets.py` in `backend/app/repositories/` do, line by line? → [section 38](#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships)
- What does `invites.py` in `backend/app/repositories/` do, line by line? → [section 39](#39-backendapprepositoriesinvitespy-queries-about-invites)
- What does `categories.py` in `backend/app/repositories/` do, line by line? → [section 40](#40-backendapprepositoriescategoriespy-queries-about-categories)
- What does `expenses.py` in `backend/app/repositories/` do, line by line? → [section 41](#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups)
- What does `budgets.py` in `backend/app/repositories/` do, line by line? → [section 42](#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts)
- What does `recurring.py` in `backend/app/repositories/` do, line by line? → [section 43](#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills)
- What does `history.py` in `backend/app/repositories/` do, line by line? → [section 44](#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications)

---

## Folder: `backend/app/repositories/` (9 files)

All the SQL: one class per group of tables. No business rules and no commits.

**The files in this folder, in the order they are explained:**

- [`__init__.py`](#36-backendapprepositories__init__py-the-package-marker) — marks `repositories` as a package; its docstring states the folder's rule.
- [`users.py`](#37-backendapprepositoriesuserspy-queries-about-users) — `UserRepository`: add, get by id, get by username or email (any letter case), and names for a set of ids.
- [`wallets.py`](#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) — `WalletRepository`: a person's wallets, member counts, one membership, the member list, roles, who handles money, and the owner.
- [`invites.py`](#39-backendapprepositoriesinvitespy-queries-about-invites) — `InviteRepository`: add, get, find a pending invite, and lists of pending invites with names filled in.
- [`categories.py`](#40-backendapprepositoriescategoriespy-queries-about-categories) — `CategoryRepository` and the eight default category names.
- [`expenses.py`](#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) — `ExpenseFilters` and `ExpenseRepository`: filtered pages, totals for balances and reports, duplicate checks and settlement queries.
- [`budgets.py`](#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) — `BudgetRepository`: add, list with categories, find, delete, and `record_alert`, which makes sure each alert is sent only once.
- [`recurring.py`](#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) — `RecurringRepository`: add, get, list, the ids due today, and `lock`, which takes one bill for one worker.
- [`history.py`](#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) — three classes in one file: `ActivityRepository`, `ImportRepository` and `NotificationRepository`.

## 36. `backend/app/repositories/__init__.py`: the package marker

### Simple version

A marker file with one docstring. It says what a repository is here: the SQL queries, one class per group of tables, with **no business rules and no commits**.

### Real-life example

The label on the drawer of the librarian's request slips: "how to fetch and shelve books; never decides who may borrow them".

### Real-world use case

A repository hides SQL behind plain method names (`get_by_email`), so the layer above reads like sentences and the database can be faked or changed without touching the rules.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  """ the sql queries, one class per group of tables; no business rules and no commits """
```

**What each line does:**

- Line 1 — the docstring: SQL queries, one class per group of tables; no business rules and no commits (committing is the service's job).

**Who uses this file:** nothing imports it; it is started or read directly (Python loads it the first time anything under `app.repositories` is imported).

### Connecting back

[Doc 06 (repository pattern)](../docs/06%20fastapi%20layered%20architecture%20and%20repository%20pattern_1.md) introduced the idea. Doc 2 [section 2](02%20architecture.md#2-the-backend-in-layers-and-why) shows where this layer sits. The nine files here are the queries themselves.

---

## 37. `backend/app/repositories/users.py`: queries about users

### Simple version

Every SQL question about the `users` table. The service asks `get_by_username("Ravi")` and does not know or care what SQL that becomes.

### Real-life example

The membership clerk who finds a card by name. "Ravi" and "ravi" are the same person to the clerk.

### Real-world use case

Case-insensitive lookups stop two people registering as `Ravi` and `ravi`. Looking up many names in one query (`names`) avoids asking the database once per row, a mistake known as the **N+1 problem**.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import func, select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3  
 4  from app.models import User
 5  
 6  
 7  class UserRepository:
 8      """ every sql query about users """
 9  
10      def __init__(self, db: AsyncSession):
11          self.db = db
12  
13      def add(self, user: User) -> None:
14          """ stages a new user; the service commits """
15          self.db.add(user)
16  
17      async def get(self, user_id: int) -> User | None:
18          """ one user by id """
19          return await self.db.get(User, user_id)
20  
21      async def get_by_username(self, username: str) -> User | None:
22          """ case-insensitive, so "Ravi" and "ravi" are the same person """
23          return await self.db.scalar(select(User).where(func.lower(User.username) == username.lower()))
24  
25      async def get_by_email(self, email: str) -> User | None:
26          """ case-insensitive email lookup """
27          return await self.db.scalar(select(User).where(func.lower(User.email) == email.lower()))
28  
29      async def names(self, user_ids: set[int]) -> dict[int, str]:
30          """ user id -> display name, for filling names into responses """
31          if not user_ids:
32              return {}
33          rows = await self.db.execute(select(User.id, User.display_name).where(User.id.in_(user_ids)))
34          return dict(rows.all())
```

**What each line does:**

- Line 1 — `func` (SQL functions such as `lower`) and `select` (build a SELECT query).
- Line 2 — `AsyncSession`, the async database session type (used only for the type hint).
- Line 4 — the `User` model.
- Lines 7–8 — `UserRepository` and its docstring.
- Lines 10–11 — `__init__` keeps the session it was given as `self.db`. Every repository is built with the request's session, so all of one request's queries share one transaction.
- Lines 13–15 — `add` calls `self.db.add(user)`, which only **stages** the new row in the session; nothing is sent until the service commits. It is a normal (not `async`) method because staging touches no database.
- Lines 17–19 — `get` finds one user by primary key with `db.get`, or `None`.
- Lines 21–23 — `get_by_username` compares `lower(users.username)` with the lower-cased input, so letter case does not matter. `db.scalar` runs the query and returns the first value or `None`.
- Lines 25–27 — `get_by_email` does the same for the email column.
- Lines 29–30 — `names` turns a set of user ids into a `{id: display_name}` dictionary in one query.
- Lines 31–32 — if the set is empty it answers `{}` without touching the database.
- Line 33 — `User.id.in_(user_ids)` becomes `WHERE users.id IN (...)`; only the two needed columns are selected.
- Line 34 — `rows.all()` is a list of `(id, display_name)` pairs, and `dict(...)` turns those pairs into the dictionary.

**Who uses this file:** [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report).

### Connecting back

Used by `services/auth.py`, `services/members.py` and anything that fills names into responses (parts 5 to 7). The repository never commits: `add` only **stages** the user; the service commits.

---

## 38. `backend/app/repositories/wallets.py`: queries about wallets and memberships

### Simple version

Every SQL question about wallets and who is in them. A **membership** is the row saying "this person is in this wallet with this role".

### Real-life example

The club's register of badges: who belongs to which club, with what colour badge.

### Real-world use case

Listing a person's wallets, joining with the membership to get the role, and counting members with `GROUP BY` are everyday SQL; here each one has a name and a place.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import case, func, select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3  
 4  from app.domain.roles import Role
 5  from app.models import Membership, User, Wallet
 6  
 7  # owner first, then members, then viewers, on every member list
 8  _ROLE_ORDER = case({Role.OWNER.value: 0, Role.MEMBER.value: 1}, value=Membership.role, else_=2)
 9  
10  
11  class WalletRepository:
12      """ sql for wallets and memberships """
13  
14      def __init__(self, db: AsyncSession):
15          self.db = db
16  
17      def add(self, obj: Wallet | Membership) -> None:
18          """ stages a new wallet or membership """
19          self.db.add(obj)
20  
21      async def list_for_user(self, user_id: int) -> list[tuple[Wallet, str]]:
22          """ every wallet the user is in, with their role, newest first """
23          rows = await self.db.execute(
24              select(Wallet, Membership.role).join(Membership, Membership.wallet_id == Wallet.id)
25              .where(Membership.user_id == user_id).order_by(Wallet.archived, Wallet.id.desc())
26          )
27          return [(wallet, role) for wallet, role in rows.all()]
28  
29      async def member_counts(self, wallet_ids: list[int]) -> dict[int, int]:
30          """ wallet id -> how many people are in it """
31          if not wallet_ids:
32              return {}
33          rows = await self.db.execute(
34              select(Membership.wallet_id, func.count()).where(Membership.wallet_id.in_(wallet_ids)).group_by(Membership.wallet_id)
35          )
36          return dict(rows.all())
37  
38      async def get_membership(self, wallet_id: int, user_id: int) -> Membership | None:
39          """ one person's membership row, or None if they aren't in the wallet """
40          return await self.db.scalar(select(Membership).where(Membership.wallet_id == wallet_id, Membership.user_id == user_id))
41  
42      async def list_members(self, wallet_id: int) -> list[tuple[Membership, User]]:
43          """ everyone in the wallet with their user row, owner first """
44          rows = await self.db.execute(
45              select(Membership, User).join(User, User.id == Membership.user_id)
46              .where(Membership.wallet_id == wallet_id).order_by(_ROLE_ORDER, User.display_name)
47          )
48          return [(m, u) for m, u in rows.all()]
49  
50      async def roles(self, wallet_id: int) -> dict[int, str]:
51          """ user id -> role, for everyone currently in the wallet """
52          rows = await self.db.execute(select(Membership.user_id, Membership.role).where(Membership.wallet_id == wallet_id))
53          return dict(rows.all())
54  
55      async def money_member_ids(self, wallet_id: int) -> list[int]:
56          """ owners and members (the people who can pay and owe), in a stable order """
57          rows = await self.db.scalars(
58              select(Membership.user_id).where(Membership.wallet_id == wallet_id, Membership.role != Role.VIEWER.value)
59              .order_by(_ROLE_ORDER, Membership.id)
60          )
61          return list(rows.all())
62  
63      async def owner_id(self, wallet_id: int) -> int:
64          """ the one owner of the wallet """
65          return await self.db.scalar(
66              select(Membership.user_id).where(Membership.wallet_id == wallet_id, Membership.role == Role.OWNER.value)
67          )
68  
69      async def delete_membership(self, membership: Membership) -> None:
70          """ takes someone out of the wallet """
71          await self.db.delete(membership)
```

**What each line does:**

- Line 1 — `case` (SQL's if/else), `func` (SQL functions such as `count`) and `select`.
- Line 2 — `AsyncSession` for the type hint.
- Line 4 — `Role`, the enum of the three roles.
- Line 5 — the `Membership`, `User` and `Wallet` models.
- Line 7 — a comment saying what the next line is for.
- Line 8 — `_ROLE_ORDER` is a SQL `CASE` expression that turns the role text into a number to sort by: owner gives 0, member gives 1 and anything else (viewer) gives 2, so lists show the owner first, then members, then viewers. The leading underscore means "private to this file".
- Lines 11–12 — `WalletRepository` and its docstring.
- Lines 14–15 — `__init__` keeps the session.
- Lines 17–19 — `add` stages a new wallet or membership (it accepts either, hence `Wallet | Membership`).
- Lines 21–22 — `list_for_user` returns every wallet a person is in, with their role.
- Lines 23–26 — selects the `Wallet` and the role, `JOIN`s the membership table on the wallet id, keeps only this user's rows, and sorts by `archived` first (false before true, so active wallets come first) and then newest first (`id` descending).
- Line 27 — turns each result row into a plain `(wallet, role)` tuple.
- Lines 29–30 — `member_counts` gives `{wallet_id: number_of_people}` for several wallets in one query.
- Lines 31–32 — no ids, no query: answers `{}`.
- Lines 33–35 — selects the wallet id and `count()` for those wallets and groups by wallet id (`GROUP BY`).
- Line 36 — turns the `(wallet_id, count)` pairs into a dictionary.
- Lines 38–40 — `get_membership` finds one person's membership in one wallet, or `None`. A route uses it to answer "is this person in this wallet, and as what?".
- Lines 42–43 — `list_members` returns every `(membership, user)` pair of a wallet.
- Lines 44–47 — joins the user table, keeps one wallet's rows, and sorts by `_ROLE_ORDER` and then by display name.
- Line 48 — turns the rows into tuples.
- Lines 50–53 — `roles` gives `{user_id: role}` for everyone in the wallet.
- Lines 55–61 — `money_member_ids` returns the ids of people who can pay and owe: everyone **except** viewers (`role != "viewer"`), ordered by role and then by membership id so the order is always the same. A stable order matters because the split arithmetic hands the leftover paise to people in order.
- Lines 63–67 — `owner_id` returns the one owner's user id (`role == "owner"`).
- Lines 69–71 — `delete_membership` removes a membership row; `await self.db.delete(...)` stages the delete, and the service commits.

**Who uses this file:** [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) describes the roles; `domain/roles.py` (part 2) defines them. `services/wallets.py` and `services/members.py` (part 5) call these methods.

---

## 39. `backend/app/repositories/invites.py`: queries about invites

### Simple version

Every SQL question about invites. The interesting part is one shared query that fetches an invite **together with** the wallet's name, the invitee's username and the inviter's display name.

### Real-life example

The club's envelope tray: each envelope is an invitation, and the front desk can show who sent it, to whom and for which club.

### Real-world use case

Joining the `users` table **twice** (once for the person invited, once for the person who invited) needs two **aliases**, two names for the same table in one query.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import Select, select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3  from sqlalchemy.orm import aliased
 4  
 5  from app.models import Invite, User, Wallet
 6  
 7  Invitee = aliased(User)
 8  Inviter = aliased(User)
 9  
10  
11  class InviteRepository:
12      """ sql for invites """
13  
14      def __init__(self, db: AsyncSession):
15          self.db = db
16  
17      def add(self, invite: Invite) -> None:
18          """ stages a new invite """
19          self.db.add(invite)
20  
21      async def get(self, invite_id: int) -> Invite | None:
22          """ one invite by id """
23          return await self.db.get(Invite, invite_id)
24  
25      async def pending(self, wallet_id: int, user_id: int) -> Invite | None:
26          """ the pending invite for this person in this wallet, if there is one """
27          return await self.db.scalar(
28              select(Invite).where(Invite.wallet_id == wallet_id, Invite.user_id == user_id, Invite.status == "pending")
29          )
30  
31      def _with_names(self) -> Select:
32          """ an invite plus the wallet name, the invitee's username and the inviter's name """
33          return (
34              select(Invite, Wallet.name, Invitee.username, Inviter.display_name)
35              .join(Wallet, Wallet.id == Invite.wallet_id)
36              .join(Invitee, Invitee.id == Invite.user_id)
37              .join(Inviter, Inviter.id == Invite.invited_by_id)
38              .where(Invite.status == "pending").order_by(Invite.id.desc())
39          )
40  
41      async def pending_for_wallet(self, wallet_id: int) -> list[tuple]:
42          """ invites waiting for an answer in one wallet """
43          return list((await self.db.execute(self._with_names().where(Invite.wallet_id == wallet_id))).all())
44  
45      async def pending_for_user(self, user_id: int) -> list[tuple]:
46          """ invites waiting for this person's answer """
47          return list((await self.db.execute(self._with_names().where(Invite.user_id == user_id))).all())
```

**What each line does:**

- Line 1 — `Select` (the type of a query, for the type hint) and `select`.
- Line 2 — `AsyncSession`.
- Line 3 — `aliased`, which gives a second name to a table within one query.
- Line 5 — the `Invite`, `User` and `Wallet` models.
- Lines 7–8 — `Invitee` and `Inviter` are two aliases of the `User` table. In SQL this is `FROM users AS users_1 ... JOIN users AS users_2`.
- Lines 11–12 — `InviteRepository` and its docstring.
- Lines 14–15 — `__init__` keeps the session.
- Lines 17–19 — `add` stages a new invite.
- Lines 21–23 — `get` finds an invite by id.
- Lines 25–29 — `pending` finds the pending invite for one person in one wallet, if there is one: the three conditions are the wallet, the person and `status == "pending"`. The service uses it to refuse a second invite to the same person.
- Lines 31–33 — `_with_names` builds (but does not run) the query shared by the two lists below.
- Line 34 — selects the invite plus three extra columns: the wallet's name, the invitee's username and the inviter's display name.
- Lines 35–37 — three `JOIN`s: the wallet, the invitee (through `Invite.user_id`) and the inviter (through `Invite.invited_by_id`).
- Lines 38–39 — only pending invites, newest first.
- Lines 41–43 — `pending_for_wallet` adds `WHERE wallet_id = ...` to the shared query, runs it and returns the rows as a list of tuples.
- Lines 45–47 — `pending_for_user` adds `WHERE user_id = ...`: the invites waiting for one person's answer (the bell and the invites screen).

**Who uses this file:** [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites).

### Connecting back

[Doc 1 section 6](01%20app%20overview.md#6-wallets-and-invites) describes invites; `InviteOut` in `schemas/wallets.py` is the shape these rows end up in. `services/members.py` (part 5) uses this repository.

---

## 40. `backend/app/repositories/categories.py`: queries about categories

### Simple version

Every SQL question about categories, plus the list of the eight categories every new wallet starts with.

### Real-life example

The labelled bins at the club: Rent, Groceries, and so on. A new club gets the same eight bins to start with, and can add more.

### Real-world use case

Putting the default names next to the code that inserts them keeps "what a new wallet starts with" in one findable place.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import func, select
 2  from sqlalchemy.ext.asyncio import AsyncSession
 3  
 4  from app.models import Category
 5  
 6  DEFAULT_CATEGORIES = ["Rent", "Groceries", "Electricity", "Internet", "Eating out", "Travel", "Shopping", "Other"]
 7  
 8  
 9  class CategoryRepository:
10      """ sql for categories """
11  
12      def __init__(self, db: AsyncSession):
13          self.db = db
14  
15      def add(self, category: Category) -> None:
16          """ stages a new category """
17          self.db.add(category)
18  
19      def add_defaults(self, wallet_id: int) -> None:
20          """ the eight categories every new wallet starts with """
21          for name in DEFAULT_CATEGORIES:
22              self.db.add(Category(wallet_id=wallet_id, name=name))
23  
24      async def for_wallet(self, wallet_id: int) -> list[Category]:
25          """ all of a wallet's categories, hidden ones included """
26          return list((await self.db.scalars(select(Category).where(Category.wallet_id == wallet_id).order_by(Category.id))).all())
27  
28      async def get(self, wallet_id: int, category_id: int) -> Category | None:
29          """ a category, only if it belongs to this wallet """
30          return await self.db.scalar(select(Category).where(Category.wallet_id == wallet_id, Category.id == category_id))
31  
32      async def get_by_name(self, wallet_id: int, name: str) -> Category | None:
33          """ case-insensitive name lookup inside one wallet """
34          return await self.db.scalar(
35              select(Category).where(Category.wallet_id == wallet_id, func.lower(Category.name) == name.strip().lower())
36          )
37  
38      async def names(self, category_ids: set[int]) -> dict[int, str]:
39          """ category id -> name """
40          if not category_ids:
41              return {}
42          rows = await self.db.execute(select(Category.id, Category.name).where(Category.id.in_(category_ids)))
43          return dict(rows.all())
```

**What each line does:**

- Line 1 — `func` and `select`.
- Line 2 — `AsyncSession`.
- Line 4 — the `Category` model.
- Line 6 — `DEFAULT_CATEGORIES`: the eight names a new wallet starts with: Rent, Groceries, Electricity, Internet, Eating out, Travel, Shopping, Other.
- Lines 9–10 — `CategoryRepository` and its docstring.
- Lines 12–13 — `__init__` keeps the session.
- Lines 15–17 — `add` stages one new category.
- Lines 19–22 — `add_defaults` stages one `Category` row per default name for the given wallet. Nothing is sent until the service commits, so the wallet and its eight categories are saved together or not at all.
- Lines 24–26 — `for_wallet` returns all of a wallet's categories in the order they were made (`id`), hidden ones included; the service decides whether to show them.
- Lines 28–30 — `get` finds a category **only if it belongs to this wallet**: the check on `wallet_id` stops a person using another wallet's category id.
- Lines 32–36 — `get_by_name` finds a category by name inside one wallet, ignoring letter case and surrounding spaces (`name.strip().lower()`); the service uses it to refuse two categories with the same name.
- Lines 38–39 — `names` turns a set of category ids into `{id: name}` in one query, the same pattern as `UserRepository.names`.
- Lines 40–41 — no ids, no query: answers `{}`.
- Line 42 — selects only the id and the name for those ids.
- Line 43 — turns the pairs into a dictionary.

**Who uses this file:** [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 7](01%20app%20overview.md#7-categories) describes categories. `services/wallets.py` (part 5) calls `add_defaults` when a wallet is created.

---

## 41. `backend/app/repositories/expenses.py`: queries about expenses, shares and settle-ups

### Simple version

The biggest repository, because money questions are the heart of the app. It fetches one page of expenses with any combination of filters, adds up who paid and who owes (for balances), adds up spending per category and per person (for budgets and reports), checks for duplicates, and handles settle-up payments.

### Real-life example

The accountant's ledger desk. "Show me January's groceries over ₹500" is one request; "what did each person put in, and what was each person's share?" is two totals; the balance is the difference between them.

### Real-world use case

Doing the adding up **inside the database** (`SUM ... GROUP BY`) is far faster than loading every expense into Python and looping. Building a query step by step from optional filters (`_filtered`) is the standard way to write a search screen without a different function for every combination.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  from dataclasses import dataclass
  2  from datetime import date
  3  
  4  from sqlalchemy import Select, exists, func, select
  5  from sqlalchemy.ext.asyncio import AsyncSession
  6  
  7  from app.models import Expense, ExpenseShare, Settlement
  8  
  9  
 10  @dataclass
 11  class ExpenseFilters:
 12      """ the filters on the expenses screen; None means "don't filter on this" """
 13  
 14      date_from: date | None = None
 15      date_to: date | None = None
 16      category_id: int | None = None
 17      paid_by_id: int | None = None
 18      amount_min: int | None = None
 19      amount_max: int | None = None
 20      text: str | None = None
 21      include_deleted: bool = False
 22  
 23  
 24  class ExpenseRepository:
 25      """ sql for expenses, their shares, and settle-up payments """
 26  
 27      def __init__(self, db: AsyncSession):
 28          self.db = db
 29  
 30      def add(self, obj: Expense | Settlement) -> None:
 31          """ stages a new expense (with its shares) or settlement """
 32          self.db.add(obj)
 33  
 34      async def get(self, wallet_id: int, expense_id: int) -> Expense | None:
 35          """ an expense, only if it belongs to this wallet """
 36          return await self.db.scalar(select(Expense).where(Expense.wallet_id == wallet_id, Expense.id == expense_id))
 37  
 38      def _filtered(self, wallet_id: int, f: ExpenseFilters) -> Select:
 39          """ builds the where clause from the filters """
 40          query = select(Expense).where(Expense.wallet_id == wallet_id)
 41          if not f.include_deleted:
 42              query = query.where(Expense.deleted.is_(False))
 43          if f.date_from:
 44              query = query.where(Expense.expense_date >= f.date_from)
 45          if f.date_to:
 46              query = query.where(Expense.expense_date <= f.date_to)
 47          if f.category_id:
 48              query = query.where(Expense.category_id == f.category_id)
 49          if f.paid_by_id:
 50              query = query.where(Expense.paid_by_id == f.paid_by_id)
 51          if f.amount_min is not None:
 52              query = query.where(Expense.amount_paise >= f.amount_min)
 53          if f.amount_max is not None:
 54              query = query.where(Expense.amount_paise <= f.amount_max)
 55          if f.text:
 56              query = query.where(Expense.description.ilike(f"%{f.text}%"))
 57          return query
 58  
 59      async def page(self, wallet_id: int, f: ExpenseFilters, page: int, page_size: int) -> tuple[list[Expense], int]:
 60          """ one page of matching expenses (newest first) and how many match in total """
 61          query = self._filtered(wallet_id, f)
 62          total = await self.db.scalar(select(func.count()).select_from(query.subquery()))
 63          rows = await self.db.scalars(
 64              query.order_by(Expense.expense_date.desc(), Expense.id.desc()).offset((page - 1) * page_size).limit(page_size)
 65          )
 66          return list(rows.all()), total
 67  
 68      async def paid_totals(self, wallet_id: int) -> dict[int, int]:
 69          """ user id -> total they paid, over all non-deleted expenses """
 70          rows = await self.db.execute(
 71              select(Expense.paid_by_id, func.sum(Expense.amount_paise))
 72              .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False)).group_by(Expense.paid_by_id)
 73          )
 74          return {uid: int(total) for uid, total in rows.all()}
 75  
 76      async def share_totals(self, wallet_id: int) -> dict[int, int]:
 77          """ user id -> total of their shares, over all non-deleted expenses """
 78          rows = await self.db.execute(
 79              select(ExpenseShare.user_id, func.sum(ExpenseShare.share_paise)).join(Expense, Expense.id == ExpenseShare.expense_id)
 80              .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False)).group_by(ExpenseShare.user_id)
 81          )
 82          return {uid: int(total) for uid, total in rows.all()}
 83  
 84      async def spent_by_category(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
 85          """ category id -> total spent with expense_date in [start, end) """
 86          rows = await self.db.execute(
 87              select(Expense.category_id, func.sum(Expense.amount_paise))
 88              .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
 89                     Expense.expense_date >= start, Expense.expense_date < end)
 90              .group_by(Expense.category_id)
 91          )
 92          return {cid: int(total) for cid, total in rows.all()}
 93  
 94      async def month_count(self, wallet_id: int, start: date, end: date) -> int:
 95          """ how many non-deleted expenses fall in [start, end) """
 96          return await self.db.scalar(
 97              select(func.count()).where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
 98                                         Expense.expense_date >= start, Expense.expense_date < end)
 99          )
100  
101      async def paid_in(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
102          """ user id -> what they paid in [start, end) """
103          rows = await self.db.execute(
104              select(Expense.paid_by_id, func.sum(Expense.amount_paise))
105              .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
106                     Expense.expense_date >= start, Expense.expense_date < end)
107              .group_by(Expense.paid_by_id)
108          )
109          return {uid: int(total) for uid, total in rows.all()}
110  
111      async def shares_in(self, wallet_id: int, start: date, end: date) -> dict[int, int]:
112          """ user id -> their shares of expenses in [start, end) """
113          rows = await self.db.execute(
114              select(ExpenseShare.user_id, func.sum(ExpenseShare.share_paise)).join(Expense, Expense.id == ExpenseShare.expense_id)
115              .where(Expense.wallet_id == wallet_id, Expense.deleted.is_(False),
116                     Expense.expense_date >= start, Expense.expense_date < end)
117              .group_by(ExpenseShare.user_id)
118          )
119          return {uid: int(total) for uid, total in rows.all()}
120  
121      async def is_duplicate(self, wallet_id: int, expense_date: date, amount_paise: int, description: str) -> bool:
122          """ true if a non-deleted expense with the same date, amount and description already exists """
123          return await self.db.scalar(select(exists().where(
124              Expense.wallet_id == wallet_id, Expense.deleted.is_(False), Expense.expense_date == expense_date,
125              Expense.amount_paise == amount_paise, func.lower(Expense.description) == description.lower(),
126          )))
127  
128      async def recurring_occurrence_exists(self, bill_id: int, occurrence: date) -> bool:
129          """ true if this bill was already added for this due date """
130          return await self.db.scalar(select(exists().where(Expense.recurring_bill_id == bill_id, Expense.occurrence_date == occurrence)))
131  
132      async def get_settlement(self, wallet_id: int, settlement_id: int) -> Settlement | None:
133          """ a settlement, only if it belongs to this wallet """
134          return await self.db.scalar(select(Settlement).where(Settlement.wallet_id == wallet_id, Settlement.id == settlement_id))
135  
136      async def list_settlements(self, wallet_id: int) -> list[Settlement]:
137          """ all settle-ups of a wallet, newest first, deleted ones included """
138          rows = await self.db.scalars(
139              select(Settlement).where(Settlement.wallet_id == wallet_id).order_by(Settlement.settled_on.desc(), Settlement.id.desc())
140          )
141          return list(rows.all())
142  
143      async def settlement_totals(self, wallet_id: int) -> tuple[dict[int, int], dict[int, int]]:
144          """ (user id -> total sent, user id -> total received) over non-deleted settle-ups """
145          rows = (await self.db.execute(
146              select(Settlement.from_user_id, Settlement.to_user_id, Settlement.amount_paise)
147              .where(Settlement.wallet_id == wallet_id, Settlement.deleted.is_(False))
148          )).all()
149          sent: dict[int, int] = {}
150          received: dict[int, int] = {}
151          for from_id, to_id, amount in rows:
152              sent[from_id] = sent.get(from_id, 0) + amount
153              received[to_id] = received.get(to_id, 0) + amount
154          return sent, received
```

**What each line does:**

- Line 1 — `dataclass`, which writes the boring parts of a small data-holding class for us.
- Line 2 — `date`.
- Line 4 — `Select` (the type of a query), `exists` (SQL's `EXISTS`), `func` and `select`.
- Line 5 — `AsyncSession`.
- Line 7 — the `Expense`, `ExpenseShare` and `Settlement` models.
- Lines 10–21 — `ExpenseFilters` is a small class holding the filters of the expenses screen. Every field defaults to `None`, meaning "do not filter on this", except `include_deleted`, which defaults to false. Using one object instead of eight separate arguments keeps the method signatures short.
- Lines 24–25 — `ExpenseRepository` and its docstring.
- Lines 27–28 — `__init__` keeps the session.
- Lines 30–32 — `add` stages a new expense (its shares come along through the relationship) or a settlement.
- Lines 34–36 — `get` finds an expense **only if it belongs to this wallet**, so a person cannot read or edit another wallet's expense by guessing an id.
- Lines 38–39 — `_filtered` builds the `SELECT` step by step. The method does not run anything; it returns the query so other methods can add to it.
- Line 40 — always filter on the wallet.
- Lines 41–42 — unless `include_deleted` is true, add `deleted IS false` (expenses are soft-deleted: hidden, not removed).
- Lines 43–46 — a `date_from` adds `expense_date >=`; a `date_to` adds `expense_date <=`. Both ends are inclusive.
- Lines 47–50 — a category or payer adds an equality check.
- Lines 51–54 — the amount limits use `is not None`, not plain truthiness, because 0 is a legitimate minimum amount.
- Lines 55–56 — `ilike` is a case-insensitive "contains" search: the text is wrapped in `%...%`. Note that a `%` or `_` typed by the user acts as a wildcard too (SQL's `LIKE` treats them specially); for a personal expense tracker that is acceptable, and it never allows SQL injection because the text is passed as a bound value, not pasted into the SQL.
- Line 57 — returns the finished query. Real SQL for filters date_from 2027-01-01, category 2, amount_min 50000 and text "gro" on wallet 1: `SELECT expenses.id, ... FROM expenses WHERE expenses.wallet_id = 1 AND expenses.deleted IS false AND expenses.expense_date >= '2027-01-01' AND expenses.category_id = 2 AND expenses.amount_paise >= 50000 AND expenses.description ILIKE '%gro%'`.
- Lines 59–60 — `page` returns one page and the total count.
- Line 61 — builds the filtered query.
- Line 62 — the **count**: the filtered query becomes a subquery and the database counts its rows: `SELECT count(*) AS count_1 FROM (SELECT ... FROM expenses WHERE wallet_id = 1 AND deleted IS false) AS anon_1`.
- Lines 63–65 — the **page**: newest date first, and for the same date the highest id first (`ORDER BY expense_date DESC, id DESC`), then `OFFSET (page - 1) * page_size` rows are skipped and `LIMIT page_size` are taken. For page 1 of size 20 that ends in `LIMIT 20 OFFSET 0`.
- Line 66 — returns the expenses and the total as a pair.
- Lines 68–73 — `paid_totals` adds up, per person, what they paid across all non-deleted expenses: `SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = 1 AND expenses.deleted IS false GROUP BY expenses.paid_by_id`.
- Line 74 — `int(total)` because the database's `sum` of integers comes back as a decimal-like number; the result is `{user_id: paise}`.
- Lines 76–82 — `share_totals` adds up, per person, their **shares**; it `JOIN`s `expense_shares` to `expenses` because the shares table does not know the wallet or the deleted flag. A person's balance is later `paid - shares`.
- Lines 84–92 — `spent_by_category` adds up spending per category for a date range written `[start, end)`: `>= start` and `< end`, so month ends need no "last day" arithmetic. Budgets use it.
- Lines 94–99 — `month_count` counts the non-deleted expenses in the range (the report's expense count).
- Lines 101–109 — `paid_in` is `paid_totals` limited to a date range; the monthly report uses it.
- Lines 111–119 — `shares_in` is `share_totals` limited to a date range.
- Lines 121–126 — `is_duplicate` answers true if a non-deleted expense with the **same date, amount and description** (ignoring letter case) already exists. `select(exists().where(...))` asks the database for a yes/no instead of loading rows. The statement import uses it to skip rows that were already added.
- Lines 128–130 — `recurring_occurrence_exists` answers whether this bill already has an expense for this due date. It is a second guard against adding the same due date twice (the unique key on the table is the first).
- Lines 132–134 — `get_settlement` finds a settlement only if it belongs to this wallet.
- Lines 136–141 — `list_settlements` returns all of a wallet's settle-ups, newest first, deleted ones included, so the screen can show a deleted payment crossed out.
- Lines 143–144 — `settlement_totals` returns two dictionaries: how much each person has **sent** and how much each has **received**, over non-deleted settlements.
- Lines 145–148 — fetches the three columns of every non-deleted settlement of the wallet.
- Lines 149–150 — two empty dictionaries.
- Lines 151–153 — loops the rows and adds each amount to the sender's total and the receiver's total (`dict.get(key, 0)` gives 0 for a first-time key).
- Line 154 — returns both.

**Who uses this file:** [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard).

### Connecting back

[Doc 1 section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) and [section 9](01%20app%20overview.md#9-balances-and-settling-up) describe the behaviour. `services/expenses.py`, `services/balances.py`, `services/budgets.py`, `services/reports.py`, `services/recurring.py` and `services/imports.py` (parts 6 and 7) call these methods. The real SQL is shown below, produced by compiling these queries.

---

## 42. `backend/app/repositories/budgets.py`: queries about budgets and sent alerts

### Simple version

Every SQL question about budgets, plus the one clever query: `record_alert` tries to save "alert 80% for Groceries in 2027-01 was sent" and tells the caller whether this was the first time.

### Real-life example

The note you put in the till: "already warned about groceries this month". Before warning again the cashier checks the note. If two cashiers try to write the note at the very same moment, only one note can exist, and only one of them is told "you were first".

### Real-world use case

Letting the database's **unique key** decide who was first is safer than "check, then insert" in code, because two requests can both check before either inserts. `ON CONFLICT DO NOTHING` makes the decision in one atomic step.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from sqlalchemy import select
 2  from sqlalchemy.dialects.postgresql import insert
 3  from sqlalchemy.ext.asyncio import AsyncSession
 4  
 5  from app.models import Budget, BudgetAlert, Category
 6  
 7  
 8  class BudgetRepository:
 9      """ sql for budgets and the alerts already sent """
10  
11      def __init__(self, db: AsyncSession):
12          self.db = db
13  
14      def add(self, budget: Budget) -> None:
15          """ stages a new budget """
16          self.db.add(budget)
17  
18      async def list_with_categories(self, wallet_id: int) -> list[tuple[Budget, Category]]:
19          """ every budget of a wallet with its category """
20          rows = await self.db.execute(
21              select(Budget, Category).join(Category, Category.id == Budget.category_id)
22              .where(Budget.wallet_id == wallet_id).order_by(Category.name)
23          )
24          return [(b, c) for b, c in rows.all()]
25  
26      async def for_category(self, wallet_id: int, category_id: int) -> Budget | None:
27          """ the budget of one category, if it has one """
28          return await self.db.scalar(select(Budget).where(Budget.wallet_id == wallet_id, Budget.category_id == category_id))
29  
30      async def delete(self, budget: Budget) -> None:
31          """ removes a budget """
32          await self.db.delete(budget)
33  
34      async def record_alert(self, wallet_id: int, category_id: int, month: str, level: int) -> bool:
35          """ saves "this alert was sent"; returns False if it was already saved (the unique key stops a second one) """
36          result = await self.db.execute(
37              insert(BudgetAlert).values(wallet_id=wallet_id, category_id=category_id, month=month, level=level)
38              .on_conflict_do_nothing().returning(BudgetAlert.id)
39          )
40          return result.scalar() is not None
```

**What each line does:**

- Line 1 — `select`.
- Line 2 — PostgreSQL's own `insert`, which (unlike the general one) has `on_conflict_do_nothing`.
- Line 3 — `AsyncSession`.
- Line 5 — the `Budget`, `BudgetAlert` and `Category` models.
- Lines 8–9 — `BudgetRepository` and its docstring.
- Lines 11–12 — `__init__` keeps the session.
- Lines 14–16 — `add` stages a new budget.
- Lines 18–24 — `list_with_categories` returns every budget with its category as `(budget, category)` pairs, sorted by category name, using a `JOIN` so one query fetches both.
- Lines 26–28 — `for_category` finds the budget of one category in one wallet, or `None`.
- Lines 30–32 — `delete` stages the removal of a budget.
- Lines 34–35 — `record_alert`.
- Lines 36–39 — runs an `INSERT ... ON CONFLICT DO NOTHING RETURNING id`. Real SQL: `INSERT INTO budget_alerts (wallet_id, category_id, month, level) VALUES (1, 2, '2027-01', 80) ON CONFLICT DO NOTHING RETURNING budget_alerts.id`. If a row with that wallet, category, month and level already exists, the database does nothing and returns no row.
- Line 40 — `result.scalar()` is the new id, or `None` when nothing was inserted; the method answers true only for a real insert.

**Who uses this file:** [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report).

### Connecting back

[Doc 1 section 10](01%20app%20overview.md#10-budgets-and-alerts) describes the alert levels; the table and its unique key are in `models/budget.py` (part 2). `services/budgets.py` (part 6) calls `record_alert` and sends the alert only when it returns true.

---

## 43. `backend/app/repositories/recurring.py`: queries about recurring bills

### Simple version

Every SQL question about recurring bills. The important method is `lock`: it loads a bill **and reserves it** until the transaction ends, so two workers cannot add the same occurrence at the same moment.

### Real-life example

A job board with a clip on each card. A worker takes a card by clipping it; if a card is already clipped, the next worker skips it instead of standing there waiting.

### Real-world use case

`SELECT ... FOR UPDATE SKIP LOCKED` is how job queues are built on a plain database: rows are claimed without blocking each other.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import date
 2  
 3  from sqlalchemy import select
 4  from sqlalchemy.ext.asyncio import AsyncSession
 5  
 6  from app.models import RecurringBill
 7  
 8  
 9  class RecurringRepository:
10      """ sql for recurring bills """
11  
12      def __init__(self, db: AsyncSession):
13          self.db = db
14  
15      def add(self, bill: RecurringBill) -> None:
16          """ stages a new bill """
17          self.db.add(bill)
18  
19      async def get(self, wallet_id: int, bill_id: int) -> RecurringBill | None:
20          """ a bill, only if it belongs to this wallet """
21          return await self.db.scalar(select(RecurringBill).where(RecurringBill.wallet_id == wallet_id, RecurringBill.id == bill_id))
22  
23      async def for_wallet(self, wallet_id: int) -> list[RecurringBill]:
24          """ all bills of a wallet, stopped ones last """
25          rows = await self.db.scalars(
26              select(RecurringBill).where(RecurringBill.wallet_id == wallet_id)
27              .order_by(RecurringBill.status == "stopped", RecurringBill.next_due_date)
28          )
29          return list(rows.all())
30  
31      async def due_ids(self, today: date) -> list[int]:
32          """ ids of active bills whose next due date has come """
33          rows = await self.db.scalars(
34              select(RecurringBill.id).where(RecurringBill.status == "active", RecurringBill.next_due_date <= today)
35              .order_by(RecurringBill.id)
36          )
37          return list(rows.all())
38  
39      async def lock(self, bill_id: int) -> RecurringBill | None:
40          """ loads one bill and locks its row until commit; another worker skips it instead of waiting """
41          return await self.db.scalar(
42              select(RecurringBill).where(RecurringBill.id == bill_id).with_for_update(skip_locked=True)
43          )
```

**What each line does:**

- Line 1 — `date`.
- Line 3 — `select`.
- Line 4 — `AsyncSession`.
- Line 6 — the `RecurringBill` model.
- Lines 9–10 — `RecurringRepository` and its docstring.
- Lines 12–13 — `__init__` keeps the session.
- Lines 15–17 — `add` stages a new bill.
- Lines 19–21 — `get` finds a bill only if it belongs to this wallet.
- Lines 23–29 — `for_wallet` lists a wallet's bills. `order_by(RecurringBill.status == "stopped", RecurringBill.next_due_date)` sorts first by a true/false value (false sorts before true, so stopped bills go last) and then by the next due date.
- Lines 31–37 — `due_ids` returns the ids of **active** bills whose `next_due_date` is today or earlier, in id order. It returns ids only, because each bill is then loaded again under a lock.
- Lines 39–40 — `lock`.
- Lines 41–43 — selects the bill by id with `.with_for_update(skip_locked=True)`. Real SQL: `SELECT recurring_bills... WHERE recurring_bills.id = 3 FOR UPDATE SKIP LOCKED`. `FOR UPDATE` locks the row until the transaction commits or rolls back; `SKIP LOCKED` makes a second worker get **no row** (`None`) instead of waiting. The service treats `None` as "someone else has it, skip".

**Who uses this file:** [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job).

### Connecting back

[Doc 1 section 12](01%20app%20overview.md#12-recurring-bills) describes the feature; doc 2 [section 6](02%20architecture.md#6-work-that-happens-without-a-request) explains the scheduler. `services/recurring.py` (part 7) uses `due_ids` to find the work and `lock` for each bill.

---

## 44. `backend/app/repositories/history.py`: queries about activity, imports and notifications

### Simple version

The three "read-mostly" tables. The activity repository has **no update and no delete on purpose**: history can only grow. The import repository stores uploads. The notification repository serves the bell, including one query that marks everything read at once.

### Real-life example

The log book (write in ink, never erase), the tray of uploaded statements, and the pigeonholes of messages.

### Real-world use case

Leaving out `update` and `delete` for the audit trail means no code path can rewrite history by accident; a **bulk update** (`mark_all_read`) is one statement instead of one per row.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  from datetime import datetime
 2  
 3  from sqlalchemy import delete, func, select, update
 4  from sqlalchemy.ext.asyncio import AsyncSession
 5  
 6  from app.models import Activity, ImportJob, Notification, User
 7  
 8  
 9  class ActivityRepository:
10      """ sql for the activity history; there is no update or delete here on purpose """
11  
12      def __init__(self, db: AsyncSession):
13          self.db = db
14  
15      def add(self, entry: Activity) -> None:
16          """ stages one history line """
17          self.db.add(entry)
18  
19      async def page(self, wallet_id: int, actor_id: int | None, action: str | None, page: int, page_size: int) -> tuple[list[tuple[Activity, str | None]], int]:
20          """ one page of history (newest first) with each actor's name, and the total count """
21          query = select(Activity, User.display_name).outerjoin(User, User.id == Activity.actor_id).where(Activity.wallet_id == wallet_id)
22          if actor_id:
23              query = query.where(Activity.actor_id == actor_id)
24          if action:
25              # "expense" matches expense.added, expense.edited and expense.deleted
26              query = query.where(Activity.action.startswith(action))
27          total = await self.db.scalar(select(func.count()).select_from(query.subquery()))
28          rows = await self.db.execute(query.order_by(Activity.id.desc()).offset((page - 1) * page_size).limit(page_size))
29          return [(a, name) for a, name in rows.all()], total
30  
31  
32  class ImportRepository:
33      """ sql for statement imports """
34  
35      def __init__(self, db: AsyncSession):
36          self.db = db
37  
38      def add(self, job: ImportJob) -> None:
39          """ stages a new import """
40          self.db.add(job)
41  
42      async def get(self, job_id: int) -> ImportJob | None:
43          """ one import by id """
44          return await self.db.get(ImportJob, job_id)
45  
46      async def for_wallet(self, wallet_id: int) -> list[ImportJob]:
47          """ a wallet's imports, newest first """
48          rows = await self.db.scalars(select(ImportJob).where(ImportJob.wallet_id == wallet_id).order_by(ImportJob.id.desc()))
49          return list(rows.all())
50  
51  
52  class NotificationRepository:
53      """ sql for notifications """
54  
55      def __init__(self, db: AsyncSession):
56          self.db = db
57  
58      def add(self, notification: Notification) -> None:
59          """ stages one notification """
60          self.db.add(notification)
61  
62      async def latest(self, user_id: int, limit: int = 50) -> list[Notification]:
63          """ a person's newest notifications """
64          rows = await self.db.scalars(
65              select(Notification).where(Notification.user_id == user_id).order_by(Notification.id.desc()).limit(limit)
66          )
67          return list(rows.all())
68  
69      async def unread_count(self, user_id: int) -> int:
70          """ the number on the bell """
71          return await self.db.scalar(select(func.count()).where(Notification.user_id == user_id, Notification.read.is_(False)))
72  
73      async def get(self, user_id: int, notification_id: int) -> Notification | None:
74          """ a notification, only if it belongs to this person """
75          return await self.db.scalar(select(Notification).where(Notification.user_id == user_id, Notification.id == notification_id))
76  
77      async def mark_all_read(self, user_id: int) -> None:
78          """ one update for all of a person's unread notifications """
79          await self.db.execute(update(Notification).where(Notification.user_id == user_id, Notification.read.is_(False)).values(read=True))
80  
81      async def delete_older_than(self, cutoff: datetime) -> int:
82          """ removes old notifications; returns how many went """
83          result = await self.db.execute(delete(Notification).where(Notification.created_at < cutoff))
84          return result.rowcount
```

**What each line does:**

- Line 1 — `datetime`.
- Line 3 — `delete`, `func`, `select` and `update`.
- Line 4 — `AsyncSession`.
- Line 6 — the `Activity`, `ImportJob`, `Notification` and `User` models.
- Lines 9–10 — `ActivityRepository` and its docstring, which states that there is no update or delete on purpose.
- Lines 12–13 — `__init__` keeps the session.
- Lines 15–17 — `add` stages one history line.
- Lines 19–20 — `page` returns one page of history and the total count.
- Line 21 — selects each `Activity` with its actor's display name. It is an `outerjoin` (a `LEFT JOIN`) so a line with **no actor** (done by the app itself) is still returned, with a name of `None`.
- Lines 22–23 — if an actor id is given, keep only that person's lines.
- Lines 24–26 — if an action is given, keep lines whose action **starts with** it, so `expense` matches `expense.added`, `expense.edited` and `expense.deleted`.
- Line 27 — counts the matching rows the same way as `ExpenseRepository.page`.
- Line 28 — newest first (`id` descending), skip `(page - 1) * page_size` rows and take `page_size`.
- Line 29 — returns `(activity, name)` pairs and the total.
- Lines 32–33 — `ImportRepository` and its docstring.
- Lines 35–36 — `__init__` keeps the session.
- Lines 38–40 — `add` stages a new import job.
- Lines 42–44 — `get` finds an import by id with `db.get`.
- Lines 46–49 — `for_wallet` lists a wallet's imports, newest first.
- Lines 52–53 — `NotificationRepository` and its docstring.
- Lines 55–56 — `__init__` keeps the session.
- Lines 58–60 — `add` stages one notification.
- Lines 62–67 — `latest` returns a person's newest notifications, newest first, at most `limit` (default 50).
- Lines 69–71 — `unread_count` is the number on the bell: a `count(*)` of this person's notifications where `read IS false`.
- Lines 73–75 — `get` finds a notification only if it belongs to this person, so nobody can mark someone else's notification read.
- Lines 77–79 — `mark_all_read` is one `UPDATE` for every unread notification of a person. Real SQL: `UPDATE notifications SET read=true WHERE notifications.user_id = 1 AND notifications.read IS false`.
- Lines 81–84 — `delete_older_than` removes every notification created before the cutoff and returns how many went (`result.rowcount`); the notification clean-up in `services/history.py` calls it with a cutoff of "now minus the configured number of days".

**Who uses this file:** [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background).

### Connecting back

[Doc 1 section 14](01%20app%20overview.md#14-activity-history) and [section 15](01%20app%20overview.md#15-notifications) describe these features. `services/history.py` and `services/imports.py` (part 7) use them. The test `test_activity_cannot_be_changed` (part 10) checks the "no update" rule from the outside: PUT and DELETE on history answer 405.

---
