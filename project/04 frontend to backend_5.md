# Shared Wallet, doc 4 of 5: from the button to the database and back (part 5 of 6)

This is part 5 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **screens 10 and 11: importing a statement, members and settings**.

**All the parts of doc 4:**

- [part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request](04%20frontend%20to%20backend_1.md)
- [part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard](04%20frontend%20to%20backend_2.md)
- [part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form](04%20frontend%20to%20backend_3.md)
- [part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills](04%20frontend%20to%20backend_4.md)
- **part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings** (this part)
- [part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions](04%20frontend%20to%20backend_6.md)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What happens when I use "Opening the Import tab" on screen 10? → [Screen 10: Import a statement](#15-screen-10-import-a-statement)
- What happens when I use "Upload button" on screen 10? → [Screen 10: Import a statement](#15-screen-10-import-a-statement)
- What happens when I use "Clicking an import row (show the problems)" on screen 10? → [Screen 10: Import a statement](#15-screen-10-import-a-statement)
- What happens when I use "Opening the Members tab" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Invite button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Cancel (invite) link" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Changing a role (refused)" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Changing a role (allowed)" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Remove button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Leave this wallet button (refused)" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Rename button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Add category button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Hide (category) button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Archive wallet button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Reopen wallet button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)
- What happens when I use "Make owner button" on screen 11? → [Screen 11: Members, invites and wallet settings](#16-screen-11-members-invites-and-wallet-settings)

---

## 15. Screen 10: Import a statement

### Simple version

The page lets a person choose a bank statement file (a table of dates, descriptions and amounts) and upload it. The backend answers at once that it got the file, and then turns every row into an expense in the background while the page shows how far it has got.

### Real-life example

Giving a pile of receipts to a friend who keeps the accounts: "Here, enter all of these." You do not stand there waiting; you hear "got them" and later "done, three entered, two I could not read".

### Real-world use case

Bank and card apps export statements, and expense tools import them instead of making people type each line. Doing the work **after** answering is how a slow job (1,000 rows) is kept from freezing the page.

### Technical deep dive

The page has one upload form (shown only to people who may handle money) and one table of past imports. The table is loaded again whenever the wallet's `version` changes, which is why it updates by itself when the background work finishes. The progress text comes from a different source: the live messages of the wallet's websocket.

**31. Opening the Import tab**

Arjun opens the Import tab. No statement has ever been uploaded in this wallet.

**The code:** from [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), lines 10 to 15:

```text
10  export function ImportPage() {
11    const { wallet, version, lastMessage, canMoney } = useWallet();
12    const jobs = useLoad(() => api.imports(wallet.id), [wallet.id, version]);
13    const [file, setFile] = useState<File | null>(null);
14    const [error, setError] = useState<string | null>(null);
15    const [open, setOpen] = useState<number | null>(null);
```

**The code:** from [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), lines 52 to 64:

```text
52        <ErrorBox message={jobs.error ?? error} />
53        <table>
54          <thead><tr><th>When</th><th>File</th><th>Status</th><th className="num">Added</th><th className="num">Skipped</th></tr></thead>
55          <tbody>
56            {jobs.data?.map((job) => (
57              // a Fragment groups the row and its problem rows; it takes the key because it's what map returns (react doc 01 section 5)
58              <Fragment key={job.id}>
59                <tr onClick={() => setOpen(open === job.id ? null : job.id)} className="clickable">
60                  <td>{formatDateTime(job.created_at)}</td>
61                  <td>{job.filename}</td>
62                  <td>{job.status}</td>
63                  <td className="num">{job.added}</td>
64                  <td className="num">{job.skipped}{job.problems.length > 0 && " (show)"}</td>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 91 to 91:

```text
 91    imports: (id: number) => request<ImportJob[]>("GET", `${w(id)}/imports`),
```

**What each part does:**

- Line 12: one load, `api.imports(wallet.id)`, re-run whenever `version` changes. This is the only request the tab makes by itself.
- Line 13: `file` starts as `null`; the Upload button (line 46) is `disabled={!file}`, so it cannot be pressed before a file is chosen.
- Line 15: `open` remembers which row's problems are shown; nothing is open yet.
- Lines 53 to 64: the table: one row per import with the time, the file name, the status and the two counters. With no data the table shows only its heading.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: arjun → `GET /wallets/1/imports`*

```text
GET http://localhost:8000/wallets/1/imports
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/imports` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 3
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (3)
 8    -> User(id=3, username='arjun')
 9  get_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 3)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=3, role=MEMBER)
16    -> WalletAccess(wallet=1, user=3, role=MEMBER)
17  get_service()    [app/api/imports.py:13]
18    ImportService.__init__()    [app/services/imports.py:92]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ImportService
21  list_imports(access=WalletAccess(wallet=1, user=3, role=MEMBER), service=ImportService)    [app/api/imports.py:21]
22    ImportService.for_wallet(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/imports.py:96]
23      ImportRepository.for_wallet(wallet_id=1)    [app/repositories/history.py:46]
24        SQL  SELECT import_jobs.id, import_jobs.wallet_id, ... (12 columns) FROM import_jobs WHERE import_jobs.wallet_id = $1::INTEGER ORDER BY import_jobs.id DESC
25             params (1)
26        -> []
27      -> []
28    -> []
29  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
30  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 13): one service per request
- Line 18 — `ImportService.__init__` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 92): builds the import service.
- Line 21 — `list_imports` ([`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 21): past imports and their results
- Line 22 — `ImportService.for_wallet` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 96): past imports with their results
- Line 23 — `ImportRepository.for_wallet` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 46): a wallet's imports, newest first
- Line 24 — SQL `SELECT import_jobs.id, import_jobs.wallet_id, ... (12 columns) FROM import_jobs WHERE import_jobs.wallet_id = $1::INTEGER ORDER BY import_jobs.id DESC`: reads rows of `import_jobs` where import_jobs.wallet_id = $1::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: ff66ac78
x-process-time: 16.7ms

[]
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/imports` | 200 | 30 | 4 | button 31 ("Opening the Import tab") |

**What to notice:**

- `GET /wallets/1/imports` returns `[]`. Its trace is short: the route builds the `ImportService`, `for_wallet` runs one `SELECT` on `import_jobs` and that is all, so it ends with `ROLLBACK` (nothing was written).
- The form is only drawn when `canMoney` is true (line 39). A viewer sees the table but no upload form, because a viewer takes no part in the money; the backend refuses a viewer's upload as well, so hiding the form is a courtesy and not the protection.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/import
Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Import a statement A .csv or .xlsx file up to 1 MB and 1,000 rows, with columns date, description, amount and (optional) category. Each row becomes an expense paid by you and split equally between the owners and members. Upload When File Status Added Skipped
```

**32. Upload button**

Arjun chooses a small file, `statement.csv`, and presses **Upload**. The file has five rows: `Milk` for 60 in Groceries, `Electricity bill` for `1,500.50` dated `03/12/2026` with the category `electricity` in small letters, a row with an empty description, a `Refund` of -50, and `Snacks` for 80.

**The code:** from [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), lines 17 to 32:

```text
17    const upload = async (event: FormEvent) => {
18      event.preventDefault();
19      if (!file) return;
20      // keep the form element now; after the await below, event.currentTarget is no longer set
21      const form = event.currentTarget as HTMLFormElement;
22      setError(null);
23      try {
24        await api.uploadStatement(wallet.id, file);
25        // clears the file box too, so it matches the state
26        form.reset();
27        setFile(null);
28        jobs.reload();
29      } catch (err) {
30        setError((err as Error).message);
31      }
32    };
```

**The code:** from [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), lines 45 to 49:

```text
45            <input type="file" accept=".csv,.xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
46            <button disabled={!file}>Upload</button>
47            {progress && (
48              <p>Processing row {progress.row} of {progress.total}…</p>
49            )}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 92 to 96:

```text
 92    uploadStatement: (id: number, file: File) => {
 93      const form = new FormData();
 94      form.append("file", file);
 95      return request<ImportJob>("POST", `${w(id)}/imports`, form);
 96    },
