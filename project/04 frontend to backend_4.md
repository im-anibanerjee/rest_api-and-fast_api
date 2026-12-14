# Shared Wallet, doc 4 of 5: from the button to the database and back (part 4 of 6)

This is part 4 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **screens 7 to 9: balances, budgets and recurring bills**.

**All the parts of doc 4:**

- [part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request](04%20frontend%20to%20backend_1.md)
- [part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard](04%20frontend%20to%20backend_2.md)
- [part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form](04%20frontend%20to%20backend_3.md)
- **part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills** (this part)
- [part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings](04%20frontend%20to%20backend_5.md)
- [part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions](04%20frontend%20to%20backend_6.md)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What happens when I use "Opening the Balances tab" on screen 7? → [Screen 7: Balances and settling up](#12-screen-7-balances-and-settling-up)
- What happens when I use "Record this payment button (copies into the form)" on screen 7? → [Screen 7: Balances and settling up](#12-screen-7-balances-and-settling-up)
- What happens when I use "Record payment button" on screen 7? → [Screen 7: Balances and settling up](#12-screen-7-balances-and-settling-up)
- What happens when I use "Delete (payment) button" on screen 7? → [Screen 7: Balances and settling up](#12-screen-7-balances-and-settling-up)
- What happens when I use "Opening the Budgets & report tab" on screen 8? → [Screen 8: Budgets and the monthly report](#13-screen-8-budgets-and-the-monthly-report)
- What happens when I use "Set (budget) button" on screen 8? → [Screen 8: Budgets and the monthly report](#13-screen-8-budgets-and-the-monthly-report)
- What happens when I use "Choosing another month" on screen 8? → [Screen 8: Budgets and the monthly report](#13-screen-8-budgets-and-the-monthly-report)
- What happens when I use "Remove (budget) link" on screen 8? → [Screen 8: Budgets and the monthly report](#13-screen-8-budgets-and-the-monthly-report)
- What happens when I use "Opening the Recurring tab" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)
- What happens when I use "Add bill button" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)
- What happens when I use "Edit and Save (recurring bill)" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)
- What happens when I use "Pause button" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)
- What happens when I use "Resume button" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)
- What happens when I use "Stop button" on screen 9? → [Screen 9: Recurring bills](#14-screen-9-recurring-bills)

---

## 12. Screen 7: Balances and settling up

### Simple version

This tab shows how much each person is owed or owes, the fewest payments that would make everybody even, a form to record a payment that really happened, and the list of past payments.

### Real-life example

The end-of-month chat in a flat: "Arjun, you owe Ravi ₹456.53", Arjun pays by UPI, and somebody writes in the notebook that it was paid.

### Real-world use case

Every expense-sharing app (Splitwise and its cousins) has this page. The important design choice is that the app only records payments, it never moves money.

### Technical deep dive

Balances are never stored; they are **calculated** from the expenses, the shares and the recorded payments each time the page loads. A payment is an entry in the notebook that reduces what one person owes another. The page keeps two loads (`balances` and `settlements`), and both list the live `version`, so they refresh when anybody changes anything.

**17. Opening the Balances tab**

Ravi opens the Balances tab. By now the wallet holds the Groceries expense (₹970.00) and 20 small Tea expenses (₹20.00 each), all paid by Ravi and split equally between three people.

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 13 to 17:

```text
 13    const { wallet, members, version, canMoney, owner, me } = useWallet();
 14    const balances = useLoad(() => api.balances(wallet.id), [wallet.id, version]);
 15    const payments = useLoad(() => api.settlements(wallet.id), [wallet.id, version]);
 16    const people = members.filter((m) => m.role !== "viewer");
 17    const [form, setForm] = useState({ from: me, to: people.find((p) => p.user_id !== me)?.user_id ?? me, amount: "", date: todayText(), note: "" });
```

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 55 to 57:

```text
 55              {balances.data?.balances.map((b) => (
 56                <tr key={b.user_id}><td>{b.name}</td><td className="num"><Money paise={b.balance_paise} signed /></td></tr>
 57              ))}
```

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 63 to 69:

```text
 63          {balances.data?.suggestions.length === 0 && <p className="muted">Everyone is even.</p>}
 64          {balances.data?.suggestions.map((s) => (
 65            <div className="row" key={`${s.from_user_id}-${s.to_user_id}`}>
 66              <span className="grow">{s.from_name} pays {s.to_name} <Money paise={s.amount_paise} /></span>
 67              {mayRecord(s.from_user_id, s.to_user_id) && <button className="secondary" onClick={() => copySuggestion(s)}>Record this payment</button>}
 68            </div>
 69          ))}
```

**What each part does:**

- Lines 14 and 15: two loads, `api.balances` and `api.settlements`, each re-run when `version` changes. They are sent separately, so a failure of one does not hide the other.
- Line 16: `people` are the members who may pay or be paid: viewers are left out, because a viewer takes no part in the money.
- Line 17: the starting values of the "Record a payment" form: from the person using the page, to the first other person.
- Lines 55 to 57: one row per person with `Money signed`: positive green with a plus sign (`+₹913.06`), negative red with a minus.
- Lines 63 to 69: the suggestions: "Everyone is even." when there are none, otherwise one row per payment with the text `Arjun pays Ravi ₹456.53`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/balances`*

```text
GET http://localhost:8000/wallets/1/balances
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/balances` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/balances.py:12]
18    BalanceService.__init__()    [app/services/balances.py:19]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BalanceService
21  balances(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BalanceService)    [app/api/balances.py:20]
22    BalanceService.balances(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/balances.py:23]
23      load_balances(wallet_id=1)    [app/services/base.py:40]
24        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
25          SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
26               params (1)
27          -> {1: 137000}
28        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
29          SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
30               params (1)
31          -> {1: 45694, 3: 45653, 2: 45653}
32        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
33          SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
34               params (1)
35          -> ({}, {})
36        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
37          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
38               params (1, 'viewer', 'owner', 0, ...)
39          -> [1, 2, 3]
40        compute_balances(paid={1: 137000}, owed={1: 45694, 3: 45653, 2: 45653}, sent={}, received={}, people=[1, 2, 3])    [app/domain/balances.py:13]
41          -> {1: 91306, 2: -45653, 3: -45653}
42        -> {1: 91306, 2: -45653, 3: -45653}
43      WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
44        SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
45             params (1)
46        -> {1: 'owner', 2: 'member', 3: 'member'}
47      UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
48        SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
49             params (1, 2, 3)
50        -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
51      BalanceService.balances.<locals>.<lambda>(u=1)    [app/services/balances.py:32]
52        -> (-91306, 'Ravi')
53      BalanceService.balances.<locals>.<lambda>(u=2)    [app/services/balances.py:32]
54        -> (45653, 'Priya')
55      BalanceService.balances.<locals>.<lambda>(u=3)    [app/services/balances.py:32]
56        -> (45653, 'Arjun')
57      suggest_payments(balances={1: 91306, 2: -45653, 3: -45653})    [app/domain/balances.py:18]
58        suggest_payments.<locals>.<genexpr>(.0=<dict_itemiterator>)    [app/domain/balances.py:20]
59        suggest_payments.<locals>.<genexpr>(.0=<dict_itemiterator>)    [app/domain/balances.py:21]
60        -> [SuggestedPayment(from_user_id=3, to_user_id=1, amount_paise=45653), SuggestedPayment(from_user_id=2, to_user_id=1, amount_paise=45653)]
61      -> BalancesOut(balances=[{user_id: 1, name: 'Ravi', role: 'owner', balance_paise: 91306}, {user_id: 3, name: 'Arjun', ro...)
62    -> BalancesOut(balances=[{user_id: 1, name: 'Ravi', role: 'owner', balance_paise: 91306}, {user_id: 3, name: 'Arjun', ro...)
63  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
64  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 12): one service per request
- Line 18 — `BalanceService.__init__` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 19): builds the balance service.
- Line 21 — `balances` ([`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 20): balances and who should pay whom
- Line 22 — `BalanceService.balances` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 23): each person's balance and the fewest payments that clear them all
- Line 51 — `BalanceService.balances.<locals>.<lambda>` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 32): the sort key of line 32: people are listed with the biggest balance first (`-balances[u]`), and by name when two balances are equal.
- Line 57 — `suggest_payments` ([`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 18): greedy: the person who owes most pays the person owed most, until everyone is at zero
- Line 58 — `suggest_payments.<locals>.<genexpr>` ([`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 20): a one-line loop of `suggest_payments`: it collects the people with a negative (debtors, line 20) or a positive (creditors, line 21) balance into a list that is then sorted, biggest first.
- Line 59 — `suggest_payments.<locals>.<genexpr>` ([`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 21): a one-line loop of `suggest_payments`: it collects the people with a negative (debtors, line 20) or a positive (creditors, line 21) balance into a list that is then sorted, biggest first.

*The response the browser got:*

```text
200 OK
x-request-id: 0980fab4
x-process-time: 27.4ms

{"balances":[{"user_id":1,"name":"Ravi","role":"owner","balance_paise":91306},{"user_id":3,"name":"Arjun","role":"member","balance_paise":-45653},{"user_id":2,"name":"Priya","role":"member","balance_paise":-45653}],"suggestions":[{"from_user_id":3,"from_name":"Arjun","to_user_id":1,"to_name":"Ravi","amount_paise":45653},{"from_user_id":2,"from_name":"Priya","to_user_id":1,"to_name":"Ravi","amount_paise":45653}]}
```

*Request 2: ravi → `GET /wallets/1/settlements`*

```text
GET http://localhost:8000/wallets/1/settlements
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/settlements` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/balances.py:12]
18    BalanceService.__init__()    [app/services/balances.py:19]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BalanceService
21  settlements(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BalanceService)    [app/api/balances.py:26]
22    BalanceService.settlements(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/balances.py:45]
23      ExpenseRepository.list_settlements(wallet_id=1)    [app/repositories/expenses.py:136]
24        SQL  SELECT settlements.id, settlements.wallet_id, ... (10 columns) FROM settlements WHERE settlements.wallet_id = $1::INTEGER ORDER BY settlements.settled_on DESC, settlements.id DESC
25             params (1)
26        -> []
27      BalanceService._settlements_out(settlements=[])    [app/services/balances.py:38]
28        UserRepository.names(user_ids={})    [app/repositories/users.py:29]
29          -> {}
30        -> []
31      -> []
32    -> []
33  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
34  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `settlements` ([`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 26): recorded payments, newest first
- Line 22 — `BalanceService.settlements` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 45): every recorded payment, newest first
- Line 23 — `ExpenseRepository.list_settlements` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 136): all settle-ups of a wallet, newest first, deleted ones included
- Line 24 — SQL `SELECT settlements.id, settlements.wallet_id, ... (10 columns) FROM settlements WHERE settlements.wallet_id = $1::INTEGER ORDER BY settlements.settled...`: reads rows of `settlements` where settlements.wallet_id = $1::INTEGER.
- Line 27 — `BalanceService._settlements_out` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 38): settlement rows -> api objects with names

*The response the browser got:*

