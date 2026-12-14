# Shared Wallet, doc 5 of 5: the whole backend as call chains, by topic (part 4 of 4)

This is part 4 of doc 5. Doc 3 explained every file line by line, and doc 4 followed every button from the screen to the database. This doc takes the **third view**: it groups the code by **topic** (log in, add an expense, settle up, budget alerts, import, recurring bills, the audit trail, the tests) and shows, for each topic, the chain of functions that runs, in order, with the files they live in. Every chain was recorded from the real running app (not drawn from memory), and the pieces that doc 3 and doc 4 already explain are linked instead of repeated.

**All the parts of doc 5:**

- [part 1 (`05 call chains_1.md`): how to read the chains, login and the JWT, adding and splitting an expense](05%20call%20chains_1.md)
- [part 2 (`05 call chains_2.md`): balances and settle-up, budget alerts over the websocket](05%20call%20chains_2.md)
- [part 3 (`05 call chains_3.md`): importing a statement in the background, recurring bills and the scheduler](05%20call%20chains_3.md)
- **part 4 (`05 call chains_4.md`): the audit trail, the tests, and the map of which file is in which chain** (this part)

**Common questions about this doc, and where each one is answered:**

- How does the audit trail and the notifications work, call by call? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- What is the call chain of "How history lines, notifications and messages are queued"? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- What is the call chain of "Reading the activity history"? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- What is the call chain of "Opening the bell"? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- What is the call chain of "Opening one notification"? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- What is the call chain of "Marking everything as read"? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- Which tests cover "the audit trail and the notifications", which fixtures do they use and what do they check? → [The audit trail and the notifications](#8-the-audit-trail-and-the-notifications)
- How do the tests run, which fixtures are built before each test, and what does each test check? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What is the call chain of "The settings of the test run"? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What is the call chain of "The fixture that builds the database (once per run)"? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What is the call chain of "The fixture that gives each test a clean app (per test)"? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What is the call chain of "The helper that makes a test read like a story"? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What is the call chain of "The shared starting point of 46 of the 54 tests"? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- Which fixtures run before a test, in which order, and what does each one do? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- What does each of the 54 tests check? → [The tests, fixture by fixture](#9-the-tests-fixture-by-fixture)
- Which source file takes part in which topic, and which tests should I run when I change it? → [Which file is in which chain](#10-which-file-is-in-which-chain)
- Which file takes part in which topic? → [Which file is in which chain](#10-which-file-is-in-which-chain)

---

## 8. The audit trail and the notifications

### Simple version

Every change in a wallet writes one line into a history table in the **same transaction** as the change, and nothing in the app can edit or delete such a line. The notifications (the bell) are a second table, written the same way, that each person can mark as read.

### Real-life example

The logbook next to the fuse box of a building: one line per change, with who, what and when, written at the moment of the change, in ink. Nobody can tear a page out. The bell is the sticky note you leave on a neighbour's door when something concerns them.

### Real-world use case

When two people disagree about "who changed this amount?", the answer is a row, not a memory. Because the line is written in the same transaction as the change, there can be no change without its line and no line without its change.

### Technical deep dive

There is no chain called "write an audit line": a line is written **inside** other chains, by one line of code in each service, `self.record(...)`. chain 25 ("How history lines, notifications and messages are queued", in [section 8](05%20call%20chains_4.md#8-the-audit-trail-and-the-notifications)) shows that code, and the chains of [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense), [section 4](05%20call%20chains_2.md#4-balances-and-settling-up), [section 6](05%20call%20chains_3.md#6-importing-a-statement-in-the-background) and [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler) show where it is called. This topic follows the other half: **reading** the history and the bell (three small requests), and the scheduled cleanup of old notifications.

![Services write history and notification rows in the same transaction as the change; the activity page and the bell read them back](../diagrams/wallet_chain_audit.png)

**How to read this diagram:** Read from the left. Any service that changes something calls `record` (a history line) and `notify` (one bell row per person); both only add rows to the session, so they are saved by the **same COMMIT** as the change itself. On the right, the Activity page and the bell only read. There is deliberately no arrow that edits or deletes a history line.

**25. How history lines, notifications and messages are queued**

These four methods of `BaseService` are called by every service in the app. Three of them only **queue**; one saves and sends.

**The code:** from [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), lines 57 to 81:

```text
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

**What each part does:**

- Lines 57 to 61, `record`: creates an `Activity` row (wallet, who did it, a short action name like `expense.edited`, what kind of thing, which one, a readable summary, and a dictionary of `changes`) and adds it to the session. It sends nothing to the database yet. `actor_id` may be empty, as for a recurring bill, and the page then shows "Shared Wallet".
- Lines 63 to 67, `notify`: for every person in the set it adds a `Notification` row **and** puts a small bell message in the outbox (`self._outbox`), a list kept on the service for this request only.
- Lines 69 to 71, `broadcast`: puts one message for the wallet's page in the outbox.
- Lines 73 to 81, `commit`: first `db.commit()`, which writes the change, the history line and the notifications in one transaction. Only after that does it empty the outbox and send each message with the manager. If `commit` raises, the sending never starts.

**What to notice:**

- That order is the reason for most of the "after COMMIT" lines in the chains of this doc.
- The history line carries no `updated_at` and has no update or delete route: it is append-only by construction, and the test `test_activity_cannot_be_changed` proves that `PUT` and `DELETE` on the activity address answer `405`.

**26. Reading the activity history**

Ravi opens the Activity tab. The history of the wallet is shown newest first, 30 lines to a page.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
2  activity(access=WalletAccess(wallet=1, user=1, role=OWNER), service=Activity...)    [app/api/history.py:29]
3    ActivityService.page(access=WalletAccess(wallet=1, user=1, role=OWNER), actor_id=None, a...)    [app/services/history.py:18]
4      ActivityRepository.page(wallet_id=1, actor_id=None, action=None, page=1, page_size=30)    [app/repositories/history.py:19]
5        SQL  SELECT count(*) over a query of activity
6        SQL  SELECT activity where wallet_id
7  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. Any member, even a viewer, may read the history. |  |
| 2 | route | The route function (`api/history.py` line 29) reads the optional filters `actor_id`, `action` and `page` from the address. | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) |
| 3 | service | The service (`services/history.py` line 18): there is no `require_money_role` here, because nothing is written. | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 4 | repository | The repository builds one query with the filters (`action` matches by **prefix**, so `invite` finds `invite.sent` and `invite.accepted`). | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 5 | database | First statement: the total number of lines that match, for the pager. |  |
| 6 to 7 | database | Second statement: one page, `ORDER BY id DESC`, joined with the users' names. The actor name of a line with no actor is shown as "Shared Wallet". |  |

**What to notice:**

- Nothing is written, so there is no `commit` and no `record`: the transaction ends with `ROLLBACK`.
- With a person chosen in the filter box, the same chain runs with `actor_id=3`, and the only difference is one more condition in the second SELECT (`actor_id`).

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) | `activity` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `ActivityService.page` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `ActivityRepository.page` |

**27. Opening the bell**

Priya's page asks for her notifications.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
2  notifications(user=User(id=2, username='priya'), service=NotificationService)    [app/api/history.py:43]
3    NotificationService.mine(user=User(id=2, username='priya'))    [app/services/history.py:33]
4      NotificationRepository.latest(user_id=2, limit=50)    [app/repositories/history.py:62]
5        SQL  SELECT notifications where user_id
6      NotificationRepository.unread_count(user_id=2)    [app/repositories/history.py:69]
7        SQL  SELECT notifications where user_id, read
8  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first: a notification belongs to a person, not to a wallet, so there is no wallet check on this route. |  |
| 2 | route | The route function (`api/history.py` line 43). | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) |
| 3 | service | The service (`services/history.py` line 33). | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 4 to 5 | repository | The newest 50 notifications of this person. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 6 to 8 | repository | The number on the bell: a `count` of this person's rows where `read` is false. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |

**What to notice:**

- Both statements use only `user_id` of the logged-in person, so nobody can read someone else's notifications by changing a number in the address (there is no number).

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) | `notifications` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.mine` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.latest`, `NotificationRepository.unread_count` |

**28. Opening one notification**

Priya clicks a notification. The page marks it as read and goes to the place it points to.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
2  mark_read(notification_id=52, user=User(id=2, username='priya'), service=Noti...)    [app/api/history.py:49]
3    NotificationService.mark_read(user=User(id=2, username='priya'), notification_id=52)    [app/services/history.py:38]
4      NotificationRepository.get(user_id=2, notification_id=52)    [app/repositories/history.py:73]
5        SQL  SELECT notifications where user_id, id
6      BaseService.commit()    [app/services/base.py:73]
7        SQL  UPDATE notifications set read
8        SQL  COMMIT
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route function (`api/history.py` line 49) with the notification's id. | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) |
| 3 | service | The service (`services/history.py` line 38). | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 4 to 5 | repository | The notification is read **by id and user together**; a notification of somebody else gives `404`, not 403. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 6 to 8 | service | `read = True` is sent as an UPDATE, then COMMIT. No message is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The UPDATE is the line `notification.read = True` of the service, sent at the commit.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) | `mark_read` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.mark_read` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.get` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.commit` |

**29. Marking everything as read**

Priya presses "Mark all as read".

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
2  mark_all_read(user=User(id=2, username='priya'), service=NotificationService)    [app/api/history.py:55]
3    NotificationService.mark_all_read(user=User(id=2, username='priya'))    [app/services/history.py:46]
4      NotificationRepository.mark_all_read(user_id=2)    [app/repositories/history.py:77]
5        SQL  UPDATE notifications set read
6      BaseService.commit()    [app/services/base.py:73]
7        SQL  COMMIT
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route function (`api/history.py` line 55). | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) |
| 3 | service | The service (`services/history.py` line 46). | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 4 to 5 | repository | **One** `UPDATE notifications SET read = true WHERE user_id = ... AND read = false`, instead of one update per row. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 6 to 7 | service | COMMIT. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The chain has no loop in Python: the database does all the work in one statement, which is what keeps this button fast however many rows there are.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) | `mark_all_read` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.mark_all_read` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.mark_all_read` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.commit` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_activity_pages_and_filters` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 14) | `api`, `flat` | 12, 34 | newest first, 30 per page, filter by person or kind of change |
| `test_activity_cannot_be_changed` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 27) | `api`, `flat` | 12, 2 | append-only: there is no route to edit or delete a history line |
| `test_notifications_read_and_unread` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 33) | `api`, `flat` | 12, 8 | the bell's count, one read, all read; someone else's notification is 404 |
| `test_old_notifications_are_cleaned_up` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 56) | `api`, `flat` | 12, 2 | the scheduled job deletes notifications older than 90 days (2 invites, 2 joins, 2 expenses = 6) |
| `test_monthly_report` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 66) | `api`, `flat` | 12, 6 | totals by category with budget use, and by person: paid, share, difference |
| `test_edit_history_has_old_and_new_values` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 77) | `api`, `flat` | 12, 3 | the activity line for an edit lists what changed |