```

**The code:** from [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), lines 27 to 34:

```text
27  @router.post("", response_model=ImportOut, status_code=status.HTTP_202_ACCEPTED)
28  async def upload_statement(file: UploadFile, access: Access, service: Service, background: BackgroundTasks, today: Today):
29      """ saves the file and answers at once; the rows are processed after the response (fastapi doc 08 section 9) """
30      # read one byte more than allowed, so a too-big file is caught without reading all of it
31      content = await file.read(settings.max_import_bytes + 1)
32      job = await service.start(access, file.filename or "statement", content)
33      background.add_task(run_import, job.id, today)
34      return job
```

**What each part does:**

- Line 45: the file box. `onChange` stores the chosen `File` in the state `file` (`e.target.files?.[0]`); a file box cannot be controlled by state, so the page only reads what was chosen.
- Line 19: `if (!file) return;` is a second safety next to the disabled button.
- Line 21: the form element is kept in a variable **before** the `await`, because after an `await` the event no longer knows its form (the comment on line 20).
- Line 24: `api.uploadStatement(wallet.id, file)`. `endpoints.ts` puts the file in a `FormData` (lines 93 and 94) and sends `POST /wallets/1/imports`. `request()` does not set a `Content-Type` for a `FormData`: the browser writes `multipart/form-data; boundary=...` itself, because only it knows the boundary text.
- Lines 26 to 28: after the answer, `form.reset()` empties the file box, `setFile(null)` empties the state so the button is disabled again, and `jobs.reload()` loads the table again at once.
- Lines 35 and 47 to 49: `progress` is the newest live message **if** it is an `import_progress`; the form then shows `Processing row 5 of 5…`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: arjun → `POST /wallets/1/imports`*

```text
POST http://localhost:8000/wallets/1/imports
Origin: http://localhost:5173
Content-Type: multipart/form-data; boundary=----WebKitFormBoundaryTOJwUuRQR8o5vvuT
Authorization: Bearer <token>
```

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
  1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
  2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
  3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
  4      -> 3
  5    SQL  BEGIN
  6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
  7         params (3)
  8    -> User(id=3, username='arjun')
  9  get_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:56]
 10    load_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:45]
 11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
 12           params (1, 3)
 13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
 14           params (1)
 15      -> WalletAccess(wallet=1, user=3, role=MEMBER)
 16    -> WalletAccess(wallet=1, user=3, role=MEMBER)
 17  get_service()    [app/api/imports.py:13]
 18    ImportService.__init__()    [app/services/imports.py:92]
 19      BaseService.__init__()    [app/services/base.py:53]
 20    -> ImportService
 21  upload_statement(file=<UploadFile>, access=WalletAccess(wallet=1, user=3, role=MEMBER), service=ImportService, background=<BackgroundTasks>, today=2027-01-15)    [app/api/imports.py:27]
 22    ImportService.start(access=WalletAccess(wallet=1, user=3, role=MEMBER), filename='statement.csv', content=<181 bytes>)    [app/services/imports.py:100]
 23      require_money_role(access=WalletAccess(wallet=1, user=3, role=MEMBER), action='import statements')    [app/services/base.py:34]
 24        can_handle_money(role=Role.MEMBER)    [app/domain/roles.py:12]
 25          -> True
 26      ensure_open(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/base.py:22]
 27      ImportRepository.add(job=ImportJob())    [app/repositories/history.py:38]
 28      SQL  INSERT INTO import_jobs (wallet_id, uploaded_by_id, filename, content, status, total_rows, added, skipped, problems, finished_at) VALUES (...) RETURNING import_jobs.id, ...
 29           params (1, 3, 'statement.csv', <181 bytes>, ...)
 30      BaseService.record(wallet_id=1, actor_id=3, action='import.started', entity_type='import', entity_id=1, summary='Arjun started importing statement.csv', changes=None)    [app/services/base.py:57]
 31      BaseService.commit()    [app/services/base.py:73]
 32        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
 33             params (1, 3, 'import.started', 'import', ...)
 34        SQL  COMMIT
 35      -> ImportOut(id=1, filename='statement.csv', status='pending', total_rows=0, added=0, skipped=0, ...)
 36    -> ImportOut(id=1, filename='statement.csv', status='pending', total_rows=0, added=0, skipped=0, ...)
 37  run_import(job_id=1, today=2027-01-15)    [app/services/imports.py:198]
 38    ImportService.__init__()    [app/services/imports.py:92]
 39      BaseService.__init__()    [app/services/base.py:53]
 40    ImportService.process(job_id=1, today=2027-01-15)    [app/services/imports.py:117]
 41      ImportRepository.get(job_id=1)    [app/repositories/history.py:42]
 42        SQL  BEGIN
 43        SQL  SELECT import_jobs.id, import_jobs.wallet_id, ... (12 columns) FROM import_jobs WHERE import_jobs.id = $1::INTEGER
 44             params (1)
 45        -> ImportJob(id=1)
 46      ImportService._process(job=ImportJob(id=1), today=2027-01-15)    [app/services/imports.py:133]
 47        read_rows(filename='statement.csv', content=<181 bytes>)    [app/services/imports.py:35]
 48          read_rows.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/imports.py:56]
 49          read_rows.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/imports.py:56]
 50          read_rows.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/imports.py:56]
 51          read_rows.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/imports.py:56]
 52          read_rows.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/imports.py:56]
 53          -> [{date: '2026-12-02', description: 'Milk', amount: '60', category: 'Groceries'}, {date: '03/12/2026', description: 'Electricity bill', amount: '1,500.50', category: 'electricity'}, {date: '2026-12-04', description: '', amount: '100', category: ''}, {date: '2026-12-05', description: 'Refund', amount: '-50', category: ''}, ...]
 54        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 55          SQL  UPDATE import_jobs SET status=$1::VARCHAR, total_rows=$2::INTEGER WHERE import_jobs.id = $3::INTEGER
 56               params ('running', 5, 1)
 57          SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
 58               params (1)
 59          -> {1: 'owner', 2: 'member', 3: 'member'}
 60        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
 61          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
 62               params (1, 'viewer', 'owner', 0, ...)
 63          -> [1, 2, 3]
 64        CategoryRepository.for_wallet(wallet_id=1)    [app/repositories/categories.py:24]
 65          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER ORDER BY categories.id
 66               params (1)
 67          -> [Category(id=1, name='Rent'), Category(id=2, name='Groceries'), Category(id=3, name='Electricity'), Category(id=4, name='Internet'), ...]
 68        parse_date(value='2026-12-02')    [app/services/imports.py:62]
 69          -> 2026-12-02
 70        parse_amount(value='60')    [app/services/imports.py:76]
 71          rupees_to_paise(text='60')    [app/domain/money.py:7]
 72            -> 6000
 73          -> 6000
 74        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-02, amount_paise=6000, description='Milk')    [app/repositories/expenses.py:121]
 75          SQL  SELECT EXISTS (SELECT * FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date = $2::DATE AND expenses.amount_paise = $3::BIGINT AND lower(expenses.description) = $4::VARCHAR) AS anon_1
 76               params (1, 2026-12-02, 6000, 'milk')
 77          -> False
 78        compute_shares(total_paise=6000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=2, value=0), ShareInput(user_id=3, value=0)], payer_id=3)    [app/domain/splits.py:27]
 79          -> {1: 2000, 2: 2000, 3: 2000}
 80        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
 81        SQL  INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_bill_id, occurrence_date, import_id, deleted, version) VALUES (...) RETURNING expenses.id, ...
 82             params (1, 'Milk', 6000, 2026-12-02, ...)
 83        SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
 84             params (23, 1, 0, 2000, ...)
 85        parse_date(value='03/12/2026')    [app/services/imports.py:62]
 86          -> 2026-12-03
 87        parse_amount(value='1,500.50')    [app/services/imports.py:76]
 88          rupees_to_paise(text='1,500.50')    [app/domain/money.py:7]
 89            -> 150050
 90          -> 150050
 91        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-03, amount_paise=150050, description='Electricity bill')    [app/repositories/expenses.py:121]
 92          SQL  SELECT EXISTS (SELECT * FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date = $2::DATE AND expenses.amount_paise = $3::BIGINT AND lower(expenses.description) = $4::VARCHAR) AS anon_1
 93               params (1, 2026-12-03, 150050, 'electricity bill')
 94          -> False
 95        compute_shares(total_paise=150050, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=2, value=0), ShareInput(user_id=3, value=0)], payer_id=3)    [app/domain/splits.py:27]
 96          -> {1: 50016, 2: 50016, 3: 50018}
 97        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
 98        SQL  INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_bill_id, occurrence_date, import_id, deleted, version) VALUES (...) RETURNING expenses.id, ...
 99             params (1, 'Electricity bill', 150050, 2026-12-03, ...)
100        SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
101             params (24, 1, 0, 50016, ...)
102        parse_date(value='2026-12-04')    [app/services/imports.py:62]
103          -> 2026-12-04
104        parse_date(value='2026-12-05')    [app/services/imports.py:62]
105          -> 2026-12-05
106        parse_amount(value='-50')    [app/services/imports.py:76]
107          rupees_to_paise(text='-50')    [app/domain/money.py:7]
108            -> -5000
109          !! ValueError: amount is not a positive number
110        parse_date(value='2026-12-06')    [app/services/imports.py:62]
111          -> 2026-12-06
112        parse_amount(value='80')    [app/services/imports.py:76]
113          rupees_to_paise(text='80')    [app/domain/money.py:7]
114            -> 8000
115          -> 8000
116        ExpenseRepository.is_duplicate(wallet_id=1, expense_date=2026-12-06, amount_paise=8000, description='Snacks')    [app/repositories/expenses.py:121]
117          SQL  SELECT EXISTS (SELECT * FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date = $2::DATE AND expenses.amount_paise = $3::BIGINT AND lower(expenses.description) = $4::VARCHAR) AS anon_1
118               params (1, 2026-12-06, 8000, 'snacks')
119          -> False
120        compute_shares(total_paise=8000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=2, value=0), ShareInput(user_id=3, value=0)], payer_id=3)    [app/domain/splits.py:27]
121          -> {1: 2666, 2: 2666, 3: 2668}
122        ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
123        SQL  INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_bill_id, occurrence_date, import_id, deleted, version) VALUES (...) RETURNING expenses.id, ...
124             params (1, 'Snacks', 8000, 2026-12-06, ...)
125        SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
126             params (25, 1, 0, 2666, ...)
127        ConnectionManager.to_wallet(wallet_id=1, message={type: 'import_progress', import_id: 1, row: 5, total: 5})    [app/core/realtime.py:35]
128          ConnectionManager.send(channel='wallet:1', message={type: 'import_progress', import_id: 1, row: 5, total: 5})    [app/core/realtime.py:26]
129        UserRepository.names(user_ids={3})    [app/repositories/users.py:29]
130          SQL  UPDATE import_jobs SET status=$1::VARCHAR, added=$2::INTEGER, skipped=$3::INTEGER, problems=$4::JSON, finished_at=$5::TIMESTAMP WITH TIME ZONE WHERE import_jobs.id = $6::INTEGER
131               params ('done', 3, 2, '[{"row": 4, "reason": "empty descript...', ...)
132          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
133               params (3)
134          -> {3: 'Arjun'}
135        BaseService.record(wallet_id=1, actor_id=3, action='import.finished', entity_type='import', entity_id=1, summary='Arjun imported statement.csv: 3 added...', changes=None)    [app/services/base.py:57]
136        check_budget(service=ImportService, wallet_id=1, category_id=8, day=2026-12-01)    [app/services/budgets.py:28]
137          BudgetRepository.for_category(wallet_id=1, category_id=8)    [app/repositories/budgets.py:26]
138            SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
139                 params (1, 3, 'import.finished', 'import', ...)
140            SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
141                 params (1, 8)
142        check_budget(service=ImportService, wallet_id=1, category_id=3, day=2026-12-01)    [app/services/budgets.py:28]
143          BudgetRepository.for_category(wallet_id=1, category_id=3)    [app/repositories/budgets.py:26]
144            SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
145                 params (1, 3)
146        check_budget(service=ImportService, wallet_id=1, category_id=2, day=2026-12-01)    [app/services/budgets.py:28]
147          BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
148            SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
149                 params (1, 2)
150            -> Budget(id=1)
151          month_bounds(day=2026-12-01)    [app/services/base.py:15]
152            -> (2026-12-01, 2027-01-01, '2026-12')
153          ExpenseRepository.spent_by_category(wallet_id=1, start=2026-12-01, end=2027-01-01)    [app/repositories/expenses.py:84]
154            SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
155                 params (1, 2026-12-01, 2027-01-01)
156            -> {2: 6000, 3: 150050, 8: 8000}
157          CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
158            SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
159                 params (1, 2)
160            -> Category(id=2, name='Groceries')
161        BaseService.notify(user_ids=[3], wallet_id=1, kind='import_done', message='Arjun imported statement.csv: 3 added...', link='/wallets/1/import')    [app/services/base.py:63]
162        BaseService.broadcast(wallet_id=1, message={type: 'import_finished', import_id: 1, status: 'done', added: 3})    [app/services/base.py:69]
163        BaseService.commit()    [app/services/base.py:73]
164          SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
165               params (3, 1, 'import_done', 'Arjun imported statement.csv: 3 added...', ...)
166          SQL  COMMIT
167          ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'import_done', message: 'Arjun imported statement.csv: 3 added...'})    [app/core/realtime.py:39]
168            ConnectionManager.send(channel='user:3', message={type: 'notification', kind: 'import_done', message: 'Arjun imported statement.csv: 3 added...'})    [app/core/realtime.py:26]
169          ConnectionManager.to_wallet(wallet_id=1, message={type: 'import_finished', import_id: 1, status: 'done', added: 3})    [app/core/realtime.py:35]
170            ConnectionManager.send(channel='wallet:1', message={type: 'import_finished', import_id: 1, status: 'done', added: 3})    [app/core/realtime.py:26]
171  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `upload_statement` ([`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 27): saves the file and answers at once; the rows are processed after the response (fastapi doc 08 section 9)
- Line 22 — `ImportService.start` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 100): checks the file type and size, saves it, and answers straight away; processing happens after the response
- Line 27 — `ImportRepository.add` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 38): stages a new import
- Line 28 — SQL `INSERT INTO import_jobs (wallet_id, uploaded_by_id, filename, content, status, total_rows, added, skipped, problems, finished_at) VALUES (...) RETURNI...`: adds one or more rows to `import_jobs`.
- Line 37 — `run_import` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 198): the background task: its own session, because the request's session is closed by now
- Line 40 — `ImportService.process` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 117): turns each good row into an expense; one transaction, so a crash adds nothing
- Line 41 — `ImportRepository.get` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 42): one import by id
- Line 43 — SQL `SELECT import_jobs.id, import_jobs.wallet_id, ... (12 columns) FROM import_jobs WHERE import_jobs.id = $1::INTEGER`: reads rows of `import_jobs` where import_jobs.id = $1::INTEGER.
- Line 46 — `ImportService._process` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 133): the row loop; raises BadFile for a file that can't be used at all
- Line 47 — `read_rows` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 35): csv or xlsx -> a list of {column name in lower case: value}, empty rows dropped
- Line 48 — `read_rows.<locals>.<genexpr>` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 56): a one-line loop inside `read_rows`: it is true for a row of the file that has at least one value that is not empty, so a fully empty row is dropped.
- Line 55 — SQL `UPDATE import_jobs SET status=$1::VARCHAR, total_rows=$2::INTEGER WHERE import_jobs.id = $3::INTEGER`: changes rows of `import_jobs`: status=$1::VARCHAR, total_rows=$2::INTEGER WHERE import_jobs.id = $3::INTEGER.
- Line 68 — `parse_date` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 62): an excel date, or text as 2027-01-31, 31/01/2027 or 31-01-2027
- Line 70 — `parse_amount` ([`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 76): an excel number or text like "1,250.50" -> paise; must be positive
- Line 71 — `rupees_to_paise` ([`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown), line 7): turns "900", "900.5" or "900.50" into 90050 paise; raises ValueError for anything else
- Line 74 — `ExpenseRepository.is_duplicate` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 121): true if a non-deleted expense with the same date, amount and description already exists
- Line 75 — SQL `SELECT EXISTS (SELECT * FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date = $2::DATE AND ex...`: reads rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date = $2::DATE AND expenses.amount_paise = $3::BIGINT AND lower(expenses.description) = $4::VARCHAR) AS anon_1.
- Line 130 — SQL `UPDATE import_jobs SET status=$1::VARCHAR, added=$2::INTEGER, skipped=$3::INTEGER, problems=$4::JSON, finished_at=$5::TIMESTAMP WITH TIME ZONE WHERE i...`: changes rows of `import_jobs`: status=$1::VARCHAR, added=$2::INTEGER, skipped=$3::INTEGER, problems=$4::JSON, finished_at=$5::TIMESTAMP WITH TIME ZONE .