```text
200 OK
x-request-id: b0408f41
x-process-time: 12.3ms

[]
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 3 | ravi | `GET /wallets/1/settlements` | 200 | 34 | 4 | button 17 ("Opening the Balances tab") |
| 4 | ravi | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |

**What to notice:**

- The trace of `GET /wallets/1/balances` is the calculation in the open: `load_balances` reads **three** totals from the database, what each person **paid** (`{1: 137000}`: Ravi paid ₹1,370.00 in all), what each person's **shares** add up to (`{1: 45694, 3: 45653, 2: 45653}`) and the **settlements** (none yet); then `compute_balances` does `paid - owed + sent - received` for each person, with no SQL: `{1: 91306, 2: -45653, 3: -45653}` (Ravi is owed ₹913.06, the others owe ₹456.53 each).
- The shares of the three people differ by a few paise (45694 against 45653) because the payer gets the leftover paise of every split (the rule of button 13 ("Save changes button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form))); 1 + 20 splits left Ravi 41 paise more than the others. The three balances add up to exactly zero: 91306 − 45653 − 45653.
- `suggest_payments` is a greedy rule: the person who owes most pays the person who is owed most, until everybody is at zero. Here that gives two payments, both to Ravi, which is the fewest possible.
- Both requests were sent twice (`StrictMode`); the second of each has the same shape.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/balances
Flat 302 OWNER [tabs] Balances Ravi +₹913.06 Arjun -₹456.53 Priya -₹456.53 Fewest payments to settle up Arjun pays Ravi ₹456.53 Record this payment Priya pays Ravi ₹456.53 Record this payment Record a payment From Ravi Arjun Priya To Ravi Arjun Priya Amount (₹) Date Note Record payment Past payments
```

**18. Record this payment button (copies into the form)**

Arjun opens the Balances tab in his own browser and presses **Record this payment** next to `Arjun pays Ravi ₹456.53`.

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 21 to 24:

```text
 21    const mayRecord = (from: number, to: number) => canMoney && (owner || from === me || to === me);
 22  
 23    // "Record this payment" copies a suggestion into the form below
 24    const copySuggestion = (s: Suggestion) => setForm({ ...form, from: s.from_user_id, to: s.to_user_id, amount: paiseToInput(s.amount_paise) });
```

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 67 to 67:

```text
 67              {mayRecord(s.from_user_id, s.to_user_id) && <button className="secondary" onClick={() => copySuggestion(s)}>Record this payment</button>}
```

**What each part does:**

- Line 21, `mayRecord(from, to)`: a payment may be recorded by someone who handles money (`canMoney`) and who is the owner or one of the two people in the payment. This is why Arjun sees the button only on **his own** line; the line `Priya pays Ravi` has none for him (compare the recorded screen text below).
- Line 24, `copySuggestion(s)`: copies the suggestion into the form: `from` and `to` become the two people and `amount` becomes `paiseToInput(45653)`, the text `456.53`.
- Line 67: the button, drawn only when `mayRecord` is true.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

- No request is sent: this button only changes what the screen shows, using data the page already has.

**What to notice:**

- **No request is sent.** This button only changes the form's state; the screen already has all the data. Nothing happens on the network and nothing in the backend, which is why the list of requests below is empty.
- It is the same idea as the filters of the expense list: first a draft in the browser, and only a later button (the next one) sends it.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/balances
Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Balances Ravi +₹913.06 Arjun -₹456.53 Priya -₹456.53 Fewest payments to settle up Arjun pays Ravi ₹456.53 Record this payment Priya pays Ravi ₹456.53 Record a payment From Ravi Arjun Priya To Ravi Arjun Priya Amount (₹) Date Note Record payment Past payments
```

**19. Record payment button**

Arjun presses **Record payment**, with the form filled by the previous button: from Arjun to Ravi, ₹456.53, dated 15 Jan 2027.

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 26 to 37:

```text
 26    const record = async (event: FormEvent) => {
 27      event.preventDefault();
 28      setError(null);
 29      const amount = rupeesToPaise(form.amount);
 30      if (amount === null || amount <= 0) return setError("Enter an amount like 1000 or 999.50");
 31      try {
 32        await api.recordPayment(wallet.id, { from_user_id: form.from, to_user_id: form.to, amount_paise: amount, settled_on: form.date, note: form.note });
 33        setForm({ ...form, amount: "", note: "" });
 34      } catch (err) {
 35        setError((err as Error).message);
 36      }
 37    };
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 73 to 73:

```text
 73    recordPayment: (id: number, data: SettlementIn) => request<Settlement>("POST", `${w(id)}/settlements`, data),
```

**What each part does:**

- Line 29, `rupeesToPaise(form.amount)`: `"456.53"` becomes `45653`. An empty or invalid amount stops here with `Enter an amount like 1000 or 999.50`.
- Line 32: `api.recordPayment(wallet.id, {...})`: `POST /wallets/1/settlements` with the two people, the amount in paise, the date and a note (empty here).
- Line 33: on success the amount and note are cleared; the page does **not** reload anything by itself.
- Lines 34 to 36: a refusal is shown in the red box.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: arjun → `POST /wallets/1/settlements`*

```text
POST http://localhost:8000/wallets/1/settlements
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"from_user_id":3,"to_user_id":1,"amount_paise":45653,"settled_on":"2027-01-15","note":""}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/settlements` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/balances.py:12]
18    BalanceService.__init__()    [app/services/balances.py:19]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BalanceService
21  record_payment(data=SettlementIn(from_user_id=3, to_user_id=1, amount_paise=45653, settled_on='2027-01-15', note=''), access=WalletAccess(wallet=1, user=3, role=MEMBER), service=BalanceService, today=2027-01-15)    [app/api/balances.py:32]
22    BalanceService.record_payment(access=WalletAccess(wallet=1, user=3, role=MEMBER), data=SettlementIn(from_user_id=3, to_user_id=1, amount_paise=45653, settled_on='2027-01-15', note=''), today=2027-01-15)    [app/services/balances.py:49]
23      require_money_role(access=WalletAccess(wallet=1, user=3, role=MEMBER), action='record payments')    [app/services/base.py:34]
24        can_handle_money(role=Role.MEMBER)    [app/domain/roles.py:12]
25          -> True
26      ensure_open(access=WalletAccess(wallet=1, user=3, role=MEMBER))    [app/services/base.py:22]
27      WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
28        SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
29             params (1)
30        -> {1: 'owner', 2: 'member', 3: 'member'}
31      BalanceService.record_payment.<locals>.<genexpr>(.0=<tuple_iterator>)    [app/services/balances.py:58]
32      ExpenseRepository.add(obj=Settlement())    [app/repositories/expenses.py:30]
33      SQL  INSERT INTO settlements (wallet_id, from_user_id, to_user_id, amount_paise, settled_on, note, created_by_id, deleted) VALUES (...) RETURNING settlements.id, ...
34           params (1, 3, 1, 45653, ...)
35      BalanceService._settlements_out(settlements=[Settlement(id=1)])    [app/services/balances.py:38]
36        UserRepository.names(user_ids={1, 3})    [app/repositories/users.py:29]
37          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER)
38               params (1, 3)
39          -> {1: 'Ravi', 3: 'Arjun'}
40        -> [SettlementOut(id=1, from_user_id=3, from_name='Arjun', to...)]
41      format_rupees(paise=45653)    [app/domain/money.py:21]
42        -> '₹456.53'
43      BaseService.record(wallet_id=1, actor_id=3, action='settlement.recorded', entity_type='settlement', entity_id=1, summary='Arjun paid Ravi ₹456.53', changes=None)    [app/services/base.py:57]
44      BaseService.notify(user_ids={1}, wallet_id=1, kind='settlement', message='Arjun paid Ravi ₹456.53', link='/wallets/1/balances')    [app/services/base.py:63]
45      BaseService.broadcast(wallet_id=1, message={type: 'settlement_added', settlement_id: 1})    [app/services/base.py:69]
46      BaseService.commit()    [app/services/base.py:73]
47        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
48             params (1, 3, 'settlement.recorded', 'settlement', ...)
49        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
50             params (1, 1, 'settlement', 'Arjun paid Ravi ₹456.53', ...)
51        SQL  COMMIT
52        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'settlement', message: 'Arjun paid Ravi ₹456.53'})    [app/core/realtime.py:39]
53          ConnectionManager.send(channel='user:1', message={type: 'notification', kind: 'settlement', message: 'Arjun paid Ravi ₹456.53'})    [app/core/realtime.py:26]
54        ConnectionManager.to_wallet(wallet_id=1, message={type: 'settlement_added', settlement_id: 1})    [app/core/realtime.py:35]
55          ConnectionManager.send(channel='wallet:1', message={type: 'settlement_added', settlement_id: 1})    [app/core/realtime.py:26]
56      -> SettlementOut(id=1, from_user_id=3, from_name='Arjun', to_user_id=1, to_name='Ravi', amount_paise=45653, ...)
57    -> SettlementOut(id=1, from_user_id=3, from_name='Arjun', to_user_id=1, to_name='Ravi', amount_paise=45653, ...)
58  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `record_payment` ([`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 32): record a payment made outside the app
- Line 22 — `BalanceService.record_payment` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 49): records "from paid to" outside the app; balances move by that amount
- Line 31 — `BalanceService.record_payment.<locals>.<genexpr>` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 58): a one-line loop over the two people of the payment: it is true if **either** of them is not an owner or a member of this wallet, which makes `any(...)` refuse the payment.
- Line 33 — SQL `INSERT INTO settlements (wallet_id, from_user_id, to_user_id, amount_paise, settled_on, note, created_by_id, deleted) VALUES (...) RETURNING settlemen...`: adds one or more rows to `settlements`.
- Line 37 — SQL `SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER)`: reads rows of `users` where users.id IN ($1::INTEGER, $2::INTEGER).

*The response the browser got:*

```text
201 Created
x-request-id: 17fb4936
x-process-time: 20.5ms

{"id":1,"from_user_id":3,"from_name":"Arjun","to_user_id":1,"to_name":"Ravi","amount_paise":45653,"settled_on":"2027-01-15","note":"","created_by_id":3,"deleted":false,"created_at":"2026-12-14T16:20:36.909881Z"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 3 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 4 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 5 | ravi | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 6 | ravi | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 7 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"settlement_added","settlement_id":1}
arjun  /ws/wallets/1    in  {"type":"settlement_added","settlement_id":1}
ravi   /ws/me           in  {"type":"notification","kind":"settlement","message":"Arjun paid Ravi ₹456.53"}
ravi   /ws/wallets/1    in  {"type":"settlement_added","settlement_id":1}
```

**What to notice:**

- The page reloads because of the **live message**, not because of the button: the backend sends `{"type":"settlement_added","settlement_id":1}` to everybody who has the wallet open, including Arjun himself. This is why the balances and the past payments of both Arjun and Ravi were loaded again in the table below, and Priya's dashboard too.
- The trace: `BalanceService.record_payment` checks the role (a member may record, `require_money_role`), loads who is in the wallet, and runs the rules of a payment: the two people must be different, the date cannot be in the future, both must be an owner or a member of this wallet (the generator expression at line 31), and a member may only record a payment they are part of. The settlement is added, a history line recorded (`settlement.recorded`), a notification queued **only for Ravi** (`notify(user_ids={1}, ...)`: the other person of the payment), and the live message queued.
- `BaseService.commit()` writes the activity line and the notification and commits, and only then sends `to_user(1)` (the bell of Ravi) and `to_wallet(1)`.
- The response is `201 Created` with the settlement, including `"created_by_id":3` (Arjun) and `"deleted":false`.
- The recorded screens afterwards show the result for both: `Ravi +₹456.53 Arjun ₹0.00 Priya -₹456.53` and the payment `15 Jan 2027 Arjun paid Ravi ₹456.53 Delete`; the suggestion list has shrunk to the one payment that is left.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
arjun: Flat 302 MEMBER Groceries is at 90% of this month's budget Dismiss [tabs] Balances Ravi +₹456.53 Arjun ₹0.00 Priya -₹456.53 Fewest payments to settle up Priya pays Ravi ₹456.53 Record a payment From Ravi Arjun Priya To Ravi Arjun Priya Amount (₹) Date Note Record payment Past payments 15 Jan 2027 Arjun paid Ravi ₹456.53 Delete
ravi: Flat 302 OWNER [tabs] Balances Ravi +₹456.53 Arjun ₹0.00 Priya -₹456.53 Fewest payments to settle up Priya pays Ravi ₹456.53 Record this payment Record a payment From Ravi Arjun Priya To Ravi Arjun Priya Amount (₹) Date Note Record payment Past payments 15 Jan 2027 Arjun paid Ravi ₹456.53 Delete
```

**20. Delete (payment) button**

Ravi, the owner, presses **Delete** next to the payment `Arjun paid Ravi ₹456.53`, as if it had been written by mistake.

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 39 to 46:

```text
 39    const remove = async (id: number) => {
 40      if (!window.confirm("Delete this payment? Balances go back to how they were.")) return;
 41      try {
 42        await api.deletePayment(wallet.id, id);
 43      } catch (err) {
 44        setError((err as Error).message);
 45      }
 46    };
```

**The code:** from [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), lines 101 to 101:

```text
101                  <td>{!p.deleted && canMoney && (owner || p.created_by_id === me) && <button className="link" onClick={() => remove(p.id)}>Delete</button>}</td>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 74 to 74:

```text
 74    deletePayment: (id: number, settlementId: number) => request<void>("DELETE", `${w(id)}/settlements/${settlementId}`),
```

**What each part does:**

- Line 101: the Delete button is drawn only for a payment that is not already deleted and only to people who may delete it: the owner, or the person who recorded it (`p.created_by_id === me`).
- Line 40, `window.confirm("Delete this payment? Balances go back to how they were.")`: the browser's confirm box; the recording clicked OK. Cancel would stop here.
- Line 42: `api.deletePayment(wallet.id, id)`: `DELETE /wallets/1/settlements/1`, answered by `204 No Content`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `DELETE /wallets/1/settlements/1`*

```text
DELETE http://localhost:8000/wallets/1/settlements/1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/settlements/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/balances.py:12]
18    BalanceService.__init__()    [app/services/balances.py:19]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BalanceService
21  delete_payment(settlement_id=1, access=WalletAccess(wallet=1, user=1, role=OWNER), service=BalanceService)    [app/api/balances.py:38]
22    BalanceService.delete_payment(access=WalletAccess(wallet=1, user=1, role=OWNER), settlement_id=1)    [app/services/balances.py:74]
23      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='delete payments')    [app/services/base.py:34]
24        can_handle_money(role=Role.OWNER)    [app/domain/roles.py:12]
25          -> True
26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
27      ExpenseRepository.get_settlement(wallet_id=1, settlement_id=1)    [app/repositories/expenses.py:132]
28        SQL  SELECT settlements.id, settlements.wallet_id, ... (10 columns) FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.id = $2::INTEGER
29             params (1, 1)
30        -> Settlement(id=1)
31      BalanceService._settlements_out(settlements=[Settlement(id=1)])    [app/services/balances.py:38]
32        UserRepository.names(user_ids={1, 3})    [app/repositories/users.py:29]
33          SQL  UPDATE settlements SET deleted=$1::BOOLEAN WHERE settlements.id = $2::INTEGER
34               params (True, 1)
35          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER)
36               params (1, 3)
37          -> {1: 'Ravi', 3: 'Arjun'}
38        -> [SettlementOut(id=1, from_user_id=3, from_name='Arjun', to...)]
39      format_rupees(paise=45653)    [app/domain/money.py:21]
40        -> '₹456.53'
41      BaseService.record(wallet_id=1, actor_id=1, action='settlement.deleted', entity_type='settlement', entity_id=1, summary='Ravi deleted the payment Arjun → Ravi...', changes={deleted: [False, True]})    [app/services/base.py:57]
42      BaseService.broadcast(wallet_id=1, message={type: 'settlement_deleted', settlement_id: 1})    [app/services/base.py:69]
43      BaseService.commit()    [app/services/base.py:73]
44        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
45             params (1, 1, 'settlement.deleted', 'settlement', ...)
46        SQL  COMMIT
47        ConnectionManager.to_wallet(wallet_id=1, message={type: 'settlement_deleted', settlement_id: 1})    [app/core/realtime.py:35]
48          ConnectionManager.send(channel='wallet:1', message={type: 'settlement_deleted', settlement_id: 1})    [app/core/realtime.py:26]
49  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `delete_payment` ([`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 38): soft delete a payment
- Line 22 — `BalanceService.delete_payment` ([`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 74): soft delete, by whoever recorded it or the owner
- Line 27 — `ExpenseRepository.get_settlement` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 132): a settlement, only if it belongs to this wallet
- Line 28 — SQL `SELECT settlements.id, settlements.wallet_id, ... (10 columns) FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.id = $2::INT...`: reads rows of `settlements` where settlements.wallet_id = $1::INTEGER AND settlements.id = $2::INTEGER.
- Line 33 — SQL `UPDATE settlements SET deleted=$1::BOOLEAN WHERE settlements.id = $2::INTEGER`: changes rows of `settlements`: deleted=$1::BOOLEAN WHERE settlements.id = $2::INTEGER.

