# Shared Wallet, doc 4 of 5: from the button to the database and back (part 3 of 6)

This is part 3 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **screens 5 and 6: the expenses list and the expense form**.

**All the parts of doc 4:**

- [part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request](04%20frontend%20to%20backend_1.md)
- [part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard](04%20frontend%20to%20backend_2.md)
- **part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form** (this part)
- [part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills](04%20frontend%20to%20backend_4.md)
- [part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings](04%20frontend%20to%20backend_5.md)
- [part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions](04%20frontend%20to%20backend_6.md)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What happens when I use "Opening the Expenses tab (empty)" on screen 5? → [Screen 5: The expenses list](#10-screen-5-the-expenses-list)
- What happens when I use "Next (page) button" on screen 5? → [Screen 5: The expenses list](#10-screen-5-the-expenses-list)
- What happens when I use "Search button" on screen 5? → [Screen 5: The expenses list](#10-screen-5-the-expenses-list)
- What happens when I use "Clicking an expense in the list" on screen 5? → [Screen 5: The expenses list](#10-screen-5-the-expenses-list)
- What happens when I use "Show deleted checkbox and Search" on screen 5? → [Screen 5: The expenses list](#10-screen-5-the-expenses-list)
- What happens when I use "Add expense button" on screen 6? → [Screen 6: The expense form](#11-screen-6-the-expense-form)
- What happens when I use "Save changes button" on screen 6? → [Screen 6: The expense form](#11-screen-6-the-expense-form)
- What happens when I use "Save changes in the second tab (someone saved first)" on screen 6? → [Screen 6: The expense form](#11-screen-6-the-expense-form)
- What happens when I use "Reload the latest version button" on screen 6? → [Screen 6: The expense form](#11-screen-6-the-expense-form)
- What happens when I use "Delete (expense) button" on screen 6? → [Screen 6: The expense form](#11-screen-6-the-expense-form)

---

## 10. Screen 5: The expenses list

### Simple version

This tab lists every expense of the wallet, newest first, 20 to a page, with boxes above it to filter by date, category, person, amount and text. The filters live in the address bar, so a refresh keeps them.

### Real-life example

A shopkeeper's bill book, with sticky tabs: you can ask for "only the groceries", "only what Priya paid" or "only the bills above ₹500", and turn to the next page of the book.

### Real-world use case

Every admin screen has a filterable, paged table. Keeping the filters in the address means a link can be shared and the Back button works.

### Technical deep dive

The page keeps two copies of the filters: `draft` (what is typed in the boxes) and the address (`?q=Groceries&page=1`, what was searched). Typing changes only the draft; the Search button copies the draft into the address; and the address is what the load depends on. That is why typing in a box sends nothing at all.

**7. Opening the Expenses tab (empty)**

Ravi clicks the Expenses tab of the brand-new wallet. Nothing has been added yet, so this is the empty list.

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 14 to 33:

```text
14  export function ExpensesPage() {
15    const { wallet, members, categories, version, canMoney } = useWallet();
16    // the filters live in the url (?q=milk&page=2), so a refresh or a shared link keeps them (react doc 04 section 7)
17    const [params, setParams] = useSearchParams();
18    const page = Number(params.get("page") ?? 1);
19    // the boxes' text before "Search" is pressed
20    const [draft, setDraft] = useState<Record<string, string>>(() => Object.fromEntries(FIELDS.map((f) => [f, params.get(f) ?? ""])));
21  
22    // the url's text turned into the api's filter object; amounts typed in rupees become paise
23    const filters: ExpenseFilters = {
24      date_from: params.get("date_from") ?? undefined,
25      date_to: params.get("date_to") ?? undefined,
26      category_id: Number(params.get("category_id")) || undefined,
27      paid_by_id: Number(params.get("paid_by_id")) || undefined,
28      amount_min: rupeesToPaise(params.get("amount_min") ?? "") ?? undefined,
29      amount_max: rupeesToPaise(params.get("amount_max") ?? "") ?? undefined,
30      q: params.get("q") ?? undefined,
31      include_deleted: params.get("include_deleted") === "true",
32    };
33    const { data, error } = useLoad(() => api.expenses(wallet.id, filters, page), [wallet.id, params.toString(), version]);
```

**What each part does:**

- Line 15, `useWallet()`: the wallet, its people and categories (for the two drop-downs) and the live `version`, all from `WalletLayout`.
- Line 17, `useSearchParams()`: reads and writes the part of the address after `?`. `page` (line 18) is the number in it, or 1.
- Line 20: `draft` starts as a copy of whatever is in the address, so a refresh with `?q=milk` shows `milk` in the box.
- Lines 23 to 32: turns the address into the filter object of the API call. Empty or missing values become `undefined` and so are not sent; the typed rupees become paise (`rupeesToPaise`).
- Line 33, `useLoad(() => api.expenses(wallet.id, filters, page), [wallet.id, params.toString(), version])`: the load. It runs when the page opens, when the address's text changes (a new search or page) and when a live message changes `version`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/expenses?page=1`*

```text
GET http://localhost:8000/wallets/1/expenses?page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses?page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  get_filters(date_from=None, date_to=None, category_id=None, paid_by_id=None, amount_min=None, amount_max=None, q=None, include_deleted=False)    [app/api/expenses.py:23]
22    -> ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None)
23  list_expenses(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/api/expenses.py:32]
24    ExpenseService.search(access=WalletAccess(wallet=1, user=1, role=OWNER), filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/services/expenses.py:115]
25      ExpenseRepository.page(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1, page_size=20)    [app/repositories/expenses.py:59]
26        ExpenseRepository._filtered(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None))    [app/repositories/expenses.py:38]
27          -> <Select>
28        SQL  SELECT count(*) AS count_1 FROM (SELECT expenses.id AS id, expenses.wallet_id AS wallet_id, expenses.description AS description, expenses.amount_paise AS amount_paise, expenses.expense_date AS expense_date, expenses.category_id AS category_id, expenses.paid...
29             params (1)
30        SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false ORDER BY expenses.expense_date DESC, expenses.id DESC LIMIT $2::INTEGER OFFSET $3::INTEGER
31             params (1, 20, 0)
32        -> ([], 0)
33      expenses_out(expenses=[])    [app/services/expenses.py:23]
34        UserRepository.names(user_ids={})    [app/repositories/users.py:29]
35          -> {}
36        CategoryRepository.names(category_ids={})    [app/repositories/categories.py:38]
37          -> {}
38        -> []
39      -> Page[ExpenseOut](items=[], total=0, page=1, page_size=20)
40    -> Page[ExpenseOut](items=[], total=0, page=1, page_size=20)
41  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
42  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 15): one service per request
- Line 18 — `ExpenseService.__init__` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 70): builds the expense service.
- Line 21 — `get_filters` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 23): the query string's filters as one object (fastapi doc 03, a class-like dependency)
- Line 23 — `list_expenses` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 32): filtered, newest first, 20 per page
- Line 24 — `ExpenseService.search` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 115): one filtered page, newest first

*The response the browser got:*

```text
200 OK
x-request-id: 231f69d1
x-process-time: 16.7ms

{"items":[],"total":0,"page":1,"page_size":20}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 42 | 5 | button 7 ("Opening the Expenses tab (empty)") |

**What to notice:**

- The list was requested twice, `StrictMode` again. The answer was `{"items":[],"total":0,"page":1,"page_size":20}`: no items yet, and the page size of 20 comes from the backend, which the pager uses.
- The trace shows how the filters become SQL: `get_filters` builds an `ExpenseFilters` object from the query string, `ExpenseRepository.page` runs **two** statements, a `count(*)` for the total and a `SELECT ... ORDER BY expense_date DESC, id DESC LIMIT 20 OFFSET 0` for the rows; deleted expenses are left out (`expenses.deleted IS false`).
- Because the list is empty the shares and names are not loaded; compare with the later page that has rows.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount No expenses match. Previous Page 1 of 1 (0 in all) Next
```

**8. Next (page) button**

Twenty-one small "Tea" expenses were added behind the scenes (through the API, with no screen involved), so the wallet now holds 22 expenses. Ravi goes to the dashboard and back to the Expenses tab, which shows `Page 1 of 2 (22 in all)`, and presses Next.

**The code:** from [`frontend/src/components/Feedback.tsx`](03%20code%20walkthrough_12.md#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens), lines 34 to 43:

```text
34  export function Pager({ page, total, pageSize, onPage }: { page: number; total: number; pageSize: number; onPage: (page: number) => void }) {
35    const pages = Math.max(1, Math.ceil(total / pageSize));
36    return (
37      <div className="pager">
38        <button disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</button>
39        <span>Page {page} of {pages} ({total} in all)</span>
40        <button disabled={page >= pages} onClick={() => onPage(page + 1)}>Next</button>
41      </div>
42    );
43  }
```

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 87 to 88:

```text
87            <Pager page={page} total={data.total} pageSize={data.page_size}
88                   onPage={(p) => setParams({ ...Object.fromEntries(params), page: String(p) })} />
```

**What each part does:**

- `Pager` lines 35 to 40: works out the number of pages (`Math.ceil(total / pageSize)`, here 22 / 20 rounded up is 2), disables Previous on page 1 and Next on the last page, and calls `onPage` with the new number.
- ExpensesPage lines 87 and 88: `onPage` puts the new page number into the address while keeping the other filters (`{ ...Object.fromEntries(params), page: String(p) }`).
- Nothing is sent by the button itself: it changes the **address**, the address changes `params.toString()`, and that is in the dependency list of the load (previous step, line 33), so the load runs again with `page=2`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/dashboard`*

```text
GET http://localhost:8000/wallets/1/dashboard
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
17  get_service()    [app/api/wallets.py:13]
18    WalletService.__init__()    [app/services/wallets.py:25]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> WalletService
21  dashboard(access=WalletAccess(wallet=1, user=1, role=OWNER), service=WalletService, today=2027-01-15)    [app/api/wallets.py:51]
22    WalletService.dashboard(access=WalletAccess(wallet=1, user=1, role=OWNER), today=2027-01-15)    [app/services/wallets.py:81]
23      ExpenseRepository.page(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1, page_size=5)    [app/repositories/expenses.py:59]
24        ExpenseRepository._filtered(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None))    [app/repositories/expenses.py:38]
25          -> <Select>
26        SQL  SELECT count(*) AS count_1 FROM (SELECT expenses.id AS id, expenses.wallet_id AS wallet_id, expenses.description AS description, expenses.amount_paise AS amount_paise, expenses.expense_date AS expense_date, expenses.category_id AS category_id, expenses.paid...
27             params (1)
28        SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false ORDER BY expenses.expense_date DESC, expenses.id DESC LIMIT $2::INTEGER OFFSET $3::INTEGER
29             params (1, 5, 0)
30        SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER, $4::INTEGER, $5::INTEGER) ORDER BY expense_shares.id
31             params (22, 21, 20, 19, ...)
32        -> ([Expense(id=22), Expense(id=21), Expense(id=20), Expense(id=19), ...], 22)
33      month_bounds(day=2027-01-15)    [app/services/base.py:15]
34        -> (2027-01-01, 2027-02-01, '2027-01')
35      load_balances(wallet_id=1)    [app/services/base.py:40]
36        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
37          SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
38               params (1)
39          -> {1: 132000}
40        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
41          SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
42               params (1)
43          -> {1: 44028, 3: 43986, 2: 43986}
44        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
45          SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
46               params (1)
47          -> ({}, {})
48        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
49          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
50               params (1, 'viewer', 'owner', 0, ...)
51          -> [1, 2, 3]
52        compute_balances(paid={1: 132000}, owed={1: 44028, 3: 43986, 2: 43986}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
53          -> {1: 87972, 2: -43986, 3: -43986}
54        -> {1: 87972, 2: -43986, 3: -43986}
55      budget_statuses(wallet_id=1, day=2027-01-15)    [app/services/budgets.py:17]
56        month_bounds(day=2027-01-15)    [app/services/base.py:15]
57          -> (2027-01-01, 2027-02-01, '2027-01')
58        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
59          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
60               params (1, 2027-01-01, 2027-02-01)
61          -> {2: 90000, 8: 42000}
62        BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
63          SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
64               params (1)
65          -> [(Budget(id=1), Category(id=2, name='Groceries'))]
66        -> [BudgetStatus(category_id=2, category_name='Groceries', li...)]
67      expenses_out(expenses=[Expense(id=22), Expense(id=21), Expense(id=20), Expense(id=19), ...])    [app/services/expenses.py:23]
68        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
69          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
70               params (1, 2, 3)
71          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
72        CategoryRepository.names(category_ids={8})    [app/repositories/categories.py:38]
73          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
74               params (8)
75          -> {8: 'Other'}
76        -> [ExpenseOut(id=22, wallet_id=1, description='Tea 21', amou...), ExpenseOut(id=21, wallet_id=1, description='Tea 20', amou...), ExpenseOut(id=20, wallet_id=1, description='Tea 19', amou...), ExpenseOut(id=19, wallet_id=1, description='Tea 18', amou...), ...]
77      -> DashboardOut(month='2027-01', today='2027-01-15', my_balance_paise=87972, budgets=[{category_id: 2, category_name: 'G...)
78    -> DashboardOut(month='2027-01', today='2027-01-15', my_balance_paise=87972, budgets=[{category_id: 2, category_name: 'G...)
79  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
80  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 30 — SQL `SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER, $2::INTEGER,...`: reads rows of `expense_shares` where expense_shares.expense_id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER, $4::INTEGER, $5::INTEGER).
- Line 69 — SQL `SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)`: reads rows of `users` where users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER).
- Line 73 — SQL `SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)`: reads rows of `categories` where categories.id IN ($1::INTEGER).

*The response the browser got:*

```text
200 OK
x-request-id: e31ad51f
x-process-time: 22.3ms

{"month":"2027-01","today":"2027-01-15","my_balance_paise":87972,"budgets":[{"category_id":2,"category_name":"Groceries","limit_paise":100000,"spent_paise":90000,"percent":90}],"latest_expenses":[{"id":22,"wallet_id":1,"description":"Tea 21","amount_paise":2000,"expense_date":"2027-01-15","category_id":8,"category_name":"Other","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"R ... (2722 characters in all)
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |
| 4 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |
| 5 | ravi | `GET /wallets/1/expenses?page=2` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |

**What to notice:**

- The new request is `GET /wallets/1/expenses?page=2` (twice, `StrictMode`). Its trace shows `LIMIT $2 OFFSET $3` with the parameters `(1, 20, 20)`: 20 rows per page, skipping the first 20, which returns the last two expenses, `Tea 1` and `Groceries` (the oldest, because the list is newest first).
- The count statement says 22 in all; the response is `{"items": [2 items], "total": 22, "page": 2, "page_size": 20}`.
- The dashboard requests at the start of this step belong to the click on the Dashboard tab that came first; they are the same shape as before.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses?page=2
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Tea 1 Other Ravi ₹20.00 15 Jan 2027 Groceries Groceries Ravi ₹900.00 Previous Page 2 of 2 (22 in all) Next
```

**9. Search button**

Ravi types `Groceries` into the Text box and presses Search.

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 35 to 40:

```text
35    const search = (event: FormEvent) => {
36      event.preventDefault();
37      const next = Object.fromEntries(Object.entries(draft).filter(([, value]) => value !== "" && value !== "false"));
38      setParams(next);
39    };
40    const set = (name: string, value: string) => setDraft({ ...draft, [name]: value });
```

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 61 to 61:

```text
61          <label>Text<input value={draft.q} onChange={(e) => set("q", e.target.value)} /></label>
```

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 66 to 66:

```text
66          <button>Search</button>
```

**What each part does:**

- Line 61: the Text box changes only `draft.q` (line 40, `set`), through `onChange`: so far no request.
- Line 35, `search`: the form's submit handler. `preventDefault()` stops the page reload.
- Line 37: takes the draft and **drops the empty values and `"false"`**, so the address stays short: only `q=Groceries` remains.
- Line 38, `setParams(next)`: replaces the address's query with that. The address changes, `params.toString()` changes, and the load of the previous steps runs again (it is the same `useLoad`).

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/expenses?q=Groceries&page=1`*

```text
GET http://localhost:8000/wallets/1/expenses?q=Groceries&page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses?q=Groceries&page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  get_filters(date_from=None, date_to=None, category_id=None, paid_by_id=None, amount_min=None, amount_max=None, q='Groceries', include_deleted=False)    [app/api/expenses.py:23]
22    -> ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None)
23  list_expenses(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/api/expenses.py:32]
24    ExpenseService.search(access=WalletAccess(wallet=1, user=1, role=OWNER), filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/services/expenses.py:115]
25      ExpenseRepository.page(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1, page_size=20)    [app/repositories/expenses.py:59]
26        ExpenseRepository._filtered(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None))    [app/repositories/expenses.py:38]
27          -> <Select>
28        SQL  SELECT count(*) AS count_1 FROM (SELECT expenses.id AS id, expenses.wallet_id AS wallet_id, expenses.description AS description, expenses.amount_paise AS amount_paise, expenses.expense_date AS expense_date, expenses.category_id AS category_id, expenses.paid...
29             params (1, '%Groceries%')
30        SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.description ILIKE $2::VARCHAR ORDER BY expenses.expense_date DESC, expenses.id DESC LIMIT $3::INTEGER OF...
31             params (1, '%Groceries%', 20, 0)
32        SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
33             params (1)
34        -> ([Expense(id=1)], 1)
35      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
36        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
37          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
38               params (1, 2, 3)
39          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
40        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
41          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
42               params (2)
43          -> {2: 'Groceries'}
44        -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
45      -> Page[ExpenseOut](items=[{id: 1, wallet_id: 1, description: 'Groceries', amount_paise: 90000, ...}], total=1, page=1, ...)
46    -> Page[ExpenseOut](items=[{id: 1, wallet_id: 1, description: 'Groceries', amount_paise: 90000, ...}], total=1, page=1, ...)
47  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
48  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 30 — SQL `SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expens...`: reads rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.description ILIKE $2::VARCHAR.
- Line 32 — SQL `SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY exp...`: reads rows of `expense_shares` where expense_shares.expense_id IN ($1::INTEGER).

*The response the browser got:*

```text
200 OK
x-request-id: 3aabade0
x-process-time: 19.5ms

{"items":[{"id":1,"wallet_id":1,"description":"Groceries","amount_paise":90000,"expense_date":"2027-01-15","category_id":2,"category_name":"Groceries","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"Ravi","value":0,"share_paise":30000},{"user_id":3,"name":"Arjun","value":0,"share_paise":30000},{"user_id":2,"name":"Priya","value":0,"share_paise":30000}],"created_by_id":1,"recurring_bill_id":null,"import_id":null,"deleted":false,"version":1,"created_at":"2026-12-14T16:20:07.127468Z"}],"total":1,"page":1,"page_size":20}
```

**What to notice:**

- The request is `GET /wallets/1/expenses?q=Groceries&page=1`. In the backend the filter goes into the SQL as a `WHERE`, not into Python: the text search is `expenses.description ILIKE $2`, a case-insensitive match on the description (the parameter is the text with a `%` on each side, so it matches anywhere in the description), so only one row is read.
- Only **one** request was sent: no `StrictMode` twin here, because this load was not started by a page opening but by a change of the address while the page was already there; effects run twice only when they are first mounted.
- The response has `"total":1`: the page shows `Page 1 of 1 (1 in all)` and one row.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses?q=Groceries
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Groceries Groceries Ravi ₹900.00 Previous Page 1 of 1 (1 in all) Next
```

**10. Clicking an expense in the list**

Ravi clicks the description `Groceries` in the list. That is a link to `/wallets/1/expenses/1`, which draws the expense form in edit mode.

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 78 to 78:

```text
78                    <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link>{e.deleted && " (deleted)"}</td>
```

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 34 to 49:

```text
 34    // when editing: load the expense and copy it into the form's state (react doc 03 section 4)
 35    useEffect(() => {
 36      if (isNew) return;
 37      api.expense(wallet.id, Number(expenseId)).then((e) => {
 38        setExpense(e);
 39        setAmount(paiseToInput(e.amount_paise));
 40        setDescription(e.description);
 41        setDate(e.expense_date);
 42        setCategoryId(e.category_id);
 43        setPaidBy(e.paid_by_id);
 44        setSplitType(e.split_type);
 45        setRows(startRows(people, e.split_type, e.shares));
 46        setConflict(false);
 47      }).catch((err: Error) => setError(err.message));
 48      // not reloaded on live changes, so nobody's typing is wiped; a clash is caught by the version check instead
 49    }, [wallet.id, expenseId, isNew]);
```

**What each part does:**

- ExpensesPage line 78: `<Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>`: a link, not a button; the router changes the address without reloading the page.
- ExpenseFormPage line 17, `useParams()`: the `expenseId` in the address; with none (the address ends in `/new`) the form is in "add" mode.
- Lines 35 to 49, the `useEffect`: when editing, it loads the expense with `api.expense(wallet.id, id)` and copies each field into the form's state, including the saved split (`startRows`), and clears an old conflict. Its dependency list is `[wallet.id, expenseId, isNew]`; **`version` is not in it**, and the comment on line 48 explains why: a live message must not reload the form and wipe what someone is typing.
- Line 84: until the expense arrives the page shows `Loading…`, so the first thing a person can type into is the loaded value.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/expenses/1`*

```text
GET http://localhost:8000/wallets/1/expenses/1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  get_expense(expense_id=1, access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService)    [app/api/expenses.py:45]
22    ExpenseService.get(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1)    [app/services/expenses.py:120]
23      ExpenseRepository.get(wallet_id=1, expense_id=1)    [app/repositories/expenses.py:34]
24        SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER
25             params (1, 1)
26        SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
27             params (1)
28        -> Expense(id=1)
29      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
30        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
31          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
32               params (1, 2, 3)
33          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
34        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
35          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
36               params (2)
37          -> {2: 'Groceries'}
38        -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
39      -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
40    -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
41  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
42  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `get_expense` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 45): one expense
- Line 22 — `ExpenseService.get` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 120): one expense (deleted ones too, so old links still open)
- Line 23 — `ExpenseRepository.get` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 34): an expense, only if it belongs to this wallet
- Line 24 — SQL `SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER`: reads rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 3335ae9b
x-process-time: 14.3ms

{"id":1,"wallet_id":1,"description":"Groceries","amount_paise":90000,"expense_date":"2027-01-15","category_id":2,"category_name":"Groceries","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"Ravi","value":0,"share_paise":30000},{"user_id":3,"name":"Arjun","value":0,"share_paise":30000},{"user_id":2,"name":"Priya","value":0,"share_paise":30000}],"created_by_id":1,"recurring_bill_id":null,"import_id":null,"deleted":false,"version":1,"created_at":"2026-12-14T16:20:07.127468Z"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/expenses/1` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |

**What to notice:**

- `GET /wallets/1/expenses/1` was sent twice because of `StrictMode` (the effect runs twice on a first mount). The trace is the same shape both times.
- This request is a plain read: the dependencies run, `ExpenseService.get` loads the expense with its shares (the second statement of `ExpenseRepository.get`) and builds the response with the names of the payer and the category.
- The response contains the **`version`** of the expense (here 1). The form keeps it: it is sent back when saving, and that is what makes the conflict button of this doc possible.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses/1
Flat 302 OWNER [tabs] Edit expense Amount (₹) Description Date Category Rent Groceries Electricity Internet Eating out Travel Shopping Other Paid by Ravi Arjun Priya Split Equally Exact amounts Percentages Ravi Arjun Priya About ₹300.00 each Save changes Delete Back
```

**11. Show deleted checkbox and Search**

Ravi searches for `Tea 21`, the expense he deleted (see the Delete button of the next screen), with the checkbox "Show deleted" ticked.

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 62 to 66:

```text
62          <label className="inline">
63            <input type="checkbox" checked={draft.include_deleted === "true"} onChange={(e) => set("include_deleted", String(e.target.checked))} />
64            Show deleted
65          </label>
66          <button>Search</button>
```

**The code:** from [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), lines 76 to 78:

```text
76                  <tr key={e.id} className={e.deleted ? "deleted" : ""}>
77                    <td>{formatDate(e.expense_date)}</td>
78                    <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link>{e.deleted && " (deleted)"}</td>
```

**What each part does:**

- Lines 62 to 65: the checkbox stores the **text** `"true"` or `"false"` in the draft (line 63, `String(e.target.checked)`), because everything in the draft is text.
- Line 37 (search): `"false"` is dropped, `"true"` stays, so the address becomes `?q=Tea+21&include_deleted=true`. Line 31 turns it back into a real boolean for the API.
- Line 76, `className={e.deleted ? "deleted" : ""}`: a deleted row gets the grey strike-through style, and line 78 adds the text ` (deleted)` after the description.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/expenses?q=Tea+21&include_deleted=true&page=1`*

```text
GET http://localhost:8000/wallets/1/expenses?q=Tea+21&include_deleted=true&page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses?q=Tea+21&include_deleted=true&page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  get_filters(date_from=None, date_to=None, category_id=None, paid_by_id=None, amount_min=None, amount_max=None, q='Tea 21', include_deleted=True)    [app/api/expenses.py:23]
22    -> ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None)
23  list_expenses(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/api/expenses.py:32]
24    ExpenseService.search(access=WalletAccess(wallet=1, user=1, role=OWNER), filters=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1)    [app/services/expenses.py:115]
25      ExpenseRepository.page(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None), page=1, page_size=20)    [app/repositories/expenses.py:59]
26        ExpenseRepository._filtered(wallet_id=1, f=ExpenseFilters(date_from=None, date_to=None, category_id=None, paid_by_id=None))    [app/repositories/expenses.py:38]
27          -> <Select>
28        SQL  SELECT count(*) AS count_1 FROM (SELECT expenses.id AS id, expenses.wallet_id AS wallet_id, expenses.description AS description, expenses.amount_paise AS amount_paise, expenses.expense_date AS expense_date, expenses.category_id AS category_id, expenses.paid...
29             params (1, '%Tea 21%')
30        SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.description ILIKE $2::VARCHAR ORDER BY expenses.expense_date DESC, expenses.id DESC LIMIT $3::INTEGER OFFSET $4::INTEGER
31             params (1, '%Tea 21%', 20, 0)
32        SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
33             params (22)
34        -> ([Expense(id=22)], 1)
35      expenses_out(expenses=[Expense(id=22)])    [app/services/expenses.py:23]
36        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
37          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
38               params (1, 2, 3)
39          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
40        CategoryRepository.names(category_ids={8})    [app/repositories/categories.py:38]
41          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
42               params (8)
43          -> {8: 'Other'}
44        -> [ExpenseOut(id=22, wallet_id=1, description='Tea 21', amou...)]
45      -> Page[ExpenseOut](items=[{id: 22, wallet_id: 1, description: 'Tea 21', amount_paise: 2000, ...}], total=1, page=1, pag...)
46    -> Page[ExpenseOut](items=[{id: 22, wallet_id: 1, description: 'Tea 21', amount_paise: 2000, ...}], total=1, page=1, pag...)
47  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
48  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 30 — SQL `SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.description ILIKE $2::VARCH...`: reads rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.description ILIKE $2::VARCHAR.

*The response the browser got:*

```text
200 OK
x-request-id: a54e1226
x-process-time: 17.0ms

{"items":[{"id":22,"wallet_id":1,"description":"Tea 21","amount_paise":2000,"expense_date":"2027-01-15","category_id":8,"category_name":"Other","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"Ravi","value":0,"share_paise":668},{"user_id":2,"name":"Priya","value":0,"share_paise":666},{"user_id":3,"name":"Arjun","value":0,"share_paise":666}],"created_by_id":1,"recurring_bill_id":null,"import_id":null,"deleted":true,"version":2,"created_at":"2026-12-14T16:20:12.174391Z"}],"total":1,"page":1,"page_size":20}
```

**What to notice:**

- The only difference from a normal search is the SQL: the `AND expenses.deleted IS false` of the earlier traces is **missing** from the `WHERE`. Deleting is a **soft delete**: the row stays in the table with `deleted = true`, which is why it can be shown here, can be opened by an old link, and still has its history.
- The response contains the row with `"deleted":true`; the screen text afterwards shows `Tea 21 (deleted)`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses?q=Tea+21&include_deleted=true
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Tea 21 (deleted) Other Ravi ₹20.00 Previous Page 1 of 1 (1 in all) Next
```

### Connecting back

[`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list) and [`frontend/src/components/Feedback.tsx`](03%20code%20walkthrough_12.md#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens) (the `Pager`) are explained line by line in doc 3; [react doc 04 section 7](../../react/docs/04%20routing.md#7-usesearchparams) explains filters in the address. The list links to the form of the next screen, and the backend side is [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) and [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups).

---

## 11. Screen 6: The expense form

### Simple version

One form is used to add a new expense and to open an old one. It has the amount, description, date, category, who paid and how to split it, plus buttons to save, delete or go back.

### Real-life example

A paper expense slip: you write what was bought, who paid, and who shares it, and later you can find the same slip, correct it, or cross it out.

### Real-world use case

Every create-or-edit screen is built this way: one component, two modes, and one hidden number (the version) that protects against two people editing at once.

### Technical deep dive

The form checks what it can before it sends anything: an amount like `900` or `900.50` and a split that adds up. What it cannot check, for example whether somebody else saved a different version a second ago, the backend decides. The five buttons below are: add, save a change, save a change that clashes with someone else's, reload after a clash, and delete.

**12. Add expense button**

Ravi presses the link **Add expense**, fills in the amount `900`, the description `Groceries`, the category Groceries, and leaves "Paid by" on himself and the split on "Equally" between all three people. Then he presses the button **Add expense**. This is the most important button of the app, and its trace is the longest in this doc. The wallet's Groceries budget of ₹1,000 had been set earlier, so the new expense also crosses 80% of it.

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 52 to 71:

```text
 52    const editable = canMoney && (isNew || (!!expense && !expense.deleted && (owner || expense.created_by_id === me)));
 53    const amountPaise = rupeesToPaise(amount);
 54  
 55    const save = async (event: FormEvent) => {
 56      event.preventDefault();
 57      setError(null);
 58      if (amountPaise === null || amountPaise <= 0) return setError("Enter an amount like 900 or 900.50");
 59      const { shares, error: splitError } = rowsToShares(rows, splitType);
 60      if (!shares) return setError(splitError ?? "Check the split");
 61      const body = { description, amount_paise: amountPaise, expense_date: date, category_id: categoryId, paid_by_id: paidBy, split_type: splitType, shares };
 62      try {
 63        if (isNew) await api.addExpense(wallet.id, body);
 64        else await api.editExpense(wallet.id, Number(expenseId), { ...body, version: expense!.version });
 65        navigate(`/wallets/${wallet.id}/expenses`);
 66      } catch (err) {
 67        // 409: someone else saved first; offer to reload their version (doc 1 section 17)
 68        if (err instanceof ApiError && err.status === 409) setConflict(true);
 69        setError((err as Error).message);
 70      }
 71    };
```

**The code:** from [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms), lines 22 to 36:

```text
22  export function rowsToShares(rows: SplitRow[], splitType: SplitType): { shares?: ShareIn[]; error?: string } {
23    const chosen = rows.filter((r) => r.included);
24    if (chosen.length === 0) return { error: "Split between at least one person" };
25    const shares: ShareIn[] = [];
26    for (const row of chosen) {
27      if (splitType === "equal") {
28        shares.push({ user_id: row.user_id, value: 0 });
29        continue;
30      }
31      const value = splitType === "exact" ? rupeesToPaise(row.text) : percentToBasisPoints(row.text);
32      if (value === null || value <= 0) return { error: `Enter a ${splitType === "exact" ? "positive amount" : "percentage"} for ${row.name}` };
33      shares.push({ user_id: row.user_id, value });
34    }
35    return { shares };
36  }
```

**The code:** from [`frontend/src/lib/money.ts`](03%20code%20walkthrough_12.md#109-frontendsrclibmoneyts-paise-to-text-and-text-back-to-paise), lines 11 to 17:

```text
11  export function rupeesToPaise(text: string): number | null {
12    const clean = text.trim().replace(/,/g, "");
13    if (!/^\d+(\.\d{1,2})?$/.test(clean)) return null;
14    const [whole, fraction = ""] = clean.split(".");
15    // string maths, not 900.5 * 100, which can give 90049.99999 (doc 1 section 8)
16    return Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
17  }
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 65 to 65:

```text
 65    addExpense: (id: number, data: ExpenseIn) => request<Expense>("POST", `${w(id)}/expenses`, data),
```

**What each part does:**

- Line 58: before anything is sent, the amount must be a positive number: `rupeesToPaise(amount)` (`money.ts` lines 11 to 17) turns `"900"` into `90000` paise with **text maths** (a regular expression checks the format, then whole and fraction parts are combined), because `900.5 * 100` can give `90049.99999` in floating point.
- Line 59, `rowsToShares(rows, splitType)` (`SplitEditor.tsx` lines 22 to 36): turns the ticked people into the list the API wants. For an equal split each person is `{user_id, value: 0}`; for exact amounts or percentages the typed value is converted and must be positive.
- Line 61: the request body is one object with the description, the amount, the date, the category, the payer, the split type and the shares.
- Line 63, `api.addExpense(wallet.id, body)`: `POST /wallets/1/expenses` (`endpoints.ts` line 65); the editing branch on line 64 adds the `version`.
- Line 65, `navigate(...)`: on success the app goes to the list. On a failure the `catch` (lines 66 to 70) shows the message and, for a 409, the reload button of button 14 ("Save changes in the second tab (someone saved first)", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)).

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets/1/expenses`*

```text
POST http://localhost:8000/wallets/1/expenses
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"description":"Groceries","amount_paise":90000,"expense_date":"2027-01-15","category_id":2,"paid_by_id":1,"split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}]}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 17  get_service()    [app/api/expenses.py:15]
 18    ExpenseService.__init__()    [app/services/expenses.py:70]
 19      BaseService.__init__()    [app/services/base.py:53]
 20    -> ExpenseService
 21  add_expense(data=ExpenseIn(description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, paid_by_id=1, split_...), access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, today=2027-01-15)    [app/api/expenses.py:39]
 22    ExpenseService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseIn(description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, paid_by_id=1, split_...), today=2027-01-15)    [app/services/expenses.py:99]
 23      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='add expenses')    [app/services/base.py:34]
 24        can_handle_money(role=Role.OWNER)    [app/domain/roles.py:12]
 25          -> True
 26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 27      ExpenseService._check_fields(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseIn(description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, paid_by_id=1, split_...), today=2027-01-15, current_category=None)    [app/services/expenses.py:75]
 28        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 29          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
 30               params (1, 2)
 31          -> Category(id=2, name='Groceries')
 32        -> 'Groceries'
 33      build_shares(wallet_id=1, amount_paise=90000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=3, value=0), ShareIn(user_id=2, value=0)], paid_by_id=1)    [app/services/expenses.py:41]
 34        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 35          SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
 36               params (1)
 37          -> {1: 'owner', 2: 'member', 3: 'member'}
 38        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 39          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 40               params (1, 2, 3)
 41          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 42        compute_shares(total_paise=90000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=3, value=0), ShareInput(user_id=2, value=0)], payer_id=1)    [app/domain/splits.py:27]
 43          -> {1: 30000, 3: 30000, 2: 30000}
 44        -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
 45      ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
 46      SQL  INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_bill_id, occurrence_date, import_id, deleted, version) VALUES (...) RETURNING expenses.id, ...
 47           params (1, 'Groceries', 90000, 2027-01-15, ...)
 48      SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
 49           params (1, 1, 0, 30000, ...)
 50      announce_new_expense(service=ExpenseService, expense=Expense(id=1), actor_id=1, actor_name='Ravi')    [app/services/expenses.py:57]
 51        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
 52          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
 53               params (1)
 54          -> {1: 'Ravi'}
 55        format_rupees(paise=90000)    [app/domain/money.py:21]
 56          -> '₹900.00'
 57        BaseService.record(wallet_id=1, actor_id=1, action='expense.added', entity_type='expense', entity_id=1, summary='Ravi added "Groceries" ₹900.00, paid ...', changes=None)    [app/services/base.py:57]
 58        BaseService.notify(user_ids={2, 3}, wallet_id=1, kind='expense_added', message='Ravi added "Groceries" ₹900.00, paid ...', link='/wallets/1/expenses/1')    [app/services/base.py:63]
 59        BaseService.broadcast(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/services/base.py:69]
 60      check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
 61        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
 62          SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
 63               params (1, 1, 'expense.added', 'expense', ...)
 64          SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) SELECT ... FROM (VALUES ...) RETURNING notifications.id, ...
 65               params (2, 1, 'expense_added', 'Ravi added "Groceries" ₹900.00, paid ...', ...)
 66          SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
 67               params (1, 2)
 68          -> Budget(id=1)
 69        month_bounds(day=2027-01-15)    [app/services/base.py:15]
 70          -> (2027-01-01, 2027-02-01, '2027-01')
 71        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
 72          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
 73               params (1, 2027-01-01, 2027-02-01)
 74          -> {2: 90000}
 75        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 76          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
 77               params (1, 2)
 78          -> Category(id=2, name='Groceries')
 79        BudgetRepository.record_alert(wallet_id=1, category_id=2, month='2027-01', level=80)    [app/repositories/budgets.py:34]
 80          SQL  INSERT INTO budget_alerts (wallet_id, category_id, month, level) VALUES (...) RETURNING budget_alerts.id, ...
 81               params (1, 2, '2027-01', 80)
 82          -> True
 83        format_rupees(paise=90000)    [app/domain/money.py:21]
 84          -> '₹900.00'
 85        format_rupees(paise=100000)    [app/domain/money.py:21]
 86          -> '₹1,000.00'
 87        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 88          SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
 89               params (1)
 90          -> {1: 'owner', 2: 'member', 3: 'member'}
 91        BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Groceries has passed 80% of its 2027-...', link='/wallets/1/budgets')    [app/services/base.py:63]
 92        BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', percent: 90, level: 80})    [app/services/base.py:69]
 93      BaseService.commit()    [app/services/base.py:73]
 94        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) SELECT ... FROM (VALUES ...) RETURNING notifications.id, ...
 95             params (1, 1, 'budget_alert', 'Groceries has passed 80% of its 2027-...', ...)
 96        SQL  COMMIT
 97        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'expense_added', message: 'Ravi added "Groceries" ₹900.00, paid ...'})    [app/core/realtime.py:39]
 98          ConnectionManager.send(channel='user:2', message={type: 'notification', kind: 'expense_added', message: 'Ravi added "Groceries" ₹900.00, paid ...'})    [app/core/realtime.py:26]
 99        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', message: 'Ravi added "Groceries" ₹900.00, paid ...'})    [app/core/realtime.py:39]
100          ConnectionManager.send(channel='user:3', message={type: 'notification', kind: 'expense_added', message: 'Ravi added "Groceries" ₹900.00, paid ...'})    [app/core/realtime.py:26]
101        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
102          ConnectionManager.send(channel='wallet:1', message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:26]
103        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:39]
104          ConnectionManager.send(channel='user:1', message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:26]
105        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:39]
106          ConnectionManager.send(channel='user:2', message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:26]
107        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:39]
108          ConnectionManager.send(channel='user:3', message={type: 'notification', kind: 'budget_alert', message: 'Groceries has passed 80% of its 2027-...'})    [app/core/realtime.py:26]
109        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', percent: 90, level: 80})    [app/core/realtime.py:35]
110          ConnectionManager.send(channel='wallet:1', message={type: 'budget_alert', category: 'Groceries', percent: 90, level: 80})    [app/core/realtime.py:26]
111      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
112        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
113          SQL  BEGIN
114          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
115               params (1, 2, 3)
116          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
117        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
118          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
119               params (2)
120          -> {2: 'Groceries'}
121        -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
122      -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
123    -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...)
124  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
125  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `add_expense` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 39): a new expense (owner or member)
- Line 22 — `ExpenseService.create` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 99): saves a new expense and its split, then checks the budget
- Line 23 — `require_money_role` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 34): 403 for viewers
- Line 24 — `can_handle_money` ([`backend/app/domain/roles.py`](03%20code%20walkthrough_2.md#14-backendappdomainrolespy-the-three-roles), line 12): only owners and members can pay, owe or be owed; viewers only look
- Line 26 — `ensure_open` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 22): an archived wallet is read-only for everyone
- Line 27 — `ExpenseService._check_fields` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 75): the date and category rules; returns the category name
- Line 28 — `CategoryRepository.get` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 28): a category, only if it belongs to this wallet
- Line 29 — SQL `SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER`: reads rows of `categories` where categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER.
- Line 33 — `build_shares` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 41): checks the payer and the people in the split, then works out every share (used by expenses and recurring bills)
- Line 34 — `WalletRepository.roles` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 50): user id -> role, for everyone currently in the wallet
- Line 35 — SQL `SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER`: reads rows of `memberships` where memberships.wallet_id = $1::INTEGER.
- Line 42 — `compute_shares` ([`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up), line 27): returns user_id -> share in paise; the shares always add up to total_paise exactly
- Line 45 — `ExpenseRepository.add` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 30): stages a new expense (with its shares) or settlement
- Line 46 — SQL `INSERT INTO expenses (wallet_id, description, amount_paise, expense_date, category_id, paid_by_id, split_type, created_by_id, recurring_bill_id, occur...`: adds one or more rows to `expenses`.
- Line 48 — SQL `INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...`: adds one or more rows to `expense_shares`.
- Line 50 — `announce_new_expense` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 57): the history line, notifications and live message for a new expense (also used by recurring bills)
- Line 52 — SQL `SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)`: reads rows of `users` where users.id IN ($1::INTEGER).
- Line 55 — `format_rupees` ([`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown), line 21): 10000000 -> "₹1,00,000.00", -3666 -> "-₹36.66": indian grouping, for messages people read
- Line 60 — `check_budget` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 28): after spending changes: sends the 80% and 100% alerts, each at most once per category per month
- Line 61 — `BudgetRepository.for_category` ([`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 26): the budget of one category, if it has one
- Line 64 — SQL `INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) SELECT ... FROM (VALUES ...) RETURNING notifications.id, ...`: adds one or more rows to `notifications`.
- Line 66 — SQL `SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER`: reads rows of `budgets` where budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER.
- Line 79 — `BudgetRepository.record_alert` ([`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 34): saves "this alert was sent"; returns False if it was already saved (the unique key stops a second one)
- Line 80 — SQL `INSERT INTO budget_alerts (wallet_id, category_id, month, level) VALUES (...) RETURNING budget_alerts.id, ...`: adds one or more rows to `budget_alerts`.