*The response the browser got:*

```text
202 Accepted
x-request-id: 379c2880
x-process-time: 16.4ms

{"id":1,"filename":"statement.csv","status":"pending","total_rows":0,"added":0,"skipped":0,"problems":[],"uploaded_by_id":3,"created_at":"2026-12-14T16:20:51.309037Z","finished_at":null}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/imports` | 200 | 30 | 4 | button 31 ("Opening the Import tab") |
| 3 | arjun | `GET /wallets/1/imports` | 200 | 30 | 4 | button 31 ("Opening the Import tab") |
| 4 | arjun | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 5 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |
| 6 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
arjun  /ws/me           in  {"type":"notification","kind":"import_done","message":"Arjun imported statement.csv: 3 added, 2 skipped"}
priya  /ws/wallets/1    in  {"type":"import_progress","import_id":1,"row":5,"total":5}
priya  /ws/wallets/1    in  {"type":"import_finished","import_id":1,"status":"done","added":3}
arjun  /ws/wallets/1    in  {"type":"import_progress","import_id":1,"row":5,"total":5}
arjun  /ws/wallets/1    in  {"type":"import_finished","import_id":1,"status":"done","added":3}
ravi   /ws/wallets/1    in  {"type":"import_progress","import_id":1,"row":5,"total":5}
ravi   /ws/wallets/1    in  {"type":"import_finished","import_id":1,"status":"done","added":3}
```

**What to notice:**

- The answer comes **before** the work: `202 Accepted`, `{"id":1,"filename":"statement.csv","status":"pending","total_rows":0,...}`. `202` means "received, not finished yet". `total_rows` is still `0` and the status is `pending`; the real numbers come later.
- The trace shows two halves. Trace lines 21 to 36 are the route and `ImportService.start`: the file is read (line 31 of the route, at most `max_import_bytes + 1` bytes, so a too-big file is noticed without reading all of it), one row is inserted into `import_jobs`, the history line `import.started` is recorded and the transaction commits. Line 37, `run_import(job_id=1)`, is the **background task**: `background.add_task` (line 33 of the route) made FastAPI run it after the response was sent, and it opens its **own** database session, which is why `ImportService.__init__` appears again.
- Lines 40 to 53 of the trace: `process`, `_process` and `read_rows`, which turns the file into a list of rows. Then every row goes through the same small steps: `parse_date` (accepts `DD/MM/YYYY`, so `03/12/2026` is 3 December 2026), `parse_amount` (which calls `rupees_to_paise`, so `"1,500.50"` becomes `150050`), `is_duplicate` (a row with the same date, amount and description as an expense already in the wallet, or as an earlier row of the same file, is skipped as a `duplicate`), `compute_shares` (the split between the people, with the payer taking the leftover paise) and then the `INSERT` statements of the expense and its shares.
- Row 4 (empty description) and row 5 (`-50`) never reach the `INSERT`: the code raises an error for them (`ValueError: amount is not a positive number` for the refund) and the service writes them into `problems` instead of stopping. The row numbers count the header line as row 1.
- Line 127 of the trace is the one place where a message is sent **before** the commit: `ConnectionManager.to_wallet(... 'import_progress' ... row 5 of 5)`. Progress is not saved data, so it does not wait for the commit. It is sent when `(number - 1) % 10 == 0` or on the last row, which is why a 5-row file sends exactly one, at row 5.
- Lines 135 to 162: the history line `import.finished`, then `check_budget` for the three categories that received an expense (ids 8, 3 and 2: Other, Electricity, Groceries), then `notify([3])` for Arjun. Lines 163 to 170: `COMMIT`, then `to_user(3)` and `to_wallet(... 'import_finished')`.
- Before any row is read, `start` checks the rules of the file itself (trace lines 21 to 36): the person must handle money (`require_money_role`), the wallet must be open, and the name must end in `.csv` or `.xlsx`, the file must not be empty and must not be larger than 1 MB. A file that breaks one of these is refused with an error at once and no background task is queued.
- The category `electricity` was written in small letters and still matched the wallet's `Electricity`, because the match ignores case; a category that does not exist at all falls back to `Other`.
- The last request of the table below, `GET /wallets/1/imports`, returns `"status":"done","total_rows":5,"added":3,"skipped":2` and `"problems":[{"row":4,"reason":"empty description"},{"row":5,"reason":"amount is not a positive number"}]`.
- Three browsers received the live frames. Priya, Arjun and Ravi each got `{"type":"import_progress","import_id":1,"row":5,"total":5}` and then `{"type":"import_finished","import_id":1,"status":"done","added":3}`; Arjun's bell socket (`/ws/me`) also got `{"type":"notification","kind":"import_done","message":"Arjun imported statement.csv: 3 added, 2 skipped"}`.
- `import_progress` does **not** bump `version` (WalletLayout line 52 returns early), so it never reloads a table; `import_finished` does, which is why Ravi's Recurring tab and Priya's dashboard in the table below reloaded their data.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/import
Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Import a statement A .csv or .xlsx file up to 1 MB and 1,000 rows, with columns date, description, amount and (optional) category. Each row becomes an expense paid by you and split equally between the owners and members. Upload When File Status Added Skipped 14 Dec 2026, 4:20 pm statement.csv done 3 2 (show)
```

**33. Clicking an import row (show the problems)**

Arjun clicks the row of `statement.csv`, whose last cell says `2 (show)`.

**The code:** from [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), lines 59 to 71:

```text
59                <tr onClick={() => setOpen(open === job.id ? null : job.id)} className="clickable">
60                  <td>{formatDateTime(job.created_at)}</td>
61                  <td>{job.filename}</td>
62                  <td>{job.status}</td>
63                  <td className="num">{job.added}</td>
64                  <td className="num">{job.skipped}{job.problems.length > 0 && " (show)"}</td>
65                </tr>
66                {open === job.id && job.problems.map((p) => (
67                  <tr key={`${job.id}-${p.row}`} className="detail">
68                    <td />
69                    <td colSpan={4}>{p.row > 0 ? `Row ${p.row}: ` : ""}{p.reason}</td>
70                  </tr>
71                ))}
```

**What each part does:**

- Line 59: the `onClick` of the row: `setOpen(open === job.id ? null : job.id)`. If this row is already open the click closes it, otherwise it opens this one.
- Line 64: the text ` (show)` appears next to the skipped number only when the job has problems (`job.problems.length > 0`).
- Lines 66 to 71: while `open === job.id`, one extra row per problem is drawn under the job: `Row 4: empty description` and `Row 5: amount is not a positive number`. A problem whose row number is 0 or less (a problem of the file as a whole) is drawn without the `Row n:` start (line 69).

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

- No request is sent: this button only changes what the screen shows, using data the page already has.

**What to notice:**

