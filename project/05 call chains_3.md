# Shared Wallet, doc 5 of 5: the whole backend as call chains, by topic (part 3 of 4)

This is part 3 of doc 5. Doc 3 explained every file line by line, and doc 4 followed every button from the screen to the database. This doc takes the **third view**: it groups the code by **topic** (log in, add an expense, settle up, budget alerts, import, recurring bills, the audit trail, the tests) and shows, for each topic, the chain of functions that runs, in order, with the files they live in. Every chain was recorded from the real running app (not drawn from memory), and the pieces that doc 3 and doc 4 already explain are linked instead of repeated.

**All the parts of doc 5:**

- [part 1 (`05 call chains_1.md`): how to read the chains, login and the JWT, adding and splitting an expense](05%20call%20chains_1.md)
- [part 2 (`05 call chains_2.md`): balances and settle-up, budget alerts over the websocket](05%20call%20chains_2.md)
- **part 3 (`05 call chains_3.md`): importing a statement in the background, recurring bills and the scheduler** (this part)
- [part 4 (`05 call chains_4.md`): the audit trail, the tests, and the map of which file is in which chain](05%20call%20chains_4.md)

**Common questions about this doc, and where each one is answered:**

- How does importing a statement in the background work, call by call? → [Importing a statement in the background](#6-importing-a-statement-in-the-background)
- What is the call chain of "Listing the imports"? → [Importing a statement in the background](#6-importing-a-statement-in-the-background)
- What is the call chain of "Uploading a statement"? → [Importing a statement in the background](#6-importing-a-statement-in-the-background)
- Which tests cover "importing a statement in the background", which fixtures do they use and what do they check? → [Importing a statement in the background](#6-importing-a-statement-in-the-background)
- How does recurring bills and the scheduler work, call by call? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)
- What is the call chain of "Creating a recurring bill"? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)
- What is the call chain of "The scheduled run on the due date"? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)
- What is the call chain of "Running the job again the same day"? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)
- What is the call chain of "Catching up after the server was off"? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)
- Which tests cover "recurring bills and the scheduler", which fixtures do they use and what do they check? → [Recurring bills and the scheduler](#7-recurring-bills-and-the-scheduler)

---

## 6. Importing a statement in the background

### Simple version

A person uploads a file of bank transactions. The server answers at once with "received", and then, **after** the answer has been sent, reads the file row by row and turns each good row into an expense, noting why it skipped the others. The page shows progress while this happens.

### Real-life example

Handing a pile of receipts to an accountant at the counter. She gives you a ticket immediately ("received, number 1") and you go home; she sorts the pile afterwards, and you can ask later how it went: "3 entered, 2 set aside, and here is why".

### Real-world use case

Reading and checking a thousand rows can take longer than anybody wants to look at a frozen page. Answering first and working afterwards is how every upload, export and report feature of a web app stays responsive.

### Technical deep dive

Two chains follow: the **upload** (one request that checks the file, saves it and answers with status 202, and the background task that runs after the answer in its own session), and the small request that lists past imports. In the upload chain, the first eleven lines belong to the request and everything from `run_import` onwards belongs to the background task, which is why the chain contains two separate COMMITs.

![The request answers 202 at once; after the response a background task reads the rows, sends progress and finishes with COMMIT and messages](../diagrams/wallet_chain_import.png)

**How to read this diagram:** Read the blue group first: the request checks the file, saves it as a job row, COMMITs, and the route answers `202 Accepted` with the status `pending`. The purple group runs **after** that answer, in a background task with its own database session: it reads the rows, and for each row either adds an expense or notes a problem (the dashed arrow is "next row"). Progress messages go out at once, while the final messages wait for the COMMIT, as everywhere else.

**19. Listing the imports**

Arjun opens the Import tab. The page asks for the list of earlier imports of the wallet.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
2  list_imports(access=WalletAccess(wallet=1, user=3, role=MEMBER), service=ImportS...)    [app/api/imports.py:21]
3    ImportService.for_wallet(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/imports.py:96]
4      ImportRepository.for_wallet(wallet_id=1)    [app/repositories/history.py:46]
5        SQL  SELECT import_jobs where wallet_id
6  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route function (`api/imports.py` line 21). | [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) |
| 3 to 4 | service | The service asks the repository. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 5 to 6 | database | One SELECT, newest first. The answer has the status, the counts and the list of problems of each job; it does **not** contain the file itself. |  |

**What to notice:**

- This request is also what the page repeats while a job is running, to find out whether it has finished.
- Nothing is written: the transaction ends with `ROLLBACK`.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) | `list_imports` |
| [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) | `ImportService.for_wallet` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `ImportRepository.for_wallet` |

**20. Uploading a statement**