*The response the browser got:*

```text
201 Created
x-request-id: c56cd3ad
x-process-time: 31.9ms

{"id":1,"wallet_id":1,"description":"Groceries","amount_paise":90000,"expense_date":"2027-01-15","category_id":2,"category_name":"Groceries","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"Ravi","value":0,"share_paise":30000},{"user_id":3,"name":"Arjun","value":0,"share_paise":30000},{"user_id":2,"name":"Priya","value":0,"share_paise":30000}],"created_by_id":1,"recurring_bill_id":null,"import_id":null,"deleted":false,"version":1,"created_at":"2026-12-14T16:20:07.127468Z"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 3 | ravi | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 6 | arjun | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 7 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 8 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |
| 9 | arjun | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 10 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/me           in  {"type":"notification","kind":"expense_added","message":"Ravi added \"Groceries\" ₹900.00, paid by Ravi"}
priya  /ws/me           in  {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
arjun  /ws/me           in  {"type":"notification","kind":"expense_added","message":"Ravi added \"Groceries\" ₹900.00, paid by Ravi"}
arjun  /ws/me           in  {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
ravi   /ws/me           in  {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
ravi   /ws/wallets/1    in  {"type":"expense_added","expense_id":1}
ravi   /ws/wallets/1    in  {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
priya  /ws/wallets/1    in  {"type":"expense_added","expense_id":1}
priya  /ws/wallets/1    in  {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
arjun  /ws/wallets/1    in  {"type":"expense_added","expense_id":1}
arjun  /ws/wallets/1    in  {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
```