*The response the browser got:*

```text
204 No Content
x-request-id: 27ded199
x-process-time: 17.2ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 3 | ravi | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 6 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"settlement_deleted","settlement_id":1}
arjun  /ws/wallets/1    in  {"type":"settlement_deleted","settlement_id":1}
ravi   /ws/wallets/1    in  {"type":"settlement_deleted","settlement_id":1}
```

The browser showed a confirm box (`window.confirm`) saying: "Delete this payment? Balances go back to how they were."; the recording clicked OK.

**What to notice:**

- It is a **soft delete** again (`UPDATE settlements SET deleted=...`), not a `DELETE FROM`: the history keeps `Ravi deleted the payment Arjun → Ravi ...`, and the row shows in the list as `Arjun paid Ravi (deleted)` with a strike-through.
- Deleted payments are left out of the totals (`settlements.deleted IS false` in `settlement_totals`), which is why the balances go back to `Ravi +₹913.06, Arjun -₹456.53, Priya -₹456.53` and both suggestions return.
- The balances page of Arjun and the dashboards reloaded for the `settlement_deleted` live message.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/balances
Flat 302 OWNER [tabs] Balances Ravi +₹913.06 Arjun -₹456.53 Priya -₹456.53 Fewest payments to settle up Arjun pays Ravi ₹456.53 Record this payment Priya pays Ravi ₹456.53 Record this payment Record a payment From Ravi Arjun Priya To Ravi Arjun Priya Amount (₹) Date Note Record payment Past payments 15 Jan 2027 Arjun paid Ravi (deleted) ₹456.53
```

### Connecting back

[`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up) is explained line by line in doc 3; [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments) and [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) have the rules and the calculation. [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) explains why the `version` in the list makes it refresh.

---

## 13. Screen 8: Budgets and the monthly report

### Simple version

The owner sets a monthly spending limit for any category, and the page shows how much of each limit has been used this month, plus a report of the month by category and by person.

### Real-life example

Envelopes of cash in a drawer: "Groceries ₹1,000 a month", and a note at the end of the month of how much of each envelope was spent.

### Real-world use case

Budgets and monthly reports are in every finance tool. The alert at 80% and 100% is what makes a budget useful: it speaks before the money is gone.

### Technical deep dive

The page has two loads, the budgets and the report, both for the month in the box at the top; changing the month or any live message loads both again. Only the owner sees the buttons that change a budget.

**21. Opening the Budgets & report tab**

Ravi opens the Budgets & report tab of the wallet, before any budget exists. The browser's clock says it is January 2027, so the month box starts at `2027-01`.

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 11 to 19:

```text
 11  export function BudgetsPage() {
 12    const { wallet, categories, version, owner } = useWallet();
 13    const [month, setMonth] = useState(monthOf(todayText()));
 14    const budgets = useLoad(() => api.budgets(wallet.id, month), [wallet.id, month, version]);
 15    const report = useLoad(() => api.monthlyReport(wallet.id, month), [wallet.id, month, version]);
 16    // what the owner has typed into each category's limit box, by category id
 17    const [limits, setLimits] = useState<Record<number, string>>({});
 18    const [error, setError] = useState<string | null>(null);
 19    const editable = owner && !wallet.archived;
```

**What each part does:**

- Line 13, `useState(monthOf(todayText()))`: the month starts as the current month, as text like `2027-01`.
- Lines 14 and 15: the two loads, `api.budgets(wallet.id, month)` and `api.monthlyReport(wallet.id, month)`. Each lists `month` and `version` in its dependencies.
- Line 19: `editable` is true only for the owner of a wallet that is not archived; the other people see the budgets but not the buttons.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/budgets?month=2027-01`*

```text
GET http://localhost:8000/wallets/1/budgets?month=2027-01
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/budgets?month=2027-01` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/budgets.py:13]
18    BudgetService.__init__()    [app/services/budgets.py:50]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BudgetService
21  budgets(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BudgetService, today=2027-01-15, month='2027-01')    [app/api/budgets.py:21]
22    BudgetService.for_month(access=WalletAccess(wallet=1, user=1, role=OWNER), day=2027-01-01)    [app/services/budgets.py:54]
23      month_bounds(day=2027-01-01)    [app/services/base.py:15]
24        -> (2027-01-01, 2027-02-01, '2027-01')
25      budget_statuses(wallet_id=1, day=2027-01-01)    [app/services/budgets.py:17]
26        month_bounds(day=2027-01-01)    [app/services/base.py:15]
27          -> (2027-01-01, 2027-02-01, '2027-01')
28        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
29          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
30               params (1, 2027-01-01, 2027-02-01)
31          -> {}
32        BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
33          SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
34               params (1)
35          -> []
36        -> []
37      -> BudgetsOut(month='2027-01', items=[])
38    -> BudgetsOut(month='2027-01', items=[])
39  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
40  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 13): one service per request
- Line 18 — `BudgetService.__init__` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 50): builds the budget service.
- Line 21 — `budgets` ([`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 21): every budget with spending for the month (this month if none is given)
- Line 22 — `BudgetService.for_month` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 54): every budget with this month's spending

*The response the browser got:*

```text
200 OK
x-request-id: e2fd000b
x-process-time: 22.0ms

{"month":"2027-01","items":[]}
```

*Request 2: ravi → `GET /wallets/1/reports/monthly?month=2027-01`*