**A test followed step by step: `test_old_notifications_are_cleaned_up`**

The test proves the cleanup rule: notifications older than 90 days are removed, and those of 89 days are not. It makes the notifications "old" by editing the database directly, and runs the scheduler job by hand.

**The code:** from [`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), lines 56 to 63:

```text
56  def test_old_notifications_are_cleaned_up(api, flat):
57      """ the scheduled job deletes notifications older than 90 days (2 invites, 2 joins, 2 expenses = 6) """
58      add_expense(api, flat, "ravi", 3000, "ravi", EVERYONE)
59      asyncio.run(_age_notifications(89))
60      assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 0
61      asyncio.run(_age_notifications(91))
62      assert api.client.portal.call(run_jobs_once, date(2027, 1, 15))["notifications_removed"] == 6
63      assert api.get("priya", "/notifications").json() == {"items": [], "unread": 0}
```

**What each part does:**

- Line 56: the test asks for `api` and `flat`. After the fixture, the wallet already has 6 notifications: two invites, two joins and, once the test adds one, two for the expense (the docstring counts them).
- Line 58: one expense, which notifies the two other people.
- Line 59: `_age_notifications(89)` (defined at line 48) opens its own database connection and sets `created_at` of **every** notification to 89 days ago. `asyncio.run` is used because the test function itself is not async.
- Line 60: `run_jobs_once(date(2027, 1, 15))` runs inside the test client's event loop (`portal.call`). The result's `notifications_removed` must be `0`: 89 days is inside the 90-day window.
- Line 61: the same with 91 days.
- Line 62: the second run must report `notifications_removed == 6`: the "cleanup" part of chain 22 ("The scheduled run on the due date", in [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler)).
- Line 63: Priya's bell is empty: `{"items": [], "unread": 0}`.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_history.py::test_old_notifications_are_cleaned_up (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 2 by the test itself; websocket connections are not in this list):

```text
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /wallets -> 201
setup  POST /wallets/1/invites -> 201
setup  POST /invites/1/accept -> 204
setup  POST /wallets/1/invites -> 201
setup  POST /invites/2/accept -> 204
setup  GET /wallets/1/categories -> 200
test   POST /wallets/1/expenses -> 201
test   GET /notifications -> 200
```

**What to notice:**

- The cutoff of the real job is computed from the real clock (`datetime.now(UTC) - 90 days`), so the test cannot move "today": it moves the **age of the rows** instead. That is a common trick for testing time without waiting for it.

### Connecting back

Doc 3 explains [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) and [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) line by line. The screens are button 47 ("Opening the Activity tab", in [section 17](04%20frontend%20to%20backend_6.md#17-screen-12-activity)), button 49 ("Opening Notifications (the bell)", in [section 18](04%20frontend%20to%20backend_6.md#18-screen-13-notifications)), button 50 ("Clicking one notification", in [section 18](04%20frontend%20to%20backend_6.md#18-screen-13-notifications)) and button 51 ("Mark all as read button", in [section 18](04%20frontend%20to%20backend_6.md#18-screen-13-notifications)) in doc 4. The cleanup job is the second half of the scheduler chains in [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler).

---

## 9. The tests, fixture by fixture

### Simple version

A test is a small function that does what a user would do, through the real API, and then checks the answer. Before each test, pytest builds the things the test asked for (called fixtures), in the right order, and after the test it takes them down again.

### Real-life example

A cooking class where every student gets a clean kitchen. Before each lesson the assistant wipes the counters (empties the database), sets the date on the wall clock to the same day for everybody (the pinned date), and puts out the pots the lesson needs (the fixtures). After the lesson everything is cleared away.

### Real-world use case

Tests that start from a clean state and a known date give the same answer every time, on any machine, and a failure points at the code, not at leftovers of another test. The call chains of this doc are what the tests run through; the tests are the proof that the chains do what this doc says.

### Technical deep dive

The 54 tests make **real HTTP requests** to the real app through FastAPI's `TestClient`, against a real PostgreSQL database that was built with the real Alembic migration. Almost nothing in the app is replaced. Four things differ from a normal run: the settings point at a separate `shared_wallet_test` database, password hashing uses its cheapest setting so the suite stays fast, the scheduler loop is switched off (the tests call the job themselves), and the date is pinned (`get_today` returns 15 January 2027). That is why a test is also a call chain: each `api.post(...)` runs a chain of this doc from the front door to the COMMIT.

**What happens when you run `pytest`.** pytest reads `pytest.ini` first, then collects the tests of the `tests` folder and runs them one at a time. For each test it looks at the **parameter names** of the test function (`api`, `flat`) and finds a fixture of the same name in `conftest.py`. A fixture that needs another fixture names it as a parameter too, so pytest builds them in dependency order: `database` (once for the whole run), then `client`, then `api`, then `flat`, and takes them down in the opposite order after the test. The printouts of `pytest -v --setup-show` in this section are real: they were recorded from this suite and show the order for the exact tests that are discussed.

![Fixtures built in order before a test: database once, then client, api and flat for each test, and torn down in reverse order](../diagrams/wallet_chain_tests.png)

**How to read this diagram:** Read from the left. `database` is built once for the whole run (session scope): it applies the migration. For every single test, `client` empties all tables and pins the date, `api` wraps the client in a helper, and `flat` (only for tests that ask for it) registers three people, creates the wallet and makes the two invitations. The test body runs last; afterwards the fixtures are torn down in the opposite order, which for `client` means removing the date pin.

**30. The settings of the test run**

**The code:** from [`backend/pytest.ini`](03%20code%20walkthrough_9.md#74-backendpytestini-pytests-settings), lines 1 to 5:

```text
1  # plain "pytest" finds the app package and the tests folder (fastapi doc 10 section 2)
2  [pytest]
3  pythonpath = .
4  testpaths = tests
5  addopts = -q
```

**What each part does:**

- Line 2: `[pytest]` starts the settings section.
- Line 3: `pythonpath = .` puts the `backend` folder on Python's search path, so `from app...` and `from tests.conftest import ...` work.
- Line 4: `testpaths = tests` makes plain `pytest` look only in the `tests` folder.
- Line 5: `addopts = -q` (quiet) is added to every run, which is why the output of a normal run is a few lines of dots and a summary.

**31. The fixture that builds the database (once per run)**

**The code:** from [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), lines 22 to 39:

```text
22  # every test runs as if today were 15 january 2027, so dates and months never depend on the real clock
23  TODAY = date(2027, 1, 15)
24  TABLES = ("activity, budget_alerts, budgets, expense_shares, expenses, import_jobs, invites, memberships, "
25            "notifications, recurring_bills, settlements, categories, wallets, users")
26  
27  
28  @pytest.fixture(scope="session", autouse=True)
29  def database():
30      """ once per run: builds the test database with the real migration, so the migration is tested too """
31      command.upgrade(Config("alembic.ini"), "head")
32  
33  
34  async def _truncate() -> None:
35      """ empties every table and restarts ids at 1 """
36      engine = create_async_engine(settings.database_url)
37      async with engine.begin() as conn:
38          await conn.execute(text(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE"))
39      await engine.dispose()
```

**What each part does:**

- Line 23: `TODAY` is the pinned date, 15 January 2027. Every test behaves as if that were the day.
- Lines 24 and 25: the names of all tables, in an order that suits `TRUNCATE`.
- Line 28: `scope="session", autouse=True`: this fixture runs **once**, before the first test, and every test depends on it without asking (`autouse`). That is the `SETUP S database` line of the printout.
- Line 31: `command.upgrade(Config("alembic.ini"), "head")` runs the **real migration**, so the migration itself is tested.
- Lines 34 to 39: `_truncate` connects with its own engine and runs `TRUNCATE ... RESTART IDENTITY CASCADE`: every table is emptied and the ids start at 1 again. `asyncio.run` is used by the `client` fixture to call it, since fixtures are normal functions.

**What to notice:**

- The three `os.environ[...]` lines at the top of the file (not shown here) must run before `app.config` is imported, because the settings are read once at import: they select the `shared_wallet_test` database, switch the testing mode on (cheap password hashing) and switch the scheduler loop off.

**32. The fixture that gives each test a clean app (per test)**

**The code:** from [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), lines 42 to 50:

```text
42  @pytest.fixture
43  def client():
44      """ a fresh, empty database and a test client with "today" pinned """
45      asyncio.run(_truncate())
46      app.dependency_overrides[get_today] = lambda: TODAY
47      with TestClient(app) as test_client:
48          yield test_client
49      # without this, an override from one test leaks into the next (fastapi doc 10 section 7)
50      app.dependency_overrides.clear()
```

**What each part does:**

- Line 43: a plain `@pytest.fixture` has **function scope**: it is built again for every test (the `F` in the printout).
- Line 45: the tables are emptied before the test, so no test can see the leftovers of another.
- Line 46: the **dependency override**: whenever the app asks for `get_today`, it gets `TODAY` instead of the real date.
- Lines 47 and 48: `with TestClient(app) as test_client: yield test_client`. The `with` starts the app (its start-up code runs) and `yield` hands the client to the test; what comes after the `yield` runs when the test is over.
- Line 50: the override is removed. Without this line the pinned date would leak into the tests of other files.

**What to notice:**

- Because the tables are emptied **before** each test rather than after, a test that crashes cannot leave the next one in a mess.

**33. The helper that makes a test read like a story**

**The code:** from [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), lines 53 to 95:

```text
53  class Api:
54      """ makes tests read like steps: api.post("ravi", "/wallets", json={...}) sends as ravi """
55  
56      def __init__(self, client: TestClient):
57          self.client = client
58          self.tokens: dict[str, str] = {}
59          self.ids: dict[str, int] = {}
60  
61      def register(self, username: str, password: str = "secret123") -> int:
62          """ registers and logs in; remembers the token and id under the username """
63          response = self.client.post("/auth/register", json={"username": username, "display_name": username.title(),
64                                                               "email": f"{username}@example.com", "password": password})
65          assert response.status_code == 201, response.text
66          self.ids[username] = response.json()["id"]
67          token = self.client.post("/auth/token", data={"username": username, "password": password}).json()["access_token"]
68          self.tokens[username] = token
69          return self.ids[username]
70  
71      def call(self, method: str, user: str | None, url: str, **kwargs):
72          """ one request, with the user's bearer token if a user is given """
73          headers = {"Authorization": f"Bearer {self.tokens[user]}"} if user else {}
74          return self.client.request(method, url, headers=headers, **kwargs)
75  
76      def get(self, user, url, **kw):
77          return self.call("GET", user, url, **kw)
78  
79      def post(self, user, url, **kw):
80          return self.call("POST", user, url, **kw)
81  
82      def put(self, user, url, **kw):
83          return self.call("PUT", user, url, **kw)
84  
85      def patch(self, user, url, **kw):
86          return self.call("PATCH", user, url, **kw)
87  
88      def delete(self, user, url, **kw):
89          return self.call("DELETE", user, url, **kw)
90  
91  
92  @pytest.fixture
93  def api(client) -> Api:
94      """ the helper above, on a fresh database """
95      return Api(client)
```

**What each part does:**

- Lines 56 to 59: `Api` remembers the client and two dictionaries: `tokens` (username to token) and `ids` (username to user id).
- Lines 61 to 69: `register` makes the two requests of the login topic (chain 1 ("Registering an account", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt)) and chain 2 ("Logging in", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt))) and stores the token and the id. `assert response.status_code == 201` makes a failed registration stop the test immediately with the server's message.
- Lines 71 to 74: `call` sends one request, with the user's bearer token as the `Authorization` header when a name is given. `None` as the user sends it without a token.
- Lines 76 to 89: `get`, `post`, `put`, `patch` and `delete` are one-line shortcuts, so a test can say `api.post("ravi", "/wallets", json={...})`.
- Lines 92 to 95: the `api` fixture, which depends on `client` (its parameter) and builds one `Api` per test.

**34. The shared starting point of 46 of the 54 tests**

**The code:** from [`backend/tests/conftest.py`](03%20code%20walkthrough_10.md#80-backendtestsconftestpy-the-shared-setup-the-test-database-the-test-client-and-the-helper-functions), lines 98 to 125:

```text
 98  def join(api: Api, wallet_id: int, username: str, role: str = "member") -> None:
 99      """ the owner (ravi) invites someone and they accept """
100      invite = api.post("ravi", f"/wallets/{wallet_id}/invites", json={"username": username, "role": role})
101      assert invite.status_code == 201, invite.text
102      assert api.post(username, f"/invites/{invite.json()['id']}/accept").status_code == 204
103  
104  
105  @pytest.fixture
106  def flat(api) -> SimpleNamespace:
107      """ the doc 1 example: ravi owns "Flat 302", priya and arjun are members """
108      for name in ("ravi", "priya", "arjun"):
109          api.register(name)
110      wallet_id = api.post("ravi", "/wallets", json={"name": "Flat 302"}).json()["id"]
111      join(api, wallet_id, "priya")
112      join(api, wallet_id, "arjun")
113      categories = {c["name"]: c["id"] for c in api.get("ravi", f"/wallets/{wallet_id}/categories").json()}
114      return SimpleNamespace(id=wallet_id, url=f"/wallets/{wallet_id}", cat=categories, ids=api.ids)
115  
116  
117  def add_expense(api: Api, flat, user: str, amount: int, paid_by: str, people: list[str], split_type: str = "equal",
118                  values: list[int] | None = None, category: str = "Groceries", day: date = TODAY, description: str = "Groceries"):
119      """ posts an expense; amounts are paise, people are usernames """
120      values = values or [0] * len(people)
121      return api.post(user, f"{flat.url}/expenses", json={
122          "description": description, "amount_paise": amount, "expense_date": day.isoformat(),
123          "category_id": flat.cat[category], "paid_by_id": flat.ids[paid_by], "split_type": split_type,
124          "shares": [{"user_id": flat.ids[p], "value": v} for p, v in zip(people, values)],
125      })
```

**What each part does:**

- Lines 98 to 102: `join` is a helper: the owner invites someone and the person accepts (two requests, and the invite must answer `201`, the accept `204`).
- Lines 105 to 114: the `flat` fixture. It registers ravi, priya and arjun (6 requests: a register and a login each), creates the wallet "Flat 302" as ravi (1 request), makes priya and arjun join (4 requests) and reads the categories (1 request). That is the **12 requests** counted in the test tables. It returns a small object with the wallet's id and address, the category ids by name and the user ids.
- Lines 117 to 125: `add_expense` posts an expense (amounts in paise, people by username) so a test can add one in a single line.

**What to notice:**

- `flat` depends on `api`, which depends on `client`: asking for `flat` is asking for all three, in that order (the printout shows it).
- The numbers of the requests in the **HTTP requests** column of the tables below include these 12 for every test that uses `flat`.

**A test followed step by step: `test_alerts_fire_once_at_80_and_once_at_100`**

This test uses the whole fixture chain (`api` and `flat`) and four of the chains of this doc. It is a good test to follow, because its asserts are about **what did not happen** as much as what did.

**The code:** from [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), lines 17 to 33:

```text
17  def test_alerts_fire_once_at_80_and_once_at_100(api, flat):
18      """ ₹1,000 limit: ₹850 crosses 80%, ₹1,050 crosses 100%, more spending sends nothing new """
19      assert api.put("priya", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000}).status_code == 403
20      api.put("ravi", f"{flat.url}/budgets/{flat.cat['Groceries']}", json={"limit_paise": 100000})
21      add_expense(api, flat, "ravi", 50000, "ravi", EVERYONE)
22      assert alerts(api, "priya") == []
23      add_expense(api, flat, "priya", 35000, "priya", EVERYONE)
24      add_expense(api, flat, "arjun", 1000, "arjun", EVERYONE)
25      add_expense(api, flat, "arjun", 19000, "arjun", EVERYONE)
26      add_expense(api, flat, "arjun", 5000, "arjun", EVERYONE)
27      assert alerts(api, "priya") == [
28          "Groceries has passed 80% of its 2027-01 budget: ₹850.00 of ₹1,000.00",
29          "Groceries has reached its 2027-01 budget: ₹1,050.00 of ₹1,000.00",
30      ]
31      status = api.get("arjun", f"{flat.url}/budgets").json()
32      assert status == {"month": "2027-01", "items": [{"category_id": flat.cat["Groceries"], "category_name": "Groceries",
33                                                       "limit_paise": 100000, "spent_paise": 110000, "percent": 110}]}
```

**What each part does:**

- Line 19: Priya, a member, tries to set a budget: the answer must be `403` (only the owner sets budgets, chain 14 ("Setting a budget", in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages))).
- Line 20: Ravi sets a limit of 100000 paise (1,000 rupees) for Groceries.
- Lines 21 and 22: Ravi adds an expense of 500 rupees (50 per cent); Priya's alert list (`alerts` is a helper at line 11 that reads her notifications of kind `budget_alert`) must still be empty.
- Lines 23 to 26: four more expenses add 350, 10, 190 and 50 rupees. After the first of them the total is 850 rupees: 85 per cent, past 80. After the third it is 1,050: past 100. The fourth is 1,100 and sends nothing new (chain 15 ("The alert check inside "add an expense"", in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages))).
- Lines 27 to 30: Priya must have **exactly two** alerts, in this order: "passed 80% of ... ₹850.00 of ₹1,000.00" and "has reached ... ₹1,050.00 of ₹1,000.00". Exactly two means that the 80 per cent alert did not fire again for the later expenses.
- Lines 31 to 33: the budgets screen shows 110000 spent and `percent` 110.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_budgets_and_live.py::test_alerts_fire_once_at_80_and_once_at_100 (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 10 by the test itself; websocket connections are not in this list):

```text
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /auth/register -> 201
setup  POST /auth/token -> 200
setup  POST /wallets -> 201
setup  POST /wallets/1/invites -> 201
setup  POST /invites/1/accept -> 204
setup  POST /wallets/1/invites -> 201
setup  POST /invites/2/accept -> 204
setup  GET /wallets/1/categories -> 200
test   PUT /wallets/1/budgets/2 -> 403
test   PUT /wallets/1/budgets/2 -> 200
test   POST /wallets/1/expenses -> 201
test   GET /notifications -> 200
test   POST /wallets/1/expenses -> 201
test   POST /wallets/1/expenses -> 201
test   POST /wallets/1/expenses -> 201
test   POST /wallets/1/expenses -> 201
test   GET /notifications -> 200
test   GET /wallets/1/budgets -> 200
```

**What to notice:**

- The fixture chain shown above is the same as for every other test that asks for `flat`: `client`, `api`, `flat`. The `database` fixture was built once, at the first test of the whole run, so it does not appear here.
- The request list above shows where the 22 requests come from: 12 by the fixtures and 10 by the test body; the two reads of the bell (`GET /notifications`) are the `alerts(...)` helper.

**All 54 tests, file by file** (the first number is how many tests the file holds, then the fixtures its tests ask for, then the range of HTTP requests one test of the file makes, the fixtures' requests included):

| File | Tests | Fixtures asked for | HTTP requests per test (lowest to highest) |
|---|---|---|---|
| [`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile) | 7 | `api` | 1 to 6 |
| [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets) | 6 | `api`, `flat` | 14 to 22 |
| [`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up) | 12 | `api`, `flat` | 13 to 44 |
| [`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report) | 5 | `api`, `flat` | 14 to 46 |
| [`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel) | 5 | `api`, `flat` | 13 to 18 |
| [`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job) | 8 | `api`, `flat` | 13 to 17 |
| [`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories) | 11 | `api`, `flat` | 4 to 23 |

Together: 54 tests in 7 files.

**test_auth.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_register_login_and_me` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 8) | `api` | 0, 3 | an account can log in and see itself; the hash never leaves the server |
| `test_username_and_email_are_unique_ignoring_case` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 16) | `api` | 0, 4 | "RAVI" is the same username as "ravi" |
| `test_wrong_password_and_unknown_user_look_the_same` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 26) | `api` | 0, 4 | the answer doesn't reveal which usernames exist |
| `test_register_rules` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 35) | `api` | 0, 1 | username letters/digits/_ 3-30, a real email, password 8+ |
| `test_expired_token_is_refused` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 43) | `api` | 0, 3 | a token past its exp gets 401 "Token has expired" |
| `test_no_token` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 53) | `api` | 0, 1 | no Authorization header at all |
| `test_profile_and_password` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 62) | `api` | 0, 6 | display name changes; the password changes only with the right old one |