Arjun uploads `statement.csv`: five rows, of which three are good ("Milk" 60, "Electricity bill" 1,500.50 dated 03/12/2026, and "Snacks" 80), one has an empty description and one is a refund of -50.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  upload_statement(file=<UploadFile>, access=WalletAccess(wallet=1, user=3, role=MEMBE...)    [app/api/imports.py:27]
 3    ImportService.start(access=WalletAccess(wallet=1, user=3, role=MEMBER), filename='state...)    [app/services/imports.py:100]
 4      require_money_role(access=WalletAccess(wallet=1, user=3, role=MEMBER), action='import ...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/base.py:22]
 6      ImportRepository.add(job=ImportJob())    [app/repositories/history.py:38]
 7      SQL  INSERT import_jobs
 8      BaseService.record(wallet_id=1, actor_id=3, action='import.started', entity_type='impo...)    [app/services/base.py:57]
 9      BaseService.commit()    [app/services/base.py:73]
10        SQL  INSERT activity
11        SQL  COMMIT
12  run_import(job_id=1, today=2027-01-15)    [app/services/imports.py:198]
13    ImportService.process(job_id=1, today=2027-01-15)    [app/services/imports.py:117]
14      ImportRepository.get(job_id=1)    [app/repositories/history.py:42]
15        SQL  BEGIN
16        SQL  SELECT import_jobs where id
17      ImportService._process(job=ImportJob(id=1), today=2027-01-15)    [app/services/imports.py:133]
18        read_rows(filename='statement.csv', content=<181 bytes>)    [app/services/imports.py:35]
19        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
20          SQL  UPDATE import_jobs set status, total_rows
21          SQL  SELECT memberships where wallet_id
22        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
23          SQL  SELECT memberships where wallet_id, role
24        CategoryRepository.for_wallet(wallet_id=1)    [app/repositories/categories.py:24]
25          SQL  SELECT categories where wallet_id
26        parse_date(value='2026-12-02')    [app/services/imports.py:62]
27        parse_amount(value='60')    [app/services/imports.py:76]
28          rupees_to_paise(text='60')    [app/domain/money.py:7]
29            -> 6000
30        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-02, amount_paise=6000, descriptio...)    [app/repositories/expenses.py:121]
31          SQL  SELECT expenses where wallet_id, deleted, expense_date, amount_paise, description
32        compute_shares(total_paise=6000, split_type=SplitType.EQUAL, people=[ShareInput(us...)    [app/domain/splits.py:27]
33          -> {1: 2000, 2: 2000, 3: 2000}
34        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
35        SQL  INSERT expenses
36        SQL  INSERT expense_shares
37        parse_date(value='03/12/2026')    [app/services/imports.py:62]
38        parse_amount(value='1,500.50')    [app/services/imports.py:76]
39          rupees_to_paise(text='1,500.50')    [app/domain/money.py:7]
40            -> 150050
41        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-03, amount_paise=150050, descript...)    [app/repositories/expenses.py:121]
42          SQL  SELECT expenses where wallet_id, deleted, expense_date, amount_paise, description
43        compute_shares(total_paise=150050, split_type=SplitType.EQUAL, people=[ShareInput(...)    [app/domain/splits.py:27]
44          -> {1: 50016, 2: 50016, 3: 50018}
45        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
46        SQL  INSERT expenses
47        SQL  INSERT expense_shares
48        parse_date(value='2026-12-04')    [app/services/imports.py:62]
49        parse_date(value='2026-12-05')    [app/services/imports.py:62]
50        parse_amount(value='-50')    [app/services/imports.py:76]
51          rupees_to_paise(text='-50')    [app/domain/money.py:7]
52            -> -5000
53          !! ValueError: amount is not a positive number
54        parse_date(value='2026-12-06')    [app/services/imports.py:62]
55        parse_amount(value='80')    [app/services/imports.py:76]
56          rupees_to_paise(text='80')    [app/domain/money.py:7]
57            -> 8000
58        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-06, amount_paise=8000, descriptio...)    [app/repositories/expenses.py:121]
59          SQL  SELECT expenses where wallet_id, deleted, expense_date, amount_paise, description
60        compute_shares(total_paise=8000, split_type=SplitType.EQUAL, people=[ShareInput(us...)    [app/domain/splits.py:27]
61          -> {1: 2666, 2: 2666, 3: 2668}
62        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
63        SQL  INSERT expenses
64        SQL  INSERT expense_shares
65        ConnectionManager.to_wallet(wallet_id=1, message={type: 'import_progress', import_id: 1, row: 5...)    [app/core/realtime.py:35]
66        UserRepository.names(user_ids={3})    [app/repositories/users.py:29]
67          SQL  UPDATE import_jobs set status, added, skipped, problems, finished_at WITH
68          SQL  SELECT users where id
69        BaseService.record(wallet_id=1, actor_id=3, action='import.finished', entity_type='imp...)    [app/services/base.py:57]
70        check_budget(service=ImportService, wallet_id=1, category_id=8, day=2026-12-01)    [app/services/budgets.py:28]
71          BudgetRepository.for_category(wallet_id=1, category_id=8)    [app/repositories/budgets.py:26]
72            SQL  INSERT activity
73            SQL  SELECT budgets where wallet_id, category_id
74        check_budget(service=ImportService, wallet_id=1, category_id=3, day=2026-12-01)    [app/services/budgets.py:28]
75          BudgetRepository.for_category(wallet_id=1, category_id=3)    [app/repositories/budgets.py:26]
76            SQL  SELECT budgets where wallet_id, category_id
77        check_budget(service=ImportService, wallet_id=1, category_id=2, day=2026-12-01)    [app/services/budgets.py:28]
78          BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
79            SQL  SELECT budgets where wallet_id, category_id
80          ExpenseRepository.spent_by_category(wallet_id=1, start=2026-12-01, end=2027-01-01)    [app/repositories/expenses.py:84]
81            SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
82          CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
83            SQL  SELECT categories where wallet_id, id
84        BaseService.notify(user_ids=[3], wallet_id=1, kind='import_done', message='Arjun impor...)    [app/services/base.py:63]
85        BaseService.broadcast(wallet_id=1, message={type: 'import_finished', import_id: 1, status...)    [app/services/base.py:69]
86        BaseService.commit()    [app/services/base.py:73]
87          SQL  INSERT notifications
88          SQL  COMMIT
89          ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'import_done', mess...)    [app/core/realtime.py:39]
90          ConnectionManager.to_wallet(wallet_id=1, message={type: 'import_finished', import_id: 1, status...)    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route reads the file (at most 1 MB plus one byte, so a too-big file is caught without reading all of it) and calls the service. | [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) |
| 3 | service | The service starts (`services/imports.py` line 100). Without calling any function it also checks that the name ends in `.csv` or `.xlsx`, that the file is not empty and that it is at most 1 MB. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 4 | service | Viewers may not import. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 | repository | The `ImportJob` row, **holding the whole file**, is added to the session. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 7 | database | `flush()` sends the INSERT, so the job has an id. |  |
| 8 | service | The history line `import.started` is queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 9 to 11 | service | The job is saved. The route now returns the job (status `pending`, `total_rows` 0) and FastAPI sends the response `202 Accepted`. **Everything after this line happens after the answer has been sent.** | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 12 | service | The background task registered by `background.add_task(run_import, job.id, today)`. It opens its **own** session, because the request's session is closed by now. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 13 | service | The processing function: one transaction for the whole job, so a crash adds nothing at all. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 14 to 16 | repository | The job is loaded again, now by the background session. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 17 | service | The row loop (`services/imports.py` line 133). | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 18 | service | The file is turned into a list of rows; empty rows are dropped. This is where the columns are checked and the row limit applies. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 19 to 21 | repository | The uploader must still be an owner or a member. The `UPDATE import_jobs set status, total_rows` before the next SELECT is the job going from `pending` to `running` (autoflush). | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 22 to 23 | repository | The people who share every imported expense equally: the owners and the members. | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) |
| 24 to 25 | repository | The visible categories, to match the file's `category` column by name (unknown names fall back to "Other"). | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) |
| 26 | service | For each row: the date is read (three formats are accepted, and a future date is refused). | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 27 to 29 | service | The amount is read: `rupees_to_paise` turns `"1,500.50"` into `150050`. | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) |
| 30 to 31 | repository | Is there already an expense with the same date, amount and description (ignoring case) in the wallet? Rows added earlier in the same file count too. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 32 to 33 | domain | The same pure split function as for a hand-typed expense, with the uploader as the payer (so the leftover paise go to Arjun). | [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) |
| 34 to 52 | repository | The expense and its shares are added. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 53 to 64 |  | A row that breaks a rule raises `ValueError`, which `_process` catches and writes into the list of problems with its reason and row number (here: "amount is not a positive number" for the refund). The loop goes on with the next row. |  |
| 65 | core | Progress: `{"type": "import_progress", "row": 5, "total": 5}` is sent **at once**, not after the COMMIT, because progress is not saved data. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |
| 66 to 68 | repository | The job is finished: the counts, the problems and the status `done` are written (the `UPDATE import_jobs` shown here, by autoflush) and the uploader's name is read for the summary. | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 69 | service | The history line `import.finished`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 70 to 83 | service | Once per category and month that the import touched, the budget alerts are checked ([section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages)). Three categories were touched; only Groceries had a budget. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 84 | service | A notification for the uploader: "Arjun imported statement.csv: 3 added, 2 skipped". | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 85 | service | The message `import_finished`, queued. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 86 to 88 | service | The expenses, shares, job update, history line and notification are written in **one** transaction. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 89 to 90 | core | After the COMMIT: the bell message, then the `import_finished` message to the wallet. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |

**What to notice:**

- A row is skipped, never half-added: each row is either all of its expense and shares, or a line in `problems`. The totals are `added = rows - problems`.
- If the file as a whole is unusable (missing columns, not readable, too many rows, the uploader no longer in the wallet) `_process` raises `BadFile`; `process` then **rolls back** everything, queues a notification and the `import_finished` message with `status: "failed"`, saves the failed job with the reason, and commits that instead.
- The first COMMIT (line 9 of the chain) belongs to the request and the second to the background task. The test client waits for background tasks before it returns the response of `POST`, which is why the tests can read the finished job right after uploading (see the test below); a real browser gets the `202` first and learns about the end through the live messages.
- Progress is sent every 10 rows and at the last row; a file of five rows sends one message.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) | `upload_statement` |
| [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) | `ImportService.start`, `run_import`, `ImportService.process`, `ImportService._process`, `read_rows`, `parse_date`, `parse_amount` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.commit`, `BaseService.notify`, `BaseService.broadcast` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `ImportRepository.add`, `ImportRepository.get` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles`, `WalletRepository.money_member_ids` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.for_wallet`, `CategoryRepository.get` |
| [`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown) | `rupees_to_paise` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.is_duplicate`, `ExpenseRepository.add`, `ExpenseRepository.spent_by_category` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet`, `ConnectionManager.to_user` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_csv_import_adds_good_rows_and_explains_the_rest` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 23) | `api`, `flat` | 12, 4 | 8 rows: 3 added, 5 skipped with reasons; each added row is paid by the uploader and split equally |
| `test_the_same_file_twice_adds_nothing` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 46) | `api`, `flat` | 12, 4 | every good row is now a duplicate |
| `test_excel_import` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 55) | `api`, `flat` | 12, 3 | real excel dates and numbers work too |
| `test_file_checks` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 71) | `api`, `flat` | 12, 6 | type, size and columns; viewers can't import |
| `test_progress_is_sent_live` ([`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), line 82) | `api`, `flat` | 12, 1 | the uploader's screen hears progress and the finish |

**A test followed step by step: `test_csv_import_adds_good_rows_and_explains_the_rest`**

This test uploads a statement of eight rows (the data is the constant `STATEMENT` at the top of the file) and checks every part of the "upload" chain: the `202`, the counts, the exact reason for each skipped row, the created expenses and the notification.

**The code:** from [`backend/tests/test_imports.py`](03%20code%20walkthrough_10.md#86-backendteststest_importspy-tests-for-importing-a-bank-statement-from-csv-and-excel), lines 23 to 43:

```text
23  def test_csv_import_adds_good_rows_and_explains_the_rest(api, flat):
24      """ 8 rows: 3 added, 5 skipped with reasons; each added row is paid by the uploader and split equally """
25      started = upload(api, flat, "priya", "january.csv", STATEMENT)
26      assert (started.status_code, started.json()["status"]) == (202, "pending")
27      job = api.get("priya", f"{flat.url}/imports").json()[0]
28      assert (job["status"], job["total_rows"], job["added"], job["skipped"]) == ("done", 8, 3, 5)
29      assert job["problems"] == [
30          {"row": 4, "reason": "empty description"},
31          {"row": 5, "reason": "unreadable date"},
32          {"row": 6, "reason": "amount is not a positive number"},
33          {"row": 7, "reason": "duplicate"},
34          {"row": 9, "reason": "date is in the future"},
35      ]
36      expenses = {e["description"]: e for e in api.get("ravi", f"{flat.url}/expenses").json()["items"]}
37      assert {d: (e["amount_paise"], e["category_name"], e["paid_by_name"]) for d, e in expenses.items()} == {
38          "Milk": (6000, "Groceries", "Priya"), "Electricity bill": (150050, "Electricity", "Priya"), "Snacks": (8000, "Other", "Priya"),
39      }
40      # ₹1,500.50 / 3 leaves 2 paise over; they go to the payer, priya (doc 1 section 8)
41      assert {s["name"]: s["share_paise"] for s in expenses["Electricity bill"]["shares"]} == {"Ravi": 50016, "Priya": 50018, "Arjun": 50016}
42      note = api.get("priya", "/notifications").json()["items"][0]
43      assert note["message"] == "Priya imported january.csv: 3 added, 5 skipped"
```

**What each part does:**

- Line 25: `upload(...)` is a helper of the file that posts the file as `multipart/form-data` (the "upload" chain). The upload is made by Priya, so Priya is the payer of every imported expense.
- Line 26: the answer is `202` with the status `pending`: the request's part of the chain.
- Lines 27 and 28: the list of imports ("listing" chain) shows the job `done`, with 8 rows, 3 added and 5 skipped.
- Lines 29 to 35: the problems list, row by row. Row 4 has an empty description, row 5 an impossible date, row 6 a negative amount, row 7 repeats row 2, and row 9 is in the future. The numbers are file lines (the header is line 1).
- Lines 36 to 39: the expenses that exist afterwards: Milk 6000 in Groceries, "Electricity bill" 150050 in Electricity (the file said `electricity` in small letters, and the match ignores case) and Snacks 8000 in Other (a category the wallet does not have, so the fallback). All three are paid by Priya.
- Lines 40 and 41: the 2 leftover paise of 150050 / 3 go to the payer, Priya (50018 against 50016 for the others).
- Lines 42 and 43: Priya's bell shows "Priya imported january.csv: 3 added, 5 skipped".

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_imports.py::test_csv_import_adds_good_rows_and_explains_the_rest (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 4 by the test itself; websocket connections are not in this list):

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
test   POST /wallets/1/imports -> 202
test   GET /wallets/1/imports -> 200
test   GET /wallets/1/expenses -> 200
test   GET /notifications -> 200
```

**What to notice:**

- The three good rows and the five problems explain eight rows: `added + skipped = total_rows`.
- The test client runs the background task before `post` returns. A browser would not wait, so the **page** polls the list and listens for `import_finished`.

### Connecting back

Doc 3 explains [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background) and [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications). The screen is button 31 ("Opening the Import tab", in [section 15](04%20frontend%20to%20backend_5.md#15-screen-10-import-a-statement)) and button 32 ("Upload button", in [section 15](04%20frontend%20to%20backend_5.md#15-screen-10-import-a-statement)) in doc 4, which also shows the progress messages inside the browser. Every good row is created with the same helpers as a hand-typed expense ([section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense)), and the budgets are checked at the end ([section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages)).

---

## 7. Recurring bills and the scheduler

### Simple version

A recurring bill is a rule: "add this expense every month on the 15th". Once an hour a scheduled job looks for rules whose date has come and adds the expenses by itself, once per due date, even if the server was off for a while.

### Real-life example

A standing order at a bank. You set it up once; on the due date the bank moves the money without being asked; if the bank's computers were down for a day, it does the payments the next morning, not twice.

### Real-world use case

Rent, subscriptions and the electricity bill repeat. A scheduled job is also the pattern behind every nightly report, cleanup and reminder in a web app, so what makes it safe (run it twice and nothing doubles) is worth learning once.

### Technical deep dive

Four chains follow: creating a bill (an owner's request), the scheduled run on its due date, a second run on the same day (which does nothing), and a **catch-up** run after the server was off for two months. The last three are not requests: nobody clicks anything. `run_jobs_once(today)` is called by the scheduler loop at start-up and then every 3600 seconds (and directly by the tests), and its two jobs, adding due bills and removing old notifications, run in two separate sessions.

![The scheduler: run_jobs_once calls run_due, which locks each due bill and catches up every missed due date in one transaction](../diagrams/wallet_chain_recurring.png)

**How to read this diagram:** Read from the top. The scheduler loop calls `run_jobs_once(today)`, which calls `run_due`. `due_ids` lists the active bills whose next due date is today or earlier; each bill is then **locked** (`SELECT ... FOR UPDATE`) so that two workers cannot do the same bill. `_catch_up` loops while the next due date is not in the future: it adds one expense per missed date, moves the next due date forward, and everything for the bill is committed at once.

**21. Creating a recurring bill**

Ravi adds the monthly bill "Rent" of 30,000 rupees on day 15, split equally. This is an ordinary owner request; it only stores the rule. The expenses come later from the scheduler.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  RecurringIn.check_day()    [app/schemas/recurring.py:25]
 3  add_bill(data=RecurringIn(description='Rent', amount_paise=3000000, category...)    [app/api/recurring.py:26]
 4    RecurringService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=RecurringIn...)    [app/services/recurring.py:57]
 5      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='add recu...)    [app/services/base.py:28]
 6      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 7      RecurringService._validate(access=WalletAccess(wallet=1, user=1, role=OWNER), data=RecurringIn...)    [app/services/recurring.py:37]
 8        CategoryRepository.get(wallet_id=1, category_id=1)    [app/repositories/categories.py:28]
 9          SQL  SELECT categories where wallet_id, id
10        build_shares(wallet_id=1, amount_paise=3000000, split_type='equal', shares=[Shar...)    [app/services/expenses.py:41]
11          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
12            SQL  SELECT memberships where wallet_id
13          UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
14            SQL  SELECT users where id
15          compute_shares(total_paise=3000000, split_type=SplitType.EQUAL, people=[ShareInput...)    [app/domain/splits.py:27]
16            -> {1: 1000000, 2: 1000000, 3: 1000000}
17      first_due_on_or_after(start=2027-01-15, frequency=Frequency.MONTHLY, day=15)    [app/domain/schedule.py:13]
18        -> 2027-01-15
19      RecurringRepository.add(bill=RecurringBill())    [app/repositories/recurring.py:15]
20      SQL  INSERT recurring_bills
21      schedule_text(bill=RecurringBill(id=1))    [app/services/recurring.py:25]
22      BaseService.record(wallet_id=1, actor_id=1, action='recurring.added', entity_type='rec...)    [app/services/base.py:57]
23      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
24      BaseService.commit()    [app/services/base.py:73]
25        SQL  INSERT activity
26        SQL  COMMIT
27        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
28      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
29        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
30          SQL  BEGIN
31          SQL  SELECT users where id
32        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
33          SQL  SELECT categories where id
34  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | schemas | The schema's own validator runs while the request body is read, before the route function: a monthly bill must use a day from 1 to 28 and a weekly one from 0 to 6. | [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills) |
| 3 | route | The route receives the validated `RecurringIn`. | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes) |
| 4 | service | The service starts (`services/recurring.py` line 57). | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 5 | service | Only the owner adds bills. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 7 to 16 | service | The same category and split checks as for an expense: the category is read and `build_shares` checks the people and computes the equal split (`{1: 1000000, 2: 1000000, 3: 1000000}`), only to prove the split would work. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 17 to 18 | domain | The pure function in `domain/schedule.py` works out the first due date on or after the start date (today unless the form said otherwise): 2027-01-15. | [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) |
| 19 | repository | The `RecurringBill` row is added, with the rule and the split as stored. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 20 to 21 | database | The INSERT. |  |
| 22 to 23 | service | The history line `recurring.added`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 24 to 27 | service | INSERT of the history line, COMMIT, then the `recurring_changed` message. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 28 to 34 | service | The answer, with the names of the payer and the category. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |

**What to notice:**

- The bill stores **only the rule** and `next_due_date`. No expense exists yet. If the start date is in the past, the form is refused ("The start date can't be in the past"), which keeps the first expense from being created for a date that has already gone by.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills) | `RecurringIn.check_day` |
| [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes) | `add_bill` |
| [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) | `RecurringService.create`, `RecurringService._validate`, `schedule_text`, `RecurringService._out` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_owner`, `ensure_open`, `BaseService.record`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get`, `CategoryRepository.names` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `build_shares` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) | `first_due_on_or_after` |
| [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) | `RecurringRepository.add` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet` |

**22. The scheduled run on the due date**

It is 15 January 2027, the due date of Ravi's Rent bill, and a Rent budget of 30,000 rupees exists. `run_jobs_once(today=2027-01-15)` runs.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  run_jobs_once(today=2027-01-15)    [app/core/scheduler.py:10]
 2    RecurringService.run_due(today=2027-01-15)    [app/services/recurring.py:127]
 3      RecurringRepository.due_ids(today=2027-01-15)    [app/repositories/recurring.py:31]
 4        SQL  BEGIN
 5        SQL  SELECT recurring_bills where status, next_due_date
 6      RecurringRepository.lock(bill_id=1)    [app/repositories/recurring.py:39]
 7        SQL  SELECT recurring_bills where id FOR UPDATE
 8      RecurringService._catch_up(bill=RecurringBill(id=1), today=2027-01-15)    [app/services/recurring.py:140]
 9        SQL  SELECT wallets where id
10        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
11          SQL  SELECT memberships where wallet_id
12        ExpenseRepository.recurring_occurrence_exists(bill_id=1, occurrence=2027-01-15)    [app/repositories/expenses.py:128]
13          SQL  SELECT expenses where recurring_bill_id, occurrence_date
14        build_shares(wallet_id=1, amount_paise=3000000, split_type='equal', shares=[Shar...)    [app/services/expenses.py:41]
15          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
16            SQL  SELECT memberships where wallet_id
17          UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
18            SQL  SELECT users where id
19          compute_shares(total_paise=3000000, split_type=SplitType.EQUAL, people=[ShareInput...)    [app/domain/splits.py:27]
20            -> {1: 1000000, 2: 1000000, 3: 1000000}
21        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
22        SQL  INSERT expenses
23        SQL  INSERT expense_shares
24        announce_new_expense(service=RecurringService, expense=Expense(id=1), actor_id=None, act...)    [app/services/expenses.py:57]
25          UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
26            SQL  SELECT users where id
27          BaseService.record(wallet_id=1, actor_id=None, action='expense.added', entity_type='ex...)    [app/services/base.py:57]
28          BaseService.notify(user_ids={1, 2, 3}, wallet_id=1, kind='expense_added', message='Rec...)    [app/services/base.py:63]
29          BaseService.broadcast(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/services/base.py:69]
30        check_budget(service=RecurringService, wallet_id=1, category_id=1, day=2027-01-15)    [app/services/budgets.py:28]
31          BudgetRepository.for_category(wallet_id=1, category_id=1)    [app/repositories/budgets.py:26]
32            SQL  INSERT activity
33            SQL  INSERT notifications
34            SQL  SELECT budgets where wallet_id, category_id
35          ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
36            SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
37          CategoryRepository.get(wallet_id=1, category_id=1)    [app/repositories/categories.py:28]
38            SQL  SELECT categories where wallet_id, id
39          BudgetRepository.record_alert(wallet_id=1, category_id=1, month='2027-01', level=80)    [app/repositories/budgets.py:34]
40            SQL  INSERT budget_alerts
41          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
42            SQL  SELECT memberships where wallet_id
43          BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Re...)    [app/services/base.py:63]
44          BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/services/base.py:69]
45          BudgetRepository.record_alert(wallet_id=1, category_id=1, month='2027-01', level=100)    [app/repositories/budgets.py:34]
46            SQL  INSERT notifications
47            SQL  INSERT budget_alerts
48          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
49            SQL  SELECT memberships where wallet_id
50          BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Re...)    [app/services/base.py:63]
51          BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/services/base.py:69]
52        next_due(current=2027-01-15, frequency=Frequency.MONTHLY, day=15)    [app/domain/schedule.py:21]
53          -> 2027-02-15
54      BaseService.commit()    [app/services/base.py:73]
55        SQL  INSERT notifications
56        SQL  UPDATE recurring_bills set next_due_date
57        SQL  COMMIT
58        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
59        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
60        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
61        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
62        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
63        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
64        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
65        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/core/realtime.py:35]
66        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
67        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
68        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
69        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budget_alert', category: 'Rent', perce...)    [app/core/realtime.py:35]
70    NotificationService.cleanup()    [app/services/history.py:51]
71      NotificationRepository.delete_older_than(cutoff=2026-09-15T16:47:32.680843+00:00)    [app/repositories/history.py:81]
72        SQL  BEGIN
73        SQL  DELETE notifications
74      BaseService.commit()    [app/services/base.py:73]
75        SQL  COMMIT
76  JOB  -> {'recurring_added': 1, 'notifications_removed': 0}
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | core | The entry point (`core/scheduler.py` line 10), called by the loop or by a test. | [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) |
| 2 | service | The first job: add what is due (`services/recurring.py` line 127). It uses its own session. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 3 to 5 | repository | One SELECT: the ids of the active bills whose `next_due_date` is today or earlier. Bills are taken one at a time from here on. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 6 to 7 | repository | `SELECT ... FOR UPDATE` re-reads the bill and **locks the row** until the transaction ends, so a second worker that wants the same bill has to wait, and then finds it no longer due. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 8 to 11 | service | The loop that does the work; its repeated turns are shown in chain 24 ("Catching up after the server was off", in [section 7](05%20call%20chains_3.md#7-recurring-bills-and-the-scheduler)). | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 12 to 13 | repository | The second guard: has an expense already been created for this bill **and this due date**? (The expense row stores `recurring_bill_id` and `occurrence_date`, and the pair is unique.) | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 14 to 20 | service | The stored split is checked against the wallet's current members and recomputed. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 21 to 23 | repository | The expense is created exactly as an add-expense request would, with no human author (`created_by_id` is empty, so the history shows "Shared Wallet" as the actor). | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 24 to 29 | service | The same helper as chain 7 ("Adding an expense", in [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense)): history line, notifications for all three, live message. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 30 to 51 | service | The budget check: this expense takes Rent to 100 per cent, so both alerts fire (chain 16 ("Both levels in one go", in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages))). | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 52 to 53 | domain | The pure function in `domain/schedule.py` moves the due date one month on: 2027-02-15. The loop sees that it is later than today and stops. | [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) |
| 54 to 69 | service | One COMMIT writes the expense, shares, history line, notifications, alerts and the new `next_due_date`; then the queued messages go out. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 70 | service | The second job, in a **second session**: it deletes notifications older than 90 days. | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 71 to 73 | repository | One `DELETE ... WHERE created_at < cutoff`. The cutoff is computed from the real clock, not from the `today` that was passed in, which is why nothing was removed here. | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) |
| 74 to 75 | service | COMMIT of the cleanup. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 76 |  | The tracer's summary of what `run_jobs_once` returned: `recurring_added: 1`, `notifications_removed: 0`. |  |

**What to notice:**

- There are **two** guards against a double expense: the lock (two workers cannot hold the same bill) and `recurring_occurrence_exists` (the same due date never creates a second expense). Either one alone would not cover every case, and both are cheap.
- The bill is processed **one at a time, each in its own transaction**: `run_due` commits after each bill. A failure in one bill's transaction does not undo the bills already done.
- `scheduler_loop` (not part of this chain, because the loop only calls `run_jobs_once`) catches every exception, logs it and sleeps 3600 seconds, so one bad run does not stop the job forever.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) | `run_jobs_once` |
| [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) | `RecurringService.run_due`, `RecurringService._catch_up` |
| [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) | `RecurringRepository.due_ids`, `RecurringRepository.lock` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.recurring_occurrence_exists`, `ExpenseRepository.add`, `ExpenseRepository.spent_by_category` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `build_shares`, `announce_new_expense` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.record`, `BaseService.notify`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.record_alert` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get` |
| [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) | `next_due` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_user`, `ConnectionManager.to_wallet` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.cleanup` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.delete_older_than` |

**23. Running the job again the same day**

The job runs a second time on 15 January 2027. Nothing is due any more, so it does no work.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  run_jobs_once(today=2027-01-15)    [app/core/scheduler.py:10]
 2    RecurringService.run_due(today=2027-01-15)    [app/services/recurring.py:127]
 3      RecurringRepository.due_ids(today=2027-01-15)    [app/repositories/recurring.py:31]
 4        SQL  BEGIN
 5        SQL  SELECT recurring_bills where status, next_due_date
 6  SQL  ROLLBACK
 7    NotificationService.cleanup()    [app/services/history.py:51]
 8      NotificationRepository.delete_older_than(cutoff=2026-09-15T16:47:32.685936+00:00)    [app/repositories/history.py:81]
 9        SQL  BEGIN
10        SQL  DELETE notifications
11      BaseService.commit()    [app/services/base.py:73]
12        SQL  COMMIT
13  JOB  -> {'recurring_added': 0, 'notifications_removed': 0}
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | core | The entry point. | [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) |
| 2 | service | The first job starts. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 3 to 5 | repository | The list is empty: the bill's `next_due_date` is now 2027-02-15, later than today. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 6 | database | The first session ends without having written anything. |  |
| 7 to 10 | service | The second job runs as always. | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 11 to 12 | service | COMMIT of the cleanup (it removed nothing). | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 13 |  | `recurring_added: 0`. |  |

**What to notice:**

- This is the "never twice" rule at its simplest: the first run moved `next_due_date` forward, so the second run does not find the bill. The lock and `recurring_occurrence_exists` guard the harder cases (two workers at once, or a crash between steps).
- The job can therefore run as often as wanted. Running it every hour costs one small SELECT when nothing is due.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) | `run_jobs_once` |
| [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) | `RecurringService.run_due` |
| [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) | `RecurringRepository.due_ids` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.cleanup` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.delete_older_than` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.commit` |

**24. Catching up after the server was off**

The server was off for two months. The bill's next due date is still 2027-01-15, and the job now runs on 16 March 2027. Three due dates have passed: 15 January, 15 February and 15 March. (No budget exists in this wallet, so `check_budget` ends early.) The recording has 110 lines; the lines of the second and third turn of the loop are the same as those of the first and are folded.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  run_jobs_once(today=2027-03-16)    [app/core/scheduler.py:10]
 2    RecurringService.run_due(today=2027-03-16)    [app/services/recurring.py:127]
 3      RecurringRepository.due_ids(today=2027-03-16)    [app/repositories/recurring.py:31]
 4        SQL  BEGIN
 5        SQL  SELECT recurring_bills where status, next_due_date
 6      RecurringRepository.lock(bill_id=1)    [app/repositories/recurring.py:39]
 7        SQL  SELECT recurring_bills where id FOR UPDATE
 8      RecurringService._catch_up(bill=RecurringBill(id=1), today=2027-03-16)    [app/services/recurring.py:140]
 9        SQL  SELECT wallets where id
10        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
11          SQL  SELECT memberships where wallet_id
12        ExpenseRepository.recurring_occurrence_exists(bill_id=1, occurrence=2027-01-15)    [app/repositories/expenses.py:128]
13          SQL  SELECT expenses where recurring_bill_id, occurrence_date
14        build_shares(wallet_id=1, amount_paise=3000000, split_type='equal', shares=[Shar...)    [app/services/expenses.py:41]
15          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
16            SQL  SELECT memberships where wallet_id
17          UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
18            SQL  SELECT users where id
19          compute_shares(total_paise=3000000, split_type=SplitType.EQUAL, people=[ShareInput...)    [app/domain/splits.py:27]
20            -> {1: 1000000, 2: 1000000, 3: 1000000}
21        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
22        SQL  INSERT expenses
23        SQL  INSERT expense_shares
24        announce_new_expense(service=RecurringService, expense=Expense(id=1), actor_id=None, act...)    [app/services/expenses.py:57]
25          UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
26            SQL  SELECT users where id
27          BaseService.record(wallet_id=1, actor_id=None, action='expense.added', entity_type='ex...)    [app/services/base.py:57]
28          BaseService.notify(user_ids={1, 2, 3}, wallet_id=1, kind='expense_added', message='Rec...)    [app/services/base.py:63]
29          BaseService.broadcast(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/services/base.py:69]
30        check_budget(service=RecurringService, wallet_id=1, category_id=1, day=2027-01-15)    [app/services/budgets.py:28]
31          BudgetRepository.for_category(wallet_id=1, category_id=1)    [app/repositories/budgets.py:26]
32            SQL  INSERT activity
33            SQL  INSERT notifications
34            SQL  SELECT budgets where wallet_id, category_id
35        next_due(current=2027-01-15, frequency=Frequency.MONTHLY, day=15)    [app/domain/schedule.py:21]
36          -> 2027-02-15
37        ... the same lines as 12 to 36 run two more times, for the due dates 2027-02-15 (expense 2) and 2027-03-15 (expense 3); the last `next_due` returns 2027-04-15, which is later than today, so the loop ends
38      BaseService.commit()    [app/services/base.py:73]
39        SQL  UPDATE recurring_bills set next_due_date
40        SQL  COMMIT
41        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
42        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
43        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
44        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
45        ... the same four messages (three bell messages and the wallet message) for expense 2 and for expense 3
46    NotificationService.cleanup()    [app/services/history.py:51]
47      NotificationRepository.delete_older_than(cutoff=2026-09-15T16:47:34.379877+00:00)    [app/repositories/history.py:81]
48        SQL  BEGIN
49        SQL  DELETE notifications
50      BaseService.commit()    [app/services/base.py:73]
51        SQL  COMMIT
52  JOB  -> {'recurring_added': 3, 'notifications_removed': 0}
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | core | The entry point, with a date far after the due date. | [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) |
| 2 | service | The first job. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 3 to 5 | repository | The bill is found: its due date is long past. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 6 to 7 | repository | The bill is locked. | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) |
| 8 to 11 | service | The loop `while bill.next_due_date <= today` starts. | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) |
| 12 to 13 | repository | First turn, for 2027-01-15: not created yet. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 14 to 20 | service | The split. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 21 to 23 | repository | The expense is created **with the date it was due**, 2027-01-15, not today's date. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 24 to 29 | service | History line, notifications and live message, queued. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 30 to 34 | service | The budget check ends after the first read: this wallet has no budget for Rent. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 35 to 36 | domain | The due date moves to 2027-02-15, still not after today, so the loop turns again. | [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) |
| 37 |  | The second and third turns, folded: expenses 2 and 3, for 2027-02-15 and 2027-03-15. |  |
| 38 to 40 | service | **One** COMMIT for all three expenses and the final `next_due_date` (2027-04-15). | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 41 to 44 | core | The messages of the first expense are sent after the COMMIT. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |
| 45 |  | The messages of the second and third expense (12 messages in all). |  |
| 46 to 51 | service | The second job. | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) |
| 52 |  | `recurring_added: 3`. |  |

**What to notice:**

- All three expenses and the new due date are saved together or not at all. If the server dies in the middle, the bill is still at 2027-01-15 and the next run starts again, without double expenses, thanks to the lock and `recurring_occurrence_exists`.
- The `UPDATE recurring_bills set next_due_date` appears several times in the full trace: SQLAlchemy sends it each time the next read happens (autoflush), and once more at the COMMIT. The recorded chain shows it under `recurring_occurrence_exists` for the second turn.
- Expenses are dated with their **due** date, so the month's reports and budgets count each rent in the right month even though all three were created on the same day.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job) | `run_jobs_once` |
| [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) | `RecurringService.run_due`, `RecurringService._catch_up` |
| [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills) | `RecurringRepository.due_ids`, `RecurringRepository.lock` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.recurring_occurrence_exists`, `ExpenseRepository.add` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `build_shares`, `announce_new_expense` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.record`, `BaseService.notify`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category` |
| [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) | `next_due` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_user`, `ConnectionManager.to_wallet` |
| [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) | `NotificationService.cleanup` |
| [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications) | `NotificationRepository.delete_older_than` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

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

**A test followed step by step: `test_catch_up_after_the_server_was_off`**

The test is the catch-up chain with the clock moved by hand: a monthly rent bill, then a run on 10 April 2027 after nothing ran since the bill was created on 15 January.

**The code:** from [`backend/tests/test_recurring.py`](03%20code%20walkthrough_10.md#87-backendteststest_recurringpy-tests-for-recurring-bills-and-the-scheduled-job), lines 50 to 55:

```text
 50  def test_catch_up_after_the_server_was_off(api, flat):
 51      """ three missed months are added at the next run """
 52      bill(api, flat)
 53      assert run(api, date(2027, 4, 10)) == 3
 54      assert rent_dates(api, flat) == ["2027-02-01", "2027-03-01", "2027-04-01"]
 55      assert api.get("ravi", f"{flat.url}/recurring").json()[0]["next_due_date"] == "2027-05-01"
```

**What each part does:**

- Line 50: the test asks for `api` and `flat`.
- Line 52: `bill(api, flat)` is a helper of the file (line 10) that posts a monthly Rent bill of 30,000 rupees on day 1 (the "creating" chain). The first due date is therefore 2027-02-01, because "today" is pinned to 2027-01-15 by the `client` fixture.
- Line 53: `run(api, date(2027, 4, 10))` calls `run_jobs_once` directly, inside the test client's event loop (helper at line 18), and returns `recurring_added`: it must be exactly 3.
- Line 54: `rent_dates` lists the dates of the rent expenses: they must be the three due dates 2027-02-01, 2027-03-01 and 2027-04-01, not the day of the run.
- Line 55: the bill's `next_due_date` must now be 2027-05-01.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_recurring.py::test_catch_up_after_the_server_was_off (fixtures used: api, client, database, flat) .
        TEARDOWN F flat
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 12 by the fixtures before the test body started, then 3 by the test itself; websocket connections are not in this list):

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
test   POST /wallets/1/recurring -> 201
test   GET /wallets/1/expenses?... -> 200
test   GET /wallets/1/recurring -> 200
```

**What to notice:**

- No scheduler thread runs in the tests: `RUN_SCHEDULER` is set to `false` in `conftest.py`. The test calls the job itself, with the date it wants, which is why the suite is fast and never depends on the real clock.
- The neighbouring test `test_added_once_on_the_due_date_even_if_the_job_runs_twice` is the "again" chain: run on 31 January (0 added), on 1 February (1 added), and on 1 February again (0 added).

### Connecting back

Doc 3 explains [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job), [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills) and [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes) line by line. The screens that create and change bills are button 26 ("Add bill button", in [section 14](04%20frontend%20to%20backend_4.md#14-screen-9-recurring-bills)), button 27 ("Edit and Save (recurring bill)", in [section 14](04%20frontend%20to%20backend_4.md#14-screen-9-recurring-bills)), button 28 ("Pause button", in [section 14](04%20frontend%20to%20backend_4.md#14-screen-9-recurring-bills)), button 29 ("Resume button", in [section 14](04%20frontend%20to%20backend_4.md#14-screen-9-recurring-bills)) and button 30 ("Stop button", in [section 14](04%20frontend%20to%20backend_4.md#14-screen-9-recurring-bills)) in doc 4. The expense that each due date creates is built with the helpers of [section 3](05%20call%20chains_1.md#3-adding-splitting-editing-and-deleting-an-expense).

---