```text
GET http://localhost:8000/wallets/1/reports/monthly?month=2027-01
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/reports/monthly?month=2027-01` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_reports()    [app/api/history.py:24]
18    BaseService.__init__()    [app/services/base.py:53]
19    -> ReportService
20  monthly_report(month='2027-01', access=WalletAccess(wallet=1, user=1, role=OWNER), service=ReportService)    [app/api/history.py:37]
21    ReportService.monthly(access=WalletAccess(wallet=1, user=1, role=OWNER), month='2027-01')    [app/services/reports.py:17]
22      month_bounds(day=2027-01-01)    [app/services/base.py:15]
23        -> (2027-01-01, 2027-02-01, '2027-01')
24      ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
25        SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
26             params (1, 2027-01-01, 2027-02-01)
27        -> {}
28      BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
29        SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
30             params (1)
31        -> []
32      CategoryRepository.names(category_ids={})    [app/repositories/categories.py:38]
33        -> {}
34      ExpenseRepository.paid_in(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:101]
35        SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.paid_by_id
36             params (1, 2027-01-01, 2027-02-01)
37        -> {}
38      ExpenseRepository.shares_in(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:111]
39        SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE A...
40             params (1, 2027-01-01, 2027-02-01)
41        -> {}
42      UserRepository.names(user_ids={})    [app/repositories/users.py:29]
43        -> {}
44      ExpenseRepository.month_count(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:94]
45        SQL  SELECT count(*) AS count_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE
46             params (1, 2027-01-01, 2027-02-01)
47        -> 0
48      -> MonthlyReport(month='2027-01', total_paise=0, expense_count=0, by_category=[], by_person=[])
49    -> MonthlyReport(month='2027-01', total_paise=0, expense_count=0, by_category=[], by_person=[])
50  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
51  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_reports` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 24): one service per request
- Line 20 — `monthly_report` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 37): totals by category and by person for ?month=YYYY-MM
- Line 21 — `ReportService.monthly` ([`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), line 17): totals by category (with budget use) and by person (paid vs share) for one month
- Line 34 — `ExpenseRepository.paid_in` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 101): user id -> what they paid in [start, end)
- Line 35 — SQL `SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND...`: counts or adds up rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE.
- Line 38 — `ExpenseRepository.shares_in` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 111): user id -> their shares of expenses in [start, end)
- Line 44 — `ExpenseRepository.month_count` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 94): how many non-deleted expenses fall in [start, end)
- Line 45 — SQL `SELECT count(*) AS count_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AN...`: counts or adds up rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE.

*The response the browser got:*

```text
200 OK
x-request-id: 782281f8
x-process-time: 25.7ms

{"month":"2027-01","total_paise":0,"expense_count":0,"by_category":[],"by_person":[]}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 3 | ravi | `GET /wallets/1/budgets?month=2027-01` | 200 | 40 | 5 | button 21 ("Opening the Budgets & report tab") |
| 4 | ravi | `GET /wallets/1/reports/monthly?month=2027-01` | 200 | 51 | 8 | button 21 ("Opening the Budgets & report tab") |

**What to notice:**

- The two requests are `GET /wallets/1/budgets?month=2027-01` and `GET /wallets/1/reports/monthly?month=2027-01` (each twice, `StrictMode`). With nothing set and nothing spent the answers are `{"month":"2027-01","items":[]}` and `{"month":"2027-01","total_paise":0,"expense_count":0,"by_category":[],"by_person":[]}`.
- The month travels as a **query parameter** (`?month=2027-01`). The route turns the text into the date `2027-01-01` (`for_month(day=2027-01-01)` in the trace) and `month_bounds` works out the range it needs, `(2027-01-01, 2027-02-01, '2027-01')`: spending is added up for dates from the first day (included) to the first day of the next month (excluded).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/budgets
Flat 302 OWNER [tabs] Month Budgets No budgets yet. Set a monthly limit Rent Set Groceries Set Electricity Set Internet Set Eating out Set Travel Set Shopping Set Other Set Report for 2027-01 ₹0.00 spent in 0 expenses By category By person Person Paid Their share Difference
```

**22. Set (budget) button**

Ravi types `1000` in the box beside Groceries and presses **Set**.

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 21 to 31:

```text
 21    const save = async (categoryId: number) => {
 22      const paise = rupeesToPaise(limits[categoryId] ?? "");
 23      if (paise === null || paise <= 0) return setError("Enter a monthly limit like 5000");
 24      setError(null);
 25      try {
 26        await api.setBudget(wallet.id, categoryId, paise);
 27        setLimits({ ...limits, [categoryId]: "" });
 28      } catch (err) {
 29        setError((err as Error).message);
 30      }
 31    };
```

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 67 to 69:

```text
 67                  <input className="short" inputMode="decimal" placeholder={current ? paiseToInput(current.limit_paise) : "₹ per month"}
 68                         value={limits[c.id] ?? ""} onChange={(e) => setLimits({ ...limits, [c.id]: e.target.value })} />
 69                  <button className="secondary" onClick={() => save(c.id)}>{current ? "Change" : "Set"}</button>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 78 to 79:

```text
 78    setBudget: (id: number, categoryId: number, limit_paise: number) =>
 79      request<{ month: string; items: BudgetStatus[] }>("PUT", `${w(id)}/budgets/${categoryId}`, { limit_paise }),
```

**What each part does:**

- Lines 67 and 68: the box shows the typed text from `limits[c.id]`; typing changes only that state.
- Line 69: the button says `Change` if the category already has a budget and `Set` if not, and calls `save(c.id)`.
- Line 22: `rupeesToPaise("1000")` is `100000` paise; an invalid or empty value stops at line 23 with `Enter a monthly limit like 5000`.
- Line 26: `api.setBudget(wallet.id, categoryId, paise)`: `PUT /wallets/1/budgets/2` with `{"limit_paise":100000}`. `PUT` is "make it so": the same call with the same body can be repeated safely, and it creates the budget or changes it.
- Line 27: clears the box after a success.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PUT /wallets/1/budgets/2`*