**test_budgets_and_live.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_alerts_fire_once_at_80_and_once_at_100` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 17) | `api`, `flat` | 12, 10 | ₹1,000 limit: ₹850 crosses 80%, ₹1,050 crosses 100%, more spending sends nothing new |
| `test_a_new_month_can_alert_again` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 36) | `api`, `flat` | 12, 4 | the once-only rule is per category per month |
| `test_dashboard` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 47) | `api`, `flat` | 12, 9 | my balance, this month's budget bars, the five newest expenses |
| `test_live_messages_reach_people_with_the_wallet_open` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 57) | `api`, `flat` | 12, 2 | after the commit, everyone on the wallet's socket hears about the expense and the alert |
| `test_sockets_need_a_good_token_and_membership` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 69) | `api`, `flat` | 12, 2 | a bad token or a stranger is turned away with code 1008 |
| `test_viewers_can_listen` ([`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets), line 79) | `api`, `flat` | 12, 5 | viewers can't change anything, but they see changes live |

**test_expenses.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_equal_split_leftover_goes_to_payer` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 13) | `api`, `flat` | 12, 1 | ₹100 / 3 paid by Ravi: Ravi ₹33.34, the others ₹33.33 (doc 1 section 8) |
| `test_leftover_goes_to_first_person_when_payer_not_in_split` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 20) | `api`, `flat` | 12, 1 | Ravi pays for Priya and Arjun only |
| `test_exact_split_must_add_up` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 25) | `api`, `flat` | 12, 2 | exact amounts must equal the total to the paisa |
| `test_percent_split` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 34) | `api`, `flat` | 12, 2 | percentages are basis points (1% = 100) and must add up to 100% |
| `test_field_rules` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 41) | `api`, `flat` | 12, 4 | no future dates, amount above zero and at most ₹10,00,000 |
| `test_who_can_edit` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 57) | `api`, `flat` | 12, 5 | members edit only what they added; the owner edits anything |
| `test_two_people_saving_the_same_version` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 68) | `api`, `flat` | 12, 3 | the second save with the old version number is refused |
| `test_edit_history_has_old_and_new_values` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 77) | `api`, `flat` | 12, 3 | the activity line for an edit lists what changed |
| `test_delete_is_soft` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 89) | `api`, `flat` | 12, 9 | a deleted expense stops counting but stays findable and in the history |
| `test_filters_and_pages` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 102) | `api`, `flat` | 12, 32 | 20 per page, newest first, and every filter |
| `test_balances_add_up_to_zero_and_suggestions_clear_them` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 121) | `api`, `flat` | 12, 7 | doc 1 section 9's example (arjun plays ani): ₹3,000 electricity paid by ravi, ₹1,200 groceries paid by priya |
| `test_settle_up_rules` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 136) | `api`, `flat` | 12, 6 | members only record payments they're in; the owner records any; two different people |

**test_history.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_activity_pages_and_filters` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 14) | `api`, `flat` | 12, 34 | newest first, 30 per page, filter by person or kind of change |
| `test_activity_cannot_be_changed` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 27) | `api`, `flat` | 12, 2 | append-only: there is no route to edit or delete a history line |
| `test_notifications_read_and_unread` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 33) | `api`, `flat` | 12, 8 | the bell's count, one read, all read; someone else's notification is 404 |
| `test_old_notifications_are_cleaned_up` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 56) | `api`, `flat` | 12, 2 | the scheduled job deletes notifications older than 90 days (2 invites, 2 joins, 2 expenses = 6) |
| `test_monthly_report` ([`backend/tests/test_history.py`](03%20code%20walkthrough_10.md#85-backendteststest_historypy-tests-for-the-activity-history-notifications-the-clean-up-job-and-the-monthly-report), line 66) | `api`, `flat` | 12, 6 | totals by category with budget use, and by person: paid, share, difference |

**test_imports.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_csv_import_adds_good_rows_and_explains_the_rest` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 23) | `api`, `flat` | 12, 4 | 8 rows: 3 added, 5 skipped with reasons; each added row is paid by the uploader and split equally |
| `test_the_same_file_twice_adds_nothing` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 46) | `api`, `flat` | 12, 4 | every good row is now a duplicate |
| `test_excel_import` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 55) | `api`, `flat` | 12, 3 | real excel dates and numbers work too |
| `test_file_checks` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 71) | `api`, `flat` | 12, 6 | type, size and columns; viewers can't import |
| `test_progress_is_sent_live` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 82) | `api`, `flat` | 12, 1 | the uploader's screen hears progress and the finish |

**test_recurring.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_only_the_owner_adds_bills_and_day_rules` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 29) | `api`, `flat` | 12, 5 | owner only; monthly day 1-28, weekly 0-6; no start date in the past |
| `test_added_once_on_the_due_date_even_if_the_job_runs_twice` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 39) | `api`, `flat` | 12, 3 | "never twice": the second run that day finds nothing due |
| `test_catch_up_after_the_server_was_off` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 50) | `api`, `flat` | 12, 3 | three missed months are added at the next run |
| `test_weekly_bill` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 58) | `api`, `flat` | 12, 1 | 15 jan 2027 is a friday (day 4), so it's due today and then every 7 days |
| `test_payer_no_longer_a_member_pauses_the_bill` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 65) | `api`, `flat` | 12, 5 | the bill is paused and the owner is told; it can't resume until fixed |
| `test_pause_resume_and_stop` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 78) | `api`, `flat` | 12, 5 | resuming skips the dates missed while paused; a stopped bill can't change |
| `test_edit_applies_from_the_next_due_date` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 92) | `api`, `flat` | 12, 4 | already-added expenses keep the old amount |
| `test_recurring_expenses_count_towards_budgets` ([`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), line 106) | `api`, `flat` | 12, 4 | a bill can trigger a budget alert like any expense |

**test_wallets.py**

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_new_wallet_has_owner_and_default_categories` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 4) | `api` | 0, 4 | the creator is the owner; eight categories are ready |
| `test_my_wallets_cards_show_role_balance_and_count` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 14) | `api`, `flat` | 12, 2 | each card: role, my balance there, how many people |
| `test_strangers_get_404_not_403` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 21) | `api`, `flat` | 12, 6 | someone outside the wallet can't even learn it exists |
| `test_invite_rules` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 30) | `api`, `flat` | 12, 9 | username must exist, not be in the wallet, and have no pending invite; only the owner invites |
| `test_decline_and_cancel` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 44) | `api`, `flat` | 12, 11 | declining closes the invite; the owner can cancel one |
| `test_member_becomes_viewer_only_at_zero_balance` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 57) | `api`, `flat` | 12, 5 | viewers can't owe, so a member with a balance can't become one |
| `test_viewer_gets_403_and_cant_be_in_a_split` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 70) | `api`, `flat` | 12, 7 | the backend checks roles even if the screen hides the button |
| `test_remove_and_leave_need_zero_balance` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 84) | `api`, `flat` | 12, 8 | "settle up first"; the owner can neither be removed nor leave |
| `test_hand_over_ownership` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 96) | `api`, `flat` | 12, 8 | only to a member; the old owner becomes a member and can then leave |
| `test_archived_wallet_is_read_only` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 107) | `api`, `flat` | 12, 6 | every change is refused until the owner reopens it |
| `test_categories` ([`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories), line 119) | `api`, `flat` | 12, 7 | owner adds (unique, ignoring case), renames and hides; a hidden one can't be picked for new expenses |

### Connecting back

Doc 3 explains every test file; the table below links each one. Doc 10 section 7 of the FastAPI series explains dependency overrides, which is what the `get_today` override is. The chains the tests run through are all in the topics above ([section 2](05%20call%20chains_1.md#2-login-and-the-jwt) to [section 8](05%20call%20chains_4.md#8-the-audit-trail-and-the-notifications)).

---

## 10. Which file is in which chain

### Simple version

A table with one row per source file and one column per topic. A number in a cell means "this file has a function in that chain".

### Real-life example

The index at the back of a book, turned around: instead of "topic, page numbers" it says "page, topics". If you are about to change a page, you can see at once which subjects it touches.

### Real-world use case

Before changing a file, look up its row: the cells name the chains that run through it, so you know which flows to re-test and which tests to run. After a bug report, look up the topic: the chains show which files to read first.

### Technical deep dive

The table is generated from the same recorded chains as the sections above. A file is listed under a topic when **a function of that file appears in a chain** of that topic, and the number is the chain's number. A file that is **missing** from the table is not named in any of the recorded chains. Those are `main.py`, `config.py` and `database.py` (start-up and settings), the `models` and most `schemas` (used by every chain, but never a function that is called), and the routes, services and repositories of wallets, members, invites and categories: the chains of those screens are in doc 4 ([section 8](04%20frontend%20to%20backend_2.md#8-screen-3-my-wallets) and [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings)).

**How to use it.** (1) Changing `domain/splits.py`: its row lists the add-expense chain, the recurring chains and the import chain; run `test_expenses.py`, `test_recurring.py` and `test_imports.py`. (2) Changing `core/realtime.py`: its row lists every chain that sends a message; run `test_budgets_and_live.py`. (3) A bug in "the balance is wrong after an edit": read the chain of the edit (chain 8 ("Editing an expense", in [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense))) and then the balance chain (chain 11 ("Reading the balances", in [section 4](05%20call%20chains_2.md#4-balances-and-settling-up))).

Each cell lists the numbers of the chains of that topic in which the file appears; an empty cell means the file is not part of any recorded chain of that topic. The files are in the order of their folders.

| File | Login and the JWT | Adding, splitting, editing and deleting an expense | Balances and settling up | Budget alerts and the live messages | Importing a statement in the background | Recurring bills and the scheduler | The audit trail and the notifications |
|---|---|---|---|---|---|---|---|
| [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) | 1, 2, 3, 4 |  |  |  |  |  |  |
| [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) | 6 |  | 11, 12, 13 |  |  |  |  |
| [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes) |  |  |  | 14 |  |  |  |
| [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) |  | 7, 8, 9, 10 |  |  |  |  |  |
| [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) |  |  |  |  |  |  | 26, 27, 28, 29 |
| [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) |  |  |  |  | 19, 20 |  |  |
| [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes) |  |  |  |  |  | 21 |  |
| [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) |  |  |  | 17, 18 |  |  |  |
| [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) | 3, 5, 6 |  |  | 17 |  |  |  |
| [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) | 4, 5 | 9 |  |  |  |  |  |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |  | 7, 8, 10 | 12, 13 | 14, 15, 17, 18 | 20 | 21, 22, 24 |  |
| [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) |  |  |  |  |  | 22, 23, 24 |  |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | 1, 2, 3, 4, 5, 6 |  |  | 17, 18 |  |  |  |
| [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) |  |  | 11 |  |  |  |  |
| [`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown) |  |  |  |  | 20 |  |  |
| [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) |  |  |  |  |  | 21, 22, 24 |  |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) |  | 7, 8 |  |  | 20 | 21, 22, 24 |  |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) |  | 7, 8 |  | 14, 15, 16 | 20 | 22, 24 |  |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) |  | 7, 8 |  | 14, 15, 16 | 20 | 21, 22 |  |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |  | 7, 8, 9, 10 | 11, 12, 13 | 14, 15, 16 | 20 | 22, 24 |  |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |  |  |  |  | 19, 20 | 22, 23, 24 | 26, 27, 28, 29 |
| [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |  |  |  |  |  | 21, 22, 23, 24 |  |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | 1, 2, 4 | 7, 8 | 11, 12, 13 |  | 20 | 21, 22, 24 |  |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |  | 7, 8 | 11, 12 | 15, 16 | 20 | 21, 22, 24 |  |
| [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills) |  |  |  |  |  | 21 |  |
| [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) | 1, 2, 4 |  |  |  |  |  |  |
| [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) |  |  | 11, 12, 13 |  |  |  |  |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | 1 | 7, 8, 9, 10 | 11, 12, 13 | 14, 15, 16 | 20 | 21, 22, 23, 24 | 28, 29 |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |  | 7, 8 |  | 14, 15, 16 | 20 | 22, 24 |  |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |  | 7, 8, 9, 10 |  |  |  | 21, 22, 24 |  |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |  |  |  |  |  | 22, 23, 24 | 26, 27, 28, 29 |
| [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |  |  |  |  | 19, 20 |  |  |
| [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |  |  |  |  |  | 21, 22, 23, 24 |  |

### Connecting back

Doc 3 is the place for every file's code line by line, doc 4 follows every button and doc 5 followed every topic; together they are the three indexes of the same app: by place, by action and by subject.

---