- **No request is sent.** The problems arrived with the list in the previous step (`problems` is part of each import in the JSON). The click only changes the state `open`, so the lists of requests below are empty.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/import
Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Import a statement A .csv or .xlsx file up to 1 MB and 1,000 rows, with columns date, description, amount and (optional) category. Each row becomes an expense paid by you and split equally between the owners and members. Upload When File Status Added Skipped 14 Dec 2026, 4:20 pm statement.csv done 3 2 (show) Row 4: empty description Row 5: amount is not a positive number
```

### Connecting back

[`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement) is explained line by line in doc 3; the route is [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) and the work is [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background). [react doc 06 section 6](../../react/docs/06%20talking%20to%20the%20backend.md#6-uploading-a-file-with-formdata) explains how a file travels in a form, and [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop) of this doc explains the live messages that arrive while the work runs.

---

## 16. Screen 11: Members, invites and wallet settings

### Simple version

The page lists the people of the wallet with their roles and balances, lets the owner invite, change roles, remove people or hand over the wallet, and holds the settings of the wallet: its name, its categories and the archive switch.

### Real-life example

The notice board of a flat: who lives here, who may sign for the bills, who has been invited to move in, and the rules written at the top.

### Real-world use case

Roles are how a shared tool decides who may do what. The rule worth learning here is the one that stops a person with unpaid money from leaving, because that keeps the books honest.

### Technical deep dive

Everything here is a request to change the **people** or the **wallet itself**, and almost every button works the same way: the function `act` (lines 25 to 34) asks for confirmation if the button has a question, sends the request, and then calls `reloadAll()` or shows the error. After a success, the backend also sends a live message, so every other open browser reloads as well.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 11 to 34:

```text
 11  export function MembersPage() {
 12    const { wallet, categories, version, owner, me, reloadAll } = useWallet();
 13    // loaded here, not taken from the wallet context, because balances change with every expense
 14    const members = useLoad(() => api.members(wallet.id), [wallet.id, version]);
 15    const invites = useLoad(() => api.walletInvites(wallet.id), [wallet.id, version]);
 16    const [username, setUsername] = useState("");
 17    const [role, setRole] = useState<Role>("member");
 18    const [newCategory, setNewCategory] = useState("");
 19    const [name, setName] = useState(wallet.name);
 20    const [error, setError] = useState<string | null>(null);
 21    const navigate = useNavigate();
 22    const editable = owner && !wallet.archived;
 23  
 24    // runs any change, shows its error if it fails, and reloads on success
 25    const act = async (action: () => Promise<unknown>, confirmText?: string) => {
 26      if (confirmText && !window.confirm(confirmText)) return;
 27      setError(null);
 28      try {
 29        await action();
 30        reloadAll();
 31      } catch (err) {
 32        setError((err as Error).message);
 33      }
 34    };
```

**34. Opening the Members tab**

Ravi, alone in the wallet, opens the Members tab.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 12 to 22:

```text
 12    const { wallet, categories, version, owner, me, reloadAll } = useWallet();
 13    // loaded here, not taken from the wallet context, because balances change with every expense
 14    const members = useLoad(() => api.members(wallet.id), [wallet.id, version]);
 15    const invites = useLoad(() => api.walletInvites(wallet.id), [wallet.id, version]);
 16    const [username, setUsername] = useState("");
 17    const [role, setRole] = useState<Role>("member");
 18    const [newCategory, setNewCategory] = useState("");
 19    const [name, setName] = useState(wallet.name);
 20    const [error, setError] = useState<string | null>(null);
 21    const navigate = useNavigate();
 22    const editable = owner && !wallet.archived;
```

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 53 to 67:

```text
 53        <table>
 54          <thead><tr><th>Person</th><th>Role</th><th className="num">Balance</th><th /></tr></thead>
 55          <tbody>
 56            {members.data?.map((m) => (
 57              <tr key={m.user_id}>
 58                <td>{m.display_name} <span className="muted">@{m.username}</span>{m.user_id === me && " (you)"}</td>
 59                <td>
 60                  {editable && m.role !== "owner" ? (
 61                    <select value={m.role} onChange={(e) => act(() => api.changeRole(wallet.id, m.user_id, e.target.value as Role))}>
 62                      <option value="member">member</option>
 63                      <option value="viewer">viewer</option>
 64                    </select>
 65                  ) : <span className={`role ${m.role}`}>{m.role}</span>}
 66                </td>
 67                <td className="num"><Money paise={m.balance_paise} signed /></td>
```

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 84 to 92:

```text
 84        <section className="card">
 85          <h2>Pending invites</h2>
 86          {invites.data?.length === 0 && <p className="muted">None.</p>}
 87          {invites.data?.map((i) => (
 88            <div className="row" key={i.id}>
 89              <span className="grow">@{i.username} as {i.role}, invited by {i.invited_by_name}</span>
 90              {editable && <button className="link" onClick={() => act(() => api.cancelInvite(wallet.id, i.id))}>Cancel</button>}
 91            </div>
 92          ))}
```

**What each part does:**

- Lines 14 and 15: two loads, the members (with balances) and the pending invites, both re-run when `version` changes. They are loaded **here** and not taken from the wallet context, because balances change with every expense (the comment on line 13).
- Line 22: `editable = owner && !wallet.archived`. Every button that changes something is drawn only when this is true, so a member or a viewer sees the table and nothing to press, and so does the owner of an archived wallet.
- Lines 56 to 67: one row per person. The role is a `<select>` for an owner looking at somebody else (line 60), and plain text otherwise; the balance is drawn by `Money` with `signed`.
- Lines 86 and 87: with no invites the page says `None.`

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/members`*

```text
GET http://localhost:8000/wallets/1/members
Origin: http://localhost:5173
Authorization: Bearer <token>
```

This request has the same shape (method, path pattern and status) as the one first printed in button 4 ("Create wallet button"); it is printed again because it is the request this button exists for, and the values differ.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  list_members(access=WalletAccess(wallet=1, user=1, role=OWNER), service=MemberService)    [app/api/members.py:26]
22    MemberService.list_members(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/members.py:27]
23      load_balances(wallet_id=1)    [app/services/base.py:40]
24        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
25          SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
26               params (1)
27          -> {}
28        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
29          SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
30               params (1)
31          -> {}
32        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
33          SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
34               params (1)
35          -> ({}, {})
36        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
37          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
38               params (1, 'viewer', 'owner', 0, ...)
39          -> [1]
40        compute_balances(paid={}, owed={}, sent={}, received={}, people=[1])    [app/domain/balances.py:13]
41          -> {1: 0}
42        -> {1: 0}
43      WalletRepository.list_members(wallet_id=1)    [app/repositories/wallets.py:42]
44        SQL  SELECT memberships.id, memberships.wallet_id, ... (11 columns) FROM memberships JOIN users ON users.id = memberships.user_id WHERE memberships.wallet_id = $1::INTEGER ORDER BY CASE memberships.role WHEN $2::VARCHAR THEN $3::INTEGER WHEN $4::VARCHAR THEN $5:...
45             params (1, 'owner', 0, 'member', ...)
46        -> [(Membership(id=1, role='owner'), User(id=1, username='ravi'))]
47      -> [MemberOut(user_id=1, username='ravi', display_name='Ravi'...)]
48    -> [MemberOut(user_id=1, username='ravi', display_name='Ravi'...)]
49  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
50  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 2608d396
x-process-time: 32.6ms

[{"user_id":1,"username":"ravi","display_name":"Ravi","role":"owner","balance_paise":0}]
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 3 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 4 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

**What to notice:**

- The trace of `GET /wallets/1/members` is printed in full in [section 3](04%20frontend%20to%20backend_1.md#3-the-path-of-one-request): it has 50 lines and shows how a request goes through every layer. Here it matters because the **balance** column comes from it: `MemberService.list_members` calls `load_balances` **once** for the whole wallet (the same function the Balances tab uses, so the numbers can never disagree) and then looks each person's number up.
- Ravi is the only person, so the balance column shows `₹0.00` and the invites table says `None.` (the recorded text of the screen below).
- Both requests are sent twice in development (`StrictMode`) and the wallet layout above also loads the members once more for its own `members` state; the table of requests shows each shape once.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER ₹0.00 Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**35. Invite button**

Ravi types `priya` in the box, leaves the role on `as member` and presses **Invite**.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 36 to 42:

```text
 36    const invite = (event: FormEvent) => {
 37      event.preventDefault();
 38      act(async () => {
 39        await api.invite(wallet.id, username, role);
 40        setUsername("");
 41      });
 42    };
```

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 93 to 102:

```text
 93          {editable && (
 94            <form className="row" onSubmit={invite}>
 95              <input placeholder="username" value={username} onChange={(e) => setUsername(e.target.value)} required />
 96              <select value={role} onChange={(e) => setRole(e.target.value as Role)}>
 97                <option value="member">as member</option>
 98                <option value="viewer">as viewer</option>
 99              </select>
100              <button>Invite</button>
101            </form>
102          )}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 48 to 48:

```text
 48    invite: (id: number, username: string, role: Role) => request<Invite>("POST", `${w(id)}/invites`, { username, role }),
```

**What each part does:**

- Line 37: `event.preventDefault()` stops the browser from reloading the page.
- Line 39: `api.invite(wallet.id, username, role)` sends `POST /wallets/1/invites` with `{"username":"priya","role":"member"}`.
- Line 40: on success the box is emptied. `act` then calls `reloadAll()` (line 30), which loads the members, invites and wallet again.
- Line 95: the box has `required`, so an empty box never reaches `invite`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets/1/invites`*

```text
POST http://localhost:8000/wallets/1/invites
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"username":"priya","role":"member"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/invites` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_invites()    [app/api/members.py:17]
18    InviteService.__init__()    [app/services/members.py:118]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> InviteService
21  invite(data=InviteCreate(username='priya', role='member'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=InviteService)    [app/api/members.py:56]
22    InviteService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=InviteCreate(username='priya', role='member'))    [app/services/members.py:123]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='invite people')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      UserRepository.get_by_username(username='priya')    [app/repositories/users.py:21]
26        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR
27             params ('priya')
28        -> User(id=2, username='priya')
29      WalletRepository.get_membership(wallet_id=1, user_id=2)    [app/repositories/wallets.py:38]
30        SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
31             params (1, 2)
32      InviteRepository.pending(wallet_id=1, user_id=2)    [app/repositories/invites.py:25]
33        SQL  SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.wallet_id = $1::INTEGER AND invites.user_id = $2::INTEGER AND invites.status = $3::VARCHAR
34             params (1, 2, 'pending')
35      InviteRepository.add(invite=Invite(role='member'))    [app/repositories/invites.py:17]
36      SQL  INSERT INTO invites (wallet_id, user_id, invited_by_id, role, status) VALUES (...) RETURNING invites.id, ...
37           params (1, 2, 1, 'member', ...)
38      BaseService.record(wallet_id=1, actor_id=1, action='invite.sent', entity_type='invite', entity_id=1, summary='Ravi invited Priya as member', changes=None)    [app/services/base.py:57]
39      BaseService.notify(user_ids=[2], wallet_id=1, kind='invite', message='Ravi invited you to Flat 302', link='/')    [app/services/base.py:63]
40      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
41      BaseService.commit()    [app/services/base.py:73]
42        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
43             params (1, 1, 'invite.sent', 'invite', ...)
44        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
45             params (2, 1, 'invite', 'Ravi invited you to Flat 302', ...)
46        SQL  COMMIT
47        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'invite', message: 'Ravi invited you to Flat 302'})    [app/core/realtime.py:39]
48          ConnectionManager.send(channel='user:2', message={type: 'notification', kind: 'invite', message: 'Ravi invited you to Flat 302'})    [app/core/realtime.py:26]
49        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
50          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
51      -> InviteOut(id=1, wallet_id=1, wallet_name='Flat 302', user_id=2, username='priya', invited_by_name='Ravi', ...)
52    -> InviteOut(id=1, wallet_id=1, wallet_name='Flat 302', user_id=2, username='priya', invited_by_name='Ravi', ...)
53  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `invite` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 56): invite a username (owner)
- Line 22 — `InviteService.create` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 123): the owner invites a username as member or viewer
- Line 32 — `InviteRepository.pending` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 25): the pending invite for this person in this wallet, if there is one
- Line 33 — SQL `SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.wallet_id = $1::INTEGER AND invites.user_id = $2::INTEGER AND invites...`: reads rows of `invites` where invites.wallet_id = $1::INTEGER AND invites.user_id = $2::INTEGER AND invites.status = $3::VARCHAR.
- Line 35 — `InviteRepository.add` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 17): stages a new invite
- Line 36 — SQL `INSERT INTO invites (wallet_id, user_id, invited_by_id, role, status) VALUES (...) RETURNING invites.id, ...`: adds one or more rows to `invites`.

*The response the browser got:*

```text
201 Created
x-request-id: c8f3b330
x-process-time: 21.5ms

{"id":1,"wallet_id":1,"wallet_name":"Flat 302","user_id":2,"username":"priya","invited_by_name":"Ravi","role":"member","status":"pending","created_at":"2026-12-14T16:19:39.864991Z"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets` | 200 | 24 | 2 | button 1 ("Log in button") |
| 3 | priya | `GET /invites` | 200 | 26 | 2 | button 1 ("Log in button") |
| 4 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 5 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/invites` | 200 | 34 | 4 | button 5 ("Accept button") |
| 7 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 9 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 10 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/invites` | 200 | 34 | 4 | button 5 ("Accept button") |
| 12 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 13 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/me           in  {"type":"notification","kind":"invite","message":"Ravi invited you to Flat 302"}
ravi   /ws/wallets/1    in  {"type":"members_changed"}
```

**What to notice:**

- The response is `201 Created` with the invite: `{"id":1,"wallet_id":1,"wallet_name":"Flat 302","user_id":2,"username":"priya","invited_by_name":"Ravi","role":"member","status":"pending",...}`.
- The rules, in the order of the trace (`InviteService.create`): `require_owner` (only the owner invites), `ensure_open` (not an archived wallet), `get_by_username` (the person must exist; the search ignores capital letters), `get_membership` (not already in the wallet), `InviteRepository.pending` (no second pending invite for the same person). Only then does `InviteRepository.add` run and the `INSERT INTO invites`.
- The history line `invite.sent` ("Ravi invited Priya as member"), a notification for Priya (`kind invite`, "Ravi invited you to Flat 302") and the live message `members_changed` are **queued**, and `BaseService.commit()` writes the first two and commits; only after `COMMIT` are the messages sent: `to_user(2)` and `to_wallet(1)`. This is the outbox pattern explained in [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop).
- Two frames arrived: Priya's `/ws/me` got `{"type":"notification","kind":"invite",...}`, which makes her bell reload (`BellProvider`, AppLayout lines 26 to 35), and Ravi's `/ws/wallets/1` got `members_changed`. This is why Priya's requests in the table below are `/wallets`, `/invites` and `/notifications`, and why Ravi's own lists loaded **twice**: once for `reloadAll` and once for the live message.
- Priya's screen afterwards shows the invite card: `Ravi invited you to Flat 302 as member  Accept  Decline`, the starting point of button 5 ("Accept button", in [section 8](04%20frontend%20to%20backend_2.md#8-screen-3-my-wallets)).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
ravi: Flat 302 OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER ₹0.00 Pending invites @priya as member, invited by Ravi Cancel as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
priya: My wallets Invites waiting for you Ravi invited you to Flat 302 as member Accept Decline No wallets yet. Create one below, or ask someone to invite you. New wallet Name Description Create wallet
```

**36. Cancel (invite) link**

Ravi invited Meera earlier (invite id 4) and now presses **Cancel** next to `@meera as member`.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 87 to 92:

```text
 87          {invites.data?.map((i) => (
 88            <div className="row" key={i.id}>
 89              <span className="grow">@{i.username} as {i.role}, invited by {i.invited_by_name}</span>
 90              {editable && <button className="link" onClick={() => act(() => api.cancelInvite(wallet.id, i.id))}>Cancel</button>}
 91            </div>
 92          ))}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 50 to 50:

```text
 50    cancelInvite: (id: number, inviteId: number) => request<void>("DELETE", `${w(id)}/invites/${inviteId}`),
```

**What each part does:**

- Line 90: the link is drawn only when `editable`. Its `onClick` is `act(() => api.cancelInvite(wallet.id, i.id))`: no confirmation question, because a cancelled invite can simply be sent again.
- `endpoints.ts` line 50: `DELETE /wallets/1/invites/4`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `DELETE /wallets/1/invites/4`*

```text
DELETE http://localhost:8000/wallets/1/invites/4
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/invites/4` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_invites()    [app/api/members.py:17]
18    InviteService.__init__()    [app/services/members.py:118]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> InviteService
21  cancel_invite(invite_id=4, access=WalletAccess(wallet=1, user=1, role=OWNER), service=InviteService)    [app/api/members.py:68]
22    InviteService.cancel(access=WalletAccess(wallet=1, user=1, role=OWNER), invite_id=4)    [app/services/members.py:149]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='cancel invites')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      InviteRepository.get(invite_id=4)    [app/repositories/invites.py:21]
26        SQL  SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.id = $1::INTEGER
27             params (4)
28        -> Invite(id=4, role='member')
29      BaseService.record(wallet_id=1, actor_id=1, action='invite.cancelled', entity_type='invite', entity_id=4, summary='Ravi cancelled an invite', changes=None)    [app/services/base.py:57]
30      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
31      BaseService.commit()    [app/services/base.py:73]
32        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
33             params (1, 1, 'invite.cancelled', 'invite', ...)
34        SQL  UPDATE invites SET status=$1::VARCHAR WHERE invites.id = $2::INTEGER
35             params ('cancelled', 4)
36        SQL  COMMIT
37        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
38          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
39  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `cancel_invite` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 68): take back a pending invite (owner)
- Line 22 — `InviteService.cancel` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 149): the owner takes back a pending invite

*The response the browser got:*

```text
204 No Content
x-request-id: bf4f2970
x-process-time: 12.8ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 3 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | priya | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 7 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 9 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 12 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 13 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 15 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 16 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 17 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/wallets/1    in  {"type":"members_changed"}
priya  /ws/wallets/1    in  {"type":"members_changed"}
arjun  /ws/wallets/1    in  {"type":"members_changed"}
```