**What to notice:**

- **How to read this trace in stages.** Lines 2 to 16: who is asking and may they use this wallet (`get_current_user`, `get_wallet_access`). Lines 17 to 22: the service is built and `ExpenseService.create` starts. Lines 23 to 26: the checks of the role and of an open wallet. Lines 27 to 32: `_check_fields` confirms the category exists in this wallet. Lines 33 to 44: `build_shares` loads who is in the wallet and calls `compute_shares`, which returns `{1: 30000, 3: 30000, 2: 30000}`: ₹900.00 shared equally is ₹300.00 each, in paise. Lines 45 to 49: the expense and its three shares are added. Lines 50 to 59: `announce_new_expense` records a history line and **queues** a notification for the two other people and a live message for the wallet. Lines 60 to 92: `check_budget` finds that Groceries has used 90% of ₹1,000.00 and queues an alert. Lines 93 to 96: `commit()`. Lines 97 to 110: the queued messages are sent. Lines 111 to 123: the answer is built.
- **The INSERTs do not appear where you might expect.** `BaseService.record` and `notify` (lines 57 and 58) only add objects to the session; SQLAlchemy sends their `INSERT INTO activity` and `INSERT INTO notifications` later, **automatically before the next `SELECT`**, which is why they are printed under `BudgetRepository.for_category` (lines 62 to 65). The trace shows the real moment the statements were sent, not the line of the code that created the objects.
- `BudgetRepository.record_alert` returned `True` (line 82): the `budget_alerts` table remembers that Groceries has already been warned at the 80% level this month, so adding another expense does not send the same alert again; a later expense that crosses 100% would send a new one.
- `notify(user_ids={2, 3}, ...)` for the expense: **only the other two people** are notified; Ravi, who added it, is not told about his own action. The alert is queued for **everybody**, Ravi included (the `to_user` lines for users 1, 2 and 3 in the part of the trace printed in [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop)).
- `COMMIT` (line 96) comes **before** any `ConnectionManager.to_user` or `to_wallet` line: this is the outbox rule of [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop).
- The response is `201 Created` with the new expense, whose `version` is 1.
- On the screen: Ravi lands on the list (`Groceries ₹900.00`), the budget banner `Groceries is at 90% of this month's budget` appears on his wallet (`WalletLayout`), and Priya's screen, which had the dashboard open, now shows `Your balance you owe ₹300.00`. The requests of Priya, Arjun and Ravi in the table below are the reloads described in [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
ravi: Flat 302 OWNER Groceries is at 90% of this month's budget Dismiss [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Groceries Groceries Ravi ₹900.00 Previous Page 1 of 1 (1 in all) Next
priya: Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Your balance you owe ₹300.00 Add expense Groceries has used 90% of its budget this month Budgets for 2027-01 Groceries ₹900.00 of ₹1,000.00 Latest expenses 15 Jan 2027 Groceries Ravi ₹900.00
```

**13. Save changes button**

Ravi is on the open Groceries form of button 10 ("Clicking an expense in the list", in [section 10](04%20frontend%20to%20backend_3.md#10-screen-5-the-expenses-list)). He changes the amount from `900` to `950` and presses **Save changes**.

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 63 to 65:

```text
 63        if (isNew) await api.addExpense(wallet.id, body);
 64        else await api.editExpense(wallet.id, Number(expenseId), { ...body, version: expense!.version });
 65        navigate(`/wallets/${wallet.id}/expenses`);
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 66 to 67:

