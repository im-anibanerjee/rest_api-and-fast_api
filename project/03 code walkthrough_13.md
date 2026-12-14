# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 13 of 14)

This is part 13 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the frontend, third part: the expenses, balances, budgets and recurring-bills screens**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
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
- **part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120** (this part)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `frontend/src/pages/` do, in one line? → [the `frontend/src/pages/` file list](#folder-frontendsrcpages-5-files)
- What does `ExpensesPage.tsx` in `frontend/src/pages/` do, line by line? → [section 116](#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list)
- What does `ExpenseFormPage.tsx` in `frontend/src/pages/` do, line by line? → [section 117](#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense)
- What does `BalancesPage.tsx` in `frontend/src/pages/` do, line by line? → [section 118](#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up)
- What does `BudgetsPage.tsx` in `frontend/src/pages/` do, line by line? → [section 119](#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report)
- What does `RecurringPage.tsx` in `frontend/src/pages/` do, line by line? → [section 120](#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills)

---

## Folder: `frontend/src/pages/` (5 files)

The screens, second part (2 of 3): the expenses list and form, balances, budgets and recurring bills.

**The files in this folder, in the order they are explained:**

- [`ExpensesPage.tsx`](#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list) — a search form on top, a table of 20 expenses per page below it, and the filters kept in the address bar.
- [`ExpenseFormPage.tsx`](#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense) — one form for three jobs: a new expense, an expense you may edit, and an expense you may only look at.
- [`BalancesPage.tsx`](#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up) — who is owed what, the fewest payments that would even everyone out, a form to record a payment, and the list of past payments.
- [`BudgetsPage.tsx`](#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report) — pick a month, see each category's budget bar, let the owner set or remove limits, and read the month's report.
- [`RecurringPage.tsx`](#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills) — a table of bills the app adds by itself, with Edit, Pause, Resume and Stop for the owner, and a form to add or change a bill.

## 116. `frontend/src/pages/ExpensesPage.tsx`: screen 5, the expenses list

### Simple version

This screen answers "show me the expenses that match this". The words you search for are not kept only inside the page: they are written into the **address** (`?q=milk&page=2`). The address is the single source of truth, so a refresh, a bookmark or a link sent to a friend shows exactly the same list. The text boxes are a separate **draft**: typing does nothing until you press Search.

### Real-life example

A library catalogue terminal. You fill in the search card (author, year, words), but nothing is looked up until you press the button; the result page prints your search on the slip, so anyone holding the slip can repeat the same search.

### Real-world use case

Any list with filters and pages (orders, tickets, emails) keeps its filters in the URL for exactly this reason: back button, refresh and sharing all keep working, and nothing extra has to be stored.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState, type FormEvent } from "react";
 2  import { Link, useSearchParams } from "react-router-dom";
 3  
 4  import { api, type ExpenseFilters } from "../api/endpoints";
 5  import { ErrorBox, Money, Pager } from "../components/Feedback";
 6  import { useLoad } from "../hooks/useLoad";
 7  import { formatDate } from "../lib/dates";
 8  import { rupeesToPaise } from "../lib/money";
 9  import { useWallet } from "./WalletLayout";
10  
11  const FIELDS = ["date_from", "date_to", "category_id", "paid_by_id", "amount_min", "amount_max", "q", "include_deleted"] as const;
12  
13  // screen 5: every expense, filtered, 20 per page (doc 1 section 16)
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
34  
35    const search = (event: FormEvent) => {
36      event.preventDefault();
37      const next = Object.fromEntries(Object.entries(draft).filter(([, value]) => value !== "" && value !== "false"));
38      setParams(next);
39    };
40    const set = (name: string, value: string) => setDraft({ ...draft, [name]: value });
41  
42    return (
43      <>
44        <form className="card filters" onSubmit={search}>
45          <label>From<input type="date" value={draft.date_from} onChange={(e) => set("date_from", e.target.value)} /></label>
46          <label>To<input type="date" value={draft.date_to} onChange={(e) => set("date_to", e.target.value)} /></label>
47          <label>Category
48            <select value={draft.category_id} onChange={(e) => set("category_id", e.target.value)}>
49              <option value="">Any</option>
50              {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
51            </select>
52          </label>
53          <label>Paid by
54            <select value={draft.paid_by_id} onChange={(e) => set("paid_by_id", e.target.value)}>
55              <option value="">Anyone</option>
56              {members.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
57            </select>
58          </label>
59          <label>Min ₹<input className="short" value={draft.amount_min} onChange={(e) => set("amount_min", e.target.value)} /></label>
60          <label>Max ₹<input className="short" value={draft.amount_max} onChange={(e) => set("amount_max", e.target.value)} /></label>
61          <label>Text<input value={draft.q} onChange={(e) => set("q", e.target.value)} /></label>
62          <label className="inline">
63            <input type="checkbox" checked={draft.include_deleted === "true"} onChange={(e) => set("include_deleted", String(e.target.checked))} />
64            Show deleted
65          </label>
66          <button>Search</button>
67        </form>
68        {canMoney && <Link className="button" to={`/wallets/${wallet.id}/expenses/new`}>Add expense</Link>}
69        <ErrorBox message={error} />
70        {data && (
71          <>
72            <table>
73              <thead><tr><th>Date</th><th>Description</th><th>Category</th><th>Paid by</th><th className="num">Amount</th></tr></thead>
74              <tbody>
75                {data.items.map((e) => (
76                  <tr key={e.id} className={e.deleted ? "deleted" : ""}>
77                    <td>{formatDate(e.expense_date)}</td>
78                    <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link>{e.deleted && " (deleted)"}</td>
79                    <td>{e.category_name}</td>
80                    <td>{e.paid_by_name}</td>
81                    <td className="num"><Money paise={e.amount_paise} /></td>
82                  </tr>
83                ))}
84              </tbody>
85            </table>
86            {data.items.length === 0 && <p className="muted">No expenses match.</p>}
87            <Pager page={page} total={data.total} pageSize={data.page_size}
88                   onPage={(p) => setParams({ ...Object.fromEntries(params), page: String(p) })} />
89          </>
90        )}
91      </>
92    );
93  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`, the type of a form's submit event.
- Line 2 — `Link` (an in-app link) and `useSearchParams` (read and change the `?...` part of the address).
- Line 4 — `api`, and `ExpenseFilters`, the type that describes the search (declared in `endpoints.ts`: dates, ids, amounts, text and the deleted flag, all optional).
- Line 5 — `ErrorBox`, `Money` (an amount in rupees) and `Pager` (the Previous / Next buttons).
- Line 6 — `useLoad`, the loading hook.
- Line 7 — `formatDate`, to write dates like `15 Jan 2027`.
- Line 8 — `rupeesToPaise`, to turn what the user typed into paise.
- Line 9 — `useWallet`, to read the wallet from the frame.
- Line 11 — `FIELDS`: the eight names a search can have. `as const` makes TypeScript treat them as exact words instead of "some text". They are used to build the draft (line 20).
- Line 13 — a comment: screen 5, every expense, filtered, 20 per page.
- Line 14 — the component.
- Line 15 — from the wallet context: the `wallet`, the `members` and `categories` (for the two dropdowns), the live `version` and `canMoney` (decides whether the Add expense button is drawn).
- Line 16 — a comment: the filters live in the address, so refresh and shared links keep them.
- Line 17 — `useSearchParams()` returns `params` (the current query string, readable with `.get`) and `setParams` (replaces it, which changes the address and redraws the page).
- Line 18 — `page`: the `page` value from the address as a number; when it is missing, `1`.
- Line 19 — a comment: the boxes' text before Search is pressed.
- Line 20 — `draft`: an object with one text per field, e.g. `{ q: "milk", date_from: "", ... }`. `useState(() => ...)` with a function runs only on the first draw: it builds the object from `FIELDS`, taking each value from the address (`params.get(f)`) or `""`. So opening a shared link fills the boxes in too.
- Line 22 — a comment: the address's text turned into the API's filter object.
- Line 23 — `filters` is rebuilt on every draw (it is cheap).
- Lines 24–25 — the two dates are passed as they are, or `undefined` when absent (an `undefined` is later skipped when the request's address is built).
- Lines 26–27 — the two ids are numbers: `Number(null)` is `0`, and `0 || undefined` becomes `undefined`, so "Any" means no filter.
- Lines 28–29 — the two amounts are typed in rupees; `rupeesToPaise` turns them into paise, or `null` for empty or invalid text, and `?? undefined` turns that `null` into `undefined` (an invalid amount is ignored, not an error).
- Line 30 — the search text.
- Line 31 — `include_deleted` is `true` only when the address says exactly `true`.
- Line 32 — closes the object.
- Line 33 — `useLoad` runs `api.expenses(wallet.id, filters, page)` and gives back `data` and `error`. The dependency list `[wallet.id, params.toString(), version]` says "load again when the wallet, the whole query string or the live version changes". `params.toString()` is text, so React can compare it; the `params` object itself is new on every draw.
- Line 35 — a comment, then `search`, the submit handler.
- Line 36 — stops the browser's own form submit (which would reload the page).
- Line 37 — starts from the draft's entries, keeps only those whose value is not `""` and not `"false"`, and turns them back into an object. So an empty box and an unticked checkbox leave no trace in the address.
- Line 38 — `setParams(next)` writes that object as the new query string. The address changes, `params` changes, so line 33 loads again. Note that `page` is not in `next`: a new search always starts on page 1.
- Line 39 — closes the function.
- Line 40 — `set(name, value)`: a helper that returns a copy of the draft with one field changed (`{ ...draft, [name]: value }`). A copy, never an edit of the old object, because React only redraws when it gets a new object.
- Lines 42–43 — `return (` and a fragment `<>` (a wrapper that draws nothing itself).
- Line 44 — the search form: class `card filters`, and `onSubmit={search}`, so the button or the Enter key runs `search`.
- Lines 45–46 — the two date boxes. `value` shows the draft, `onChange` stores each change with `set`.
- Lines 47–52 — the Category dropdown: the first option `Any` has the value `""`, then one option per category (`key` lets React tell the rows apart, see [react doc 01 section 5](../../react/docs/01%20react%20and%20typescript%20basics.md#5-lists-and-keys)).
- Lines 53–58 — the Paid by dropdown, the same way with the members; the option's value is the user's id.
- Lines 59–60 — the two amount boxes (`Min ₹` and `Max ₹`); the text is kept as typed.
- Line 61 — the text box, matched by the backend against the description.
- Lines 62–65 — the Show deleted checkbox. A checkbox has no text value, so `checked` is `draft.include_deleted === "true"` and `onChange` stores the words `"true"` or `"false"` with `String(...)`.
- Line 66 — the Search button (inside a form a button submits by default).
- Line 67 — closes the form.
- Line 68 — only if `canMoney`, a link drawn as a button to the add form.
- Line 69 — the error box, empty when there is no error.
- Line 70 — draw the rest only once `data` has arrived.
- Lines 71–72 — a fragment and the table.
- Line 73 — the header row; the Amount column is right-aligned by the `num` class.
- Lines 74–75 — the table body, and one row per item of this page.
- Line 76 — the row's class is `deleted` for a deleted expense, which the stylesheet strikes out.
- Line 77 — the date as `15 Jan 2027`.
- Line 78 — the description is a link to that expense's page; a deleted one gets ` (deleted)` after it.
- Lines 79–80 — the category's and the payer's names, which the backend already sends as text (`category_name`, `paid_by_name`).
- Line 81 — the amount.
- Lines 82–85 — closes the row, the loop, the body and the table.
- Line 86 — if the page has no items: `No expenses match.`
- Lines 87–88 — `Pager` gets the page number, the `total` count and `page_size` (20) from the response. When Previous or Next is pressed, `onPage(p)` writes the old query string again (`Object.fromEntries(params)`) with `page` replaced, so the filters stay and only the page changes.
- Lines 89–93 — closes the fragment, the condition, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 04 section 7](../../react/docs/04%20routing.md#7-usesearchparams) taught `useSearchParams`, [react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) controlled inputs, and [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) why `params.toString()` is a good dependency. Doc 1 [section 16](01%20app%20overview.md#16-reports-and-search) describes the search and the 20 per page. The backend is `GET /wallets/{id}/expenses` ([`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), `PAGE_SIZE = 20` in [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses)). Doc 4 traces the Search button from the click to the SQL.

---

## 117. `frontend/src/pages/ExpenseFormPage.tsx`: screen 6, add, edit or open one expense

### Simple version

The same form is drawn for adding and for editing; the address decides which. `/expenses/new` has no id, so it is empty; `/expenses/17` has the id 17, so the page loads expense 17 and copies it into the form's boxes. Whether the boxes are **editable** is worked out from who you are (role, owner, author) and whether the expense is deleted; when it is not, the whole form is **disabled** but still readable.

### Real-life example

A paper claim form kept in a folder. A blank one is for filing a new claim; a filled one is for correcting it, but only by the clerk who filed it or the manager. Anyone else may read it, with the pen taken away.

### Real-world use case

"One form for create and edit" is the standard way: less code, and the two screens can never drift apart. Handling a **409 conflict** (somebody saved first) is how apps with many editors avoid silently overwriting each other.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { useEffect, useState, type FormEvent } from "react";
  2  import { useNavigate, useParams } from "react-router-dom";
  3  
  4  import { ApiError } from "../api/client";
  5  import { api } from "../api/endpoints";
  6  import type { Expense, SplitType } from "../api/types";
  7  import { ErrorBox } from "../components/Feedback";
  8  import { SplitEditor, rowsToShares, startRows, type SplitRow } from "../components/SplitEditor";
  9  import { todayText } from "../lib/dates";
 10  import { paiseToInput, rupeesToPaise } from "../lib/money";
 11  import { useWallet } from "./WalletLayout";
 12  
 13  // screen 6: add a new expense, or open one to edit or delete it (doc 1 section 8)
 14  export function ExpenseFormPage() {
 15    const { wallet, members, categories, canMoney, owner, me } = useWallet();
 16    // "new" for the add form, otherwise the expense's id (react doc 04 section 4)
 17    const { expenseId } = useParams();
 18    const isNew = expenseId === undefined;
 19    const navigate = useNavigate();
 20    // only owners and members can pay or be in a split
 21    const people = members.filter((m) => m.role !== "viewer");
 22  
 23    const [expense, setExpense] = useState<Expense | null>(null);
 24    const [amount, setAmount] = useState("");
 25    const [description, setDescription] = useState("");
 26    const [date, setDate] = useState(todayText());
 27    const [categoryId, setCategoryId] = useState<number>(categories.find((c) => !c.hidden)?.id ?? 0);
 28    const [paidBy, setPaidBy] = useState<number>(me);
 29    const [splitType, setSplitType] = useState<SplitType>("equal");
 30    const [rows, setRows] = useState<SplitRow[]>(() => startRows(people, "equal"));
 31    const [error, setError] = useState<string | null>(null);
 32    const [conflict, setConflict] = useState(false);
 33  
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
 50  
 51    // members change only their own expenses; the owner changes anything (doc 1 section 3)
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
 72  
 73    const remove = async () => {
 74      if (!window.confirm("Delete this expense? It stays in the activity history.")) return;
 75      try {
 76        await api.deleteExpense(wallet.id, Number(expenseId));
 77        navigate(`/wallets/${wallet.id}/expenses`);
 78      } catch (err) {
 79        setError((err as Error).message);
 80      }
 81    };
 82  
 83    // when editing, show nothing until the expense arrives, so typing can't be overwritten by the load
 84    if (!isNew && !expense) return error ? <ErrorBox message={error} /> : <p>Loading…</p>;
 85  
 86    // a hidden category can't be picked, except the one an old expense already has
 87    const choices = categories.filter((c) => !c.hidden || c.id === expense?.category_id);
 88  
 89    return (
 90      <form className="card" onSubmit={save}>
 91        <h2>{isNew ? "Add expense" : expense?.deleted ? "Deleted expense" : editable ? "Edit expense" : "Expense"}</h2>
 92        {expense?.recurring_bill_id && <p className="muted">Added automatically by a recurring bill.</p>}
 93        {expense?.import_id && <p className="muted">Added by a statement import.</p>}
 94        <fieldset disabled={!editable}>
 95          <label>Amount (₹)<input inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="900.50" required /></label>
 96          <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={100} required /></label>
 97          <label>Date<input type="date" value={date} max={todayText()} onChange={(e) => setDate(e.target.value)} required /></label>
 98          <label>Category
 99            <select value={categoryId} onChange={(e) => setCategoryId(Number(e.target.value))}>
100              {choices.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
101            </select>
102          </label>
103          <label>Paid by
104            <select value={paidBy} onChange={(e) => setPaidBy(Number(e.target.value))}>
105              {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
106            </select>
107          </label>
108        </fieldset>
109        <SplitEditor rows={rows} splitType={splitType} amountPaise={amountPaise} disabled={!editable} onRows={setRows}
110                     onSplitType={(type) => { setSplitType(type); setRows(rows.map((r) => ({ ...r, text: "" }))); }} />
111        <ErrorBox message={error} />
112        {conflict && <button type="button" className="secondary" onClick={() => navigate(0)}>Reload the latest version</button>}
113        <div className="row">
114          {editable && <button>{isNew ? "Add expense" : "Save changes"}</button>}
115          {editable && !isNew && <button type="button" className="danger" onClick={remove}>Delete</button>}
116          <button type="button" className="secondary" onClick={() => navigate(-1)}>Back</button>
117        </div>
118        {!isNew && !editable && !expense?.deleted && (
119          <p className="muted">{canMoney ? "Only the person who added this, or the owner, can change it." : "You can look but not change anything here."}</p>
120        )}
121      </form>
122    );
123  }
```

**What each line does:**

- Line 1 — `useEffect` (run code after the page is drawn), `useState`, and `FormEvent`.
- Line 2 — `useNavigate` (change page from code) and `useParams` (read the `:expenseId` part of the address).
- Line 4 — `ApiError`, the error class of `request()`, which carries the HTTP status.
- Line 5 — `api`.
- Line 6 — the types `Expense` and `SplitType` (`equal`, `exact` or `percent`).
- Line 7 — `ErrorBox`.
- Line 8 — `SplitEditor` (the split part of the form) with two helpers: `startRows` (builds the rows) and `rowsToShares` (turns the rows into what the API wants), and the `SplitRow` type.
- Line 9 — `todayText`, today's date as text.
- Line 10 — `paiseToInput` and `rupeesToPaise`, the two directions of money conversion.
- Line 11 — `useWallet`.
- Line 13 — a comment: screen 6.
- Line 14 — the component.
- Line 15 — from the wallet context: the wallet, the members and categories, `canMoney`, `owner` (am I the owner) and `me` (my user id).
- Line 16 — a comment: `new` for the add form, otherwise the expense's id.
- Line 17 — `useParams()` returns the values written as `:name` in the route. On `expenses/new` there is no `expenseId`, so it is `undefined`.
- Line 18 — `isNew` is true exactly when there is no id.
- Line 19 — `navigate`, to leave the page after saving.
- Line 20 — a comment: only owners and members can pay or be in a split.
- Line 21 — `people`: the members who are not viewers.
- Line 23 — `expense`: the loaded expense, `null` until it arrives (and for ever on the add form).
- Lines 24–25 — the amount and the description, as text, starting empty.
- Line 26 — the date, starting at today.
- Line 27 — the category id, starting at the first category that is not hidden (or `0` if none).
- Line 28 — who paid, starting with me.
- Line 29 — the split type, starting `equal`.
- Line 30 — `rows`: the split rows, one per person, built once by `startRows` (everyone ticked). `useState(() => ...)` runs the function only on the first draw.
- Line 31 — `error`, a message or `null`.
- Line 32 — `conflict`, true after a 409.
- Line 34 — a comment: when editing, load the expense and copy it into the form's state.
- Line 35 — `useEffect` runs after the first draw and again whenever something in the list on line 49 changes.
- Line 36 — on the add form there is nothing to load.
- Line 37 — `api.expense(...)` asks the backend for expense number `expenseId`. `.then(...)` runs when the answer arrives.
- Lines 38–46 — copies the answer into state: the whole expense (for its version and flags), then each box: the amount as text (`paiseToInput`), description, date, category, payer, split type, and the split rows rebuilt from the saved shares (`startRows(people, type, shares)`); finally `setConflict(false)`, because a freshly loaded expense has no conflict.
- Line 47 — `.catch(...)` shows the error message (for example `Expense not found`).
- Line 48 — a comment: the expense is **not** reloaded when a live message arrives, so nobody's typing is wiped; a clash is caught by the version check on save.
- Line 49 — the list `[wallet.id, expenseId, isNew]`: load again only if the wallet or the id changes.
- Line 51 — a comment: members change only their own expenses, the owner changes anything.
- Line 52 — `editable`: you need a money role (`canMoney`), and then either it is the add form, or the expense has loaded, is not deleted and (you are the owner or you created it). `!!expense` turns the object into a true or false.
- Line 53 — `amountPaise`: the typed amount in paise, or `null`; it is recomputed on every draw and also handed to the split editor.
- Line 55 — a comment, then `save`, the submit handler.
- Line 56 — stops the browser's reload.
- Line 57 — clears the old error.
- Line 58 — a missing or non-positive amount stops here with a message. `return setError(...)` runs `setError` and leaves the function in one step.
- Line 59 — `rowsToShares` checks the split rows and answers either `shares` or an `error` (renamed `splitError` here to avoid clashing with the state variable).
- Line 60 — no shares means stop with that message.
- Line 61 — `body`: the object that is sent: the fields exactly as the backend's `ExpenseIn` schema names them.
- Line 62 — `try {`.
- Line 63 — on the add form, `api.addExpense` sends `POST /wallets/{id}/expenses`.
- Line 64 — otherwise `api.editExpense` sends `PUT .../expenses/{id}` with the body plus `version: expense!.version`, the version number this form started from. The `!` tells TypeScript that `expense` is not `null` here.
- Line 65 — on success go back to the list.
- Lines 66–67 — `catch`, with a comment about the 409.
- Line 68 — if the error is an `ApiError` with status 409, set `conflict` so the Reload button appears.
- Line 69 — and in every case show the error's message (for a 409: `This expense was changed by someone else, reload it`).
- Lines 70–71 — closes the `catch` and the function.
- Line 73 — `remove`, the delete handler.
- Line 74 — `window.confirm` asks "Delete this expense? It stays in the activity history." and gives `true` for OK; on Cancel the function stops.
- Line 75 — `try {`.
- Line 76 — `api.deleteExpense` sends `DELETE .../expenses/{id}`.
- Line 77 — back to the list.
- Lines 78–81 — on failure show the message; closes the function.
- Line 83 — a comment: when editing, show nothing until the expense arrives.
- Line 84 — for an existing expense that has not loaded yet: the error if there is one, otherwise `Loading…`. This `return` is before the form, so no box can be typed into (and then overwritten by the load).
- Line 86 — a comment: a hidden category cannot be picked, except the one an old expense already has.
- Line 87 — `choices`: the categories that are not hidden, plus the expense's own category.
- Line 89 — `return (`, and the form `onSubmit={save}`.
- Line 90 — the form (`card`) and its submit handler.
- Line 91 — the title: `Add expense`, `Deleted expense`, `Edit expense`, or `Expense` (read-only), chosen by nested conditions.
- Line 92 — a note if the expense came from a recurring bill.
- Line 93 — a note if it came from a statement import.
- Line 94 — `fieldset disabled={!editable}`: when not editable the browser disables every box inside.
- Line 95 — the amount box (`inputMode="decimal"` shows a number keypad on phones) and its placeholder.
- Line 96 — the description box, at most 100 characters (the backend's limit too).
- Line 97 — the date box: `max={todayText()}` stops a future date in the picker (the backend refuses it as well, with `The date can't be in the future`).
- Lines 98–102 — the Category dropdown from `choices`; `Number(e.target.value)` because a dropdown's value is always text.
- Lines 103–107 — the Paid by dropdown from `people`.
- Line 108 — closes the fieldset.
- Lines 109–110 — the split editor. The form owns the rows; the editor reports changes through `onRows` and `onSplitType`. When the split type changes, the typed texts are cleared (`text: ""`), because a number typed as rupees is not a percentage.
- Line 111 — the error box.
- Line 112 — after a 409, a button that reloads the page (`navigate(0)` means "go 0 steps": reload) so the form loads the latest version.
- Line 113 — a row for the buttons.
- Line 114 — the save button, only when editable; its text is `Add expense` or `Save changes`.
- Line 115 — the Delete button, only when editing something you may change; `type="button"` so it does not submit.
- Line 116 — Back (`navigate(-1)` goes one step back in history).
- Line 117 — closes the row.
- Lines 118–120 — when you can see but not change a live expense, a note says why: `Only the person who added this, or the owner, can change it.` for members, or `You can look but not change anything here.` for viewers.
- Lines 121–123 — closes the form, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 04 section 4](../../react/docs/04%20routing.md#4-useparams) taught `useParams`, [react doc 03 section 1](../../react/docs/03%20effects%20and%20loading%20data.md#1-useeffect) and [react doc 03 section 4](../../react/docs/03%20effects%20and%20loading%20data.md#4-async-await-and-fetch) `useEffect` with a fetch, [react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) controlled inputs. The split part is [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms). Doc 1 [section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) is the screen, [section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) the permission rule and [section 17](01%20app%20overview.md#17-rules-for-tricky-situations) the version check, which the backend does in `update` of [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses). Doc 4 traces Add expense and Save changes from the click to the SQL.

---

## 118. `frontend/src/pages/BalancesPage.tsx`: screen 7, balances and settling up

### Simple version

The backend does all the adding-up; this screen shows four blocks and one form. The only logic that lives here is **who may press which button**, and how a suggestion is copied into the form. Saving a payment does not reload anything by hand: the backend announces the change over the live connection, the wallet frame raises its `version`, and the two `useLoad` calls (which list `version`) fetch again.

### Real-life example

A flatmates' notice board. One column says who is owed and who owes, one says "to even out: Arjun gives Ravi 33.33", and a tear-off slip is where you note that you really handed the cash over.

### Real-world use case

"Settle up" screens in expense-splitting apps work this way: the system suggests, the humans actually pay outside the app (cash, UPI) and then record it, so the app never moves money itself.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { useState, type FormEvent } from "react";
  2  
  3  import { api } from "../api/endpoints";
  4  import type { Suggestion } from "../api/types";
  5  import { ErrorBox, Money } from "../components/Feedback";
  6  import { useLoad } from "../hooks/useLoad";
  7  import { formatDate, todayText } from "../lib/dates";
  8  import { paiseToInput, rupeesToPaise } from "../lib/money";
  9  import { useWallet } from "./WalletLayout";
 10  
 11  // screen 7: balances, who should pay whom, and recorded payments (doc 1 section 9)
 12  export function BalancesPage() {
 13    const { wallet, members, version, canMoney, owner, me } = useWallet();
 14    const balances = useLoad(() => api.balances(wallet.id), [wallet.id, version]);
 15    const payments = useLoad(() => api.settlements(wallet.id), [wallet.id, version]);
 16    const people = members.filter((m) => m.role !== "viewer");
 17    const [form, setForm] = useState({ from: me, to: people.find((p) => p.user_id !== me)?.user_id ?? me, amount: "", date: todayText(), note: "" });
 18    const [error, setError] = useState<string | null>(null);
 19  
 20    // a member may record only payments they're part of; the owner may record any (doc 1 section 3)
 21    const mayRecord = (from: number, to: number) => canMoney && (owner || from === me || to === me);
 22  
 23    // "Record this payment" copies a suggestion into the form below
 24    const copySuggestion = (s: Suggestion) => setForm({ ...form, from: s.from_user_id, to: s.to_user_id, amount: paiseToInput(s.amount_paise) });
 25  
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
 38  
 39    const remove = async (id: number) => {
 40      if (!window.confirm("Delete this payment? Balances go back to how they were.")) return;
 41      try {
 42        await api.deletePayment(wallet.id, id);
 43      } catch (err) {
 44        setError((err as Error).message);
 45      }
 46    };
 47  
 48    return (
 49      <>
 50        <ErrorBox message={balances.error ?? payments.error ?? error} />
 51        <section className="card">
 52          <h2>Balances</h2>
 53          <table>
 54            <tbody>
 55              {balances.data?.balances.map((b) => (
 56                <tr key={b.user_id}><td>{b.name}</td><td className="num"><Money paise={b.balance_paise} signed /></td></tr>
 57              ))}
 58            </tbody>
 59          </table>
 60        </section>
 61        <section className="card">
 62          <h2>Fewest payments to settle up</h2>
 63          {balances.data?.suggestions.length === 0 && <p className="muted">Everyone is even.</p>}
 64          {balances.data?.suggestions.map((s) => (
 65            <div className="row" key={`${s.from_user_id}-${s.to_user_id}`}>
 66              <span className="grow">{s.from_name} pays {s.to_name} <Money paise={s.amount_paise} /></span>
 67              {mayRecord(s.from_user_id, s.to_user_id) && <button className="secondary" onClick={() => copySuggestion(s)}>Record this payment</button>}
 68            </div>
 69          ))}
 70        </section>
 71        {canMoney && (
 72          <form className="card" onSubmit={record}>
 73            <h2>Record a payment</h2>
 74            <div className="row">
 75              <label>From
 76                <select value={form.from} onChange={(e) => setForm({ ...form, from: Number(e.target.value) })}>
 77                  {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
 78                </select>
 79              </label>
 80              <label>To
 81                <select value={form.to} onChange={(e) => setForm({ ...form, to: Number(e.target.value) })}>
 82                  {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
 83                </select>
 84              </label>
 85              <label>Amount (₹)<input className="short" inputMode="decimal" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required /></label>
 86              <label>Date<input type="date" value={form.date} max={todayText()} onChange={(e) => setForm({ ...form, date: e.target.value })} /></label>
 87            </div>
 88            <label>Note<input value={form.note} maxLength={100} onChange={(e) => setForm({ ...form, note: e.target.value })} placeholder="UPI, cash…" /></label>
 89            <button disabled={!mayRecord(form.from, form.to)}>Record payment</button>
 90          </form>
 91        )}
 92        <section className="card">
 93          <h2>Past payments</h2>
 94          <table>
 95            <tbody>
 96              {payments.data?.map((p) => (
 97                <tr key={p.id} className={p.deleted ? "deleted" : ""}>
 98                  <td>{formatDate(p.settled_on)}</td>
 99                  <td>{p.from_name} paid {p.to_name}{p.note && ` · ${p.note}`}{p.deleted && " (deleted)"}</td>
100                  <td className="num"><Money paise={p.amount_paise} /></td>
101                  <td>{!p.deleted && canMoney && (owner || p.created_by_id === me) && <button className="link" onClick={() => remove(p.id)}>Delete</button>}</td>
102                </tr>
103              ))}
104            </tbody>
105          </table>
106        </section>
107      </>
108    );
109  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`.
- Line 3 — `api`.
- Line 4 — the `Suggestion` type: one "A pays B this much" line.
- Line 5 — `ErrorBox` and `Money`.
- Line 6 — `useLoad`.
- Line 7 — `formatDate` and `todayText`.
- Line 8 — `paiseToInput` (paise to text for a box) and `rupeesToPaise` (the other way).
- Line 9 — `useWallet`.
- Line 11 — a comment: screen 7.
- Line 12 — the component.
- Line 13 — from the wallet context: the wallet, the members, the live `version`, `canMoney`, `owner` and `me`.
- Line 14 — loads `api.balances(wallet.id)`: an object with `balances` (one number per person) and `suggestions`. It is loaded again when `wallet.id` or `version` changes.
- Line 15 — loads `api.settlements(wallet.id)`, the list of recorded payments, the same way.
- Line 16 — `people`: the members who are not viewers (only owners and members can pay or receive).
- Line 17 — `form`: the five values of the Record a payment form in one object: `from` (me), `to` (the first other person, or me if I am alone), `amount` (empty text), `date` (today) and `note`.
- Line 18 — `error`, a message or `null`.
- Line 20 — a comment: a member may record only payments they are part of; the owner may record any.
- Line 21 — `mayRecord(from, to)`: true if I have a money role, and I am the owner or one side of the payment. The backend checks the same rule (`You can only record payments you're part of`); the screen only hides or disables the button so nobody clicks a thing that will be refused.
- Line 23 — a comment: "Record this payment" copies a suggestion into the form.
- Line 24 — `copySuggestion` returns nothing but calls `setForm` with a copy of the form in which `from`, `to` and `amount` come from the suggestion. `paiseToInput(3333)` gives the text `33.33`.
- Line 26 — `record`, the submit handler.
- Line 27 — stops the browser's reload.
- Line 28 — clears the old error.
- Line 29 — the amount typed, in paise or `null`.
- Line 30 — a missing or non-positive amount stops with a message.
- Line 31 — `try {`.
- Line 32 — `api.recordPayment` sends `POST /wallets/{id}/settlements` with the two user ids, the amount in paise, the date and the note.
- Line 33 — on success the amount and the note are cleared; the two people and the date stay, so recording a second payment is quick. Nothing else is reloaded here: the live message does it.
- Lines 34–35 — `catch`: shows the backend's message, for example `A payment needs two different people` when From and To are the same person.
- Lines 36–37 — closes the `try`/`catch` and the function.
- Line 39 — `remove`, the delete handler for a payment.
- Line 40 — `window.confirm` asks the question and stops the function on Cancel.
- Lines 41–42 — `try`, then `api.deletePayment` sends `DELETE .../settlements/{id}`.
- Lines 43–46 — shows an error if it fails; closes the function.
- Lines 48–49 — `return (` and a fragment.
- Line 50 — one error box for all three sources: either load failing, or the form's own error (`??` takes the first one that is not empty).
- Lines 51–52 — the first card, titled `Balances`.
- Lines 53–54 — a table and its body.
- Lines 55–57 — one row per person: the name, and `Money` with `signed` (green and `+` when owed, red and `-` when owing).
- Lines 58–60 — closes the body, the table and the card.
- Lines 61–62 — the suggestions card.
- Line 63 — if the list is empty: `Everyone is even.`
- Lines 64–65 — one row per suggestion; the `key` is the two ids joined (`3-1`), which is unique for each pair.
- Line 66 — the text `Arjun pays Ravi ₹33.33`.
- Line 67 — the Record this payment button, drawn only if I may record that payment; it runs `copySuggestion`.
- Lines 68–70 — closes the row, the loop and the card.
- Line 71 — the form is drawn only for people with a money role.
- Lines 72–73 — the form and its title.
- Line 74 — a row for the first four fields.
- Lines 75–79 — the From dropdown, one option per person.
- Lines 80–84 — the To dropdown the same way.
- Line 85 — the amount box.
- Line 86 — the date box; `max={todayText()}` stops a future date (the backend refuses it too).
- Line 87 — closes the row.
- Line 88 — the note box, at most 100 characters.
- Line 89 — the submit button, `disabled` when I may not record that particular pair.
- Lines 90–91 — closes the form and the condition.
- Lines 92–93 — the past payments card.
- Lines 94–95 — the table and its body.
- Line 96 — one row per payment.
- Line 97 — deleted payments get the class `deleted`.
- Line 98 — the date.
- Line 99 — the text `Ravi paid Arjun`, then ` · note` if there is a note, then ` (deleted)` if it was deleted.
- Line 100 — the amount.
- Line 101 — the Delete button, shown only for a live payment, to someone with a money role who is the owner or recorded it (the backend's `delete_payment` has the same rule).
- Lines 102–106 — closes the row, the loop, the body, the table and the card.
- Lines 107–109 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) taught controlled inputs, [react doc 02 section 4](../../react/docs/02%20state%20and%20events.md#4-passing-callbacks-down) callbacks, [react doc 03 section 5](../../react/docs/03%20effects%20and%20loading%20data.md#5-loading-and-error-states) loading states. Doc 1 [section 9](01%20app%20overview.md#9-balances-and-settling-up) is the screen; the suggestion rule is `suggest_payments` in [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom) and the routes are in [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) (rules in [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments)). The live reload comes from the `settlement_added` message ([`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs)). Doc 4 traces Record payment from the click to the SQL.

---

## 119. `frontend/src/pages/BudgetsPage.tsx`: screen 8, budgets and the monthly report

### Simple version

One month is chosen in a month picker; two loads depend on it, the budgets and the report. The owner sees an extra card with one box per category. The numbers (`spent`, `percent`) are computed by the backend; the screen only draws them.

### Real-life example

A household's monthly spending board: each row shows how much of the limit has been used, and the person who keeps the books can change the limits.

### Real-world use case

Budget screens in every finance app are this: a period selector, a list of progress bars, and an editor limited to the people who may change them.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { useState } from "react";
  2  
  3  import { api } from "../api/endpoints";
  4  import { BudgetBar, ErrorBox, Money } from "../components/Feedback";
  5  import { useLoad } from "../hooks/useLoad";
  6  import { monthOf, todayText } from "../lib/dates";
  7  import { paiseToInput, rupeesToPaise } from "../lib/money";
  8  import { useWallet } from "./WalletLayout";
  9  
 10  // screen 8: budgets for a month, plus that month's report (doc 1 sections 10 and 16)
 11  export function BudgetsPage() {
 12    const { wallet, categories, version, owner } = useWallet();
 13    const [month, setMonth] = useState(monthOf(todayText()));
 14    const budgets = useLoad(() => api.budgets(wallet.id, month), [wallet.id, month, version]);
 15    const report = useLoad(() => api.monthlyReport(wallet.id, month), [wallet.id, month, version]);
 16    // what the owner has typed into each category's limit box, by category id
 17    const [limits, setLimits] = useState<Record<number, string>>({});
 18    const [error, setError] = useState<string | null>(null);
 19    const editable = owner && !wallet.archived;
 20  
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
 32  
 33    const remove = async (categoryId: number) => {
 34      try {
 35        await api.removeBudget(wallet.id, categoryId);
 36      } catch (err) {
 37        setError((err as Error).message);
 38      }
 39    };
 40  
 41    return (
 42      <>
 43        <label className="inline">Month <input type="month" value={month} onChange={(e) => setMonth(e.target.value)} /></label>
 44        <ErrorBox message={budgets.error ?? report.error ?? error} />
 45        <section className="card">
 46          <h2>Budgets</h2>
 47          {budgets.data?.items.length === 0 && <p className="muted">No budgets yet.</p>}
 48          {budgets.data?.items.map((b) => (
 49            <div key={b.category_id} className="budget">
 50              <div className="row">
 51                <span className="grow">{b.category_name}</span>
 52                <Money paise={b.spent_paise} /> of <Money paise={b.limit_paise} /> ({b.percent}%)
 53                {editable && <button className="link" onClick={() => remove(b.category_id)}>Remove</button>}
 54              </div>
 55              <BudgetBar percent={b.percent} />
 56            </div>
 57          ))}
 58        </section>
 59        {editable && (
 60          <section className="card">
 61            <h2>Set a monthly limit</h2>
 62            {categories.filter((c) => !c.hidden).map((c) => {
 63              const current = budgets.data?.items.find((b) => b.category_id === c.id);
 64              return (
 65                <div className="row" key={c.id}>
 66                  <span className="grow">{c.name}</span>
 67                  <input className="short" inputMode="decimal" placeholder={current ? paiseToInput(current.limit_paise) : "₹ per month"}
 68                         value={limits[c.id] ?? ""} onChange={(e) => setLimits({ ...limits, [c.id]: e.target.value })} />
 69                  <button className="secondary" onClick={() => save(c.id)}>{current ? "Change" : "Set"}</button>
 70                </div>
 71              );
 72            })}
 73          </section>
 74        )}
 75        {report.data && (
 76          <section className="card">
 77            <h2>Report for {report.data.month}</h2>
 78            <p><Money paise={report.data.total_paise} /> spent in {report.data.expense_count} expenses</p>
 79            <h3>By category</h3>
 80            <table>
 81              <tbody>
 82                {report.data.by_category.map((c) => (
 83                  <tr key={c.category_id}>
 84                    <td>{c.name}</td>
 85                    <td className="num"><Money paise={c.spent_paise} /></td>
 86                    <td className="num">{c.limit_paise !== null ? <>of <Money paise={c.limit_paise} /> ({c.percent}%)</> : "no budget"}</td>
 87                  </tr>
 88                ))}
 89              </tbody>
 90            </table>
 91            <h3>By person</h3>
 92            <table>
 93              <thead><tr><th>Person</th><th className="num">Paid</th><th className="num">Their share</th><th className="num">Difference</th></tr></thead>
 94              <tbody>
 95                {report.data.by_person.map((p) => (
 96                  <tr key={p.user_id}>
 97                    <td>{p.name}</td>
 98                    <td className="num"><Money paise={p.paid_paise} /></td>
 99                    <td className="num"><Money paise={p.share_paise} /></td>
100                    <td className="num"><Money paise={p.difference_paise} signed /></td>
101                  </tr>
102                ))}
103              </tbody>
104            </table>
105          </section>
106        )}
107      </>
108    );
109  }
```

**What each line does:**

- Line 1 — `useState`.
- Line 3 — `api`.
- Line 4 — `BudgetBar` (the progress bar), `ErrorBox` and `Money`.
- Line 5 — `useLoad`.
- Line 6 — `monthOf` (the `2027-01` part of a date) and `todayText`.
- Line 7 — `paiseToInput` and `rupeesToPaise`.
- Line 8 — `useWallet`.
- Line 10 — a comment: screen 8.
- Line 11 — the component.
- Line 12 — from the wallet context: the wallet, the categories, the live `version` and `owner`.
- Line 13 — `month`: the chosen month as text like `2027-01`, starting at the current month.
- Line 14 — loads the budgets of that month; it loads again when the wallet, the month or the live `version` changes.
- Line 15 — loads the monthly report, with the same three triggers.
- Line 16 — a comment: what the owner has typed into each category's limit box.
- Line 17 — `limits`: an object whose keys are category ids and whose values are the typed texts, e.g. `{ 2: "5000" }`.
- Line 18 — `error`, for the actions on this screen.
- Line 19 — `editable`: only the owner, and only while the wallet is not archived. This hides the set and remove controls; the backend refuses them for anyone else (`require_owner` and `ensure_open`).
- Line 21 — `save(categoryId)`, run by the Set / Change button of one category.
- Line 22 — the typed text of that category (or `""`) turned into paise.
- Line 23 — an invalid or non-positive amount stops with a message.
- Line 24 — clears the old error.
- Line 25 — `try {`.
- Line 26 — `api.setBudget` sends `PUT /wallets/{id}/budgets/{categoryId}` with `{ limit_paise }`. It is a PUT because it sets the limit whether or not one existed.
- Line 27 — on success the box for that category is emptied. The list is not reloaded here: the backend sends `budgets_changed`, the frame raises `version` and line 14 loads again.
- Lines 28–31 — on failure show the message; closes the function.
- Line 33 — `remove(categoryId)`, run by the Remove link.
- Lines 34–35 — `try`, then `api.removeBudget` sends `DELETE .../budgets/{categoryId}`.
- Lines 36–39 — on failure show the message; closes the function.
- Lines 41–42 — `return (` and a fragment.
- Line 43 — the month picker. `type="month"` makes the browser show a month chooser whose value is text like `2027-01`; changing it sets `month`, which reloads both lists.
- Line 44 — one error box for the two loads and the actions.
- Lines 45–46 — the first card, titled `Budgets`.
- Line 47 — if the month has no budgets: `No budgets yet.`
- Line 48 — one block per budget; `key` is the category id.
- Lines 49–50 — the block and its first line.
- Line 51 — the category's name, taking the free space (`grow`).
- Line 52 — `Money` for the spent amount, then `of`, `Money` for the limit and the percent used.
- Line 53 — the Remove link, only if editable.
- Line 54 — closes the line.
- Line 55 — `BudgetBar` fills to the percent (orange from 80, red from 100).
- Lines 56–58 — closes the block, the loop and the card.
- Line 59 — the "Set a monthly limit" card is drawn only if editable.
- Lines 60–61 — the card and its title.
- Line 62 — one row per category that is not hidden.
- Line 63 — `current`: this category's existing budget in the loaded list, if any.
- Lines 64–65 — `return (` and the row.
- Line 66 — the category's name.
- Lines 67–68 — the limit box. Its placeholder is the current limit as text (`5000.00`) or `₹ per month`. Its value is `limits[c.id] ?? ""` and each keystroke stores a copy of `limits` with that one key changed.
- Line 69 — the button reads `Change` when a budget exists and `Set` when not; both run `save` for this category.
- Lines 70–71 — closes the row and the `return`.
- Line 72 — closes the loop.
- Lines 73–74 — closes the card and the condition.
- Line 75 — the report card is drawn once the report has arrived.
- Lines 76–77 — the card, titled `Report for 2027-01`.
- Line 78 — the total spent and the number of expenses.
- Line 79 — the heading `By category`.
- Lines 80–81 — the table and its body.
- Line 82 — one row per category in the report.
- Line 83 — the row.
- Line 84 — the category's name.
- Line 85 — the spent amount.
- Line 86 — either `of <limit> (percent%)` when the category has a budget (`limit_paise` is not `null`), or `no budget`.
- Lines 87–90 — closes the row, the loop, the body and the table.
- Line 91 — the heading `By person`.
- Lines 92–94 — a table with a header (Person, Paid, Their share, Difference) and the body.
- Line 95 — one row per person.
- Line 96 — the row.
- Line 97 — the person's name.
- Line 98 — what they paid.
- Line 99 — their share of the month's expenses.
- Line 100 — `Money` with `signed`: paid minus share, green if positive and red if negative.
- Lines 101–105 — closes the row, the loop, the body, the table and the card.
- Lines 106–109 — closes the condition, the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 1](../../react/docs/02%20state%20and%20events.md#1-usestate) taught `useState`, [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) the dependency array that makes a change of month reload both lists. Doc 1 [section 10](01%20app%20overview.md#10-budgets-and-alerts) describes budgets and alerts and [section 16](01%20app%20overview.md#16-reports-and-search) the report. The routes are in [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes) and [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) (`/reports/monthly`), the rules in [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts). Doc 4 traces the Set button from the click to the SQL.

---

## 120. `frontend/src/pages/RecurringPage.tsx`: screen 9, recurring bills

### Simple version

Two components in one file. `RecurringPage` is the list; `BillForm` is the add or edit form. The page keeps one value, `editing`, that says which of three things is on screen: nothing (the form is closed), `"new"` (the add form) or a bill (the edit form). Because `BillForm` is a separate component, it has its **own** state, which is created when it appears and thrown away when it disappears.

### Real-life example

A standing-order list at a bank counter: each line says what is paid, how often and when next; the manager can amend a line, put it on hold, release it or cancel it for good.

### Real-world use case

Rent, subscriptions and EMIs are recurring bills. A list plus a "form that opens in place" is the common layout for managing such records, and the status buttons are a small state machine: active, paused, stopped.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { useState, type FormEvent } from "react";
  2  
  3  import { api } from "../api/endpoints";
  4  import type { RecurringBill, SplitType } from "../api/types";
  5  import { ErrorBox, Money } from "../components/Feedback";
  6  import { SplitEditor, rowsToShares, startRows, type SplitRow } from "../components/SplitEditor";
  7  import { useLoad } from "../hooks/useLoad";
  8  import { WEEKDAYS, formatDate, todayText } from "../lib/dates";
  9  import { paiseToInput, rupeesToPaise } from "../lib/money";
 10  import { useWallet } from "./WalletLayout";
 11  
 12  // screen 9: bills the app adds by itself, like rent (doc 1 section 12)
 13  export function RecurringPage() {
 14    const { wallet, version, owner } = useWallet();
 15    const bills = useLoad(() => api.recurring(wallet.id), [wallet.id, version]);
 16    // the bill being edited, "new" for the add form, or null when the form is closed
 17    const [editing, setEditing] = useState<RecurringBill | "new" | null>(null);
 18    const [error, setError] = useState<string | null>(null);
 19    const editable = owner && !wallet.archived;
 20  
 21    const setStatus = async (bill: RecurringBill, status: RecurringBill["status"]) => {
 22      if (status === "stopped" && !window.confirm(`Stop "${bill.description}" for good?`)) return;
 23      try {
 24        await api.setRecurringStatus(wallet.id, bill.id, status);
 25      } catch (err) {
 26        setError((err as Error).message);
 27      }
 28    };
 29  
 30    const schedule = (b: RecurringBill) => (b.frequency === "monthly" ? `Monthly on day ${b.day}` : `Weekly on ${WEEKDAYS[b.day]}`);
 31  
 32    return (
 33      <>
 34        <ErrorBox message={bills.error ?? error} />
 35        {editable && editing === null && <button onClick={() => setEditing("new")}>Add a recurring bill</button>}
 36        {editing !== null && <BillForm bill={editing === "new" ? null : editing} onDone={() => setEditing(null)} />}
 37        <table>
 38          <thead><tr><th>Bill</th><th>Schedule</th><th>Next due</th><th className="num">Amount</th><th>Status</th><th /></tr></thead>
 39          <tbody>
 40            {bills.data?.map((b) => (
 41              <tr key={b.id} className={b.status === "stopped" ? "deleted" : ""}>
 42                <td>{b.description} <span className="muted">({b.category_name}, paid by {b.paid_by_name})</span></td>
 43                <td>{schedule(b)}</td>
 44                <td>{b.status === "stopped" ? "-" : formatDate(b.next_due_date)}</td>
 45                <td className="num"><Money paise={b.amount_paise} /></td>
 46                <td>{b.status}</td>
 47                <td>
 48                  {editable && b.status !== "stopped" && (
 49                    <>
 50                      <button className="link" onClick={() => setEditing(b)}>Edit</button>
 51                      {b.status === "active"
 52                        ? <button className="link" onClick={() => setStatus(b, "paused")}>Pause</button>
 53                        : <button className="link" onClick={() => setStatus(b, "active")}>Resume</button>}
 54                      <button className="link" onClick={() => setStatus(b, "stopped")}>Stop</button>
 55                    </>
 56                  )}
 57                </td>
 58              </tr>
 59            ))}
 60          </tbody>
 61        </table>
 62        {bills.data?.length === 0 && <p className="muted">No recurring bills.</p>}
 63      </>
 64    );
 65  }
 66  
 67  // the add / edit form, a separate component with its own state (react doc 01 section 3)
 68  function BillForm({ bill, onDone }: { bill: RecurringBill | null; onDone: () => void }) {
 69    const { wallet, members, categories, me } = useWallet();
 70    const people = members.filter((m) => m.role !== "viewer");
 71    const [description, setDescription] = useState(bill?.description ?? "");
 72    const [amount, setAmount] = useState(bill ? paiseToInput(bill.amount_paise) : "");
 73    const [categoryId, setCategoryId] = useState(bill?.category_id ?? categories.find((c) => !c.hidden)?.id ?? 0);
 74    const [paidBy, setPaidBy] = useState(bill?.paid_by_id ?? me);
 75    const [frequency, setFrequency] = useState<"monthly" | "weekly">(bill?.frequency ?? "monthly");
 76    const [day, setDay] = useState(bill?.day ?? 1);
 77    const [startDate, setStartDate] = useState(todayText());
 78    const [splitType, setSplitType] = useState<SplitType>(bill?.split_type ?? "equal");
 79    const [rows, setRows] = useState<SplitRow[]>(() => startRows(people, bill?.split_type ?? "equal", bill?.shares));
 80    const [error, setError] = useState<string | null>(null);
 81  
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
 97  
 98    return (
 99      <form className="card" onSubmit={save}>
100        <h2>{bill ? "Edit recurring bill" : "New recurring bill"}</h2>
101        {bill && <p className="muted">Changes apply from the next due date; expenses already added stay as they are.</p>}
102        <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={100} required /></label>
103        <label>Amount (₹)<input inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} required /></label>
104        <label>Category
105          <select value={categoryId} onChange={(e) => setCategoryId(Number(e.target.value))}>
106            {categories.filter((c) => !c.hidden).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
107          </select>
108        </label>
109        <label>Paid by
110          <select value={paidBy} onChange={(e) => setPaidBy(Number(e.target.value))}>
111            {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
112          </select>
113        </label>
114        <div className="row">
115          <label>How often
116            <select value={frequency} onChange={(e) => { setFrequency(e.target.value as "monthly" | "weekly"); setDay(e.target.value === "monthly" ? 1 : 0); }}>
117              <option value="monthly">Monthly</option>
118              <option value="weekly">Weekly</option>
119            </select>
120          </label>
121          <label>{frequency === "monthly" ? "Day of the month" : "Day of the week"}
122            <select value={day} onChange={(e) => setDay(Number(e.target.value))}>
123              {frequency === "monthly"
124                ? Array.from({ length: 28 }, (_, i) => <option key={i + 1} value={i + 1}>{i + 1}</option>)
125                : WEEKDAYS.map((name, i) => <option key={i} value={i}>{name}</option>)}
126            </select>
127          </label>
128          {!bill && <label>Starting<input type="date" value={startDate} min={todayText()} onChange={(e) => setStartDate(e.target.value)} /></label>}
129        </div>
130        <SplitEditor rows={rows} splitType={splitType} amountPaise={rupeesToPaise(amount)} onRows={setRows}
131                     onSplitType={(type) => { setSplitType(type); setRows(rows.map((r) => ({ ...r, text: "" }))); }} />
132        <ErrorBox message={error} />
133        <div className="row">
134          <button>{bill ? "Save" : "Add bill"}</button>
135          <button type="button" className="secondary" onClick={onDone}>Cancel</button>
136        </div>
137      </form>
138    );
139  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`.
- Line 3 — `api`.
- Line 4 — the types `RecurringBill` and `SplitType`.
- Line 5 — `ErrorBox` and `Money`.
- Line 6 — the split editor with its helpers (`rowsToShares`, `startRows`) and the `SplitRow` type, the same ones the expense form uses.
- Line 7 — `useLoad`.
- Line 8 — `WEEKDAYS` (Monday first), `formatDate` and `todayText`.
- Line 9 — `paiseToInput` and `rupeesToPaise`.
- Line 10 — `useWallet`.
- Line 12 — a comment: screen 9.
- Line 13 — the page component.
- Line 14 — from the wallet context: the wallet, the live `version` and `owner`.
- Line 15 — loads the bills, again when `wallet.id` or `version` changes.
- Line 16 — a comment: which form is open.
- Line 17 — `editing` is a bill (editing it), the word `"new"` (adding) or `null` (closed). The `|` in a type means "one of these".
- Line 18 — `error`, for the Pause, Resume and Stop actions.
- Line 19 — `editable`: the owner of a wallet that is not archived.
- Line 21 — `setStatus(bill, status)`, the handler of Pause, Resume and Stop.
- Line 22 — stopping is for good, so it asks first with `window.confirm`; the question names the bill. On Cancel the function ends.
- Lines 23–24 — `try`, then `api.setRecurringStatus` sends `PATCH .../recurring/{id}/status` with `{ status }`. The list reloads by itself when the backend sends `recurring_changed`.
- Lines 25–28 — on failure show the message; closes the function.
- Line 30 — `schedule(b)`: text for the Schedule column, `Monthly on day 1` or `Weekly on Friday`. For a weekly bill `day` is a number from 0 (Monday) to 6 (Sunday) and `WEEKDAYS[b.day]` is the name.
- Lines 32–33 — `return (` and a fragment.
- Line 34 — the error box (a failed load, or a failed action).
- Line 35 — the Add a recurring bill button, only for the owner and only while no form is open; it sets `editing` to `"new"`.
- Line 36 — when a form is open, draw `BillForm`. `bill` is `null` for the add form; `onDone` closes the form by setting `editing` back to `null`.
- Lines 37–38 — the table and its header row.
- Line 39 — the body.
- Line 40 — one row per bill.
- Line 41 — stopped bills get the class `deleted` (struck out).
- Line 42 — the description, with `(category, paid by name)` in grey.
- Line 43 — the schedule text.
- Line 44 — the next due date, or `-` for a stopped bill.
- Line 45 — the amount.
- Line 46 — the status word.
- Line 47 — the cell for the buttons.
- Line 48 — buttons only for the owner, and not for a stopped bill (a stopped bill cannot be changed; the backend answers `A stopped bill can't be changed` with a 409).
- Lines 49–50 — a fragment, and the Edit link, which sets `editing` to this bill.
- Lines 51–53 — an active bill shows Pause, any other (paused) shows Resume.
- Line 54 — the Stop link.
- Lines 55–56 — closes the fragment and the condition.
- Lines 57–61 — closes the cell, the row, the loop, the body and the table.
- Line 62 — if there are no bills: `No recurring bills.`
- Lines 63–65 — closes the fragment, the return and the function.
- Line 67 — a comment: the add / edit form is a separate component with its own state.
- Line 68 — `BillForm`, taking `bill` (`null` when adding) and `onDone` (a function to call when finished). The type after the `:` spells out both.
- Line 69 — from the wallet context: the wallet, the members, the categories and `me`.
- Line 70 — `people`: the members who are not viewers.
- Line 71 — the description box's text, from the bill or empty.
- Line 72 — the amount as text: `paiseToInput` of the bill's amount, or empty.
- Line 73 — the category id: the bill's, or the first category that is not hidden.
- Line 74 — who pays: the bill's payer, or me.
- Line 75 — the frequency, `monthly` or `weekly`.
- Line 76 — the day: the bill's, or `1`.
- Line 77 — the starting date (only used when adding), today.
- Line 78 — the split type: the bill's or `equal`.
- Line 79 — the split rows, built once by `startRows` from the bill's saved shares.
- Line 80 — `error`, for this form.
- Line 82 — `save`, the submit handler.
- Line 83 — stops the browser's reload.
- Line 84 — the amount in paise or `null`.
- Line 85 — a missing or non-positive amount stops with a message.
- Line 86 — the split rows checked and turned into `shares`, or an error.
- Line 87 — no shares: stop with that error.
- Line 88 — `body`: the fields exactly as the backend's schema names them, including `frequency` and `day`.
- Line 89 — `try {`.
- Line 90 — when editing a bill, `api.editRecurring` sends `PUT .../recurring/{id}`.
- Line 91 — when adding, `api.addRecurring` sends `POST .../recurring` with the same body plus `start_date`.
- Line 92 — `onDone()` closes the form.
- Lines 93–96 — on failure show the message in the form; closes the function.
- Lines 98–99 — `return (` and the form; its `onSubmit` is `save`.
- Line 100 — the title, `Edit recurring bill` or `New recurring bill`.
- Line 101 — when editing, a grey note: `Changes apply from the next due date; expenses already added stay as they are.`
- Line 102 — the description box (at most 100 characters).
- Line 103 — the amount box.
- Lines 104–108 — the Category dropdown, without the hidden categories.
- Lines 109–113 — the Paid by dropdown.
- Line 114 — a row for the next fields.
- Lines 115–120 — the How often dropdown. When it changes, the day is reset to a value valid for the new kind: `1` for monthly, `0` (Monday) for weekly.
- Line 121 — the label of the day box depends on the frequency.
- Line 122 — the day dropdown.
- Lines 123–125 — for monthly, the days 1 to 28 (`Array.from({ length: 28 }, ...)` builds a list of 28 items; 28 so that the day exists in every month, as the backend's schema says); for weekly, one option per name in `WEEKDAYS`, whose value is its index.
- Lines 126–127 — closes the dropdown and the label.
- Line 128 — the Starting date box, only when adding; `min={todayText()}` blocks a past date (the backend refuses it too).
- Line 129 — closes the row.
- Lines 130–131 — the split editor; changing the split type clears the typed texts.
- Line 132 — the form's error box.
- Line 133 — a row for the buttons.
- Line 134 — the submit button: `Save` or `Add bill`.
- Line 135 — Cancel, which only calls `onDone`.
- Lines 136–139 — closes the row, the form, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 01 section 3](../../react/docs/01%20react%20and%20typescript%20basics.md#3-components-and-props) taught components and props (`BillForm` receives `bill` and `onDone`), [react doc 02 section 1](../../react/docs/02%20state%20and%20events.md#1-usestate) state and [react doc 02 section 4](../../react/docs/02%20state%20and%20events.md#4-passing-callbacks-down) passing a callback down. Doc 1 [section 12](01%20app%20overview.md#12-recurring-bills) is the screen. The rules are in [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job); the part that actually adds the expenses on the due date is [`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job). Doc 4 traces Add bill and Pause from the click to the SQL.

---