**What to notice:**

- The answer is `204 No Content`, and the invite is **not** deleted from the table: `InviteService.cancel` changes its status (`UPDATE invites SET status=...`), which is why the trace has `UPDATE` and no `DELETE FROM`. The invite list shows only pending invites, so it disappears from the screen.
- The rules: `require_owner`, `ensure_open`, `InviteRepository.get(invite_id=4)`, the history line `invite.cancelled` and the live message `members_changed`, which went to all three open wallet sockets (that is why Arjun's and Priya's wallet pages loaded their data again in the table below).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER ₹0.00 Arjun @arjun member viewer ₹0.00 Make ownerRemove Priya @priya member viewer ₹0.00 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**37. Changing a role (refused)**

Ravi picks `viewer` in the role box of Arjun. At this point Arjun is owed ₹637.11 by the others.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 25 to 34:

```text
 25    const act = async (action: () => Promise<unknown>, confirmText?: string) => {
 26      if (confirmText && !window.confirm(confirmText)) return;
 27      setError(null);
 28      try {
 29        await action();
 30        reloadAll();
 31      } catch (err) {
 32        setError((err as Error).message);
 33      }
 34    };
```

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 60 to 65:

```text
 60                  {editable && m.role !== "owner" ? (
 61                    <select value={m.role} onChange={(e) => act(() => api.changeRole(wallet.id, m.user_id, e.target.value as Role))}>
 62                      <option value="member">member</option>
 63                      <option value="viewer">viewer</option>
 64                    </select>
 65                  ) : <span className={`role ${m.role}`}>{m.role}</span>}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 44 to 44:

```text
 44    changeRole: (id: number, userId: number, role: Role) => request<Member>("PATCH", `${w(id)}/members/${userId}`, { role }),
```

**What each part does:**

- Line 61: `onChange` is `act(() => api.changeRole(wallet.id, m.user_id, e.target.value))`: no question, the request is sent as soon as a role is picked. It is `PATCH /wallets/1/members/3` with `{"role":"viewer"}`.
- Lines 31 and 32: the request failed, so the catch puts the backend's `detail` text into the state `error`, and line 52 draws it in the red `ErrorBox` above the table. `reloadAll()` (line 30) is **not** reached.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 5: ravi → `PATCH /wallets/1/members/3`*

```text
PATCH http://localhost:8000/wallets/1/members/3
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"role":"viewer"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/members/3` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  change_role(user_id=3, data=RoleChange(role='viewer'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=MemberService)    [app/api/members.py:32]
22    MemberService.change_role(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=3, role='viewer')    [app/services/members.py:48]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change roles')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      MemberService._other_member(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=3)    [app/services/members.py:35]
26        WalletRepository.get_membership(wallet_id=1, user_id=3)    [app/repositories/wallets.py:38]
27          SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
28               params (1, 3)
29          -> Membership(id=3, role='member')
30        UserRepository.get(user_id=3)    [app/repositories/users.py:17]
31          SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
32               params (3)
33          -> User(id=3, username='arjun')
34        -> (Membership(id=3, role='member'), User(id=3, username='arjun'))
35      MemberService._require_zero_balance(wallet_id=1, user=User(id=3, username='arjun'))    [app/services/members.py:42]
36        load_balances(wallet_id=1)    [app/services/base.py:40]
37          ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
38            SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
39                 params (1)
40            -> {1: 137000, 3: 164050}
41          ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
42            SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
43                 params (1)
44            -> {1: 100376, 3: 100339, 2: 100335}
45          ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
46            SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
47                 params (1)
48            -> ({}, {})
49          WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
50            SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
51                 params (1, 'viewer', 'owner', 0, ...)
52            -> [1, 2, 3]
53          compute_balances(paid={1: 137000, 3: 164050}, owed={1: 100376, 3: 100339, 2: 100335}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
54            -> {1: 36624, 2: -100335, 3: 63711}
55          -> {1: 36624, 2: -100335, 3: 63711}
56        format_rupees(paise=63711)    [app/domain/money.py:21]
57          -> '₹637.11'
58        AppError.__init__(detail="Settle up first: Arjun's balance is ₹...")    [app/core/errors.py:11]
59        !! Conflict: Settle up first: Arjun's balance is ₹637.11
60      !! Conflict: Settle up first: Arjun's balance is ₹637.11
61    !! Conflict: Settle up first: Arjun's balance is ₹637.11
62  SQL  ROLLBACK
63  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
64  app_error_handler(exc=Conflict(detail="Settle up first: Arjun's balance is ₹..."))    [app/core/errors.py:51]
65    -> <JSONResponse>
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `change_role` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 32): member <-> viewer (owner)
- Line 22 — `MemberService.change_role` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 48): the owner switches someone between member and viewer
- Line 25 — `MemberService._other_member` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 35): someone else's membership in this wallet, or 404
- Line 30 — `UserRepository.get` ([`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 17): one user by id
- Line 35 — `MemberService._require_zero_balance` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 42): nobody leaves or stops handling money while they still owe or are owed

*The response the browser got:*

```text
409 Conflict
x-request-id: a89ce016
x-process-time: 18.6ms

{"error":"conflict","detail":"Settle up first: Arjun's balance is ₹637.11"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 1 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 2 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 3 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 4 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |

**What to notice:**

- The answer is `409 Conflict`: `{"error":"conflict","detail":"Settle up first: Arjun's balance is ₹637.11"}`. A viewer cannot take part in the money, so a person whose balance is not zero cannot be made one.
- Trace lines 21 to 65: `change_role` runs `require_owner`, `ensure_open`, `_other_member`, then `_require_zero_balance`, which calls `load_balances` (three totals from the database and then `compute_balances`) and raises `Conflict`. The balances at that moment were paid `{1: 137000, 3: 164050}`, owed `{1: 100376, 3: 100339, 2: 100335}`, giving `{1: 36624, 2: -100335, 3: 63711}`: Arjun's 63711 paise is the ₹637.11 of the message.
- Because the error was raised before any `INSERT` or `UPDATE`, the trace ends with `ROLLBACK`, and no live message is sent: nothing changed, so nobody needs to reload.
- The app-wide error handler (`app_error_handler`) turned the `Conflict` into the JSON above, the same handler that answers every refusal in this doc.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 OWNER [tabs] Settle up first: Arjun's balance is ₹637.11 Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**38. Changing a role (allowed)**

Meera, who has a balance of ₹0.00, is made a viewer by Ravi with the same role box.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 60 to 65:

```text
 60                  {editable && m.role !== "owner" ? (
 61                    <select value={m.role} onChange={(e) => act(() => api.changeRole(wallet.id, m.user_id, e.target.value as Role))}>
 62                      <option value="member">member</option>
 63                      <option value="viewer">viewer</option>
 64                    </select>
 65                  ) : <span className={`role ${m.role}`}>{m.role}</span>}
```

**The code:** from [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), lines 48 to 65:

```text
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
```

**What each part does:**

- The same line 61 as before: `PATCH /wallets/1/members/4` with `{"role":"viewer"}`.
- Here the answer is a success, so `act` continues to line 30 and calls `reloadAll()`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1/members/4`*

```text
PATCH http://localhost:8000/wallets/1/members/4
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"role":"viewer"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/members/4` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  change_role(user_id=4, data=RoleChange(role='viewer'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=MemberService)    [app/api/members.py:32]
22    MemberService.change_role(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=4, role='viewer')    [app/services/members.py:48]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change roles')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      MemberService._other_member(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=4)    [app/services/members.py:35]
26        WalletRepository.get_membership(wallet_id=1, user_id=4)    [app/repositories/wallets.py:38]
27          SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
28               params (1, 4)
29          -> Membership(id=4, role='member')
30        UserRepository.get(user_id=4)    [app/repositories/users.py:17]
31          SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
32               params (4)
33          -> User(id=4, username='meera')
34        -> (Membership(id=4, role='member'), User(id=4, username='meera'))
35      MemberService._require_zero_balance(wallet_id=1, user=User(id=4, username='meera'))    [app/services/members.py:42]
36        load_balances(wallet_id=1)    [app/services/base.py:40]
37          ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
38            SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
39                 params (1)
40            -> {1: 137000, 3: 164050}
41          ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
42            SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
43                 params (1)
44            -> {1: 100376, 3: 100339, 2: 100335}
45          ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
46            SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
47                 params (1)
48            -> ({}, {})
49          WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
50            SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
51                 params (1, 'viewer', 'owner', 0, ...)
52            -> [1, 2, 3, 4]
53          compute_balances(paid={1: 137000, 3: 164050}, owed={1: 100376, 3: 100339, 2: 100335}, sent={}, received={}, people=[1, 2, 3, 4])    [app/domain/balances.py:13]
54            -> {1: 36624, 2: -100335, 3: 63711, 4: 0}
55          -> {1: 36624, 2: -100335, 3: 63711, 4: 0}
56      BaseService.record(wallet_id=1, actor_id=1, action='member.role_changed', entity_type='member', entity_id=4, summary='Ravi made Meera a viewer', changes={role: ['member', 'viewer']})    [app/services/base.py:57]
57      BaseService.notify(user_ids=[4], wallet_id=1, kind='role_changed', message='You are now a viewer in Flat 302', link='/wallets/1')    [app/services/base.py:63]
58      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
59      BaseService.commit()    [app/services/base.py:73]
60        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
61             params (1, 1, 'member.role_changed', 'member', ...)
62        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
63             params (4, 1, 'role_changed', 'You are now a viewer in Flat 302', ...)
64        SQL  UPDATE memberships SET role=$1::VARCHAR WHERE memberships.id = $2::INTEGER
65             params ('viewer', 4)
66        SQL  COMMIT
67        ConnectionManager.to_user(user_id=4, message={type: 'notification', kind: 'role_changed', message: 'You are now a viewer in Flat 302'})    [app/core/realtime.py:39]
68          ConnectionManager.send(channel='user:4', message={type: 'notification', kind: 'role_changed', message: 'You are now a viewer in Flat 302'})    [app/core/realtime.py:26]
69        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
70          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
71      load_balances(wallet_id=1)    [app/services/base.py:40]
72        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
73          SQL  BEGIN
74          SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
75               params (1)
76          -> {1: 137000, 3: 164050}
77        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
78          SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
79               params (1)
80          -> {1: 100376, 3: 100339, 2: 100335}
81        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
82          SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
83               params (1)
84          -> ({}, {})
85        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
86          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
87               params (1, 'viewer', 'owner', 0, ...)
88          -> [1, 2, 3]
89        compute_balances(paid={1: 137000, 3: 164050}, owed={1: 100376, 3: 100339, 2: 100335}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
90          -> {1: 36624, 2: -100335, 3: 63711}
91        -> {1: 36624, 2: -100335, 3: 63711}
92      -> MemberOut(user_id=4, username='meera', display_name='Meera', role='viewer', balance_paise=0)
93    -> MemberOut(user_id=4, username='meera', display_name='Meera', role='viewer', balance_paise=0)
94  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
95  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 64 — SQL `UPDATE memberships SET role=$1::VARCHAR WHERE memberships.id = $2::INTEGER`: changes rows of `memberships`: role=$1::VARCHAR WHERE memberships.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 822f92a2
x-process-time: 22.8ms

{"user_id":4,"username":"meera","display_name":"Meera","role":"viewer","balance_paise":0}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | meera | `GET /wallets` | 200 | 48 | 7 | button 1 ("Log in button") |
| 3 | meera | `GET /invites` | 200 | 24 | 2 | button 1 ("Log in button") |
| 4 | meera | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 5 | arjun | `GET /wallets/1/imports` | 200 | 30 | 4 | button 31 ("Opening the Import tab") |
| 6 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 8 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 9 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 10 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 12 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 13 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 15 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 16 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 17 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 18 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 20 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 21 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 22 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
meera  /ws/me           in  {"type":"notification","kind":"role_changed","message":"You are now a viewer in Flat 302"}
priya  /ws/wallets/1    in  {"type":"members_changed"}
arjun  /ws/wallets/1    in  {"type":"members_changed"}
ravi   /ws/wallets/1    in  {"type":"members_changed"}
```

**What to notice:**

- `200 OK` with the changed person: `{"user_id":4,"username":"meera","display_name":"Meera","role":"viewer","balance_paise":0}`.
- This time `_require_zero_balance` passes: `compute_balances` returns `{1: 36624, 2: -100335, 3: 63711, 4: 0}` and Meera's entry is zero.
- Then come `UPDATE memberships SET role`, the history line `member.role_changed` with the changes `{role: ['member', 'viewer']}`, and the notification for Meera (`kind role_changed`, "You are now a viewer in Flat 302"). After `COMMIT` the messages go out: Meera's bell, and `members_changed` to every open wallet socket.
- Only a change **to** viewer needs the zero balance (line 56 of the service); a change back to member does not.
- Meera's screen in the table below shows her wallet card with `my_role: viewer`, and Arjun's and Priya's pages loaded their wallet and members again for the live message.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Meera @meera member viewer ₹0.00 Remove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**39. Remove button**

Ravi presses **Remove** next to Meera, whose balance is zero.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 74 to 76:

```text
 74                  {editable && m.role !== "owner" && (
 75                    <button className="link" onClick={() => act(() => api.removeMember(wallet.id, m.user_id), `Remove ${m.display_name}?`)}>Remove</button>
 76                  )}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 45 to 45:

```text
 45    removeMember: (id: number, userId: number) => request<void>("DELETE", `${w(id)}/members/${userId}`),
```

**What each part does:**

- Line 75: `act(() => api.removeMember(wallet.id, m.user_id), "Remove Meera?")`. `act` first calls `window.confirm("Remove Meera?")` (line 26); the recording answered OK. A Cancel would stop at line 26 and send nothing.
- `endpoints.ts` line 45: `DELETE /wallets/1/members/4`, answered by `204 No Content`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `DELETE /wallets/1/members/4`*

```text
DELETE http://localhost:8000/wallets/1/members/4
Origin: http://localhost:5173
Authorization: Bearer <token>
```

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  remove_member(user_id=4, access=WalletAccess(wallet=1, user=1, role=OWNER), service=MemberService)    [app/api/members.py:38]
22    MemberService.remove(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=4)    [app/services/members.py:67]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='remove people')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      MemberService._other_member(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=4)    [app/services/members.py:35]
26        WalletRepository.get_membership(wallet_id=1, user_id=4)    [app/repositories/wallets.py:38]
27          SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
28               params (1, 4)
29          -> Membership(id=4, role='viewer')
30        UserRepository.get(user_id=4)    [app/repositories/users.py:17]
31          SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
32               params (4)
33          -> User(id=4, username='meera')
34        -> (Membership(id=4, role='viewer'), User(id=4, username='meera'))
35      MemberService._require_zero_balance(wallet_id=1, user=User(id=4, username='meera'))    [app/services/members.py:42]
36        load_balances(wallet_id=1)    [app/services/base.py:40]
37          ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
38            SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
39                 params (1)
40            -> {1: 137000, 3: 164050}
41          ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
42            SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
43                 params (1)
44            -> {1: 100376, 3: 100339, 2: 100335}
45          ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
46            SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
47                 params (1)
48            -> ({}, {})
49          WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
50            SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
51                 params (1, 'viewer', 'owner', 0, ...)
52            -> [1, 2, 3]
53          compute_balances(paid={1: 137000, 3: 164050}, owed={1: 100376, 3: 100339, 2: 100335}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
54            -> {1: 36624, 2: -100335, 3: 63711}
55          -> {1: 36624, 2: -100335, 3: 63711}
56      WalletRepository.delete_membership(membership=Membership(id=4, role='viewer'))    [app/repositories/wallets.py:69]
57      BaseService.record(wallet_id=1, actor_id=1, action='member.removed', entity_type='member', entity_id=4, summary='Ravi removed Meera', changes=None)    [app/services/base.py:57]
58      BaseService.notify(user_ids=[4], wallet_id=1, kind='removed', message='You were removed from Flat 302', link='/')    [app/services/base.py:63]
59      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
60      BaseService.commit()    [app/services/base.py:73]
61        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
62             params (1, 1, 'member.removed', 'member', ...)
63        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
64             params (4, 1, 'removed', 'You were removed from Flat 302', ...)
65        SQL  DELETE FROM memberships WHERE memberships.id = $1::INTEGER
66             params (4)
67        SQL  COMMIT
68        ConnectionManager.to_user(user_id=4, message={type: 'notification', kind: 'removed', message: 'You were removed from Flat 302'})    [app/core/realtime.py:39]
69          ConnectionManager.send(channel='user:4', message={type: 'notification', kind: 'removed', message: 'You were removed from Flat 302'})    [app/core/realtime.py:26]
70        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
71          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
72  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `remove_member` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 38): take someone out at a zero balance (owner)
- Line 22 — `MemberService.remove` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 67): the owner takes someone out, only at a zero balance
- Line 56 — `WalletRepository.delete_membership` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 69): takes someone out of the wallet
- Line 65 — SQL `DELETE FROM memberships WHERE memberships.id = $1::INTEGER`: deletes rows from `memberships`.