```text
 66    editExpense: (id: number, expenseId: number, data: ExpenseIn & { version: number }) =>
 67      request<Expense>("PUT", `${w(id)}/expenses/${expenseId}`, data),
```

**What each part does:**

- Line 64, `api.editExpense(wallet.id, Number(expenseId), { ...body, version: expense!.version })`: the same body as when adding, **plus the `version` that came with the expense** (here 1). `PUT /wallets/1/expenses/1` (`endpoints.ts` lines 66 and 67).
- Line 65: on success, back to the list.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PUT /wallets/1/expenses/1`*

```text
PUT http://localhost:8000/wallets/1/expenses/1
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"description":"Groceries","amount_paise":95000,"expense_date":"2027-01-15","category_id":2,"paid_by_id":1,"split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"version":1}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/expenses/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 17  get_service()    [app/api/expenses.py:15]
 18    ExpenseService.__init__()    [app/services/expenses.py:70]
 19      BaseService.__init__()    [app/services/base.py:53]
 20    -> ExpenseService
 21  edit_expense(expense_id=1, data=ExpenseUpdate(description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, paid_by_id=1, sp...), access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, today=2027-01-15)    [app/api/expenses.py:51]
 22    ExpenseService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1, data=ExpenseUpdate(description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, paid_by_id=1, sp...), today=2027-01-15)    [app/services/expenses.py:127]
 23      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='edit expenses')    [app/services/base.py:34]
 24        can_handle_money(role=Role.OWNER)    [app/domain/roles.py:12]
 25          -> True
 26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 27      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1)    [app/services/expenses.py:87]
 28        ExpenseRepository.get(wallet_id=1, expense_id=1)    [app/repositories/expenses.py:34]
 29          SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER
 30               params (1, 1)
 31          SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
 32               params (1)
 33          -> Expense(id=1)
 34        -> Expense(id=1)
 35      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(id=1), action='edit')    [app/services/expenses.py:94]
 36      ExpenseService._check_fields(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseUpdate(description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, paid_by_id=1, sp...), today=2027-01-15, current_category=2)    [app/services/expenses.py:75]
 37        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 38          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
 39               params (1, 2)
 40          -> Category(id=2, name='Groceries')
 41        -> 'Groceries'
 42      build_shares(wallet_id=1, amount_paise=95000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=3, value=0), ShareIn(user_id=2, value=0)], paid_by_id=1)    [app/services/expenses.py:41]
 43        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 44          SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
 45               params (1)
 46          -> {1: 'owner', 2: 'member', 3: 'member'}
 47        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 48          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 49               params (1, 2, 3)
 50          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 51        compute_shares(total_paise=95000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=3, value=0), ShareInput(user_id=2, value=0)], payer_id=1)    [app/domain/splits.py:27]
 52          -> {1: 31668, 3: 31666, 2: 31666}
 53        -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
 54      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
 55        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 56          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 57               params (1, 2, 3)
 58          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 59        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
 60          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
 61               params (2)
 62          -> {2: 'Groceries'}
 63        -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
 64      SQL  UPDATE expenses SET amount_paise=$1::BIGINT, updated_at=$2::TIMESTAMP WITH TIME ZONE, version=$3::INTEGER WHERE expenses.id = $4::INTEGER AND expenses.version = $5::INTEGER
 65           params (95000, 2026-12-14T16:20:18.499778+00:00, 2, 1, ...)
 66      SQL  INSERT INTO expense_shares (expense_id, user_id, value, share_paise) SELECT ... FROM (VALUES ...) RETURNING expense_shares.id, ...
 67           params (1, 1, 0, 31668, ...)
 68      SQL  DELETE FROM expense_shares WHERE expense_shares.id = $1::INTEGER
 69           params 3 rows, first (1,)
 70      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
 71        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 72          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 73               params (1, 2, 3)
 74          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 75        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
 76          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
 77               params (2)
 78          -> {2: 'Groceries'}
 79        -> [ExpenseOut(id=1, wallet_id=1, description='Groceries', am...)]
 80      _diff(before=ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...), after=ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, ...))    [app/services/expenses.py:179]
 81        format_rupees(paise=90000)    [app/domain/money.py:21]
 82          -> '₹900.00'
 83        format_rupees(paise=95000)    [app/domain/money.py:21]
 84          -> '₹950.00'
 85        _diff.<locals>.split_text(e=ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=90000, expense_date='2027-01-15', category_id=2, ...))    [app/services/expenses.py:181]
 86          _diff.<locals>.split_text.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/expenses.py:182]
 87            format_rupees(paise=30000)    [app/domain/money.py:21]
 88              -> '₹300.00'
 89            format_rupees(paise=30000)    [app/domain/money.py:21]
 90              -> '₹300.00'
 91            format_rupees(paise=30000)    [app/domain/money.py:21]
 92              -> '₹300.00'
 93          -> 'equal: Ravi ₹300.00, Arjun ₹300.00, P...'
 94        _diff.<locals>.split_text(e=ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, ...))    [app/services/expenses.py:181]
 95          _diff.<locals>.split_text.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/expenses.py:182]
 96            format_rupees(paise=31668)    [app/domain/money.py:21]
 97              -> '₹316.68'
 98            format_rupees(paise=31666)    [app/domain/money.py:21]
 99              -> '₹316.66'