```text
PUT http://localhost:8000/wallets/1/budgets/2
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"limit_paise":100000}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/budgets/2` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/budgets.py:13]
18    BudgetService.__init__()    [app/services/budgets.py:50]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BudgetService
21  set_budget(category_id=2, data=BudgetIn(limit_paise=100000), access=WalletAccess(wallet=1, user=1, role=OWNER), service=BudgetService, today=2027-01-15)    [app/api/budgets.py:28]
22    BudgetService.set(access=WalletAccess(wallet=1, user=1, role=OWNER), category_id=2, data=BudgetIn(limit_paise=100000), today=2027-01-15)    [app/services/budgets.py:58]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='set budgets')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
26        SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
27             params (1, 2)
28        -> Category(id=2, name='Groceries')
29      BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
30        SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
31             params (1, 2)
32      BudgetRepository.add(budget=Budget())    [app/repositories/budgets.py:14]
33      SQL  INSERT INTO budgets (wallet_id, category_id, limit_paise) VALUES (...) RETURNING budgets.id, ...
34           params (1, 2, 100000)
35      format_rupees(paise=100000)    [app/domain/money.py:21]
36        -> '₹1,000.00'
37      format_rupees(paise=100000)    [app/domain/money.py:21]
38        -> '₹1,000.00'
39      BaseService.record(wallet_id=1, actor_id=1, action='budget.set', entity_type='budget', entity_id=1, summary='Ravi set the Groceries budget to ₹1,0...', changes={limit: ['none', '₹1,000.00']})    [app/services/base.py:57]
40      check_budget(service=BudgetService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
41        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
42          SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
43               params (1, 1, 'budget.set', 'budget', ...)
44          SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
45               params (1, 2)
46          -> Budget(id=1)
47        month_bounds(day=2027-01-15)    [app/services/base.py:15]
48          -> (2027-01-01, 2027-02-01, '2027-01')
49        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
50          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
51               params (1, 2027-01-01, 2027-02-01)
52          -> {}
53        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
54          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
55               params (1, 2)
56          -> Category(id=2, name='Groceries')
57      BaseService.broadcast(wallet_id=1, message={type: 'budgets_changed'})    [app/services/base.py:69]
58      BaseService.commit()    [app/services/base.py:73]
59        SQL  COMMIT
60        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budgets_changed'})    [app/core/realtime.py:35]
61          ConnectionManager.send(channel='wallet:1', message={type: 'budgets_changed'})    [app/core/realtime.py:26]
62      BudgetService.for_month(access=WalletAccess(wallet=1, user=1, role=OWNER), day=2027-01-15)    [app/services/budgets.py:54]
63        month_bounds(day=2027-01-15)    [app/services/base.py:15]
64          -> (2027-01-01, 2027-02-01, '2027-01')
65        budget_statuses(wallet_id=1, day=2027-01-15)    [app/services/budgets.py:17]
66          month_bounds(day=2027-01-15)    [app/services/base.py:15]
67            -> (2027-01-01, 2027-02-01, '2027-01')
68          ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
69            SQL  BEGIN
70            SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
71                 params (1, 2027-01-01, 2027-02-01)
72            -> {}
73          BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
74            SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
75                 params (1)
76            -> [(Budget(id=1), Category(id=2, name='Groceries'))]
77          -> [BudgetStatus(category_id=2, category_name='Groceries', li...)]
78        -> BudgetsOut(month='2027-01', items=[{category_id: 2, category_name: 'Groceries', limit_paise: 100000, spent_paise: 0, ...)
79      -> BudgetsOut(month='2027-01', items=[{category_id: 2, category_name: 'Groceries', limit_paise: 100000, spent_paise: 0, ...)
80    -> BudgetsOut(month='2027-01', items=[{category_id: 2, category_name: 'Groceries', limit_paise: 100000, spent_paise: 0, ...)
81  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
82  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `set_budget` ([`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 28): set or change a category's limit (owner)
- Line 22 — `BudgetService.set` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 58): creates or changes a category's limit, then rechecks alerts
- Line 23 — `require_owner` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 28): 403 unless the person asking is the owner
- Line 32 — `BudgetRepository.add` ([`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 14): stages a new budget
- Line 33 — SQL `INSERT INTO budgets (wallet_id, category_id, limit_paise) VALUES (...) RETURNING budgets.id, ...`: adds one or more rows to `budgets`.

*The response the browser got:*

```text
200 OK
x-request-id: be94395a
x-process-time: 23.7ms

{"month":"2027-01","items":[{"category_id":2,"category_name":"Groceries","limit_paise":100000,"spent_paise":0,"percent":0}]}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 3 | arjun | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 4 | ravi | `GET /wallets/1/budgets?month=2027-01` | 200 | 40 | 5 | button 21 ("Opening the Budgets & report tab") |
| 5 | ravi | `GET /wallets/1/reports/monthly?month=2027-01` | 200 | 55 | 9 | button 21 ("Opening the Budgets & report tab") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/wallets/1    in  {"type":"budgets_changed"}
priya  /ws/wallets/1    in  {"type":"budgets_changed"}
arjun  /ws/wallets/1    in  {"type":"budgets_changed"}
```

**What to notice:**

- The answer is the **whole new list of budgets** (`{"month":"2027-01","items":[{"category_id":2,"category_name":"Groceries","limit_paise":100000,"spent_paise":0,"percent":0}]}`), so the caller gets the new state in one round trip.
- The trace has three phases. First the rules: `require_owner` (only the owner may set budgets), `ensure_open` (the wallet is not archived), the category must exist. Then the write: the budget is looked up (`for_category` returns nothing), a new one is added and a history line recorded (`changes={limit: ['none', '₹1,000.00']}`). Then `check_budget`: setting a limit can itself cross 80% if the month's spending is already high, so the same check as after an expense runs here (it finds `{}` spent: nothing yet).
- `COMMIT` comes first and then `to_wallet(budgets_changed)`. **After** the commit the service reads the new statuses (`for_month`, `budget_statuses`), which starts a **new transaction**: the second `SQL BEGIN` at line 69 of the trace, and the usual `ROLLBACK` at the end.
- Priya's and Arjun's dashboards reload for `budgets_changed`, because the dashboard shows budgets.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/budgets
Flat 302 OWNER [tabs] Month Budgets Groceries ₹0.00 of ₹1,000.00 (0%) Remove Set a monthly limit Rent Set Groceries Change Electricity Set Internet Set Eating out Set Travel Set Shopping Set Other Set Report for 2027-01 ₹0.00 spent in 0 expenses By category Groceries ₹0.00 of ₹1,000.00 (0%) By person Person Paid Their share Difference
```

**23. Choosing another month**

Ravi changes the month box from `2027-01` to `2026-12`.

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 13 to 15:

```text
 13    const [month, setMonth] = useState(monthOf(todayText()));
 14    const budgets = useLoad(() => api.budgets(wallet.id, month), [wallet.id, month, version]);
 15    const report = useLoad(() => api.monthlyReport(wallet.id, month), [wallet.id, month, version]);
```

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 43 to 43:

```text
 43        <label className="inline">Month <input type="month" value={month} onChange={(e) => setMonth(e.target.value)} /></label>
```

**What each part does:**

- Line 43: `<input type="month" value={month} onChange={(e) => setMonth(e.target.value)} />`: the browser's month picker; every choice calls `setMonth`.
- Lines 14 and 15: `month` is in both dependency lists, so changing it loads both again.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/budgets?month=2026-12`*

```text
GET http://localhost:8000/wallets/1/budgets?month=2026-12
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/budgets?month=2026-12` was answered with 200 by the CORS middleware, so no function of the app ran for it.

This request has the same shape (method, path pattern and status) as the one first printed in button 21 ("Opening the Budgets & report tab"); it is printed again because it is the request this button exists for, and the values differ.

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
17  get_service()    [app/api/budgets.py:13]
18    BudgetService.__init__()    [app/services/budgets.py:50]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BudgetService
21  budgets(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BudgetService, today=2027-01-15, month='2026-12')    [app/api/budgets.py:21]
22    BudgetService.for_month(access=WalletAccess(wallet=1, user=1, role=OWNER), day=2026-12-01)    [app/services/budgets.py:54]
23      month_bounds(day=2026-12-01)    [app/services/base.py:15]
24        -> (2026-12-01, 2027-01-01, '2026-12')
25      budget_statuses(wallet_id=1, day=2026-12-01)    [app/services/budgets.py:17]
26        month_bounds(day=2026-12-01)    [app/services/base.py:15]
27          -> (2026-12-01, 2027-01-01, '2026-12')
28        ExpenseRepository.spent_by_category(wallet_id=1, start=2026-12-01, end=2027-01-01)    [app/repositories/expenses.py:84]
29          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
30               params (1, 2026-12-01, 2027-01-01)
31          -> {}
32        BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
33          SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
34               params (1)
35          -> [(Budget(id=1), Category(id=2, name='Groceries'))]
36        -> [BudgetStatus(category_id=2, category_name='Groceries', li...)]
37      -> BudgetsOut(month='2026-12', items=[{category_id: 2, category_name: 'Groceries', limit_paise: 100000, spent_paise: 0, ...)
38    -> BudgetsOut(month='2026-12', items=[{category_id: 2, category_name: 'Groceries', limit_paise: 100000, spent_paise: 0, ...)
39  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
40  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 7cdf44bf
x-process-time: 17.7ms

{"month":"2026-12","items":[{"category_id":2,"category_name":"Groceries","limit_paise":100000,"spent_paise":0,"percent":0}]}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/reports/monthly?month=2026-12` | 200 | 55 | 9 | button 21 ("Opening the Budgets & report tab") |

**What to notice:**

- Two requests, with `month=2026-12`, and **one of each only**: no `StrictMode` twins, because these loads were started by a change while the page was open.
- The budget list for December still shows `Groceries ₹0.00 of ₹1,000.00 (0%)`: **a budget is a monthly limit that applies to every month**, not a limit for one month; only `spent` is calculated for the chosen month (0 in December, because nothing was bought then). The report has no expenses either (`"expense_count":0`) but lists Groceries with its limit.
- Nothing is written, nothing is broadcast; both traces end with `ROLLBACK`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/budgets
Flat 302 OWNER [tabs] Month Budgets Groceries ₹0.00 of ₹1,000.00 (0%) Remove Set a monthly limit Rent Set Groceries Change Electricity Set Internet Set Eating out Set Travel Set Shopping Set Other Set Report for 2026-12 ₹0.00 spent in 0 expenses By category Groceries ₹0.00 of ₹1,000.00 (0%) By person Person Paid Their share Difference
```

**24. Remove (budget) link**

A second budget, Eating out with a limit of ₹500, had been set. Ravi presses **Remove** beside it.

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 33 to 39:

```text
 33    const remove = async (categoryId: number) => {
 34      try {
 35        await api.removeBudget(wallet.id, categoryId);
 36      } catch (err) {
 37        setError((err as Error).message);
 38      }
 39    };
```

**The code:** from [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), lines 53 to 53:

```text
 53                {editable && <button className="link" onClick={() => remove(b.category_id)}>Remove</button>}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 80 to 80:

```text
 80    removeBudget: (id: number, categoryId: number) => request<void>("DELETE", `${w(id)}/budgets/${categoryId}`),
```

**What each part does:**

- Line 53: the Remove link is drawn only when `editable` (the owner).
- Line 35: `api.removeBudget(wallet.id, categoryId)`: `DELETE /wallets/1/budgets/5` (5 is the category's id).
- Nothing else in the handler: the page reloads by itself because of the live message of the backend.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `DELETE /wallets/1/budgets/5`*

```text
DELETE http://localhost:8000/wallets/1/budgets/5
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
17  get_service()    [app/api/budgets.py:13]
18    BudgetService.__init__()    [app/services/budgets.py:50]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> BudgetService
21  remove_budget(category_id=5, access=WalletAccess(wallet=1, user=1, role=OWNER), service=BudgetService)    [app/api/budgets.py:34]
22    BudgetService.delete(access=WalletAccess(wallet=1, user=1, role=OWNER), category_id=5)    [app/services/budgets.py:82]
23      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='remove budgets')    [app/services/base.py:28]
24      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
25      BudgetRepository.for_category(wallet_id=1, category_id=5)    [app/repositories/budgets.py:26]
26        SQL  SELECT budgets.id, budgets.wallet_id, ... (5 columns) FROM budgets WHERE budgets.wallet_id = $1::INTEGER AND budgets.category_id = $2::INTEGER
27             params (1, 5)
28        -> Budget(id=2)
29      CategoryRepository.get(wallet_id=1, category_id=5)    [app/repositories/categories.py:28]
30        SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
31             params (1, 5)
32        -> Category(id=5, name='Eating out')
33      BudgetRepository.delete(budget=Budget(id=2))    [app/repositories/budgets.py:30]
34      format_rupees(paise=50000)    [app/domain/money.py:21]
35        -> '₹500.00'
36      BaseService.record(wallet_id=1, actor_id=1, action='budget.removed', entity_type='budget', entity_id=2, summary='Ravi removed the Eating out budget', changes={limit: ['₹500.00', 'none']})    [app/services/base.py:57]
37      BaseService.broadcast(wallet_id=1, message={type: 'budgets_changed'})    [app/services/base.py:69]
38      BaseService.commit()    [app/services/base.py:73]
39        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
40             params (1, 1, 'budget.removed', 'budget', ...)
41        SQL  DELETE FROM budgets WHERE budgets.id = $1::INTEGER
42             params (2)
43        SQL  COMMIT
44        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budgets_changed'})    [app/core/realtime.py:35]
45          ConnectionManager.send(channel='wallet:1', message={type: 'budgets_changed'})    [app/core/realtime.py:26]
46  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `remove_budget` ([`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 34): remove a category's limit (owner)
- Line 22 — `BudgetService.delete` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 82): removes a category's limit
- Line 33 — `BudgetRepository.delete` ([`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 30): removes a budget
- Line 41 — SQL `DELETE FROM budgets WHERE budgets.id = $1::INTEGER`: deletes rows from `budgets`.

*The response the browser got:*

```text
204 No Content
x-request-id: 43a200e1
x-process-time: 19.0ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/budgets?month=2027-01` | 200 | 40 | 5 | button 21 ("Opening the Budgets & report tab") |
| 3 | ravi | `GET /wallets/1/reports/monthly?month=2027-01` | 200 | 55 | 9 | button 21 ("Opening the Budgets & report tab") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/wallets/1    in  {"type":"budgets_changed"}
priya  /ws/wallets/1    in  {"type":"budgets_changed"}
arjun  /ws/wallets/1    in  {"type":"budgets_changed"}
```

**What to notice:**

- The answer is `204 No Content`. In the trace the budget is looked up first (`for_category`) and the category is loaded for the text of the history line (`Ravi removed the Eating out budget`, with `changes={limit: ['₹500.00', 'none']}`).
- `DELETE FROM budgets WHERE budgets.id = ...` is a **real delete**, unlike expenses and payments: a budget has no money history of its own; the removal is kept in the activity history instead.
- The recorded budgets page then shows only Groceries; Priya's and Arjun's dashboards reloaded.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/budgets
Flat 302 OWNER [tabs] Month Budgets Groceries ₹0.00 of ₹1,000.00 (0%) Remove Set a monthly limit Rent Set Groceries Change Electricity Set Internet Set Eating out Set Travel Set Shopping Set Other Set Report for 2027-01 ₹0.00 spent in 0 expenses By category Groceries ₹0.00 of ₹1,000.00 (0%) By person Person Paid Their share Difference
```

### Connecting back

[`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report) is explained line by line in doc 3; [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) and [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report) hold the rules. The alerts that a budget sends are explained at the expense button of this doc (button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form))).

---

## 14. Screen 9: Recurring bills

### Simple version

The owner can set up a bill that repeats, like the rent on the 1st of every month. The app adds it as a normal expense by itself every time it falls due. The owner can edit, pause, resume or stop the bill.

### Real-life example

A standing order at a bank: you set it up once and then do not think about it, but you can pause it when you are away or cancel it for good.

### Real-world use case

Subscriptions, rent, utility and EMI trackers all need this. The interesting part is that nobody presses a button when the bill falls due: a background job does.

### Technical deep dive

The five buttons below only **manage** the bills; they never add an expense. The expense is added later by the scheduler job described in the app start-up ([section 2](04%20frontend%20to%20backend_1.md#2-how-the-backend-starts)); doc 5 follows that job step by step. The page has one load, the list of bills.

**25. Opening the Recurring tab**

Ravi opens the Recurring tab of the wallet; no bills exist yet.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 13 to 19:

```text
 13  export function RecurringPage() {
 14    const { wallet, version, owner } = useWallet();
 15    const bills = useLoad(() => api.recurring(wallet.id), [wallet.id, version]);
 16    // the bill being edited, "new" for the add form, or null when the form is closed
 17    const [editing, setEditing] = useState<RecurringBill | "new" | null>(null);
 18    const [error, setError] = useState<string | null>(null);
 19    const editable = owner && !wallet.archived;
```

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 35 to 36:

```text
 35        {editable && editing === null && <button onClick={() => setEditing("new")}>Add a recurring bill</button>}
 36        {editing !== null && <BillForm bill={editing === "new" ? null : editing} onDone={() => setEditing(null)} />}
```

**What each part does:**

- Line 15: one load, `api.recurring(wallet.id)`, listing `version`.
- Line 17: `editing` holds three possible things: `null` (the form is closed), `"new"` (the add form is open) or a bill (it is being edited).
- Line 35: the button **Add a recurring bill** is drawn only for the owner and only while the form is closed; line 36 draws the form while `editing` is not `null`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/recurring`*

```text
GET http://localhost:8000/wallets/1/recurring
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/recurring` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/recurring.py:12]
18    RecurringService.__init__()    [app/services/recurring.py:33]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> RecurringService
21  list_bills(access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService)    [app/api/recurring.py:20]
22    RecurringService.for_wallet(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/recurring.py:53]
23      RecurringRepository.for_wallet(wallet_id=1)    [app/repositories/recurring.py:23]
24        SQL  SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER ORDER BY recurring_bills.status = $2::VARCHAR, recurring_bills.next_due_date
25             params (1, 'stopped')
26        -> []
27      RecurringService._out(bills=[])    [app/services/recurring.py:44]
28        UserRepository.names(user_ids={})    [app/repositories/users.py:29]
29          -> {}
30        CategoryRepository.names(category_ids={})    [app/repositories/categories.py:38]
31          -> {}
32        -> []
33      -> []
34    -> []
35  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
36  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 12): one service per request
- Line 18 — `RecurringService.__init__` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 33): builds the recurring-bill service.
- Line 21 — `list_bills` ([`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 20): every recurring bill
- Line 22 — `RecurringService.for_wallet` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 53): every bill of the wallet
- Line 23 — `RecurringRepository.for_wallet` ([`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 23): all bills of a wallet, stopped ones last
- Line 24 — SQL `SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER ORDER BY rec...`: reads rows of `recurring_bills` where recurring_bills.wallet_id = $1::INTEGER.
- Line 27 — `RecurringService._out` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 44): bill rows -> api objects with names

*The response the browser got:*

```text
200 OK
x-request-id: cb363788
x-process-time: 9.8ms

[]
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/recurring` | 200 | 36 | 4 | button 25 ("Opening the Recurring tab") |

**What to notice:**

- The answer is an empty list, `[]`. The trace is short: one `SELECT` of the wallet's bills; the names of people and categories are looked up only for the bills that were found, so with no bills there is no more SQL (`UserRepository.names(user_ids={})` returns at once).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status No recurring bills.
```

**26. Add bill button**

Ravi opens the form, fills in `Rent`, `30000`, the category Rent, leaves "Monthly" on day 1 and the split on equal, and presses **Add bill**. The starting date is today in the recorded browser, 15 January 2027.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 82 to 96:

```text
 82    const save = async (event: FormEvent) => {
 83      event.preventDefault();
 84      const amountPaise = rupeesToPaise(amount);
 85      if (amountPaise === null || amountPaise <= 0) return setError("Enter an amount like 15000");
 86      const { shares, error: splitError } = rowsToShares(rows, splitType);
 87      if (!shares) return setError(splitError ?? "Check the split");
 88      const body = { description, amount_paise: amountPaise, category_id: categoryId, paid_by_id: paidBy, split_type: splitType, shares, frequency, day };
 89      try {
 90        if (bill) await api.editRecurring(wallet.id, bill.id, body);
 91        else await api.addRecurring(wallet.id, { ...body, start_date: startDate });
 92        onDone();
 93      } catch (err) {
 94        setError((err as Error).message);
 95      }
 96    };
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 85 to 85:

```text
 85    addRecurring: (id: number, data: RecurringIn) => request<RecurringBill>("POST", `${w(id)}/recurring`, data),
```

**What each part does:**

- Lines 84 to 87: the same two checks as the expense form: a valid positive amount and a split that works (`rowsToShares`).
- Line 88: the body: description, amount, category, payer, split type, shares, how often (`frequency`) and the day (1 to 28 for monthly, 0 to 6 for weekly).
- Line 91: for a new bill `{ ...body, start_date: startDate }`, `api.addRecurring(...)`: `POST /wallets/1/recurring`.
- Line 92, `onDone()`: closes the form. The list reloads when the live message arrives.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets/1/recurring`*

```text
POST http://localhost:8000/wallets/1/recurring
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"description":"Rent","amount_paise":3000000,"category_id":1,"paid_by_id":1,"split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"start_date":"2027-01-15"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/recurring` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/recurring.py:12]
18    RecurringService.__init__()    [app/services/recurring.py:33]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> RecurringService
21  RecurringIn.check_day()    [app/schemas/recurring.py:25]
22    -> RecurringIn(description='Rent', amount_paise=3000000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...)
23  add_bill(data=RecurringIn(description='Rent', amount_paise=3000000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...), access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService, today=2027-01-15)    [app/api/recurring.py:26]
24    RecurringService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=RecurringIn(description='Rent', amount_paise=3000000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...), today=2027-01-15)    [app/services/recurring.py:57]
25      require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='add recurring bills')    [app/services/base.py:28]
26      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
27      RecurringService._validate(access=WalletAccess(wallet=1, user=1, role=OWNER), data=RecurringIn(description='Rent', amount_paise=3000000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...))    [app/services/recurring.py:37]
28        CategoryRepository.get(wallet_id=1, category_id=1)    [app/repositories/categories.py:28]
29          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
30               params (1, 1)
31          -> Category(id=1, name='Rent')
32        build_shares(wallet_id=1, amount_paise=3000000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=3, value=0), ShareIn(user_id=2, value=0)], paid_by_id=1)    [app/services/expenses.py:41]
33          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
34            SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
35                 params (1)
36            -> {1: 'owner', 2: 'member', 3: 'member'}
37          UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
38            SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
39                 params (1, 2, 3)
40            -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
41          compute_shares(total_paise=3000000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=3, value=0), ShareInput(user_id=2, value=0)], payer_id=1)    [app/domain/splits.py:27]
42            -> {1: 1000000, 3: 1000000, 2: 1000000}
43          -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
44      first_due_on_or_after(start=2027-01-15, frequency=Frequency.MONTHLY, day=1)    [app/domain/schedule.py:13]
45        next_due(current=2027-01-01, frequency=Frequency.MONTHLY, day=1)    [app/domain/schedule.py:21]
46          -> 2027-02-01
47        -> 2027-02-01
48      RecurringRepository.add(bill=RecurringBill())    [app/repositories/recurring.py:15]
49      SQL  INSERT INTO recurring_bills (wallet_id, description, amount_paise, category_id, paid_by_id, split_type, split, frequency, day, next_due_date, status, created_by_id) VALUES (...) RETURNING recurring_bills.id, ...
50           params (1, 'Rent', 3000000, 1, ...)
51      format_rupees(paise=3000000)    [app/domain/money.py:21]
52        -> '₹30,000.00'
53      schedule_text(bill=RecurringBill(id=1))    [app/services/recurring.py:25]
54        -> 'monthly on day 1'
55      BaseService.record(wallet_id=1, actor_id=1, action='recurring.added', entity_type='recurring', entity_id=1, summary='Ravi added the recurring bill "Rent" ...', changes=None)    [app/services/base.py:57]
56      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
57      BaseService.commit()    [app/services/base.py:73]
58        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
59             params (1, 1, 'recurring.added', 'recurring', ...)
60        SQL  COMMIT
61        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
62          ConnectionManager.send(channel='wallet:1', message={type: 'recurring_changed'})    [app/core/realtime.py:26]
63      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
64        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
65          SQL  BEGIN
66          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
67               params (1)
68          -> {1: 'Ravi'}
69        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
70          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
71               params (1)
72          -> {1: 'Rent'}
73        -> [RecurringOut(id=1, description='Rent', amount_paise=30000...)]
74      -> RecurringOut(id=1, description='Rent', amount_paise=3000000, category_id=1, category_name='Rent', paid_by_id=1, ...)
75    -> RecurringOut(id=1, description='Rent', amount_paise=3000000, category_id=1, category_name='Rent', paid_by_id=1, ...)
76  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
77  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `RecurringIn.check_day` ([`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills), line 25): the allowed range of day depends on the frequency
- Line 23 — `add_bill` ([`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 26): a new recurring bill (owner)
- Line 24 — `RecurringService.create` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 57): the owner adds a bill; its first due date is worked out from the start date
- Line 27 — `RecurringService._validate` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 37): the same checks as an expense: a visible category, money people, a split that adds up
- Line 44 — `first_due_on_or_after` ([`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills), line 13): the first date on or after start that matches the rule; day is 1-28 for monthly, 0-6 (monday=0) for weekly
- Line 45 — `next_due` ([`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills), line 21): the due date after current
- Line 48 — `RecurringRepository.add` ([`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 15): stages a new bill
- Line 49 — SQL `INSERT INTO recurring_bills (wallet_id, description, amount_paise, category_id, paid_by_id, split_type, split, frequency, day, next_due_date, status, ...`: adds one or more rows to `recurring_bills`.
- Line 53 — `schedule_text` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 25): "monthly on day 1" or "weekly on Friday", for history lines

*The response the browser got:*

```text
201 Created
x-request-id: f215fab5
x-process-time: 27.0ms

{"id":1,"description":"Rent","amount_paise":3000000,"category_id":1,"category_name":"Rent","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"next_due_date":"2027-02-01","status":"active"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 4 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 5 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"recurring_changed"}
arjun  /ws/wallets/1    in  {"type":"recurring_changed"}
ravi   /ws/wallets/1    in  {"type":"recurring_changed"}
```

**What to notice:**

- The trace starts with a line **before** the route: `RecurringIn.check_day()` is the schema's own validator, which pydantic runs while it reads the body (a day must fit the frequency: 1 to 28 for monthly, 0 to 6 for weekly). A bad body would be refused here with 422 without the route function ever running.
- `first_due_on_or_after(start=2027-01-15, monthly, day=1)` works out the **next due date**: the 1st of January is already past, so it is 1 February 2027. No expense is added now; the row stored says `next_due_date 2027-02-01` (the recorded list shows `Monthly on day 1`, `1 Feb 2027`, `₹30,000.00`, `active`).
- The shares of the split are checked now (`build_shares` runs, giving ₹10,000.00 each), so a bill that could never be added is refused today and not on the due date.
- The broadcast is `{"type":"recurring_changed"}`: all three open browsers received it (see the live messages below).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status Rent (Rent, paid by Ravi) Monthly on day 1 1 Feb 2027 ₹30,000.00 active EditPauseStop
```

**27. Edit and Save (recurring bill)**

Ravi presses **Edit** on the Rent row, changes the amount to `31000` and presses **Save**.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 50 to 50:

```text
 50                      <button className="link" onClick={() => setEditing(b)}>Edit</button>
```

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 90 to 90:

```text
 90        if (bill) await api.editRecurring(wallet.id, bill.id, body);
```

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 101 to 101:

```text
101        {bill && <p className="muted">Changes apply from the next due date; expenses already added stay as they are.</p>}
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 86 to 86:

```text
 86    editRecurring: (id: number, billId: number, data: RecurringIn) => request<RecurringBill>("PUT", `${w(id)}/recurring/${billId}`, data),
```

**What each part does:**

- Line 50: Edit opens the same `BillForm`, with the bill's own values as the starting state.
- Line 101: the note under the title: `Changes apply from the next due date; expenses already added stay as they are.`
- Line 90: for an existing bill the body goes to `api.editRecurring(wallet.id, bill.id, body)`: `PUT /wallets/1/recurring/1`, **without** a start date (the schedule continues from where it is).

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PUT /wallets/1/recurring/1`*

```text
PUT http://localhost:8000/wallets/1/recurring/1
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"description":"Rent","amount_paise":3100000,"category_id":1,"paid_by_id":1,"split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/recurring/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 17  get_service()    [app/api/recurring.py:12]
 18    RecurringService.__init__()    [app/services/recurring.py:33]
 19      BaseService.__init__()    [app/services/base.py:53]
 20    -> RecurringService
 21  RecurringIn.check_day()    [app/schemas/recurring.py:25]
 22    -> RecurringIn(description='Rent', amount_paise=3100000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...)
 23  edit_bill(bill_id=1, data=RecurringIn(description='Rent', amount_paise=3100000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...), access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService, today=2027-01-15)    [app/api/recurring.py:32]
 24    RecurringService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1, data=RecurringIn(description='Rent', amount_paise=3100000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...), today=2027-01-15)    [app/services/recurring.py:88]
 25      RecurringService._load_changeable(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1)    [app/services/recurring.py:77]
 26        require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change recurring bills')    [app/services/base.py:28]
 27        ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 28        RecurringRepository.get(wallet_id=1, bill_id=1)    [app/repositories/recurring.py:19]
 29          SQL  SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER AND recurring_bills.id = $2::INTEGER
 30               params (1, 1)
 31          -> RecurringBill(id=1)
 32        -> RecurringBill(id=1)
 33      RecurringService._validate(access=WalletAccess(wallet=1, user=1, role=OWNER), data=RecurringIn(description='Rent', amount_paise=3100000, category_id=1, paid_by_id=1, split_type='equal', shares=[{user_...))    [app/services/recurring.py:37]
 34        CategoryRepository.get(wallet_id=1, category_id=1)    [app/repositories/categories.py:28]
 35          SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER AND categories.id = $2::INTEGER
 36               params (1, 1)
 37          -> Category(id=1, name='Rent')
 38        build_shares(wallet_id=1, amount_paise=3100000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=3, value=0), ShareIn(user_id=2, value=0)], paid_by_id=1)    [app/services/expenses.py:41]
 39          WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
 40            SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
 41                 params (1)
 42            -> {1: 'owner', 2: 'member', 3: 'member'}
 43          UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 44            SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 45                 params (1, 2, 3)
 46            -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 47          compute_shares(total_paise=3100000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=3, value=0), ShareInput(user_id=2, value=0)], payer_id=1)    [app/domain/splits.py:27]
 48            -> {1: 1033334, 3: 1033333, 2: 1033333}
 49          -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
 50      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
 51        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
 52          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
 53               params (1)
 54          -> {1: 'Ravi'}
 55        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
 56          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
 57               params (1)
 58          -> {1: 'Rent'}
 59        -> [RecurringOut(id=1, description='Rent', amount_paise=30000...)]
 60      SQL  UPDATE recurring_bills SET amount_paise=$1::BIGINT WHERE recurring_bills.id = $2::INTEGER
 61           params (3100000, 1)
 62      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
 63        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
 64          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
 65               params (1)
 66          -> {1: 'Ravi'}
 67        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
 68          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
 69               params (1)
 70          -> {1: 'Rent'}
 71        -> [RecurringOut(id=1, description='Rent', amount_paise=31000...)]
 72      UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
 73        SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
 74             params (1, 2, 3)
 75        -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
 76      _diff(before=RecurringOut(id=1, description='Rent', amount_paise=3000000, category_id=1, category_name='Rent', paid_by_id=1, ...), after=RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...), names={1: 'Ravi', 2: 'Priya', 3: 'Arjun'})    [app/services/recurring.py:182]
 77        format_rupees(paise=3000000)    [app/domain/money.py:21]
 78          -> '₹30,000.00'
 79        format_rupees(paise=3100000)    [app/domain/money.py:21]
 80          -> '₹31,000.00'
 81        _diff.<locals>.split(b=RecurringOut(id=1, description='Rent', amount_paise=3000000, category_id=1, category_name='Rent', paid_by_id=1, ...))    [app/services/recurring.py:187]
 82          _diff.<locals>.split.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/recurring.py:188]
 83          -> 'equal: Ravi, Arjun, Priya'
 84        _diff.<locals>.split(b=RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...))    [app/services/recurring.py:187]
 85          _diff.<locals>.split.<locals>.<genexpr>(.0=<list_iterator>)    [app/services/recurring.py:188]
 86          -> 'equal: Ravi, Arjun, Priya'
 87        _diff.<locals>.schedule(b=RecurringOut(id=1, description='Rent', amount_paise=3000000, category_id=1, category_name='Rent', paid_by_id=1, ...))    [app/services/recurring.py:184]
 88          -> 'monthly on day 1'
 89        _diff.<locals>.schedule(b=RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...))    [app/services/recurring.py:184]
 90          -> 'monthly on day 1'
 91        -> {amount: ['₹30,000.00', '₹31,000.00']}
 92      BaseService.record(wallet_id=1, actor_id=1, action='recurring.edited', entity_type='recurring', entity_id=1, summary='Ravi edited the recurring bill "Rent"', changes={amount: ['₹30,000.00', '₹31,000.00']})    [app/services/base.py:57]
 93      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
 94      BaseService.commit()    [app/services/base.py:73]
 95        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
 96             params (1, 1, 'recurring.edited', 'recurring', ...)
 97        SQL  COMMIT
 98        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
 99          ConnectionManager.send(channel='wallet:1', message={type: 'recurring_changed'})    [app/core/realtime.py:26]
100      -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
101    -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
102  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 23 — `edit_bill` ([`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 32): change a bill from its next due date on (owner)
- Line 24 — `RecurringService.update` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 88): edits a bill; already-added expenses are not touched
- Line 25 — `RecurringService._load_changeable` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 77): an owner-only, not-stopped bill of this wallet
- Line 28 — `RecurringRepository.get` ([`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 19): a bill, only if it belongs to this wallet
- Line 29 — SQL `SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER AND recurrin...`: reads rows of `recurring_bills` where recurring_bills.wallet_id = $1::INTEGER AND recurring_bills.id = $2::INTEGER.
- Line 60 — SQL `UPDATE recurring_bills SET amount_paise=$1::BIGINT WHERE recurring_bills.id = $2::INTEGER`: changes rows of `recurring_bills`: amount_paise=$1::BIGINT WHERE recurring_bills.id = $2::INTEGER.
- Line 76 — `_diff` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 182): field -> [old, new] for every field an edit changed, in words a person can read
- Line 81 — `_diff.<locals>.split` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 187): helper inside `_diff`: writes a split as text for the before/after record.
- Line 82 — `_diff.<locals>.split.<locals>.<genexpr>` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 188): a one-line loop inside `split`: one text piece per person of the split (`name (value)`), joined with commas.
- Line 87 — `_diff.<locals>.schedule` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 184): helper inside `_diff`: writes a bill's schedule as text for the before/after record.

*The response the browser got:*

```text
200 OK
x-request-id: 73305370
x-process-time: 20.3ms

{"id":1,"description":"Rent","amount_paise":3100000,"category_id":1,"category_name":"Rent","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"next_due_date":"2027-02-01","status":"active"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 3 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"recurring_changed"}
arjun  /ws/wallets/1    in  {"type":"recurring_changed"}
ravi   /ws/wallets/1    in  {"type":"recurring_changed"}
```

**What to notice:**

- The body has no `start_date`, and the response keeps `"next_due_date":"2027-02-01"`: an edit changes the amount, not the calendar.
- The service takes a copy before and after the change and writes the difference to the history, with the **names** of the people in the split (`_diff` has a version for bills), then broadcasts `recurring_changed`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status Rent (Rent, paid by Ravi) Monthly on day 1 1 Feb 2027 ₹31,000.00 active EditPauseStop
```

**28. Pause button**

Ravi presses **Pause** on the Rent row.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 21 to 28:

```text
 21    const setStatus = async (bill: RecurringBill, status: RecurringBill["status"]) => {
 22      if (status === "stopped" && !window.confirm(`Stop "${bill.description}" for good?`)) return;
 23      try {
 24        await api.setRecurringStatus(wallet.id, bill.id, status);
 25      } catch (err) {
 26        setError((err as Error).message);
 27      }
 28    };
```

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 51 to 54:

```text
 51                      {b.status === "active"
 52                        ? <button className="link" onClick={() => setStatus(b, "paused")}>Pause</button>
 53                        : <button className="link" onClick={() => setStatus(b, "active")}>Resume</button>}
 54                      <button className="link" onClick={() => setStatus(b, "stopped")}>Stop</button>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 87 to 88:

```text
 87    setRecurringStatus: (id: number, billId: number, status: RecurringBill["status"]) =>
 88      request<RecurringBill>("PATCH", `${w(id)}/recurring/${billId}/status`, { status }),
```

**What each part does:**

- Lines 51 to 53: the middle button depends on the status: an active bill shows **Pause**, a paused one shows **Resume**.
- Line 24, `api.setRecurringStatus(wallet.id, bill.id, status)`: `PATCH /wallets/1/recurring/1/status` with `{"status":"paused"}`. `PATCH` changes one thing of an existing thing (here only the status).
- Line 22: only `"stopped"` asks for a confirmation; pausing does not.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1/recurring/1/status`*

```text
PATCH http://localhost:8000/wallets/1/recurring/1/status
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"status":"paused"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/recurring/1/status` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_service()    [app/api/recurring.py:12]
18    RecurringService.__init__()    [app/services/recurring.py:33]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> RecurringService
21  set_bill_status(bill_id=1, data=RecurringStatus(status='paused'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService, today=2027-01-15)    [app/api/recurring.py:38]
22    RecurringService.set_status(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1, status='paused', today=2027-01-15)    [app/services/recurring.py:110]
23      RecurringService._load_changeable(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1)    [app/services/recurring.py:77]
24        require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change recurring bills')    [app/services/base.py:28]
25        ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
26        RecurringRepository.get(wallet_id=1, bill_id=1)    [app/repositories/recurring.py:19]
27          SQL  SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER AND recurring_bills.id = $2::INTEGER
28               params (1, 1)
29          -> RecurringBill(id=1)
30        -> RecurringBill(id=1)
31      BaseService.record(wallet_id=1, actor_id=1, action='recurring.paused', entity_type='recurring', entity_id=1, summary='Ravi paused the recurring bill "Rent"', changes={status: ['active', 'paused']})    [app/services/base.py:57]
32      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
33      BaseService.commit()    [app/services/base.py:73]
34        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
35             params (1, 1, 'recurring.paused', 'recurring', ...)
36        SQL  UPDATE recurring_bills SET status=$1::VARCHAR WHERE recurring_bills.id = $2::INTEGER
37             params ('paused', 1)
38        SQL  COMMIT
39        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
40          ConnectionManager.send(channel='wallet:1', message={type: 'recurring_changed'})    [app/core/realtime.py:26]
41      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
42        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
43          SQL  BEGIN
44          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
45               params (1)
46          -> {1: 'Ravi'}
47        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
48          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
49               params (1)
50          -> {1: 'Rent'}
51        -> [RecurringOut(id=1, description='Rent', amount_paise=31000...)]
52      -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
53    -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
54  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
55  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `set_bill_status` ([`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 38): pause, resume or stop (owner)
- Line 22 — `RecurringService.set_status` ([`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 110): pause, resume or stop; resuming skips the dates missed while paused
- Line 36 — SQL `UPDATE recurring_bills SET status=$1::VARCHAR WHERE recurring_bills.id = $2::INTEGER`: changes rows of `recurring_bills`: status=$1::VARCHAR WHERE recurring_bills.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 9542f15c
x-process-time: 20.5ms

{"id":1,"description":"Rent","amount_paise":3100000,"category_id":1,"category_name":"Rent","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"next_due_date":"2027-02-01","status":"paused"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 3 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"recurring_changed"}
arjun  /ws/wallets/1    in  {"type":"recurring_changed"}
ravi   /ws/wallets/1    in  {"type":"recurring_changed"}
```

**What to notice:**

- The response shows `"status":"paused"` and still `"next_due_date":"2027-02-01"`. The trace is the shortest of the bill buttons: the bill is loaded and checked (`_load_changeable`: owner, open wallet, bill exists), the status is changed, the history line `recurring.paused` is written with `changes={status: ['active', 'paused']}`, and the single `UPDATE recurring_bills SET status=...` runs inside `commit()`.
- While the bill is paused the scheduler skips it (`status != "active"`; see doc 5).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status Rent (Rent, paid by Ravi) Monthly on day 1 1 Feb 2027 ₹31,000.00 paused EditResumeStop
```

**29. Resume button**

Ravi presses **Resume** on the paused bill.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 53 to 53:

```text
 53                        : <button className="link" onClick={() => setStatus(b, "active")}>Resume</button>}
```

**What each part does:**

- Line 53: the same position as Pause, now showing **Resume** and calling `setStatus(b, "active")`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1/recurring/1/status`*

```text
PATCH http://localhost:8000/wallets/1/recurring/1/status
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"status":"active"}
```

This request has the same shape (method, path pattern and status) as the one first printed in button 28 ("Pause button"); it is printed again because it is the request this button exists for, and the values differ.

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
17  get_service()    [app/api/recurring.py:12]
18    RecurringService.__init__()    [app/services/recurring.py:33]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> RecurringService
21  set_bill_status(bill_id=1, data=RecurringStatus(status='active'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService, today=2027-01-15)    [app/api/recurring.py:38]
22    RecurringService.set_status(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1, status='active', today=2027-01-15)    [app/services/recurring.py:110]
23      RecurringService._load_changeable(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1)    [app/services/recurring.py:77]
24        require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change recurring bills')    [app/services/base.py:28]
25        ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
26        RecurringRepository.get(wallet_id=1, bill_id=1)    [app/repositories/recurring.py:19]
27          SQL  SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER AND recurring_bills.id = $2::INTEGER
28               params (1, 1)
29          -> RecurringBill(id=1)
30        -> RecurringBill(id=1)
31      build_shares(wallet_id=1, amount_paise=3100000, split_type='equal', shares=[ShareIn(user_id=1, value=0), ShareIn(user_id=3, value=0), ShareIn(user_id=2, value=0)], paid_by_id=1)    [app/services/expenses.py:41]
32        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
33          SQL  SELECT memberships.user_id, memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER
34               params (1)
35          -> {1: 'owner', 2: 'member', 3: 'member'}
36        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
37          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER, $2::INTEGER, $3::INTEGER)
38               params (1, 2, 3)
39          -> {1: 'Ravi', 2: 'Priya', 3: 'Arjun'}
40        compute_shares(total_paise=3100000, split_type=SplitType.EQUAL, people=[ShareInput(user_id=1, value=0), ShareInput(user_id=3, value=0), ShareInput(user_id=2, value=0)], payer_id=1)    [app/domain/splits.py:27]
41          -> {1: 1033334, 3: 1033333, 2: 1033333}
42        -> [ExpenseShare(), ExpenseShare(), ExpenseShare()]
43      BaseService.record(wallet_id=1, actor_id=1, action='recurring.resumed', entity_type='recurring', entity_id=1, summary='Ravi resumed the recurring bill "Rent"', changes={status: ['paused', 'active']})    [app/services/base.py:57]
44      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
45      BaseService.commit()    [app/services/base.py:73]
46        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
47             params (1, 1, 'recurring.resumed', 'recurring', ...)
48        SQL  UPDATE recurring_bills SET status=$1::VARCHAR WHERE recurring_bills.id = $2::INTEGER
49             params ('active', 1)
50        SQL  COMMIT
51        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
52          ConnectionManager.send(channel='wallet:1', message={type: 'recurring_changed'})    [app/core/realtime.py:26]
53      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
54        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
55          SQL  BEGIN
56          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
57               params (1)
58          -> {1: 'Ravi'}
59        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
60          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
61               params (1)
62          -> {1: 'Rent'}
63        -> [RecurringOut(id=1, description='Rent', amount_paise=31000...)]
64      -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
65    -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
66  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
67  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 097cf65b
x-process-time: 20.2ms

{"id":1,"description":"Rent","amount_paise":3100000,"category_id":1,"category_name":"Rent","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"next_due_date":"2027-02-01","status":"active"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 3 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 4 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 5 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"recurring_changed"}
arjun  /ws/wallets/1    in  {"type":"recurring_changed"}
ravi   /ws/wallets/1    in  {"type":"recurring_changed"}
```

**What to notice:**

- The request has the same shape as the previous one, `PATCH ... {"status":"active"}`, but the trace is longer because of two rules that apply only when **resuming**: `build_shares` runs again (people may have left or become viewers while the bill slept, and a split that no longer works must be refused now), and if the next due date has already passed, it would be moved to the next date after today (`first_due_on_or_after`), so that **dates missed while paused are skipped and not added in a flood**. Here the due date (1 Feb) is still in the future, so it stays.
- The history line is `recurring.resumed`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status Rent (Rent, paid by Ravi) Monthly on day 1 1 Feb 2027 ₹31,000.00 active EditPauseStop
```

**30. Stop button**

Ravi presses **Stop** on the Rent row.

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 22 to 22:

```text
 22      if (status === "stopped" && !window.confirm(`Stop "${bill.description}" for good?`)) return;
```

**The code:** from [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), lines 41 to 44:

```text
 41              <tr key={b.id} className={b.status === "stopped" ? "deleted" : ""}>
 42                <td>{b.description} <span className="muted">({b.category_name}, paid by {b.paid_by_name})</span></td>
 43                <td>{schedule(b)}</td>
 44                <td>{b.status === "stopped" ? "-" : formatDate(b.next_due_date)}</td>
```

**What each part does:**

- Line 22: `window.confirm(`Stop "${bill.description}" for good?`)`. The browser showed `Stop "Rent" for good?` and the recording clicked OK; Cancel would stop here.
- Line 41: a stopped bill's row gets the grey strike-through style; line 44 shows `-` instead of a next due date; line 48 hides Edit, Pause and Resume: the page offers no way to bring a stopped bill back.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /wallets/1/recurring/1/status`*

```text
PATCH http://localhost:8000/wallets/1/recurring/1/status
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"status":"stopped"}
```

This request has the same shape (method, path pattern and status) as the one first printed in button 28 ("Pause button"); it is printed again because it is the request this button exists for, and the values differ.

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
17  get_service()    [app/api/recurring.py:12]
18    RecurringService.__init__()    [app/services/recurring.py:33]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> RecurringService
21  set_bill_status(bill_id=1, data=RecurringStatus(status='stopped'), access=WalletAccess(wallet=1, user=1, role=OWNER), service=RecurringService, today=2027-01-15)    [app/api/recurring.py:38]
22    RecurringService.set_status(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1, status='stopped', today=2027-01-15)    [app/services/recurring.py:110]
23      RecurringService._load_changeable(access=WalletAccess(wallet=1, user=1, role=OWNER), bill_id=1)    [app/services/recurring.py:77]
24        require_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), action='change recurring bills')    [app/services/base.py:28]
25        ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
26        RecurringRepository.get(wallet_id=1, bill_id=1)    [app/repositories/recurring.py:19]
27          SQL  SELECT recurring_bills.id, recurring_bills.wallet_id, ... (14 columns) FROM recurring_bills WHERE recurring_bills.wallet_id = $1::INTEGER AND recurring_bills.id = $2::INTEGER
28               params (1, 1)
29          -> RecurringBill(id=1)
30        -> RecurringBill(id=1)
31      BaseService.record(wallet_id=1, actor_id=1, action='recurring.stopped', entity_type='recurring', entity_id=1, summary='Ravi stopped the recurring bill "Rent"', changes={status: ['active', 'stopped']})    [app/services/base.py:57]
32      BaseService.broadcast(wallet_id=1, message={type: 'recurring_changed'})    [app/services/base.py:69]
33      BaseService.commit()    [app/services/base.py:73]
34        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
35             params (1, 1, 'recurring.stopped', 'recurring', ...)
36        SQL  UPDATE recurring_bills SET status=$1::VARCHAR WHERE recurring_bills.id = $2::INTEGER
37             params ('stopped', 1)
38        SQL  COMMIT
39        ConnectionManager.to_wallet(wallet_id=1, message={type: 'recurring_changed'})    [app/core/realtime.py:35]
40          ConnectionManager.send(channel='wallet:1', message={type: 'recurring_changed'})    [app/core/realtime.py:26]
41      RecurringService._out(bills=[RecurringBill(id=1)])    [app/services/recurring.py:44]
42        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
43          SQL  BEGIN
44          SQL  SELECT users.id, users.display_name FROM users WHERE users.id IN ($1::INTEGER)
45               params (1)
46          -> {1: 'Ravi'}
47        CategoryRepository.names(category_ids={1})    [app/repositories/categories.py:38]
48          SQL  SELECT categories.id, categories.name FROM categories WHERE categories.id IN ($1::INTEGER)
49               params (1)
50          -> {1: 'Rent'}
51        -> [RecurringOut(id=1, description='Rent', amount_paise=31000...)]
52      -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
53    -> RecurringOut(id=1, description='Rent', amount_paise=3100000, category_id=1, category_name='Rent', paid_by_id=1, ...)
54  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
55  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 8ce04c86
x-process-time: 19.5ms

{"id":1,"description":"Rent","amount_paise":3100000,"category_id":1,"category_name":"Rent","paid_by_id":1,"paid_by_name":"Ravi","split_type":"equal","shares":[{"user_id":1,"value":0},{"user_id":3,"value":0},{"user_id":2,"value":0}],"frequency":"monthly","day":1,"next_due_date":"2027-02-01","status":"stopped"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/recurring` | 200 | 40 | 6 | button 25 ("Opening the Recurring tab") |
| 3 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 4 | priya | `GET /wallets/1/dashboard` | 200 | 80 | 14 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |

*Live messages the browsers received over their websockets during this step:*

```text
priya  /ws/wallets/1    in  {"type":"recurring_changed"}
arjun  /ws/wallets/1    in  {"type":"recurring_changed"}
ravi   /ws/wallets/1    in  {"type":"recurring_changed"}
```

The browser showed a confirm box (`window.confirm`) saying: "Stop "Rent" for good?"; the recording clicked OK.

**What to notice:**

- The request is `PATCH ... {"status":"stopped"}` once more. The history line is `recurring.stopped`. The row stays in the table with the status `stopped`.
- All three status changes use the same route and the same service function (`set_status`); the status is the only difference.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/recurring
Flat 302 OWNER [tabs] Add a recurring bill Bill Schedule Next due Amount Status Rent (Rent, paid by Ravi) Monthly on day 1 - ₹31,000.00 stopped
```

### Connecting back

[`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills) is explained line by line in doc 3, as are [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job) and [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills). [react doc 03 section 4](../../react/docs/03%20effects%20and%20loading%20data.md#4-async-await-and-fetch) explains the form that opens inside the page.

---