*The response the browser got:*

```text
204 No Content
x-request-id: c8e8f4dc
x-process-time: 24.9ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | meera | `GET /wallets` | 200 | 24 | 2 | button 1 ("Log in button") |
| 3 | meera | `GET /invites` | 200 | 24 | 2 | button 1 ("Log in button") |
| 4 | meera | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 5 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 7 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 9 | arjun | `GET /wallets/1/imports` | 200 | 30 | 4 | button 31 ("Opening the Import tab") |
| 10 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 12 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 13 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 14 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 15 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 16 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 17 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 20 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 21 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 22 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
meera  /ws/me           in  {"type":"notification","kind":"removed","message":"You were removed from Flat 302"}
priya  /ws/wallets/1    in  {"type":"members_changed"}
arjun  /ws/wallets/1    in  {"type":"members_changed"}
ravi   /ws/wallets/1    in  {"type":"members_changed"}
```

The browser showed a confirm box (`window.confirm`) saying: "Remove Meera?"; the recording clicked OK.

**What to notice:**

- Unlike an invite or an expense, a membership is really deleted: the trace has `DELETE FROM memberships`.
- The rules are the same as for a role change: owner only, an open wallet, and a balance of zero (Meera's was `0`); the owner cannot be removed ("hand over ownership first"). The history line is `member.removed`, and Meera gets a notification (`kind removed`, "You were removed from Flat 302") on her bell.
- After removal Meera's next request for `/wallets/1` is refused: see button 59 ("A person outside the wallet opens its address", in [section 20](04%20frontend%20to%20backend_6.md#20-screen-15-the-frame-around-every-screen)).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**40. Leave this wallet button (refused)**

Arjun, a member, presses **Leave this wallet** while the others still owe him ₹637.11.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 44 to 48:

```text
 44    const leave = () =>
 45      act(async () => {
 46        await api.leave(wallet.id);
 47        navigate("/");
 48      }, `Leave ${wallet.name}?`);
```

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 82 to 82:

```text
 82        {!owner && !wallet.archived && <button className="secondary" onClick={leave}>Leave this wallet</button>}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 46 to 46:

```text
 46    leave: (id: number) => request<void>("POST", `${w(id)}/leave`),
```

**What each part does:**

- Line 82: the button is drawn for everybody who is **not** the owner, in a wallet that is not archived. The owner has no Leave button: an owner must hand the wallet over first (button 46 ("Make owner button", in [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings))), and the backend refuses an owner who tries anyway.
- Line 48: the question `Leave Flat 302?`, shown by `act`; the recording answered OK.
- Line 46: `api.leave(wallet.id)`: `POST /wallets/1/leave`. If it succeeded, line 47 would take Arjun to the wallet list with `navigate("/")`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 5: arjun → `POST /wallets/1/leave`*

```text
POST http://localhost:8000/wallets/1/leave
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/leave` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 3
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (3)
 8    -> User(id=3, username='arjun')
 9  get_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=3, username='arjun'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 3)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=3, role=MEMBER)
16    -> WalletAccess(wallet=1, user=3, role=MEMBER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  leave(access=WalletAccess(wallet=1, user=3, role=MEMBER), service=MemberService)    [app/api/members.py:44]
22    MemberService.leave(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/members.py:82]
23      ensure_open(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/base.py:22]
24      MemberService._require_zero_balance(wallet_id=1, user=User(id=3, username='arjun'))    [app/services/members.py:42]
25        load_balances(wallet_id=1)    [app/services/base.py:40]
26          ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
27            SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
28                 params (1)
29            -> {1: 137000, 3: 164050}
30          ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
31            SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
32                 params (1)
33            -> {1: 100376, 3: 100339, 2: 100335}
34          ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
35            SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
36                 params (1)
37            -> ({}, {})
38          WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
39            SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
40                 params (1, 'viewer', 'owner', 0, ...)
41            -> [1, 2, 3]
42          compute_balances(paid={1: 137000, 3: 164050}, owed={1: 100376, 3: 100339, 2: 100335}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
43            -> {1: 36624, 2: -100335, 3: 63711}
44          -> {1: 36624, 2: -100335, 3: 63711}
45        format_rupees(paise=63711)    [app/domain/money.py:21]
46          -> '₹637.11'
47        AppError.__init__(detail="Settle up first: Arjun's balance is ₹...")    [app/core/errors.py:11]
48        !! Conflict: Settle up first: Arjun's balance is ₹637.11
49      !! Conflict: Settle up first: Arjun's balance is ₹637.11
50    !! Conflict: Settle up first: Arjun's balance is ₹637.11
51  SQL  ROLLBACK
52  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
53  app_error_handler(exc=Conflict(detail="Settle up first: Arjun's balance is ₹..."))    [app/core/errors.py:51]
54    -> <JSONResponse>
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `leave` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 44): leave at a zero balance (not the owner)
- Line 22 — `MemberService.leave` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 82): anyone but the owner can leave, at a zero balance

*The response the browser got:*

```text
409 Conflict
x-request-id: 3fc8cd89
x-process-time: 34.9ms

{"error":"conflict","detail":"Settle up first: Arjun's balance is ₹637.11"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 1 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 2 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 3 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 4 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |

The browser showed a confirm box (`window.confirm`) saying: "Leave Flat 302?"; the recording clicked OK.

**What to notice:**

- The answer is `409 Conflict` with `Settle up first: Arjun's balance is ₹637.11`, and `act` shows it in the red box (the screen text below). Arjun is still in the wallet and `navigate("/")` was never reached.
- The trace: `MemberService.leave` calls the same `_require_zero_balance` as button 37 ("Changing a role (refused)", in [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings)), which raises `Conflict`, and the transaction ends with `ROLLBACK`.
- An owner cannot leave at all ("Hand over ownership before leaving"), which is why line 82 draws no button for the owner.
- The rule protects the others: somebody who is owed money, or who owes it, cannot simply vanish from the calculation.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Settle up first: Arjun's balance is ₹637.11 Person Role Balance Ravi @ravi OWNER +₹366.24 Arjun @arjun (you) MEMBER +₹637.11 Priya @priya MEMBER -₹1,003.35 Leave this wallet Pending invites None.
```

**41. Rename button**

Ravi changes the name box from `Flat 302` to `Flat 302B` and presses **Rename**.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 108 to 113:

```text
108            {editable && (
109              <>
110                <form className="row" onSubmit={(e) => { e.preventDefault(); act(() => api.updateWallet(wallet.id, { name })); }}>
111                  <input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required />
112                  <button className="secondary">Rename</button>
113                </form>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 38 to 38:

```text
 38    updateWallet: (id: number, data: { name?: string; description?: string }) => request<Wallet>("PATCH", w(id), data),
```

**What each part does:**

- Line 110: the form's own handler: it stops the page reload and calls `act(() => api.updateWallet(wallet.id, { name }))`.
- Line 111: the box has `maxLength={50}` and `required`.
- `endpoints.ts` line 38: `PATCH /wallets/1` with `{"name":"Flat 302B"}`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1`*

```text
PATCH http://localhost:8000/wallets/1
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"name":"Flat 302B"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_service()    [app/api/wallets.py:13]
18    WalletService.__init__()    [app/services/wallets.py:25]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> WalletService
21  update_wallet(data=WalletUpdate(name='Flat 302B', description=None), access=WalletAccess(wallet=1, user=1, role=OWNER), service=WalletService)    [app/api/wallets.py:39]
22    WalletService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), data=WalletUpdate(name='Flat 302B', description=None))    [app/services/wallets.py:50]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action="change the wallet's details")    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      BaseService.record(wallet_id=1, actor_id=1, action='wallet.edited', entity_type='wallet', entity_id=1, summary="Ravi changed the wallet's details", changes={name: ['Flat 302', 'Flat 302B']})    [app/services/base.py:57]
26      BaseService.broadcast(wallet_id=1, message={type: 'wallet_updated'})    [app/services/base.py:69]
27      BaseService.commit()    [app/services/base.py:73]
28        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
29             params (1, 1, 'wallet.edited', 'wallet', ...)
30        SQL  UPDATE wallets SET name=$1::VARCHAR WHERE wallets.id = $2::INTEGER
31             params ('Flat 302B', 1)
32        SQL  COMMIT
33        ConnectionManager.to_wallet(wallet_id=1, message={type: 'wallet_updated'})    [app/core/realtime.py:35]
34          ConnectionManager.send(channel='wallet:1', message={type: 'wallet_updated'})    [app/core/realtime.py:26]
35      wallet_out(wallet=Wallet(id=1, name='Flat 302B'), role=Role.OWNER)    [app/services/wallets.py:16]
36        -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
37      -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
38    -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
39  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `update_wallet` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 39): rename or re-describe (owner)
- Line 22 — `WalletService.update` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 50): renames the wallet or changes its description
- Line 30 — SQL `UPDATE wallets SET name=$1::VARCHAR WHERE wallets.id = $2::INTEGER`: changes rows of `wallets`: name=$1::VARCHAR WHERE wallets.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: c21c17de
x-process-time: 20.5ms