100            format_rupees(paise=31666)    [app/domain/money.py:21]
101              -> '₹316.66'
102          -> 'equal: Ravi ₹316.68, Arjun ₹316.66, P...'
103        -> {amount: ['₹900.00', '₹950.00'], split: ['equal: Ravi ₹300.00, Arjun ₹300.00, P...', 'equal: Ravi ₹316.68, Arjun ₹316.66, P...']}
104      BaseService.record(wallet_id=1, actor_id=1, action='expense.edited', entity_type='expense', entity_id=1, summary='Ravi edited "Groceries"', changes={amount: ['₹900.00', '₹950.00'], split: ['equal: Ravi ₹300.00, Arjun ₹300.00, P...', 'equal: Ravi ₹316.68, Arjun ₹316.66, P...']})    [app/services/base.py:57]
105      BaseService.broadcast(wallet_id=1, message={type: 'expense_updated', expense_id: 1})    [app/services/base.py:69]
106      check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
107        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
108          SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
109               params (1, 1, 'expense.edited', 'expense', ...)
110          SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
111               params (1, 2)
112          -> Budget(id=1)
113        month_bounds(day=2027-01-15)    [app/services/base.py:15]
114          -> (2027-01-01, 2027-02-01, '2027-01')
115        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
116          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
117               params (1, 2027-01-01, 2027-02-01)
118          -> {2: 95000, 8: 42000}
119        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
120          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
121               params (1, 2)
122          -> Category(id=2, name='Groceries')
123        BudgetRepository.record_alert(wallet_id=1, category_id=2, month='2027-01', level=80)    [app/repositories/budgets.py:34]
124          SQL  INSERT INTO budget_alerts (wallet_id, category_id, month, level) VALUES (...) RETURNING budget_alerts.id, ...
125               params (1, 2, '2027-01', 80)
126          -> False
127      BaseService.commit()    [app/services/base.py:73]
128        SQL  COMMIT
129        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_updated', expense_id: 1})    [app/core/realtime.py:35]
130          ConnectionManager.send(channel='wallet:1', message={type: 'expense_updated', expense_id: 1})    [app/core/realtime.py:26]
131      -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, ...)
132    -> ExpenseOut(id=1, wallet_id=1, description='Groceries', amount_paise=95000, expense_date='2027-01-15', category_id=2, ...)
133  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `edit_expense` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 51): replace an expense and its split; send back the version you loaded
- Line 22 — `ExpenseService.update` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 127): changes an expense and its split together; refuses if someone else saved it first
- Line 27 — `ExpenseService._load` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 87): a live expense of this wallet, or 404
- Line 35 — `ExpenseService._require_author_or_owner` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 94): members can change only what they added; the owner can change anything
- Line 64 — SQL `UPDATE expenses SET amount_paise=$1::BIGINT, updated_at=$2::TIMESTAMP WITH TIME ZONE, version=$3::INTEGER WHERE expenses.id = $4::INTEGER AND expenses...`: changes rows of `expenses`: amount_paise=$1::BIGINT, updated_at=$2::TIMESTAMP WITH TIME ZONE, version=$3::INTEGER WHERE expenses.id = $4::INTEGER AN.
- Line 68 — SQL `DELETE FROM expense_shares WHERE expense_shares.id = $1::INTEGER`: deletes rows from `expense_shares`.
- Line 80 — `_diff` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 179): field -> [old, new] for every field the edit changed, in words a person can read
- Line 85 — `_diff.<locals>.split_text` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 181): helper inside `_diff`: writes a split as text for the before/after record.
- Line 86 — `_diff.<locals>.split_text.<locals>.<genexpr>` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 182): a one-line loop inside `split_text`: one text piece per share (`name amount`), joined with commas.

*The response the browser got:*

```text
200 OK
x-request-id: faf1fc2f
x-process-time: 38.6ms

{"id":1,"wallet_id":1,"description":"Groceries","amount_paise":95000,"expense_date":"2027-01-15","category_id":2,"category_name":"Groceries","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"name":"Ravi","value":0,"share_paise":31668},{"user_id":3,"name":"Arjun","value":0,"share_paise":31666},{"user_id":2,"name":"Priya","value":0,"share_paise":31666}],"created_by_id":1,"recurring_bill_id":null,"import_id":null,"deleted":false,"version":2,"created_at":"2026-12-14T16:20:07.127468Z"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 4 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |
| 5 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/wallets/1    in  {"type":"expense_updated","expense_id":1}
priya  /ws/wallets/1    in  {"type":"expense_updated","expense_id":1}
arjun  /ws/wallets/1    in  {"type":"expense_updated","expense_id":1}
```

**What to notice:**

- The request body ends with `"version":1`; the response (`version` 2) shows that every successful save adds one.
- The service compares `data.version` with the saved `expense.version` (`services/expenses.py` line 133: `if data.version != expense.version`). They are equal, so it goes on, checks the fields and **rebuilds the shares**: ₹950.00 over three people is `{1: 31668, 3: 31666, 2: 31666}`. 31666 × 3 = 94998, so the 2 leftover paise go to the payer (`compute_shares`, lines 54 to 56 of `domain/splits.py`): the shares always add up to the amount exactly.
- The service takes a copy of the expense **before** the change (`before`), applies the change, takes a copy **after**, and records the difference in the history (`_diff`). The activity screen later shows the line `Ravi edited "Groceries"`, with the before and after of what changed kept beside it.
- The two other people's dashboards reload (the requests of Arjun and Priya), because the backend sends `expense_updated` to the wallet.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Tea 21 Other Ravi ₹20.00 15 Jan 2027 Tea 20 Other Ravi ₹20.00 15 Jan 2027 Tea 19 Other Ravi ₹20.00 15 Jan 2027 Tea 18 Other Ravi ₹20.00 15 Jan 2027 Tea 17 Other Ravi ₹20.00 15 Jan 2027 Tea 16 Other Ravi ₹20.00 15 Jan 2027 Tea 15 Other Ravi ₹20.00 15 Jan 2027 Tea 14 Other Ravi ₹20.00 15 Jan 2027 Tea 13 Other Ravi ₹20.00 15 Jan 2027 Tea 12 Other Ravi ₹20.00 15 Jan 2027 Tea 11 Other Ravi ₹20.00 15 Jan 2027 Tea 10 Other Ravi ₹20.00 15 Jan 2027 Tea 9 Other Ravi ₹20.00 15 Jan 2027 Tea 8 Other Ravi ₹20.00 15 Jan 2027 Tea 7 Other Ravi ₹20.00 15 Jan 2027 Tea 6 Other Ravi ₹20.00 15 Jan 2027 Tea 5 Other Ravi ₹20.00 15 Jan 2027 Tea 4 Other Ravi ₹20.00 15 Jan 2027 Tea 3 Other Ravi ₹20.00 15 Jan 2027 Tea 2 Other Ravi ₹20.00 Previous Page 1 of 2 (22 in all) Next
```

**14. Save changes in the second tab (someone saved first)**

Ravi has the same expense open in two browser tabs, both showing amount 950.00 (version 2). In the first tab he saves 970 (version 3). Then in the **second** tab, which still has version 2 in its memory, he changes the description to `Veg and fruit` and presses Save changes. This is what happens when two people edit the same thing at once; here it is one person with two tabs.

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 66 to 70:

```text
 66      } catch (err) {
 67        // 409: someone else saved first; offer to reload their version (doc 1 section 17)
 68        if (err instanceof ApiError && err.status === 409) setConflict(true);
 69        setError((err as Error).message);
 70      }