{"id":1,"name":"Flat 302B","description":"Rent, groceries and bills","archived":false,"created_at":"2026-12-14T16:19:36.693887Z","my_role":"owner"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 9 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 10 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 11 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 12 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 13 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 15 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 16 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 17 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 18 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 20 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"wallet_updated"}
arjun  /ws/wallets/1    in  {"type":"wallet_updated"}
ravi   /ws/wallets/1    in  {"type":"wallet_updated"}
```

**What to notice:**

- `200 OK` with the wallet. The service writes the history line `wallet.edited` with `changes={name: ['Flat 302', 'Flat 302B']}`, then `UPDATE wallets SET name`, and sends the live message `wallet_updated` to all three open sockets.
- `wallet_updated` is one of the messages that bumps `metaVersion` in the wallet layout, which is what reloads the wallet itself: the new name is in the heading of every open browser (the screen text below says `Flat 302B`).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Add category Archive wallet
```

**42. Add category button**

Ravi types `Pets` in the `new category` box and presses **Add category**.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 123 to 126:

```text
123                <form className="row" onSubmit={(e) => { e.preventDefault(); act(async () => { await api.addCategory(wallet.id, newCategory); setNewCategory(""); }); }}>
124                  <input placeholder="new category" value={newCategory} onChange={(e) => setNewCategory(e.target.value)} maxLength={30} required />
125                  <button className="secondary">Add category</button>
126                </form>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 57 to 57:

```text
 57    addCategory: (id: number, name: string) => request<Category>("POST", `${w(id)}/categories`, { name }),
```

**What each part does:**

- Line 123: the handler: `await api.addCategory(wallet.id, newCategory)` and then `setNewCategory("")` empties the box; the category list itself is drawn from `categories` of the wallet context (line 115), so it changes only when the context reloads.
- Line 124: `maxLength={30}` and `required`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets/1/categories`*

```text
POST http://localhost:8000/wallets/1/categories
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"name":"Pets"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/categories` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_service()    [app/api/categories.py:12]
18    CategoryService.__init__()    [app/services/categories.py:12]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> CategoryService
21  add_category(data=CategoryCreate(name='Pets'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=CategoryService)    [app/api/categories.py:26]
22    CategoryService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=CategoryCreate(name='Pets'))    [app/services/categories.py:26]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='add categories')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      CategoryService._require_free_name(wallet_id=1, name='Pets', except_id=None)    [app/services/categories.py:20]
26        CategoryRepository.get_by_name(wallet_id=1, name='Pets')    [app/repositories/categories.py:32]
27          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND lower(categories.name) = $2::VARCHAR
28               params (1, 'pets')
29      CategoryRepository.add(category=Category(name='Pets'))    [app/repositories/categories.py:15]
30      SQL  INSERT INTO categories (wallet_id, name, hidden) VALUES (...) RETURNING categories.id, ...
31           params (1, 'Pets', False)
32      BaseService.record(wallet_id=1, actor_id=1, action='category.added', entity_type='category', entity_id=9, summary='Ravi added the category Pets', changes=None)    [app/services/base.py:57]
33      BaseService.broadcast(wallet_id=1, message={type: 'categories_changed'})    [app/services/base.py:69]
34      BaseService.commit()    [app/services/base.py:73]
35        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
36             params (1, 1, 'category.added', 'category', ...)
37        SQL  COMMIT
38        ConnectionManager.to_wallet(wallet_id=1, message={type: 'categories_changed'})    [app/core/realtime.py:35]
39          ConnectionManager.send(channel='wallet:1', message={type: 'categories_changed'})    [app/core/realtime.py:26]
40      -> CategoryOut(id=9, name='Pets', hidden=False)
41    -> CategoryOut(id=9, name='Pets', hidden=False)
42  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `add_category` ([`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 26): a new category (owner)
- Line 22 — `CategoryService.create` ([`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 26): the owner adds a category
- Line 25 — `CategoryService._require_free_name` ([`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 20): names are unique inside a wallet, ignoring case
- Line 26 — `CategoryRepository.get_by_name` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 32): case-insensitive name lookup inside one wallet
- Line 27 — SQL `SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND lower(categories.name) = $2::...`: reads rows of `categories` where categories.wallet_id = $1::INTEGER AND lower(categories.name) = $2::VARCHAR.
- Line 29 — `CategoryRepository.add` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 15): stages a new category
- Line 30 — SQL `INSERT INTO categories (wallet_id, name, hidden) VALUES (...) RETURNING categories.id, ...`: adds one or more rows to `categories`.

*The response the browser got:*

```text
201 Created
x-request-id: 3dfab642
x-process-time: 19.5ms

{"id":9,"name":"Pets","hidden":false}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 3 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 4 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 5 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 8 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 9 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 12 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 13 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 15 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 16 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 17 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 20 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"categories_changed"}
arjun  /ws/wallets/1    in  {"type":"categories_changed"}
ravi   /ws/wallets/1    in  {"type":"categories_changed"}
```

**What to notice:**

- `201 Created`: `{"id":9,"name":"Pets","hidden":false}`.
- The service first runs `_require_free_name`: a name already used in the wallet (compared without capital letters) is refused with a conflict. Then it inserts the row, records the history and sends `categories_changed`, which bumps `metaVersion` and loads the categories again in every open browser. This is how the new category reaches the dropdowns of the expense form.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Pets Hide Add category Archive wallet
```

**43. Hide (category) button**

Ravi presses **Hide** next to the new `Pets` category.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 115 to 121:

```text
115                {categories.map((c) => (
116                  <div className="row" key={c.id}>
117                    <span className={`grow ${c.hidden ? "muted" : ""}`}>{c.name}{c.hidden && " (hidden)"}</span>
118                    <button className="link" onClick={() => act(() => api.updateCategory(wallet.id, c.id, { hidden: !c.hidden }))}>
119                      {c.hidden ? "Unhide" : "Hide"}
120                    </button>
121                  </div>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 58 to 59:

```text
 58    updateCategory: (id: number, categoryId: number, data: { name?: string; hidden?: boolean }) =>
 59      request<Category>("PATCH", `${w(id)}/categories/${categoryId}`, data),
```

**What each part does:**

- Line 118: `api.updateCategory(wallet.id, c.id, { hidden: !c.hidden })`: the button sends the **opposite** of what the category is now, so the same button is `Hide` and `Unhide` (line 119).
- Line 117: a hidden category is drawn grey with `(hidden)` after its name.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1/categories/9`*

```text
PATCH http://localhost:8000/wallets/1/categories/9
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"hidden":true}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/categories/9` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_service()    [app/api/categories.py:12]
18    CategoryService.__init__()    [app/services/categories.py:12]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> CategoryService
21  update_category(category_id=9, data=CategoryUpdate(name=None, hidden=True), access=WalletAccess(wallet=1, user=1, role=OWNER), service=CategoryService)    [app/api/categories.py:32]
22    CategoryService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), category_id=9, data=CategoryUpdate(name=None, hidden=True))    [app/services/categories.py:40]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change categories')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      CategoryRepository.get(wallet_id=1, category_id=9)    [app/repositories/categories.py:28]
26        SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
27             params (1, 9)
28        -> Category(id=9, name='Pets')
29      BaseService.record(wallet_id=1, actor_id=1, action='category.edited', entity_type='category', entity_id=9, summary='Ravi changed the category Pets', changes={hidden: [False, True]})    [app/services/base.py:57]
30      BaseService.broadcast(wallet_id=1, message={type: 'categories_changed'})    [app/services/base.py:69]
31      BaseService.commit()    [app/services/base.py:73]
32        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
33             params (1, 1, 'category.edited', 'category', ...)
34        SQL  UPDATE categories SET hidden=$1::BOOLEAN WHERE categories.id = $2::INTEGER
35             params (True, 9)
36        SQL  COMMIT
37        ConnectionManager.to_wallet(wallet_id=1, message={type: 'categories_changed'})    [app/core/realtime.py:35]
38          ConnectionManager.send(channel='wallet:1', message={type: 'categories_changed'})    [app/core/realtime.py:26]
39      -> CategoryOut(id=9, name='Pets', hidden=True)
40    -> CategoryOut(id=9, name='Pets', hidden=True)
41  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `update_category` ([`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 32): rename, hide or unhide (owner)
- Line 22 — `CategoryService.update` ([`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 40): the owner renames, hides or unhides a category; old expenses keep it either way
- Line 34 — SQL `UPDATE categories SET hidden=$1::BOOLEAN WHERE categories.id = $2::INTEGER`: changes rows of `categories`: hidden=$1::BOOLEAN WHERE categories.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: a790177e
x-process-time: 15.4ms

{"id":9,"name":"Pets","hidden":true}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 3 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 4 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 5 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 8 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 9 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 11 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 12 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 13 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 15 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 16 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 17 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 18 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 19 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 20 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"categories_changed"}
arjun  /ws/wallets/1    in  {"type":"categories_changed"}
ravi   /ws/wallets/1    in  {"type":"categories_changed"}
```

**What to notice:**

- `PATCH /wallets/1/categories/9` with `{"hidden":true}` answered by `200 OK`. The history line has `changes={hidden: [False, True]}`, and `categories_changed` goes out.
- A category is hidden and not deleted so that old expenses keep their category. Hiding only removes it from the choices: the expense form and the budget and recurring forms leave hidden categories out, except the one an old expense already has (ExpenseFormPage line 87).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Pets (hidden) Unhide Add category Archive wallet
```

**44. Archive wallet button**

Ravi presses **Archive wallet**.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 129 to 132:

```text
129            <button className="secondary" onClick={() => act(() => api.archiveWallet(wallet.id, !wallet.archived),
130              wallet.archived ? undefined : "Archive this wallet? Nobody can change anything until you reopen it.")}>
131              {wallet.archived ? "Reopen wallet" : "Archive wallet"}
132            </button>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 39 to 39:

```text
 39    archiveWallet: (id: number, archived: boolean) => request<Wallet>("PUT", `${w(id)}/archive`, { archived }),
```

**What each part does:**

- Line 130: the text of the question, `Archive this wallet? Nobody can change anything until you reopen it.`. It is given to `act` only when the wallet is **not** archived yet; the recording answered OK.
- Line 129: `api.archiveWallet(wallet.id, !wallet.archived)`: `PUT /wallets/1/archive` with `{"archived":true}`. The button sends the opposite of the current state, and its label (line 131) is `Archive wallet` or `Reopen wallet`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PUT /wallets/1/archive`*