```

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 112 to 112:

```text
112        {conflict && <button type="button" className="secondary" onClick={() => navigate(0)}>Reload the latest version</button>}
```

**What each part does:**

- Line 68, `if (err instanceof ApiError && err.status === 409) setConflict(true)`: a 409 status means "somebody else saved first". `conflict` becomes true.
- Line 69: the backend's message is shown in the red box.
- Line 112: because `conflict` is true, the button **Reload the latest version** appears; it is the next button of this doc.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi (second tab) → `PUT /wallets/1/expenses/1`*

```text
PUT http://localhost:8000/wallets/1/expenses/1
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"description":"Veg and fruit","amount_paise":95000,"expense_date":"2027-01-15","category_id":2,"paid_by_id":1,"split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"version":2}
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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  edit_expense(expense_id=1, data=ExpenseUpdate(description='Veg and fruit', amount_paise=95000, expense_date='2027-01-15', category_id=2, paid_by_id=1...), access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService, today=2027-01-15)    [app/api/expenses.py:51]
22    ExpenseService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1, data=ExpenseUpdate(description='Veg and fruit', amount_paise=95000, expense_date='2027-01-15', category_id=2, paid_by_id=1...), today=2027-01-15)    [app/services/expenses.py:127]
23      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='edit expenses')    [app/services/base.py:34]
24        can_handle_money(role=Role.OWNER)    [app/domain/roles.py:12]
25          -> True
26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
27      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1)    [app/services/expenses.py:87]
28        ExpenseRepository.get(wallet_id=1, expense_id=1)    [app/repositories/expenses.py:34]
29          SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER
30               params (1, 1)
31          SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
32               params (1)
33          -> Expense(id=1)
34        -> Expense(id=1)
35      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(id=1), action='edit')    [app/services/expenses.py:94]
36      AppError.__init__(detail='This expense was changed by someone e...')    [app/core/errors.py:11]
37      !! Conflict: This expense was changed by someone else, reload it
38    !! Conflict: This expense was changed by someone else, reload it
39  SQL  ROLLBACK
40  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
41  app_error_handler(exc=Conflict(detail='This expense was changed by someone e...'))    [app/core/errors.py:51]
42    -> <JSONResponse>
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
409 Conflict
x-request-id: 17c31f8c
x-process-time: 13.3ms

{"error":"conflict","detail":"This expense was changed by someone else, reload it"}
```

**What to notice:**

- The request body ends with `"version":2`, but the saved expense is already at version 3. The trace is short: it stops at `ExpenseService.update` line 134 with `raise Conflict(...)`, before anything is checked or written. The `!!` lines show the exception leaving the functions, and `app_error_handler` turns it into the response.
- The answer is `409` with `{"error":"conflict","detail":"This expense was changed by someone else, reload it"}`. **Nothing was written** (no INSERT, no UPDATE), so the first tab's 970 is kept.
- There are two guards in the backend: this comparison of the versions, and a second one in the SQL itself, `UPDATE expenses SET ... WHERE expenses.id = ... AND expenses.version = ...` (visible in the delete trace of the last button). If two saves arrive in the very same moment and both pass the first check, the database lets only one `UPDATE` match, and the other raises `StaleDataError`, which the service turns into the same `Conflict` (`services/expenses.py` lines 149 to 152).
- On the screen the form is not wiped: the person's typing stays, the red message appears and the reload button is offered.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: 
Flat 302 OWNER [tabs] Edit expense Amount (₹) Description Date Category Rent Groceries Electricity Internet Eating out Travel Shopping Other Paid by Ravi Arjun Priya Split Equally Exact amounts Percentages Ravi Arjun Priya About ₹316.66 each This expense was changed by someone else, reload it Reload the latest version Save changes Delete Back
```

**15. Reload the latest version button**

In the second tab Ravi presses **Reload the latest version**.

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 112 to 112:

```text
112        {conflict && <button type="button" className="secondary" onClick={() => navigate(0)}>Reload the latest version</button>}
```

**What each part does:**

- Line 112, `onClick={() => navigate(0)}`: `navigate(0)` is "go to the same place by reloading the page", the same as pressing F5. It is not a normal route change: the whole app starts again.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi (second tab) → `GET /auth/me`*

```text
GET http://localhost:8000/auth/me
Origin: http://localhost:5173
Authorization: Bearer <token>
```

This request has the same shape (method, path pattern and status) as the one first printed in button 1 ("Log in button"); it is printed again because it is the request this button exists for, and the values differ.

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
 9  me(user=User(id=1, username='ravi'))    [app/api/auth.py:33]
10    -> User(id=1, username='ravi')
11  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
12  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: e6d2bc6f
x-process-time: 3.4ms

{"id":1,"username":"ravi","display_name":"Ravi","email":"ravi@example.com"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi (second tab) | `GET /auth/me` | 200 | 12 | 1 | button 1 ("Log in button") |
| 3 | ravi (second tab) | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | ravi (second tab) | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | ravi (second tab) | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | ravi (second tab) | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 7 | ravi (second tab) | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | ravi (second tab) | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 9 | ravi (second tab) | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | ravi (second tab) | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | ravi (second tab) | `GET /wallets/1/expenses/1` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |
| 12 | ravi (second tab) | `GET /wallets/1/expenses/1` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |

**What to notice:**

- Because the whole page reloads, the table shows the **start-up** of the app again: two `GET /auth/me` (the saved token is checked, `StrictMode` twin), then the wallet, members, categories and notifications, and finally the expense twice. These are the requests of [section 1](04%20frontend%20to%20backend_1.md#1-how-the-frontend-starts) running again.
- The expense that comes back is the latest saved one, `amount_paise` 97000 and version 3, so the form shows `970.00` and `About ₹323.33 each` (97000 / 3 rounded down to the paise). The typed description `Veg and fruit` is gone: a reload throws away whatever was typed, and the form shows the newest saved version, from which the person can type the change again.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: 
Flat 302 OWNER [tabs] Edit expense Amount (₹) Description Date Category Rent Groceries Electricity Internet Eating out Travel Shopping Other Paid by Ravi Arjun Priya Split Equally Exact amounts Percentages Ravi Arjun Priya About ₹323.33 each Save changes Delete Back
```

**16. Delete (expense) button**

Ravi opens the expense `Tea 21` (one of the 21 small expenses) and presses **Delete**.

**The code:** from [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), lines 73 to 81:

```text
 73    const remove = async () => {
 74      if (!window.confirm("Delete this expense? It stays in the activity history.")) return;
 75      try {
 76        await api.deleteExpense(wallet.id, Number(expenseId));
 77        navigate(`/wallets/${wallet.id}/expenses`);
 78      } catch (err) {
 79        setError((err as Error).message);
 80      }
 81    };
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 68 to 68:

```text
 68    deleteExpense: (id: number, expenseId: number) => request<void>("DELETE", `${w(id)}/expenses/${expenseId}`),
```

**What each part does:**

- Line 74, `window.confirm("Delete this expense? It stays in the activity history.")`: the browser's own confirm box. If the person presses Cancel, `return` stops here and nothing is sent. The recording clicked OK.
- Line 76, `api.deleteExpense(wallet.id, Number(expenseId))`: `DELETE /wallets/1/expenses/22` (`endpoints.ts` line 68).
- Line 77: on success, back to the list.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 3: ravi → `DELETE /wallets/1/expenses/22`*

```text
DELETE http://localhost:8000/wallets/1/expenses/22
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
17  get_service()    [app/api/expenses.py:15]
18    ExpenseService.__init__()    [app/services/expenses.py:70]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> ExpenseService
21  delete_expense(expense_id=22, access=WalletAccess(wallet=1, user=1, role=OWNER), service=ExpenseService)    [app/api/expenses.py:57]
22    ExpenseService.delete(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=22)    [app/services/expenses.py:165]
23      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='delete expenses')    [app/services/base.py:34]
24        can_handle_money(role=Role.OWNER)    [app/domain/roles.py:12]
25          -> True
26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
27      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=22)    [app/services/expenses.py:87]
28        ExpenseRepository.get(wallet_id=1, expense_id=22)    [app/repositories/expenses.py:34]
29          SQL  SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.id = $2::INTEGER
30               params (1, 22)
31          SQL  SELECT expense_shares.expense_id, expense_shares.id, ... (5 columns) FROM expense_shares WHERE expense_shares.expense_id IN ($1::INTEGER) ORDER BY expense_shares.id
32               params (22)
33          -> Expense(id=22)
34        -> Expense(id=22)
35      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(id=22), action='delete')    [app/services/expenses.py:94]
36      format_rupees(paise=2000)    [app/domain/money.py:21]
37        -> '₹20.00'
38      BaseService.record(wallet_id=1, actor_id=1, action='expense.deleted', entity_type='expense', entity_id=22, summary='Ravi deleted "Tea 21" ₹20.00', changes={deleted: [False, True]})    [app/services/base.py:57]
39      BaseService.broadcast(wallet_id=1, message={type: 'expense_deleted', expense_id: 22})    [app/services/base.py:69]
40      BaseService.commit()    [app/services/base.py:73]
41        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
42             params (1, 1, 'expense.deleted', 'expense', ...)
43        SQL  UPDATE expenses SET deleted=$1::BOOLEAN, updated_at=now(), version=$2::INTEGER WHERE expenses.id = $3::INTEGER AND expenses.version = $4::INTEGER
44             params (True, 2, 22, 1)
45        SQL  COMMIT
46        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_deleted', expense_id: 22})    [app/core/realtime.py:35]
47          ConnectionManager.send(channel='wallet:1', message={type: 'expense_deleted', expense_id: 22})    [app/core/realtime.py:26]
48  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `delete_expense` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 57): soft delete
- Line 22 — `ExpenseService.delete` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 165): soft delete: the row stays, marked deleted, and stops counting everywhere
- Line 43 — SQL `UPDATE expenses SET deleted=$1::BOOLEAN, updated_at=now(), version=$2::INTEGER WHERE expenses.id = $3::INTEGER AND expenses.version = $4::INTEGER`: changes rows of `expenses`: deleted=$1::BOOLEAN, updated_at=now(), version=$2::INTEGER WHERE expenses.id = $3::INTEGER AND expenses.version = $4::IN.

*The response the browser got:*

```text
204 No Content
x-request-id: 45d06bac
x-process-time: 13.8ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 1 | ravi | `GET /wallets/1/expenses/22` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |
| 2 | ravi | `GET /wallets/1/expenses/22` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |
| 7 | ravi | `GET /wallets/1/expenses?page=1` | 200 | 48 | 8 | button 7 ("Opening the Expenses tab (empty)") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"expense_deleted","expense_id":22}
arjun  /ws/wallets/1    in  {"type":"expense_deleted","expense_id":22}
ravi   /ws/wallets/1    in  {"type":"expense_deleted","expense_id":22}
```

The browser showed a confirm box (`window.confirm`) saying: "Delete this expense? It stays in the activity history."; the recording clicked OK.

**What to notice:**

- The answer is `204 No Content`: nothing to send back.
- It is a **soft delete**. The trace shows `UPDATE expenses SET deleted=..., version=... WHERE expenses.id = ... AND expenses.version = ...` and not a `DELETE FROM`. The row is only marked, so the history keeps `Ravi deleted "Tea 21" ₹20.00` and old links still open it. The `AND expenses.version` in the `WHERE` is the second guard of the previous button.
- The statements run in `commit()`: `INSERT INTO activity` for the history line, then the `UPDATE`, then `COMMIT`, and only then `ConnectionManager.to_wallet` sends `expense_deleted` to everyone who has the wallet open. Priya's and Arjun's dashboards reload for that message.
- The list loaded afterwards no longer contains `Tea 21` (its `WHERE ... deleted IS false`).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Tea 20 Other Ravi ₹20.00 15 Jan 2027 Tea 19 Other Ravi ₹20.00 15 Jan 2027 Tea 18 Other Ravi ₹20.00 15 Jan 2027 Tea 17 Other Ravi ₹20.00 15 Jan 2027 Tea 16 Other Ravi ₹20.00 15 Jan 2027 Tea 15 Other Ravi ₹20.00 15 Jan 2027 Tea 14 Other Ravi ₹20.00 15 Jan 2027 Tea 13 Other Ravi ₹20.00 15 Jan 2027 Tea 12 Other Ravi ₹20.00 15 Jan 2027 Tea 11 Other Ravi ₹20.00 15 Jan 2027 Tea 10 Other Ravi ₹20.00 15 Jan 2027 Tea 9 Other Ravi ₹20.00 15 Jan 2027 Tea 8 Other Ravi ₹20.00 15 Jan 2027 Tea 7 Other Ravi ₹20.00 15 Jan 2027 Tea 6 Other Ravi ₹20.00 15 Jan 2027 Tea 5 Other Ravi ₹20.00 15 Jan 2027 Tea 4 Other Ravi ₹20.00 15 Jan 2027 Tea 3 Other Ravi ₹20.00 15 Jan 2027 Tea 2 Other Ravi ₹20.00 15 Jan 2027 Tea 1 Other Ravi ₹20.00 Previous Page 1 of 2 (21 in all) Next
```

### Connecting back

[`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms) and [`frontend/src/lib/money.ts`](03%20code%20walkthrough_12.md#109-frontendsrclibmoneyts-paise-to-text-and-text-back-to-paise) are explained line by line in doc 3; [react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) explains forms in React. The backend rules are in [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) and [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up).

---