```text
PUT http://localhost:8000/wallets/1/archive
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"archived":true}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/archive` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_service()    [app/api/wallets.py:13]
18    WalletService.__init__()    [app/services/wallets.py:25]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> WalletService
21  archive_wallet(data=ArchiveIn(archived=True), access=WalletAccess(wallet=1, user=1, role=OWNER), service=WalletService)    [app/api/wallets.py:45]
22    WalletService.set_archived(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ArchiveIn(archived=True))    [app/services/wallets.py:68]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='archive the wallet')    [app/services/base.py:28]
24      BaseService.record(wallet_id=1, actor_id=1, action='wallet.archived', entity_type='wallet', entity_id=1, summary='Ravi archived the wallet', changes={archived: [False, True]})    [app/services/base.py:57]
25      BaseService.broadcast(wallet_id=1, message={type: 'wallet_updated'})    [app/services/base.py:69]
26      BaseService.commit()    [app/services/base.py:73]
27        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
28             params (1, 1, 'wallet.archived', 'wallet', ...)
29        SQL  UPDATE wallets SET archived=$1::BOOLEAN WHERE wallets.id = $2::INTEGER
30             params (True, 1)
31        SQL  COMMIT
32        ConnectionManager.to_wallet(wallet_id=1, message={type: 'wallet_updated'})    [app/core/realtime.py:35]
33          ConnectionManager.send(channel='wallet:1', message={type: 'wallet_updated'})    [app/core/realtime.py:26]
34      wallet_out(wallet=Wallet(id=1, name='Flat 302B'), role=Role.OWNER)    [app/services/wallets.py:16]
35        -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=True, created_at='2026-12-14T16:1...)
36      -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=True, created_at='2026-12-14T16:1...)
37    -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=True, created_at='2026-12-14T16:1...)
38  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `archive_wallet` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 45): archive or reopen (owner)
- Line 22 — `WalletService.set_archived` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 68): archives the wallet (read-only for everyone) or opens it again
- Line 29 — SQL `UPDATE wallets SET archived=$1::BOOLEAN WHERE wallets.id = $2::INTEGER`: changes rows of `wallets`: archived=$1::BOOLEAN WHERE wallets.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 75ad5978
x-process-time: 15.0ms

{"id":1,"name":"Flat 302B","description":"Rent, groceries and bills","archived":true,"created_at":"2026-12-14T16:19:36.693887Z","my_role":"owner"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 8 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 9 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 12 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 13 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 15 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 16 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 17 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 20 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"wallet_updated"}
arjun  /ws/wallets/1    in  {"type":"wallet_updated"}
ravi   /ws/wallets/1    in  {"type":"wallet_updated"}
```

The browser showed a confirm box (`window.confirm`) saying: "Archive this wallet? Nobody can change anything until you reopen it."; the recording clicked OK.

**What to notice:**

- `200 OK`; `WalletService.set_archived` (owner only) records the history line `wallet.archived`, runs `UPDATE wallets SET archived`, and `wallet_updated` goes to the open sockets.
- The screen afterwards: `This wallet is archived: you can look at everything, but nothing can change.` and the role boxes, the Remove links, the invite form and the category forms **disappear**, because `editable` (line 22) became false. Only `Reopen wallet` is left.
- The same flag also stops the money screens: `canMoney` of the wallet layout includes `!wallet.data.archived`, and the backend's `ensure_open` refuses a change in an archived wallet, so the rule holds even for somebody who calls the API directly.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B OWNER This wallet is archived: you can look at everything, but nothing can change. [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun MEMBER +₹637.11 Priya @priya MEMBER -₹1,003.35 Pending invites None. Wallet settings Reopen wallet
```

**45. Reopen wallet button**

Ravi presses **Reopen wallet**.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 129 to 132:

```text
129            <button className="secondary" onClick={() => act(() => api.archiveWallet(wallet.id, !wallet.archived),
130              wallet.archived ? undefined : "Archive this wallet? Nobody can change anything until you reopen it.")}>
131              {wallet.archived ? "Reopen wallet" : "Archive wallet"}
132            </button>
```

**What each part does:**

- The same button as before, now with `wallet.archived` true: line 130 gives `undefined` instead of a question, so `act` sends the request at once. `PUT /wallets/1/archive` with `{"archived":false}`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PUT /wallets/1/archive`*

```text
PUT http://localhost:8000/wallets/1/archive
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"archived":false}
```

This request has the same shape (method, path pattern and status) as the one first printed in button 44 ("Archive wallet button"); it is printed again because it is the request this button exists for, and the values differ.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_service()    [app/api/wallets.py:13]
18    WalletService.__init__()    [app/services/wallets.py:25]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> WalletService
21  archive_wallet(data=ArchiveIn(archived=False), access=WalletAccess(wallet=1, user=1, role=OWNER), service=WalletService)    [app/api/wallets.py:45]
22    WalletService.set_archived(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ArchiveIn(archived=False))    [app/services/wallets.py:68]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='archive the wallet')    [app/services/base.py:28]
24      BaseService.record(wallet_id=1, actor_id=1, action='wallet.reopened', entity_type='wallet', entity_id=1, summary='Ravi reopened the wallet', changes={archived: [True, False]})    [app/services/base.py:57]
25      BaseService.broadcast(wallet_id=1, message={type: 'wallet_updated'})    [app/services/base.py:69]
26      BaseService.commit()    [app/services/base.py:73]
27        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
28             params (1, 1, 'wallet.reopened', 'wallet', ...)
29        SQL  UPDATE wallets SET archived=$1::BOOLEAN WHERE wallets.id = $2::INTEGER
30             params (False, 1)
31        SQL  COMMIT
32        ConnectionManager.to_wallet(wallet_id=1, message={type: 'wallet_updated'})    [app/core/realtime.py:35]
33          ConnectionManager.send(channel='wallet:1', message={type: 'wallet_updated'})    [app/core/realtime.py:26]
34      wallet_out(wallet=Wallet(id=1, name='Flat 302B'), role=Role.OWNER)    [app/services/wallets.py:16]
35        -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
36      -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
37    -> WalletOut(id=1, name='Flat 302B', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:...)
38  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 35f738a0
x-process-time: 19.9ms

{"id":1,"name":"Flat 302B","description":"Rent, groceries and bills","archived":false,"created_at":"2026-12-14T16:19:36.693887Z","my_role":"owner"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 3 | arjun | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 4 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 6 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 7 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 8 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 9 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 11 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 12 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 13 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 15 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 16 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 17 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 19 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 20 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"wallet_updated"}
arjun  /ws/wallets/1    in  {"type":"wallet_updated"}
ravi   /ws/wallets/1    in  {"type":"wallet_updated"}
```

**What to notice:**

- `200 OK`; the history line is `wallet.reopened`. No confirmation, because reopening cannot hurt anything.
- The screen afterwards is the same as before the archive: the role boxes, the Remove links and the forms are back.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B OWNER [tabs] Person Role Balance Ravi @ravi (you) OWNER +₹366.24 Arjun @arjun member viewer +₹637.11 Make ownerRemove Priya @priya member viewer -₹1,003.35 Make ownerRemove Pending invites None. as member as viewer Invite Wallet settings Rename Categories Rent Hide Groceries Hide Electricity Hide Internet Hide Eating out Hide Travel Hide Shopping Hide Other Hide Pets (hidden) Unhide Add category Archive wallet
```

**46. Make owner button**

Ravi presses **Make owner** next to Priya. A wallet has one owner, so this hands the wallet over.

**The code:** from [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), lines 69 to 73:

```text
 69                  {editable && m.role === "member" && (
 70                    <button className="link" onClick={() => act(() => api.transferOwnership(wallet.id, m.user_id), `Make ${m.display_name} the owner? You become a member.`)}>
 71                      Make owner
 72                    </button>
 73                  )}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 47 to 47:

```text
 47    transferOwnership: (id: number, user_id: number) => request<void>("POST", `${w(id)}/transfer-ownership`, { user_id }),
```

**What each part does:**

- Line 70: the question `Make Priya the owner? You become a member.`; the recording answered OK. Then `api.transferOwnership(wallet.id, m.user_id)`: `POST /wallets/1/transfer-ownership` with `{"user_id":2}`, answered by `204 No Content`.
- Line 69: the button is drawn only for a person whose role is `member`: a viewer cannot be made owner directly.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets/1/transfer-ownership`*

```text
POST http://localhost:8000/wallets/1/transfer-ownership
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"user_id":2}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/transfer-ownership` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 1
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (1)
 8    -> User(id=1, username='ravi')
 9  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 1)
13      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
14           params (1)
15      -> WalletAccess(wallet=1, user=1, role=OWNER)
16    -> WalletAccess(wallet=1, user=1, role=OWNER)
17  get_members()    [app/api/members.py:12]
18    MemberService.__init__()    [app/services/members.py:23]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> MemberService
21  transfer_ownership(data=OwnershipTransfer(user_id=2), access=WalletAccess(wallet=1, user=1, role=OWNER), service=MemberService)    [app/api/members.py:50]
22    MemberService.transfer_ownership(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=2)    [app/services/members.py:96]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='hand over ownership')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      MemberService._other_member(access=WalletAccess(wallet=1, user=1, role=OWNER), user_id=2)    [app/services/members.py:35]
26        WalletRepository.get_membership(wallet_id=1, user_id=2)    [app/repositories/wallets.py:38]
27          SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
28               params (1, 2)
29          -> Membership(id=2, role='member')
30        UserRepository.get(user_id=2)    [app/repositories/users.py:17]
31          SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
32               params (2)
33          -> User(id=2, username='priya')
34        -> (Membership(id=2, role='member'), User(id=2, username='priya'))
35      WalletRepository.get_membership(wallet_id=1, user_id=1)    [app/repositories/wallets.py:38]
36        SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
37             params (1, 1)
38        -> Membership(id=1, role='owner')
39      BaseService.record(wallet_id=1, actor_id=1, action='member.ownership_transferred', entity_type='member', entity_id=2, summary='Ravi Kumar handed ownership to Priya', changes={owner: ['Ravi Kumar', 'Priya']})    [app/services/base.py:57]
40      BaseService.notify(user_ids=[2], wallet_id=1, kind='ownership', message='You are now the owner of Flat 302B', link='/wallets/1')    [app/services/base.py:63]
41      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
42      BaseService.commit()    [app/services/base.py:73]
43        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
44             params (1, 1, 'member.ownership_transferred', 'member', ...)
45        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
46             params (2, 1, 'ownership', 'You are now the owner of Flat 302B', ...)
47        SQL  UPDATE memberships SET role=$1::VARCHAR WHERE memberships.id = $2::INTEGER
48             params 2 rows, first (<Role.MEMBER: 'member'>, 1)
49        SQL  COMMIT
50        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'ownership', message: 'You are now the owner of Flat 302B'})    [app/core/realtime.py:39]
51          ConnectionManager.send(channel='user:2', message={type: 'notification', kind: 'ownership', message: 'You are now the owner of Flat 302B'})    [app/core/realtime.py:26]
52        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
53          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
54  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `transfer_ownership` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 50): hand the owner role to a member (owner)
- Line 22 — `MemberService.transfer_ownership` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 96): a member becomes the owner; the old owner becomes a member

*The response the browser got:*

```text
204 No Content
x-request-id: 5b312b57
x-process-time: 19.8ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 3 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 4 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 5 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 6 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 7 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 8 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 9 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 10 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 12 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 13 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 14 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 15 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 16 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 17 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 18 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/me           in  {"type":"notification","kind":"ownership","message":"You are now the owner of Flat 302B"}
arjun  /ws/wallets/1    in  {"type":"members_changed"}
ravi   /ws/wallets/1    in  {"type":"members_changed"}
```

The browser showed a confirm box (`window.confirm`) saying: "Make Priya the owner? You become a member."; the recording clicked OK.

**What to notice:**

- `MemberService.transfer_ownership` records `member.ownership_transferred`, queues a notification for Priya (`kind ownership`, "You are now the owner of Flat 302B"), and changes **two** rows with `UPDATE memberships SET role`: Priya becomes `owner` and Ravi `member` (lines 105 and 106 of the service). They are in one transaction, so there is never a moment with two owners or none. Only a person whose role is `member` can receive the wallet; a viewer is refused with "make them a member first".
- `members_changed` went to the open sockets (Arjun's and Ravi's, Priya's bell got the notification).
- The screen afterwards, from Ravi's browser: `Flat 302B MEMBER`, the table `Priya OWNER`, `Ravi Kumar (you) MEMBER`, and under it `Leave this wallet`. Ravi lost the settings and the buttons in one step, because `owner` of the wallet context changed with the reload.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/members
Flat 302B MEMBER [tabs] Person Role Balance Priya @priya OWNER -₹1,003.35 Arjun @arjun MEMBER +₹637.11 Ravi Kumar @ravi (you) MEMBER +₹366.24 Leave this wallet Pending invites None.
```

### Connecting back

[`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings) is explained line by line in doc 3; the routes are [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes) and [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), and the rules are in [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites) and [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard). Doc 2 [section 2](04%20frontend%20to%20backend_1.md#2-how-the-backend-starts) explains why the rules live in services and not in routes.

---
