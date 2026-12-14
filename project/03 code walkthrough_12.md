# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 12 of 14)

This is part 12 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the frontend, second part: shared components, hooks, helper functions and the first five screens**.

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
- **part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115** (this part)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `frontend/src/components/` do, in one line? → [the `frontend/src/components/` file list](#folder-frontendsrccomponents-3-files)
- What does `AppLayout.tsx` in `frontend/src/components/` do, line by line? → [section 103](#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen)
- What does `Feedback.tsx` in `frontend/src/components/` do, line by line? → [section 104](#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens)
- What does `SplitEditor.tsx` in `frontend/src/components/` do, line by line? → [section 105](#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms)
- What does each file in `frontend/src/hooks/` do, in one line? → [the `frontend/src/hooks/` file list](#folder-frontendsrchooks-2-files)
- What does `useLoad.ts` in `frontend/src/hooks/` do, line by line? → [section 106](#106-frontendsrchooksuseloadts-load-data-from-the-backend-with-loading-and-error-states)
- What does `useSocket.ts` in `frontend/src/hooks/` do, line by line? → [section 107](#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops)
- What does each file in `frontend/src/lib/` do, in one line? → [the `frontend/src/lib/` file list](#folder-frontendsrclib-3-files)
- What does `dates.ts` in `frontend/src/lib/` do, line by line? → [section 108](#108-frontendsrclibdatests-small-date-helpers)
- What does `money.ts` in `frontend/src/lib/` do, line by line? → [section 109](#109-frontendsrclibmoneyts-paise-to-text-and-text-back-to-paise)
- What does `roles.ts` in `frontend/src/lib/` do, line by line? → [section 110](#110-frontendsrclibrolests-two-questions-about-a-role)
- What does each file in `frontend/src/pages/` do, in one line? → [the `frontend/src/pages/` file list](#folder-frontendsrcpages-5-files)
- What does `LoginPage.tsx` in `frontend/src/pages/` do, line by line? → [section 111](#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page)
- What does `RegisterPage.tsx` in `frontend/src/pages/` do, line by line? → [section 112](#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page)
- What does `WalletsPage.tsx` in `frontend/src/pages/` do, line by line? → [section 113](#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form)
- What does `WalletLayout.tsx` in `frontend/src/pages/` do, line by line? → [section 114](#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs)
- What does `DashboardPage.tsx` in `frontend/src/pages/` do, line by line? → [section 115](#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard)

---

## Folder: `frontend/src/components/` (3 files)

Pieces shared by many screens: the top bar and frame, the small building blocks (error box, money, balance text, budget bar, pager) and the split editor.

**The files in this folder, in the order they are explained:**

- [`AppLayout.tsx`](#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen) — draws the top bar (home, notifications with the unread badge, profile, log out) and the page below it.
- [`Feedback.tsx`](#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens) — five tiny components: `ErrorBox`, `Money`, `BalanceText`, `BudgetBar` and `Pager`.
- [`SplitEditor.tsx`](#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms) — the radio buttons and per-person rows for equal, exact and percent splits, plus the two functions that turn rows into the data the backend wants.

## 103. `frontend/src/components/AppLayout.tsx`: the top bar and the frame around every logged-in screen

### Simple version

Every logged-in screen has the same top bar. Instead of copying it into 14 screens, this component draws the bar **once** and leaves a hole (`<Outlet />`) where the current screen appears. It also starts the live notification count for everything inside it.

### Real-life example

The frame of a picture gallery: the same wall, the same title strip and the same bell at the door in every room. Only the painting in the middle changes.

### Real-world use case

A shared frame keeps the navigation consistent and makes sure the bell is connected **once** for the whole logged-in app, not once per screen.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { Link, NavLink, Outlet } from "react-router-dom";
 2  
 3  import { BellProvider, useBell } from "../auth/BellContext";
 4  import { useAuth } from "../auth/AuthContext";
 5  
 6  // the top bar on every logged-in screen: home, the bell, profile and log out (doc 1 section 4)
 7  function TopBar() {
 8    const { user, logout } = useAuth();
 9    const { unread } = useBell();
10    return (
11      <header className="topbar">
12        {/* Link changes the page without reloading the browser (react doc 04 section 5) */}
13        <Link to="/" className="brand">Shared Wallet</Link>
14        <nav>
15          <NavLink to="/notifications" className="bell">
16            Notifications{unread > 0 && <span className="badge">{unread}</span>}
17          </NavLink>
18          <NavLink to="/profile">{user?.display_name}</NavLink>
19          <button className="link" onClick={logout}>Log out</button>
20        </nav>
21      </header>
22    );
23  }
24  
25  // the frame around every logged-in page; the page itself appears where <Outlet /> is (react doc 04 section 3)
26  export function AppLayout() {
27    return (
28      <BellProvider>
29        <TopBar />
30        <main className="page">
31          <Outlet />
32        </main>
33      </BellProvider>
34    );
35  }
```

**What each line does:**

- Line 1 — `Link` (a link that changes the page without reloading the browser), `NavLink` (a link that knows whether it is the current page) and `Outlet` (the hole for the child screen).
- Line 3 — the bell provider and the hook that reads it.
- Line 4 — `useAuth`, for the user's name and the `logout` function.
- Line 6 — a comment: the top bar on every logged-in screen.
- Line 7 — `TopBar`, a small component used only in this file (it is not exported).
- Line 8 — the logged-in `user` and the `logout` function.
- Line 9 — `unread`, the live notification count.
- Lines 10–11 — `return (` and `<header className="topbar">`: the styled bar.
- Line 12 — a comment: `Link` changes the page without reloading the browser.
- Line 13 — the brand name; it links to `/` (My wallets).
- Line 14 — the group of links.
- Line 15 — a `NavLink` to `/notifications`.
- Line 16 — the word `Notifications` and, **only when `unread > 0`**, a red badge with the number. `a && b` draws `b` only if `a` is true.
- Line 17 — closes the `NavLink`.
- Line 18 — a link to the profile page, whose text is the user's display name (`user?.display_name`; the `?.` is safe if `user` were `null`).
- Line 19 — the Log out button: `onClick={logout}` runs the function from the auth context. `className="link"` makes it look like a word, not a button.
- Lines 20–23 — closes the nav, the header, the return and the function.
- Line 25 — a comment: the frame around every logged-in page.
- Line 26 — the exported component `AppLayout`.
- Lines 27–28 — it starts with `<BellProvider>`: everything inside can read the unread count and open `/ws/me`.
- Line 29 — the top bar.
- Line 30 — `<main className="page">` is the centred content column.
- Line 31 — `<Outlet />`: the screen that matched the address appears here.
- Lines 32–35 — closing tags and the end of the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 04 section 3](../../react/docs/04%20routing.md#3-nested-routes-and-outlet) explained layouts with `Outlet`, [react doc 04 section 5](../../react/docs/04%20routing.md#5-link-and-usenavigate) `Link` and `NavLink`, and [react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) providers. `App.tsx` uses this as the frame inside the guard ([`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen)), and the unread number comes from [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar). Doc 1 [section 4](01%20app%20overview.md#4-the-screens) shows the bar as a person sees it.

---

## 104. `frontend/src/components/Feedback.tsx`: small building blocks used on many screens

### Simple version

A **component** is a function that returns what to draw. Some pieces of the screen appear in many places: a red error box, an amount in rupees, a progress bar, the Previous / Next buttons. Writing each one once, here, means every screen shows them the same way.

### Real-life example

Rubber stamps in an office. Each screen presses the same "red error" or "rupee amount" stamp instead of drawing it by hand.

### Real-world use case

Reusable components are what make a React app consistent and small. If the rule for colouring a debt changes, you change `Money` once.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { formatRupees } from "../lib/money";
 2  
 3  // tiny building blocks used on many screens (react doc 01 section 3: components and props)
 4  
 5  // a red box with an error message; draws nothing when there is no error (react doc 01 section 6)
 6  export function ErrorBox({ message }: { message: string | null | undefined }) {
 7    if (!message) return null;
 8    return <p className="error">{message}</p>;
 9  }
10  
11  // an amount coloured green when positive, red when negative
12  export function Money({ paise, signed = false }: { paise: number; signed?: boolean }) {
13    const tone = !signed || paise === 0 ? "" : paise > 0 ? "positive" : "negative";
14    return <span className={`money ${tone}`}>{(signed && paise > 0 ? "+" : "") + formatRupees(paise)}</span>;
15  }
16  
17  // "you are owed ₹X" / "you owe ₹X" / "you're even", the words doc 1 uses for a balance
18  export function BalanceText({ paise }: { paise: number }) {
19    if (paise === 0) return <span className="muted">you're even</span>;
20    return paise > 0 ? <span>you are owed <Money paise={paise} signed /></span> : <span>you owe <Money paise={-paise} /></span>;
21  }
22  
23  // a bar that fills to percent; orange from 80%, red from 100% (doc 1 section 10)
24  export function BudgetBar({ percent }: { percent: number }) {
25    const level = percent >= 100 ? "over" : percent >= 80 ? "warn" : "";
26    return (
27      <div className="bar">
28        <div className={`bar-fill ${level}`} style={{ width: `${Math.min(percent, 100)}%` }} />
29      </div>
30    );
31  }
32  
33  // page numbers under a long list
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

**What each line does:**

- Line 1 — `formatRupees`, which turns paise into text like `₹1,500.50`.
- Line 3 — a comment: tiny building blocks (components and props).
- Line 5 — a comment: a red box that draws nothing when there is no error.
- Line 6 — `ErrorBox` takes one **prop**, `message`, which may be text, `null` or `undefined`.
- Line 7 — if there is no message, `return null` draws nothing.
- Lines 8–9 — otherwise a paragraph with the class `error` (red on pink).
- Line 11 — a comment: an amount coloured green when positive, red when negative.
- Line 12 — `Money` takes `paise` (a number) and an optional `signed` (default `false`).
- Line 13 — `tone`: if the amount is not `signed`, or is 0, there is no colour (`""`); else `positive` or `negative`.
- Lines 14–15 — a `span` with the classes `money` and the tone. The text is a `+` when `signed` and positive, followed by `formatRupees(paise)`. A negative amount already starts with `-` from the formatter.
- Line 17 — a comment: the words doc 1 uses for a balance.
- Line 18 — `BalanceText` takes `paise`.
- Line 19 — if it is 0, a grey `you're even`.
- Lines 20–21 — otherwise, for a positive amount: `you are owed` and a **signed** `Money` (green, with a `+`); for a negative one: `you owe` and `Money` of the **opposite** number (`-paise`, which is positive), so it reads "you owe ₹100.00" and not "you owe -₹100.00".
- Line 23 — a comment: a bar that fills to a percent; orange from 80%, red from 100%.
- Line 24 — `BudgetBar` takes `percent`.
- Line 25 — `level` is `over` at 100 or more, `warn` at 80 or more, otherwise empty. These are the class names from the stylesheet (lines 84 and 85).
- Lines 26–27 — `return (` and the grey track `div.bar`.
- Line 28 — the fill `div`. Its `style` sets the width to `Math.min(percent, 100)` percent: 110% still fills the bar completely and does not overflow. `{{ width: ... }}` has double braces: the outer pair means "JavaScript here" and the inner pair is the style object.
- Lines 29–31 — closing tags and the end of the function.
- Line 33 — a comment: page numbers under a long list.
- Line 34 — `Pager` takes the current `page`, the `total` number of items, the `pageSize` and a function `onPage` to call with the new page number.
- Line 35 — the number of pages: `Math.ceil(total / pageSize)`, but at least 1, so an empty list says "Page 1 of 1".
- Lines 36–37 — `return (` and the `div.pager`.
- Line 38 — the Previous button; `disabled` when `page <= 1`; clicking calls `onPage(page - 1)`.
- Line 39 — the text, for example `Page 1 of 2 (25 in all)`.
- Line 40 — the Next button; `disabled` on the last page.
- Lines 41–43 — closing tags and the end of the function.

**Who uses this file:** [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), [`frontend/src/pages/RegisterPage.tsx`](03%20code%20walkthrough_12.md#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form).

### Connecting back

[react doc 01 section 3](../../react/docs/01%20react%20and%20typescript%20basics.md#3-components-and-props) taught components and props, [react doc 01 section 6](../../react/docs/01%20react%20and%20typescript%20basics.md#6-conditional-rendering) conditional rendering. The look comes from classes in [`frontend/src/styles.css`](03%20code%20walkthrough_11.md#96-frontendsrcstylescss-the-one-stylesheet-for-the-whole-app). The rupee text comes from [`frontend/src/lib/money.ts`](03%20code%20walkthrough_12.md#109-frontendsrclibmoneyts-paise-to-text-and-text-back-to-paise). Doc 1 [section 10](01%20app%20overview.md#10-budgets-and-alerts) defines the 80% and 100% colours.

---

## 105. `frontend/src/components/SplitEditor.tsx`: the "who shares this expense, and how" part of the forms

### Simple version

When you add an expense, you choose **how** to split it (equally, by exact amounts, or by percentages) and **between whom**. This component draws that part of the form. The form owns the data; this component only shows it and reports each change upward. Two helper functions convert between what a person types (`"33.33"`) and what the backend wants (`3333` basis points).

### Real-life example

The bill-splitting sheet at a restaurant table: a tick-box next to each name, and a box for how much each person puts in, with a running total at the bottom ("so far ₹800 of ₹900").

### Real-world use case

This is the most intricate form in the app, and it is used twice: for expenses and for recurring bills. Writing it as one component means both forms split money the same way, and the same error messages appear.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import type { Member, ShareIn, SplitType } from "../api/types";
 2  import { basisPointsToInput, formatRupees, paiseToInput, percentToBasisPoints, rupeesToPaise } from "../lib/money";
 3  
 4  // one row per person while editing a split: ticked or not, and the text typed for exact or percent
 5  export interface SplitRow {
 6    user_id: number;
 7    name: string;
 8    included: boolean;
 9    text: string;
10  }
11  
12  // builds the starting rows: everyone ticked for a new expense, or the saved split when editing
13  export function startRows(people: Member[], splitType: SplitType, saved?: ShareIn[]): SplitRow[] {
14    return people.map((p) => {
15      const share = saved?.find((s) => s.user_id === p.user_id);
16      const text = !share || splitType === "equal" ? "" : splitType === "exact" ? paiseToInput(share.value) : basisPointsToInput(share.value);
17      return { user_id: p.user_id, name: p.display_name, included: saved ? share !== undefined : true, text };
18    });
19  }
20  
21  // the rows -> what the api wants, or an error message to show before sending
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
37  
38  interface Props {
39    rows: SplitRow[];
40    splitType: SplitType;
41    amountPaise: number | null;
42    disabled?: boolean;
43    onRows: (rows: SplitRow[]) => void;
44    onSplitType: (splitType: SplitType) => void;
45  }
46  
47  // the "how to split, and between whom" part of the expense and recurring-bill forms (doc 1 section 8)
48  export function SplitEditor({ rows, splitType, amountPaise, disabled, onRows, onSplitType }: Props) {
49    // the parent owns the rows; this component only reports changes upward (react doc 02 section 4)
50    const update = (userId: number, change: Partial<SplitRow>) =>
51      onRows(rows.map((r) => (r.user_id === userId ? { ...r, ...change } : r)));
52  
53    // a running total worked out during render, never stored in state (react doc 02 section 5)
54    const chosen = rows.filter((r) => r.included);
55    const typed = chosen.reduce((sum, r) => sum + ((splitType === "exact" ? rupeesToPaise(r.text) : percentToBasisPoints(r.text)) ?? 0), 0);
56    const hint =
57      splitType === "equal"
58        ? amountPaise && chosen.length ? `About ${formatRupees(Math.floor(amountPaise / chosen.length))} each` : ""
59        : splitType === "exact"
60          ? `Adds up to ${formatRupees(typed)}${amountPaise ? ` of ${formatRupees(amountPaise)}` : ""}`
61          : `Adds up to ${basisPointsToInput(typed)}% of 100%`;
62  
63    return (
64      <fieldset className="split" disabled={disabled}>
65        <legend>Split</legend>
66        <div className="row">
67          {(["equal", "exact", "percent"] as SplitType[]).map((type) => (
68            <label key={type} className="inline">
69              <input type="radio" name="split" checked={splitType === type} onChange={() => onSplitType(type)} />
70              {type === "equal" ? "Equally" : type === "exact" ? "Exact amounts" : "Percentages"}
71            </label>
72          ))}
73        </div>
74        {/* one line per person; key tells react which line is which between renders (react doc 01 section 5) */}
75        {rows.map((row) => (
76          <div className="row" key={row.user_id}>
77            <label className="inline grow">
78              <input type="checkbox" checked={row.included} onChange={(e) => update(row.user_id, { included: e.target.checked })} />
79              {row.name}
80            </label>
81            {splitType !== "equal" && row.included && (
82              <input className="short" inputMode="decimal" placeholder={splitType === "exact" ? "₹" : "%"} value={row.text}
83                     onChange={(e) => update(row.user_id, { text: e.target.value })} />
84            )}
85          </div>
86        ))}
87        <p className="muted">{hint}</p>
88      </fieldset>
89    );
90  }
```

**What each line does:**

- Line 1 — the types `Member`, `ShareIn` and `SplitType`.
- Line 2 — the money helpers: `basisPointsToInput`, `formatRupees`, `paiseToInput`, `percentToBasisPoints` and `rupeesToPaise`.
- Line 4 — a comment: one row per person while editing a split.
- Lines 5–10 — `SplitRow`: the person's id and name, whether they are `included` (ticked) and `text`, the text typed in the amount or percentage box. The text is kept as **text** while typing, because `"33."` is not yet a number.
- Line 12 — a comment: builds the starting rows: everyone ticked for a new expense, or the saved split when editing.
- Line 13 — `startRows(people, splitType, saved?)`, returning a list of `SplitRow`.
- Line 14 — `people.map(...)`: one row for each person in the wallet.
- Line 15 — `share`: the saved share of this person, if there is one (`undefined` when adding a new expense).
- Line 16 — the starting text: empty if there is no saved share or the split is equal; for `exact` the saved paise as text (`paiseToInput`); otherwise the saved basis points as a percentage (`basisPointsToInput`).
- Line 17 — the row: the id, the display name, `included` (when editing: only if the person had a saved share; when adding: everyone) and the text.
- Lines 18–19 — closes the `map` and the function.
- Line 21 — a comment: the rows turn into what the API wants, or an error message to show **before** sending.
- Line 22 — `rowsToShares(rows, splitType)` returns an object with either `shares` or `error`.
- Line 23 — `chosen`: only the ticked rows.
- Line 24 — if no one is ticked, return the error `Split between at least one person`.
- Line 25 — `shares` starts as an empty list.
- Line 26 — a loop over each chosen row.
- Lines 27–30 — for an equal split, add `{ user_id, value: 0 }` and `continue` to the next person: the backend ignores the value.
- Line 31 — otherwise turn the typed text into a number: `rupeesToPaise` for exact, `percentToBasisPoints` for percent. The result is `null` if the text is not a valid amount.
- Line 32 — if it is `null` or zero or less, stop with the message `Enter a positive amount for <name>` or `Enter a percentage for <name>`.
- Line 33 — otherwise add the share.
- Lines 34–36 — closes the loop, returns `{ shares }` and ends the function.
- Lines 38–45 — `Props`: what the component receives: the rows, the split type, the amount of the whole expense (or `null` if not typed yet), an optional `disabled` and two callbacks: `onRows` (the rows changed) and `onSplitType` (a radio button was clicked).
- Line 47 — a comment: the split part of the expense and recurring-bill forms.
- Line 48 — the `SplitEditor` component; the parameters in braces are its props.
- Line 49 — a comment: the parent owns the rows and this component only reports changes upward.
- Lines 50–51 — `update(userId, change)`: it builds a **new** list in which the row with that id is replaced by a copy with the change applied (`{ ...r, ...change }`), and passes it to `onRows`. React state is never changed in place.
- Line 53 — a comment: the running total is worked out during render, never stored in state.
- Line 54 — `chosen`, the ticked rows.
- Line 55 — `typed`: the sum of the typed amounts (paise for exact, basis points for percent). A box that is empty or invalid counts as 0 (`?? 0`).
- Lines 56–61 — `hint`, the grey line at the bottom: for an equal split `About ₹X each` (the amount divided by the people, rounded down); for exact `Adds up to ₹X of ₹Y`; for percent `Adds up to N% of 100%`.
- Lines 63–65 — `return (`, the `fieldset` with the class `split` (disabled when `disabled` is true) and its `legend`, `Split`.
- Lines 66–73 — a row with three radio buttons, made by looping over `["equal", "exact", "percent"]`. Each is a controlled radio: `checked` is true for the current type, and clicking calls `onSplitType`. The label shows `Equally`, `Exact amounts` or `Percentages`. `key={type}` helps React tell the items apart.
- Line 74 — a comment: one line per person; `key` tells React which line is which between renders.
- Lines 75–76 — a loop over the rows, one `div.row` per person (`key={row.user_id}`).
- Lines 77–80 — the tick box and the name: `checked` is the row's `included`, and changing it calls `update` with the new value of `included`.
- Lines 81–84 — **only** when the split is not equal and the person is ticked, a small box for the amount or percentage (the placeholder is `₹` or `%`; `inputMode="decimal"` shows a number keypad on a phone). Its value is the row's `text`, and typing calls `update` with the new `text`.
- Lines 85–86 — closes the row and the loop.
- Line 87 — the hint line.
- Lines 88–90 — closes the `fieldset`, the return and the function.

**Who uses this file:** [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills).

### Connecting back

[react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) taught controlled inputs, [react doc 02 section 4](../../react/docs/02%20state%20and%20events.md#4-passing-callbacks-down) passing callbacks down and [react doc 02 section 5](../../react/docs/02%20state%20and%20events.md#5-values-worked-out-during-render) values worked out during render. The rules the backend applies to these shares are in [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) and tested in [`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up). Doc 1 [section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) is the screen.

---

## Folder: `frontend/src/hooks/` (2 files)

Two custom hooks: one loads data from the backend, one listens on a websocket.

**The files in this folder, in the order they are explained:**

- [`useLoad.ts`](#106-frontendsrchooksuseloadts-load-data-from-the-backend-with-loading-and-error-states) — a custom hook: `useLoad(loadFunction, deps)` returns `data`, `error`, `loading`, `reload` and `setData`.
- [`useSocket.ts`](#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops) — a custom hook: `useSocket(path, onMessage)` opens a websocket with the token, calls `onMessage` for each message and reconnects after 2 seconds if it drops.

## 106. `frontend/src/hooks/useLoad.ts`: load data from the backend, with loading and error states

### Simple version

Almost every screen does the same thing when it opens: ask the backend for data, show "Loading…", then show the data or an error. This hook does that **once**. A screen writes one line (`useLoad(() => api.dashboard(1), [1])`) and gets back everything it needs. It loads again when something in the list `deps` changes.

### Real-life example

A waiter who takes your order, tells you "coming", and later returns with the dish or an apology. And if you change your order while the kitchen is cooking, the waiter ignores the dish for the old order.

### Real-world use case

Without this hook, every screen would repeat 15 lines of loading code, and many would forget the tricky case: an old answer arriving **after** a newer one and overwriting it. `stale` below solves it for all screens in one place.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useEffect, useState } from "react";
 2  
 3  // loads data when a page opens, and again whenever one of deps changes (react doc 05 section 4: a custom hook)
 4  export function useLoad<T>(load: () => Promise<T>, deps: unknown[]) {
 5    // three pieces of state: the data, an error message, and whether we're waiting (react doc 03 section 5)
 6    const [data, setData] = useState<T | null>(null);
 7    const [error, setError] = useState<string | null>(null);
 8    const [loading, setLoading] = useState(true);
 9    // bumping this number re-runs the effect, which is how reload() works
10    const [attempt, setAttempt] = useState(0);
11  
12    // runs after render, and again when deps change (react doc 03 sections 1 and 2)
13    useEffect(() => {
14      let stale = false;
15      setLoading(true);
16      load()
17        .then((result) => {
18          if (!stale) {
19            setData(result);
20            setError(null);
21          }
22        })
23        .catch((err: Error) => {
24          if (!stale) setError(err.message);
25        })
26        .finally(() => {
27          if (!stale) setLoading(false);
28        });
29      // cleanup: if deps change before the answer arrives, ignore the old answer (react doc 03 section 3)
30      return () => {
31        stale = true;
32      };
33      // deps come from the page that calls this hook: when any of them changes, the data loads again
34    }, [...deps, attempt]);
35  
36    return { data, error, loading, reload: () => setAttempt((n) => n + 1), setData };
37  }
```

**What each line does:**

- Line 1 — `useEffect` and `useState` from React.
- Line 3 — a comment: loads when a page opens and again when one of `deps` changes.
- Line 4 — the hook is a **generic** function: `T` is the type of the data. `load` is a function that returns a promise of `T` (for example `() => api.balances(1)`), and `deps` is a list of values.
- Line 5 — a comment: three pieces of state.
- Line 6 — `data`, `null` until the answer arrives.
- Line 7 — `error`, a message or `null`.
- Line 8 — `loading`, `true` from the start.
- Lines 9–10 — `attempt`, a counter. Changing it re-runs the effect, which is how `reload()` works.
- Line 12 — a comment: the effect runs after the screen is drawn and again when `deps` change.
- Line 13 — `useEffect(() => {` starts the effect.
- Line 14 — `let stale = false`: a flag that says "this request has been replaced".
- Line 15 — show the loading state.
- Line 16 — `load()` starts the request, which returns a promise.
- Lines 17–22 — `.then`: when the answer arrives, **if it is not stale**, store the data and clear any old error.
- Lines 23–25 — `.catch`: on failure, **if not stale**, store the error's message (an `ApiError` has the friendly text).
- Lines 26–28 — `.finally`: either way, if not stale, stop loading.
- Line 29 — a comment: the cleanup.
- Lines 30–32 — the function the effect returns runs **before the next run** of the effect, and when the component disappears. It sets `stale = true`, so an answer to the old request is ignored.
- Lines 33–34 — `[...deps, attempt]`: the effect depends on the caller's list **and** on `attempt`. This is why `load` itself is not in the list: it is a new function on every render, and the caller decides what matters.
- Line 36 — the hook returns: `data`, `error`, `loading`, `reload` (bumps `attempt`) and `setData`, which lets a screen change the loaded data by hand.
- Line 37 — closes the function.

**Who uses this file:** [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form).

### Connecting back

[react doc 03 section 1](../../react/docs/03%20effects%20and%20loading%20data.md#1-useeffect), [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) and [react doc 03 section 3](../../react/docs/03%20effects%20and%20loading%20data.md#3-cleanup) taught the effect, its dependency list and the clean-up; [react doc 03 section 5](../../react/docs/03%20effects%20and%20loading%20data.md#5-loading-and-error-states) the loading and error states; [react doc 05 section 4](../../react/docs/05%20context%20and%20custom%20hooks.md#4-custom-hooks) custom hooks. Every screen in parts 12 to 14 calls this hook.

---

## 107. `frontend/src/hooks/useSocket.ts`: listen on a websocket and reconnect when it drops

### Simple version

A **websocket** is a phone line that stays open, so the backend can push a message the moment something happens. This hook opens that line for a screen, passes each message to the screen's function, and **redials** if the line drops. It also tidies up when the screen goes away.

### Real-life example

A walkie-talkie left switched on. If the signal is lost, it tries again every couple of seconds, and when it comes back it tells you "reconnected: you may have missed something".

### Real-world use case

Real connections drop: a laptop sleeps, the Wi-Fi blinks. Handling that once, here, means every live screen recovers by itself.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useEffect, useRef } from "react";
 2  
 3  import { WS_URL, getToken } from "../api/client";
 4  import type { LiveMessage } from "../api/types";
 5  
 6  // opens a websocket to path, calls onMessage for every message, and reconnects after a drop (react doc 06 section 5)
 7  export function useSocket(path: string | null, onMessage: (message: LiveMessage) => void) {
 8    // a ref keeps the newest onMessage without reopening the socket on every render (react doc 05 section 5)
 9    const handler = useRef(onMessage);
10    handler.current = onMessage;
11  
12    useEffect(() => {
13      if (path === null) return;
14      let socket: WebSocket | null = null;
15      let retry: number | undefined;
16      let closedByUs = false;
17      let firstConnect = true;
18  
19      const connect = () => {
20        // browsers can't add an Authorization header to a websocket, so the token goes in the url (doc 1 section 11)
21        socket = new WebSocket(`${WS_URL}${path}?token=${getToken() ?? ""}`);
22        socket.onopen = () => {
23          // after a reconnect, things may have changed while we were away, so pages reload
24          if (!firstConnect) handler.current({ type: "reconnected" });
25          firstConnect = false;
26        };
27        socket.onmessage = (event) => handler.current(JSON.parse(event.data) as LiveMessage);
28        socket.onclose = () => {
29          if (!closedByUs) retry = window.setTimeout(connect, 2000);
30        };
31      };
32      connect();
33  
34      // cleanup when the page closes or path changes: stop retrying and close (react doc 03 section 3)
35      return () => {
36        closedByUs = true;
37        window.clearTimeout(retry);
38        // in development react runs every effect twice on purpose; a socket still connecting is closed once it opens
39        if (socket?.readyState === WebSocket.CONNECTING) socket.onopen = () => socket?.close();
40        else socket?.close();
41      };
42    }, [path]);
43  }
```

**What each line does:**

- Line 1 — `useEffect` and `useRef`.
- Line 3 — the websocket address and the token getter from `client.ts`.
- Line 4 — the `LiveMessage` type.
- Line 6 — a comment: opens a websocket to `path`, calls `onMessage` for every message and reconnects after a drop.
- Line 7 — the hook: `path` may be `null`, which means "do not connect yet".
- Line 8 — a comment: a ref keeps the newest `onMessage` without reopening the socket on every render.
- Line 9 — `useRef(onMessage)`: a **ref** is a box that survives renders and can change without causing a redraw.
- Line 10 — on every render, put the newest function in the box. The effect below calls `handler.current`, so it always uses the latest function while the socket stays open.
- Line 12 — the effect, which opens the connection.
- Line 13 — no path means no socket: stop here.
- Lines 14–17 — four local variables: the `socket`, the `retry` timer, `closedByUs` (so we do not redial after our own close) and `firstConnect`.
- Line 19 — `connect`, a function that opens one connection.
- Line 20 — a comment: browsers cannot add an `Authorization` header to a websocket, so the token goes in the URL.
- Line 21 — `new WebSocket(...)` with the address `ws://localhost:8000/ws/wallets/1?token=<token>`.
- Lines 22–26 — `onopen`: when the line opens, if this is **not** the first connection, tell the screen with a made-up message `{ type: "reconnected" }`, so it reloads what it may have missed. Then `firstConnect = false`.
- Line 27 — `onmessage`: parse the JSON text and hand it to the newest `onMessage`.
- Lines 28–30 — `onclose`: if **we** did not close it, wait 2 seconds (`2000` milliseconds) and call `connect` again.
- Line 31 — closes `connect`.
- Line 32 — starts the first connection.
- Line 34 — a comment: the clean-up when the screen closes or `path` changes.
- Lines 35–36 — the effect returns a function; it first sets `closedByUs = true`.
- Line 37 — it cancels a pending reconnection timer.
- Line 38 — a comment: in development React runs every effect twice on purpose; a socket still connecting is closed as soon as it opens.
- Lines 39–40 — if the socket is still connecting, close it once it opens; otherwise close it now.
- Lines 41–42 — closes the cleanup; `[path]` makes the effect run again only when the path changes.
- Line 43 — closes the function.

**Who uses this file:** [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs).

### Connecting back

[react doc 06 section 5](../../react/docs/06%20talking%20to%20the%20backend.md#5-websockets-in-the-browser) explained websockets in the browser, [react doc 03 section 3](../../react/docs/03%20effects%20and%20loading%20data.md#3-cleanup) the clean-up and [react doc 05 section 5](../../react/docs/05%20context%20and%20custom%20hooks.md#5-useref-and-usecallback) `useRef`. The backend side is [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) and [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), and the messages are tested in [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets). Doc 2 [section 5](02%20architecture.md#5-live-updates-commit-first-then-tell-people) explains the design.

---

## Folder: `frontend/src/lib/` (3 files)

Small plain functions with no screen in them: dates, money and roles.

**The files in this folder, in the order they are explained:**

- [`dates.ts`](#108-frontendsrclibdatests-small-date-helpers) — today's date as text, the month of a date, and two readable date formats.
- [`money.ts`](#109-frontendsrclibmoneyts-paise-to-text-and-text-back-to-paise) — formats paise as rupees with Indian grouping, and reads typed amounts back into whole paise without floating-point errors.
- [`roles.ts`](#110-frontendsrclibrolests-two-questions-about-a-role) — `isOwner` and `canHandleMoney`, used to hide buttons a person's role cannot use.

## 108. `frontend/src/lib/dates.ts`: small date helpers

### Simple version

Dates travel between the frontend and the backend as **text** like `2027-01-15`. These helpers make "today" in the right time zone, cut a month out of a date and show dates the way people read them (`15 Jan 2027`).

### Real-life example

A calendar and a clock on the wall: one gives the date, the other the time, and both are set to your own city.

### Real-world use case

Dates are a classic bug source. The most important line here is `todayText`: using the plain UTC date would show **tomorrow's** date for someone in India in the early morning, or yesterday's in the US in the evening.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  // small date helpers; dates travel as "YYYY-MM-DD" text, like the backend's date fields
 2  
 3  // today as "2027-01-15" in the browser's own time zone
 4  export function todayText(): string {
 5    const now = new Date();
 6    return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
 7  }
 8  
 9  // "2027-01" for the month of a "YYYY-MM-DD" text
10  export const monthOf = (day: string) => day.slice(0, 7);
11  
12  // "2027-01-15T10:30:00Z" -> "15 Jan 2027, 4:00 pm" in the browser's time zone
13  export function formatDateTime(iso: string): string {
14    return new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" });
15  }
16  
17  // "2027-01-15" -> "15 Jan 2027"
18  export function formatDate(day: string): string {
19    return new Date(day + "T00:00:00").toLocaleDateString("en-IN", { dateStyle: "medium" });
20  }
21  
22  export const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
```

**What each line does:**

- Line 1 — a comment: dates travel as `YYYY-MM-DD` text, like the backend's date fields.
- Line 3 — a comment: today in the browser's own time zone.
- Lines 4–5 — `todayText`, which starts with `now`, the current moment.
- Lines 6–7 — the browser's time-zone offset is subtracted so that the date that `toISOString()` prints is the **local** date, and `.slice(0, 10)` keeps the first 10 characters, `YYYY-MM-DD`. For example, at 22:30 UTC on 15 January 2027 it returns `2027-01-16` in India (it is already the 16th there), while the plain UTC date would say `2027-01-15`.
- Line 9 — a comment: `2027-01` for the month of a date.
- Line 10 — `monthOf`: the first 7 characters. `monthOf("2027-01-15")` is `2027-01`.
- Line 12 — a comment: an exact moment, shown in the browser's time zone.
- Lines 13–15 — `formatDateTime`: `new Date(iso).toLocaleString("en-IN", ...)` with a medium date and a short time. `2027-01-15T10:30:00Z` shows as `15 Jan 2027, 4:00 pm` in India.
- Line 17 — a comment: a plain date.
- Lines 18–20 — `formatDate`: it adds `T00:00:00` to the date, so the browser reads it as **local** midnight. A bare `2027-01-15` is read as UTC midnight, which can show the previous day west of Greenwich. `formatDate("2027-01-15")` is `15 Jan 2027`.
- Line 22 — `WEEKDAYS`, Monday first, so the index matches the backend's weekday numbers (0 is Monday, 4 is Friday): `WEEKDAYS[4]` is `Friday`. The recurring screen uses it.

**Who uses this file:** [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills).

### Connecting back

The backend stores dates as plain dates, and the server decides "today" for its own rules in `get_today` ([`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller); the tests pin it to 15 January 2027). Screens use these helpers in parts 12 to 14.

---

## 109. `frontend/src/lib/money.ts`: paise to text and text back to paise

### Simple version

The backend counts money in whole **paise** (₹1 = 100 paise), so there are no decimals to go wrong. The screen shows rupees with commas, and takes rupees from text boxes. These functions convert in both directions. The tricky part is reading `"900.50"` into `90050` **exactly**.

### Real-life example

A cashier who counts coins, not notes with fractions. When you say "nine hundred and fifty paise" she never makes a mistake, but "9.5 rupees times 100" in a calculator can come out as 949.9999.

### Real-world use case

Every money app has this file. Floating-point numbers cannot store 0.1 exactly, so `1.15 * 100` is not 115 in JavaScript; if the app did that, an amount would be off by a paisa.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  // money arrives from the backend as whole paise; these turn it into text and back
 2  
 3  const rupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });
 4  
 5  // 10000000 -> "₹1,00,000.00", with indian grouping like the backend's messages
 6  export function formatRupees(paise: number): string {
 7    return rupees.format(paise / 100);
 8  }
 9  
10  // "900.50" -> 90050; null when the text isn't a positive amount with at most 2 decimals
11  export function rupeesToPaise(text: string): number | null {
12    const clean = text.trim().replace(/,/g, "");
13    if (!/^\d+(\.\d{1,2})?$/.test(clean)) return null;
14    const [whole, fraction = ""] = clean.split(".");
15    // string maths, not 900.5 * 100, which can give 90049.99999 (doc 1 section 8)
16    return Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
17  }
18  
19  // 90050 -> "900.50", for putting an amount back into a text box
20  export function paiseToInput(paise: number): string {
21    return (paise / 100).toFixed(2);
22  }
23  
24  // basis points <-> the percent typed in a box: 3333 <-> "33.33"
25  // the same maths as rupees to paise: 33.33% is 3333 basis points, like ₹33.33 is 3333 paise
26  export const percentToBasisPoints = rupeesToPaise;
27  
28  export function basisPointsToInput(points: number): string {
29    return (points / 100).toFixed(2).replace(/\.00$/, "");
30  }
```

**What each line does:**

- Line 1 — a comment: money arrives as whole paise and these convert it to text and back.
- Line 3 — `rupees`, one formatter made once: `Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" })` knows the rupee sign and the Indian grouping.
- Line 5 — a comment: `10000000` becomes `₹1,00,000.00`.
- Lines 6–8 — `formatRupees(paise)`: divide by 100 and format. Real results: `10000000` gives `₹1,00,000.00`, `3334` gives `₹33.34`, `150050` gives `₹1,500.50`, `0` gives `₹0.00` and `-14000` gives `-₹140.00`.
- Line 10 — a comment: `"900.50"` becomes `90050`, or `null` when the text is not a positive amount with at most 2 decimals.
- Line 11 — `rupeesToPaise(text)`.
- Line 12 — `clean`: spaces removed at both ends and commas removed, so `"1,500.50"` works.
- Line 13 — the regular expression `^\d+(\.\d{1,2})?$` allows only digits, optionally followed by a dot and 1 or 2 digits. Anything else returns `null`. Real results: `"900.50"` gives `90050`, `"1,500.50"` gives `150050`, `"900.5"` gives `90050`, `" 60 "` gives `6000`, `"0.1"` gives `10`, `"0"` gives `0`, and `"900.505"`, `".5"`, `"-5"`, `"12.345"` and `"abc"` all give `null`.
- Line 14 — it splits the text at the dot into `whole` and `fraction` (an empty text if there is no dot).
- Line 15 — a comment: string maths, not `900.5 * 100`, which can go wrong.
- Line 16 — `whole * 100` plus the fraction padded to two digits (`"5"` becomes `"50"`), as whole numbers. No decimal multiplication happens. For comparison, JavaScript really gives `1.15 * 100 = 114.99999999999999` and `4.35 * 100 = 434.99999999999994`.
- Line 17 — closes the function.
- Line 19 — a comment: `90050` becomes `"900.50"`, for putting an amount back into a text box.
- Lines 20–22 — `paiseToInput`: divide by 100 and `toFixed(2)`. `90050` gives `"900.50"` and `5` gives `"0.05"`.
- Lines 24–25 — a comment: basis points and percentages use the same maths as paise and rupees: 33.33% is 3333 basis points, like ₹33.33 is 3333 paise.
- Line 26 — `percentToBasisPoints` is **the same function** as `rupeesToPaise`: `"33.33"` gives `3333`, `"20"` gives `2000`, `"40.5"` gives `4050`.
- Lines 28–30 — `basisPointsToInput`: divide by 100, show two decimals and remove a trailing `.00`. Real results: `3333` gives `"33.33"`, `2000` gives `"20"`, `4050` gives `"40.50"`, `0` gives `"0"` and `10000` gives `"100"`.

**Who uses this file:** [`frontend/src/components/Feedback.tsx`](03%20code%20walkthrough_12.md#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens), [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills).

### Connecting back

Doc 1 [section 8](01%20app%20overview.md#8-adding-an-expense-and-splitting-it) explains the rounding rule and why money is whole paise; the same rules are in [`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown). The checks on typed amounts are used by [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms) and the expense form.

---

## 110. `frontend/src/lib/roles.ts`: two questions about a role

### Simple version

A person's role (owner, member or viewer) decides which buttons they should see. These two tiny functions answer the two questions the screens ask: "is this person the owner?" and "can this person pay, owe and add expenses?".

### Real-life example

A badge colour at a conference: the screen checks the colour to decide which doors to show you.

### Real-world use case

Hiding a button is only a courtesy. The comment says the important thing: the **backend still checks every request**, so a viewer who sends the request by hand still gets 403 (proved by `test_viewer_gets_403_and_cant_be_in_a_split`).

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  import type { Role } from "../api/types";
2  
3  // the frontend hides buttons by role; the backend still checks every request (doc 1 section 3)
4  
5  export const isOwner = (role: Role) => role === "owner";
6  
7  // owners and members can pay, owe and add expenses; viewers only look
8  export const canHandleMoney = (role: Role) => role === "owner" || role === "member";
```

**What each line does:**

- Line 1 — the `Role` type.
- Line 3 — a comment: the frontend hides buttons by role; the backend still checks every request.
- Line 5 — `isOwner(role)` is true only for `"owner"`.
- Line 7 — a comment: owners and members can pay, owe and add expenses; viewers only look.
- Line 8 — `canHandleMoney(role)` is true for `"owner"` or `"member"`.

**Who uses this file:** [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs).

### Connecting back

Doc 1 [section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) defines the roles. The server-side rules are in [`backend/app/domain/roles.py`](03%20code%20walkthrough_2.md#14-backendappdomainrolespy-the-three-roles), and the test is in [`backend/tests/test_wallets.py`](03%20code%20walkthrough_10.md#82-backendteststest_walletspy-tests-for-wallets-invites-roles-archiving-and-categories).

---

## Folder: `frontend/src/pages/` (5 files)

The screens, first part (1 of 3): login, register, my wallets, the frame around one wallet and the dashboard. The other ten files of this folder are in the next two parts.

**The files in this folder, in the order they are explained:**

- [`LoginPage.tsx`](#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page) — a form with username and password; on success it saves the login and goes to the page you were trying to reach.
- [`RegisterPage.tsx`](#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page) — a four-box form that creates the account and then sends you to the login page with a "created" note.
- [`WalletsPage.tsx`](#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form) — the home page: the invites waiting for you, a card for each wallet with your role and balance, and a form to create a wallet.
- [`WalletLayout.tsx`](#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs) — loads the wallet, its people and categories, keeps them live over a websocket, shares them with every tab through a context, and draws the tab bar.
- [`DashboardPage.tsx`](#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard) — your balance, budget warnings and bars for this month, and the five latest expenses.

## 111. `frontend/src/pages/LoginPage.tsx`: screen 1, the login page

### Simple version

A **form** screen has three jobs: remember what is typed in each box, do something when the form is sent, and show a message if it goes wrong. This page does all three for logging in. Typing is kept in React **state**; sending calls `login()` from the auth context; a failure shows the backend's own message.

### Real-life example

A reception desk. You hand over your name and pin; if they are right the clerk takes you where you were going; if not, she tells you exactly what is wrong, and the form stays filled in.

### Real-world use case

Every web app has this page. The patterns here (controlled inputs, `preventDefault`, a `busy` flag, `try/catch/finally`, showing the backend's message) are the same on every form screen in the app.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState, type FormEvent } from "react";
 2  import { Link, useLocation, useNavigate } from "react-router-dom";
 3  
 4  import { useAuth } from "../auth/AuthContext";
 5  import { ErrorBox } from "../components/Feedback";
 6  
 7  // screen 1: log in (doc 1 section 5)
 8  export function LoginPage() {
 9    // each box's text lives in state; the input shows it and typing changes it (react doc 02 sections 1 and 3)
10    const [username, setUsername] = useState("");
11    const [password, setPassword] = useState("");
12    const [error, setError] = useState<string | null>(null);
13    const [busy, setBusy] = useState(false);
14    const { login } = useAuth();
15    const navigate = useNavigate();
16    // where to go after logging in, and why we're here, sent by whoever redirected us (react doc 04 section 6)
17    const state = useLocation().state as { from?: string; expired?: boolean; registered?: boolean } | null;
18  
19    // the form's submit event: stop the browser's own page reload, then call the backend (react doc 02 section 2)
20    const submit = async (event: FormEvent) => {
21      event.preventDefault();
22      setBusy(true);
23      setError(null);
24      try {
25        await login(username, password);
26        navigate(state?.from ?? "/", { replace: true });
27      } catch (err) {
28        setError((err as Error).message);
29      } finally {
30        setBusy(false);
31      }
32    };
33  
34    return (
35      <div className="auth-box">
36        <h1>Shared Wallet</h1>
37        {state?.expired && <p className="notice">Your session ended. Log in again to carry on.</p>}
38        {state?.registered && <p className="notice">Account created. Log in with it now.</p>}
39        <form onSubmit={submit}>
40          <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} autoFocus required /></label>
41          <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
42          <ErrorBox message={error} />
43          <button disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
44        </form>
45        <p>No account yet? <Link to="/register">Register</Link></p>
46      </div>
47    );
48  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`, the type of a form's submit event.
- Line 2 — `Link` (a link), `useLocation` (the current address and any note sent with it) and `useNavigate` (go to another page from code).
- Line 4 — `useAuth`, for the `login` function.
- Line 5 — `ErrorBox`, the red message box.
- Line 7 — a comment: screen 1, log in.
- Line 8 — the `LoginPage` component.
- Line 9 — a comment: each box's text lives in state; the input shows it and typing changes it.
- Lines 10–11 — `username` and `password`, both starting as empty text. `useState("")` returns the current value and a function to change it.
- Line 12 — `error`, a message or `null`.
- Line 13 — `busy`, true while the request is on its way.
- Line 14 — `login`, taken from the auth context.
- Line 15 — `navigate`, the function that changes page.
- Line 16 — a comment: where to go after logging in, and why we are here, sent by whoever redirected us.
- Line 17 — `useLocation().state` is the note sent along with a redirect. The `as` tells TypeScript its shape: `from` (the page you wanted), `expired` (your login ran out) and `registered` (you just made an account); it can also be `null` when you opened `/login` directly.
- Line 19 — a comment: the form's submit event: stop the browser's own reload, then call the backend.
- Line 20 — `submit`, an `async` function: it can `await` the backend's answer.
- Line 21 — `event.preventDefault()`: a form's default action is to reload the page; this stops that.
- Lines 22–23 — show "busy" and clear the old error.
- Line 24 — `try {` begins the part that may fail.
- Line 25 — `await login(username, password)` waits for the login to finish (it asks `/auth/token`, then `/auth/me`).
- Line 26 — on success, `navigate(state?.from ?? "/", { replace: true })`: go to the page you wanted, or to `/`. `replace` swaps the history entry, so the Back button does not return to the login form.
- Lines 27–28 — `catch`: if `login` threw, show the error's message. A wrong password gives the backend's `Incorrect username or password`, a stopped backend gives `Can't reach the server. Is the backend running?`.
- Lines 29–30 — `finally` runs in both cases: the form is no longer busy.
- Lines 31–32 — closes the `try` and the function.
- Lines 34–35 — `return (` and the box `div.auth-box`.
- Line 36 — the title.
- Line 37 — if `state?.expired` is true, a notice: `Your session ended. Log in again to carry on.`
- Line 38 — if `state?.registered` is true, a notice: `Account created. Log in with it now.`
- Line 39 — the form; `onSubmit={submit}` runs `submit` when the button is pressed or Enter is hit.
- Line 40 — the username box. `value={username}` shows the state, and `onChange` stores each keystroke back into it: a **controlled input**. `autoFocus` puts the cursor in it at once; `required` makes the browser refuse an empty box.
- Line 41 — the password box; `type="password"` hides the letters.
- Line 42 — the error box, drawn only if there is an error.
- Line 43 — the button (inside a form, a button submits by default). It is disabled while `busy`, and its text changes to `Logging in…`.
- Line 44 — closes the form.
- Line 45 — a link to the register page.
- Lines 46–48 — closing tags and the end of the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 1](../../react/docs/02%20state%20and%20events.md#1-usestate), [react doc 02 section 2](../../react/docs/02%20state%20and%20events.md#2-events) and [react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) taught state, events and controlled inputs, and [react doc 04 section 6](../../react/docs/04%20routing.md#6-protected-routes) the redirect with a note that this page reads. Doc 1 [section 5](01%20app%20overview.md#5-signing-up-and-logging-in) is the screen, `login()` is in [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app) and the backend route is `/auth/token` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes)). Doc 4 traces the Log in button from the click to the database.

---

## 112. `frontend/src/pages/RegisterPage.tsx`: screen 2, the register page

### Simple version

Like the login page, but with four boxes. Instead of four separate state variables, the form keeps **one object** with four fields, and one small function builds the change handler for any field. The browser's own checks (`pattern`, `minLength`) catch mistakes early; the backend checks again.

### Real-life example

A sign-up sheet at a club: you write four things, the secretary checks them, and if all is fine you are told to sign in with the new card.

### Real-world use case

Forms with many fields use this "one state object" pattern. Having the checks in **both** places is normal: the browser checks for convenience, the backend checks for safety, because anyone can skip the browser.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState, type ChangeEvent, type FormEvent } from "react";
 2  import { Link, useNavigate } from "react-router-dom";
 3  
 4  import { api } from "../api/endpoints";
 5  import { ErrorBox } from "../components/Feedback";
 6  
 7  // screen 2: register (doc 1 section 5)
 8  export function RegisterPage() {
 9    // one state object for the whole form instead of four separate ones (react doc 02 section 3)
10    const [form, setForm] = useState({ username: "", display_name: "", email: "", password: "" });
11    const [error, setError] = useState<string | null>(null);
12    const navigate = useNavigate();
13  
14    // returns a change handler for one field; [field] picks which key of the object to replace
15    const field = (name: keyof typeof form) => (e: ChangeEvent<HTMLInputElement>) => setForm({ ...form, [name]: e.target.value });
16  
17    const submit = async (event: FormEvent) => {
18      event.preventDefault();
19      try {
20        await api.register(form);
21        // doc 1's screen map: register leads to log in
22        navigate("/login", { state: { registered: true } });
23      } catch (err) {
24        setError((err as Error).message);
25      }
26    };
27  
28    return (
29      <div className="auth-box">
30        <h1>Create an account</h1>
31        <form onSubmit={submit}>
32          <label>Username<input value={form.username} onChange={field("username")} pattern="[A-Za-z0-9_]{3,30}"
33                                title="3-30 letters, numbers or _" required /></label>
34          <label>Display name<input value={form.display_name} onChange={field("display_name")} maxLength={50} required /></label>
35          <label>Email<input type="email" value={form.email} onChange={field("email")} required /></label>
36          <label>Password<input type="password" value={form.password} onChange={field("password")} minLength={8} required /></label>
37          <ErrorBox message={error} />
38          <button>Register</button>
39        </form>
40        <p>Already registered? <Link to="/login">Log in</Link></p>
41      </div>
42    );
43  }
```

**What each line does:**

- Line 1 — `useState`, and the types of a typing event (`ChangeEvent`) and a submit event (`FormEvent`).
- Line 2 — `Link` and `useNavigate`.
- Line 4 — `api`, for `api.register`.
- Line 5 — `ErrorBox`.
- Line 7 — a comment: screen 2, register.
- Line 8 — the `RegisterPage` component.
- Line 9 — a comment: one state object for the whole form instead of four separate ones.
- Line 10 — `form`, an object with the four fields, all empty.
- Line 11 — `error`.
- Line 12 — `navigate`.
- Line 14 — a comment: returns a change handler for one field.
- Line 15 — `field(name)` returns a function that runs on every keystroke. `{ ...form, [name]: e.target.value }` makes a **copy** of the form with one field replaced; the square brackets use the **value** of `name` as the key (`"username"`, `"email"`, ...). `keyof typeof form` limits `name` to the four real field names.
- Line 17 — `submit`, `async`.
- Line 18 — stop the browser's own page reload.
- Lines 19–20 — `try`: `await api.register(form)` sends the whole object to `/auth/register`.
- Line 21 — a comment: doc 1's screen map says register leads to log in.
- Line 22 — on success, go to `/login` and send the note `registered: true`, which makes the login page show `Account created. Log in with it now.`
- Lines 23–26 — `catch`: show the backend's message (for example `That username is already taken` or `That email is already registered`), then close the function.
- Lines 28–31 — `return (`, the box, the title and the form.
- Lines 32–33 — the username box (the line is split in two). `pattern="[A-Za-z0-9_]{3,30}"` is the same rule as the backend, `title` is the hint the browser shows when the pattern is not met, and `required` refuses an empty box.
- Line 34 — the display name; `maxLength={50}` stops typing at 50 characters.
- Line 35 — the email; `type="email"` makes the browser check that it looks like an address.
- Line 36 — the password; `minLength={8}` is the backend's rule too.
- Line 37 — the error box.
- Line 38 — the Register button (it submits the form).
- Line 39 — closes the form.
- Line 40 — a link back to the login page.
- Lines 41–43 — closing tags and the end of the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) taught controlled inputs and the object-state pattern. The rules in the HTML attributes copy the backend's: a username of 3 to 30 letters, digits or `_`, a display name up to 50, a password of at least 8 (see [`backend/app/schemas/auth.py`](03%20code%20walkthrough_3.md#30-backendappschemasauthpy-register-login-and-profile-shapes), tested in [`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile)). Doc 1 [section 5](01%20app%20overview.md#5-signing-up-and-logging-in) is the screen.

---

## 113. `frontend/src/pages/WalletsPage.tsx`: screen 3, my wallets, my invites and a new-wallet form

### Simple version

This is the first screen after login. It loads **two lists** from the backend (your wallets and your pending invites), draws them, and lets you accept or decline an invite or create a new wallet. It reloads itself when a live notification arrives, so a new invite appears by itself.

### Real-life example

The lobby of a building with several flats: a board of your flats (each with your role and what you owe or are owed), a pile of letters addressed to you (invites), and a desk where you can register a new flat.

### Real-world use case

List-and-form screens like this are the bread and butter of an app. Notice how little this screen knows: it calls named functions from `api`, draws what comes back, and reloads when told to.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState, type FormEvent } from "react";
 2  import { Link, useNavigate } from "react-router-dom";
 3  
 4  import { api } from "../api/endpoints";
 5  import { useBell } from "../auth/BellContext";
 6  import { BalanceText, ErrorBox } from "../components/Feedback";
 7  import { useLoad } from "../hooks/useLoad";
 8  
 9  // screen 3: my wallets, invites waiting for me, and a new-wallet form (doc 1 section 6)
10  export function WalletsPage() {
11    // a new invite arrives as a live notification, which bumps the bell's version and reloads this page
12    const { version } = useBell();
13    const wallets = useLoad(() => api.myWallets(), [version]);
14    const invites = useLoad(() => api.myInvites(), [version]);
15    const [name, setName] = useState("");
16    const [description, setDescription] = useState("");
17    const [error, setError] = useState<string | null>(null);
18    const navigate = useNavigate();
19  
20    const create = async (event: FormEvent) => {
21      event.preventDefault();
22      try {
23        const wallet = await api.createWallet(name, description);
24        navigate(`/wallets/${wallet.id}`);
25      } catch (err) {
26        setError((err as Error).message);
27      }
28    };
29  
30    const answer = async (inviteId: number, accept: boolean) => {
31      try {
32        await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId));
33        invites.reload();
34        wallets.reload();
35      } catch (err) {
36        setError((err as Error).message);
37      }
38    };
39  
40    return (
41      <>
42        <h1>My wallets</h1>
43        <ErrorBox message={wallets.error ?? invites.error ?? error} />
44        {/* && draws the part on the right only when the left side is true (react doc 01 section 6) */}
45        {invites.data && invites.data.length > 0 && (
46          <section className="card">
47            <h2>Invites waiting for you</h2>
48            {invites.data.map((invite) => (
49              <div className="row" key={invite.id}>
50                <span className="grow">{invite.invited_by_name} invited you to <b>{invite.wallet_name}</b> as {invite.role}</span>
51                <button onClick={() => answer(invite.id, true)}>Accept</button>
52                <button className="secondary" onClick={() => answer(invite.id, false)}>Decline</button>
53              </div>
54            ))}
55          </section>
56        )}
57        <div className="cards">
58          {/* one card per wallet, drawn from the array with map (react doc 01 section 5) */}
59          {wallets.data?.map((wallet) => (
60            <Link to={`/wallets/${wallet.id}`} className={`card wallet-card ${wallet.archived ? "archived" : ""}`} key={wallet.id}>
61              <h2>{wallet.name}</h2>
62              <p className="muted">{wallet.description}</p>
63              <p><span className={`role ${wallet.my_role}`}>{wallet.my_role}</span> · {wallet.member_count} people{wallet.archived && " · archived"}</p>
64              <p><BalanceText paise={wallet.my_balance_paise} /></p>
65            </Link>
66          ))}
67        </div>
68        {wallets.data?.length === 0 && <p className="muted">No wallets yet. Create one below, or ask someone to invite you.</p>}
69        <form className="card" onSubmit={create}>
70          <h2>New wallet</h2>
71          <label>Name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
72          <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={200} /></label>
73          <button>Create wallet</button>
74        </form>
75      </>
76    );
77  }
```

**What each line does:**

- Line 1 — `useState` and `FormEvent`.
- Line 2 — `Link` and `useNavigate`.
- Line 4 — `api`.
- Line 5 — `useBell`, for the live `version` counter.
- Line 6 — `BalanceText` and `ErrorBox`.
- Line 7 — `useLoad`.
- Line 9 — a comment: screen 3: my wallets, invites waiting for me and a new-wallet form.
- Line 10 — the `WalletsPage` component.
- Line 11 — a comment: a new invite arrives as a live notification, which bumps the bell's version and reloads this page.
- Line 12 — `version`, the counter from the bell context.
- Line 13 — `wallets`: `useLoad` runs `api.myWallets()` when the page opens and again whenever `version` changes. It gives back `data`, `error`, `loading` and `reload`.
- Line 14 — `invites`: the same for `api.myInvites()`.
- Lines 15–16 — the two text boxes of the new-wallet form: `name` and `description`.
- Line 17 — `error`, for this page's own errors.
- Line 18 — `navigate`.
- Line 20 — `create`, the form's submit function.
- Line 21 — stop the browser's page reload.
- Line 22 — `try`.
- Line 23 — `await api.createWallet(name, description)` posts the new wallet and returns it.
- Line 24 — on success, go to the new wallet's page, `/wallets/<id>`.
- Lines 25–28 — `catch`: show the backend's message; then close the function.
- Line 30 — `answer(inviteId, accept)`: accept or decline an invite.
- Line 31 — `try`.
- Line 32 — `await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId))` picks one of the two calls and waits for it.
- Lines 33–34 — reload both lists: the invite disappears and, if accepted, the new wallet card appears.
- Lines 35–38 — `catch` shows the message; closes the function.
- Lines 40–42 — `return (`, `<>` (a **fragment**: a wrapper that draws nothing of its own) and the title `My wallets`.
- Line 43 — the error box shows the first error among the wallet list, the invite list and this page's own (`??` takes the first one that is not `null`).
- Line 44 — a comment: `&&` draws the part on the right only when the left side is true.
- Lines 45–47 — when the invites have loaded and there is at least one, draw the `section.card` with the title `Invites waiting for you`.
- Lines 48–50 — `invites.data.map(...)` draws one row per invite. `key={invite.id}` lets React tell the rows apart. The sentence reads, for example: `Ravi invited you to Flat 302 as member`.
- Line 51 — the Accept button calls `answer(invite.id, true)`.
- Line 52 — the Decline button (`secondary` makes it grey) calls `answer(invite.id, false)`.
- Lines 53–56 — closes the row, the loop, the section and the condition.
- Lines 57–58 — `div.cards` is the grid; a comment says each wallet is one card drawn with `map`.
- Lines 59–60 — `wallets.data?.map(...)`: for each wallet a `Link` to `/wallets/<id>` styled as a card; the class `archived` is added for an archived wallet, so it is faded.
- Line 61 — the wallet's name.
- Line 62 — its description, in grey.
- Line 63 — the role label (the class is the role, so it is coloured), the member count and `· archived` if it is.
- Line 64 — your balance there, written by `BalanceText` (`you owe ₹100.00`, `you are owed ...` or `you're even`).
- Lines 65–67 — closes the link, the loop and the grid.
- Line 68 — if the list loaded and is empty, a hint: `No wallets yet. Create one below, or ask someone to invite you.`
- Lines 69–70 — the new-wallet form and its title.
- Line 71 — the name box (`maxLength={50}`, `required`), a controlled input.
- Line 72 — the description box (`maxLength={200}`).
- Line 73 — the Create wallet button.
- Lines 74–77 — closes the form, the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 01 section 5](../../react/docs/01%20react%20and%20typescript%20basics.md#5-lists-and-keys) taught lists and keys, [react doc 01 section 6](../../react/docs/01%20react%20and%20typescript%20basics.md#6-conditional-rendering) conditional rendering and [react doc 03 section 5](../../react/docs/03%20effects%20and%20loading%20data.md#5-loading-and-error-states) loading states. Doc 1 [section 6](01%20app%20overview.md#6-wallets-and-invites) is the screen. The backend is `GET /wallets`, `GET /invites`, `POST /invites/{id}/accept` and `/decline`, and `POST /wallets` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes)).

---

## 114. `frontend/src/pages/WalletLayout.tsx`: the frame around one wallet: loading, live updates and the tabs

### Simple version

Everything inside a wallet (dashboard, expenses, balances, ...) needs the same facts: the wallet, who is in it, the categories, my role. This component loads them **once**, listens on the wallet's live websocket, draws the header and the tab bar, and shares everything with the tab below through a context (`useWallet()`).

### Real-life example

The reception of a flat. The receptionist (this component) knows the flat's name, residents and rules, wears a sign for the day's alerts, and points visitors to the right room (the tab). Each room can ask her instead of working it out again.

### Real-world use case

It also holds the **live-update logic**. A version number goes up on every message, and each tab includes that number in its dependency list, so every open tab reloads itself when something changes. One small mechanism makes the whole wallet live.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { createContext, useContext, useState } from "react";
  2  import { NavLink, Outlet, useParams } from "react-router-dom";
  3  
  4  import { api } from "../api/endpoints";
  5  import type { Category, LiveMessage, Member, Wallet } from "../api/types";
  6  import { ErrorBox } from "../components/Feedback";
  7  import { useAuth } from "../auth/AuthContext";
  8  import { useLoad } from "../hooks/useLoad";
  9  import { useSocket } from "../hooks/useSocket";
 10  import { canHandleMoney, isOwner } from "../lib/roles";
 11  
 12  interface WalletState {
 13    wallet: Wallet;
 14    members: Member[];
 15    categories: Category[];
 16    // goes up on every live message, so each tab reloads its own data
 17    version: number;
 18    lastMessage: LiveMessage | null;
 19    canMoney: boolean;
 20    owner: boolean;
 21    me: number;
 22    reloadAll: () => void;
 23  }
 24  
 25  const WalletContext = createContext<WalletState | null>(null);
 26  
 27  // the tabs of one wallet (doc 1 section 4, screens 4 to 12)
 28  const TABS = [
 29    ["", "Dashboard"], ["expenses", "Expenses"], ["balances", "Balances"], ["budgets", "Budgets & report"],
 30    ["recurring", "Recurring"], ["import", "Import"], ["members", "Members"], ["activity", "Activity"],
 31  ];
 32  
 33  // loads one wallet, keeps it live over a websocket, and draws its tabs around the chosen tab (react doc 04 section 3)
 34  export function WalletLayout() {
 35    // the :walletId part of the url (react doc 04 section 4)
 36    const walletId = Number(useParams().walletId);
 37    const { user } = useAuth();
 38    const [version, setVersion] = useState(0);
 39    // only bumped when the wallet itself, its people or its categories change
 40    const [metaVersion, setMetaVersion] = useState(0);
 41    const [lastMessage, setLastMessage] = useState<LiveMessage | null>(null);
 42    const [alert, setAlert] = useState<string | null>(null);
 43  
 44    const wallet = useLoad(() => api.wallet(walletId), [walletId, metaVersion]);
 45    const members = useLoad(() => api.members(walletId), [walletId, metaVersion]);
 46    const categories = useLoad(() => api.categories(walletId), [walletId, metaVersion]);
 47  
 48    // every message from /ws/wallets/{id} bumps the version; a budget alert also shows a banner (doc 1 section 11)
 49    // the socket opens only once the wallet has loaded; a stranger gets 404 and no socket at all
 50    useSocket(wallet.data ? `/ws/wallets/${walletId}` : null, (message) => {
 51      setLastMessage(message);
 52      if (message.type === "import_progress") return;
 53      if (message.type === "budget_alert") {
 54        setAlert(`${message.category} is at ${message.percent}% of this month's budget`);
 55      }
 56      if (["members_changed", "categories_changed", "wallet_updated", "reconnected"].includes(message.type)) {
 57        setMetaVersion((v) => v + 1);
 58      }
 59      setVersion((v) => v + 1);
 60    });
 61  
 62    if (wallet.error) return <ErrorBox message={wallet.error} />;
 63    if (!wallet.data || !members.data || !categories.data || !user) return <p>Loading…</p>;
 64  
 65    const role = wallet.data.my_role;
 66    const state: WalletState = {
 67      wallet: wallet.data, members: members.data, categories: categories.data, version, lastMessage,
 68      canMoney: canHandleMoney(role) && !wallet.data.archived, owner: isOwner(role), me: user.id,
 69      reloadAll: () => {
 70        setMetaVersion((v) => v + 1);
 71        setVersion((v) => v + 1);
 72      },
 73    };
 74  
 75    return (
 76      <WalletContext.Provider value={state}>
 77        <div className="wallet-head">
 78          <h1>{wallet.data.name}</h1>
 79          <span className={`role ${role}`}>{role}</span>
 80        </div>
 81        {wallet.data.archived && <p className="notice">This wallet is archived: you can look at everything, but nothing can change.</p>}
 82        {alert && (
 83          <p className="alert">
 84            {alert} <button className="link" onClick={() => setAlert(null)}>Dismiss</button>
 85          </p>
 86        )}
 87        <nav className="tabs">
 88          {TABS.map(([path, label]) => (
 89            // NavLink adds class "active" to the tab of the page you're on (react doc 04 section 5)
 90            <NavLink key={path} to={`/wallets/${walletId}/${path}`} end={path === ""}>{label}</NavLink>
 91          ))}
 92        </nav>
 93        <Outlet />
 94      </WalletContext.Provider>
 95    );
 96  }
 97  
 98  // how every tab reads the wallet, its people and categories (react doc 05 section 4)
 99  export function useWallet(): WalletState {
100    const state = useContext(WalletContext);
101    if (state === null) throw new Error("useWallet must be used inside <WalletLayout>");
102    return state;
103  }
```

**What each line does:**

- Line 1 — `createContext`, `useContext` and `useState`.
- Line 2 — `NavLink` (a link that marks the current page), `Outlet` (the place of the child tab) and `useParams` (reads the `:walletId` of the address).
- Line 4 — `api`.
- Line 5 — the types used below.
- Line 6 — `ErrorBox`.
- Line 7 — `useAuth`, to know who I am.
- Lines 8–9 — the two hooks `useLoad` and `useSocket`.
- Line 10 — the role helpers.
- Lines 12–23 — `WalletState`, the shape of what the context gives to every tab: the `wallet`, its `members` and `categories`, `version` (it goes up on every live message so each tab reloads its own data), `lastMessage`, `canMoney` (may I add expenses?), `owner`, `me` (my user id) and `reloadAll`.
- Line 25 — the context, empty at first.
- Line 27 — a comment: the tabs of one wallet.
- Lines 28–31 — `TABS`, a list of pairs `[path, label]`: the dashboard has the empty path `""`, then `expenses`, `balances`, `budgets` (labelled `Budgets & report`), `recurring`, `import`, `members` and `activity`.
- Line 33 — a comment: loads one wallet, keeps it live over a websocket, draws the tabs.
- Line 34 — the `WalletLayout` component.
- Lines 35–36 — `walletId`: `useParams().walletId` is the **text** from the address (`"1"`); `Number(...)` makes it a number.
- Line 37 — `user`, the logged-in user.
- Line 38 — `version`, the counter that every live message raises.
- Lines 39–40 — `metaVersion`, raised only when the wallet itself, its people or its categories change.
- Line 41 — `lastMessage`, the newest live message, kept for tabs that want it (the import tab reads progress from it).
- Line 42 — `alert`, the text of the budget-alert banner, or `null`.
- Lines 44–46 — three loads: `api.wallet`, `api.members` and `api.categories`, each reloading when `walletId` or `metaVersion` changes.
- Lines 48–49 — comments: every message from `/ws/wallets/{id}` raises the version, and the socket opens only once the wallet has loaded, so a stranger who gets a 404 never opens one.
- Line 50 — `useSocket(path or null, handler)`: the path is `/ws/wallets/<id>` when `wallet.data` exists, otherwise `null` (do not connect).
- Line 51 — remember the message as `lastMessage`.
- Line 52 — `import_progress` messages stop here (`return`): they arrive every few rows and must not make every tab reload. The import tab reads them from `lastMessage`.
- Lines 53–55 — a `budget_alert` also sets the banner text, for example `Groceries is at 90% of this month's budget`.
- Lines 56–58 — for `members_changed`, `categories_changed`, `wallet_updated` and `reconnected`, also raise `metaVersion`, which reloads the wallet, members and categories.
- Line 59 — raise `version`: every tab that has `version` in its dependency list reloads.
- Line 60 — closes the handler and the hook call.
- Line 62 — if the wallet failed to load (for example a stranger's `Wallet not found`), draw only the error.
- Line 63 — while anything is still missing, draw `Loading…`. All the hooks above run **before** these returns; hooks must always run in the same order.
- Line 65 — `role`, my role in this wallet.
- Lines 66–68 — the `state` object. `canMoney` is true only for an owner or a member **and** a wallet that is not archived. `owner` and `me` come from the role and the user.
- Lines 69–73 — `reloadAll`: raise both counters, so a tab can ask for a full refresh after it changed something.
- Lines 75–76 — `return (` and `<WalletContext.Provider value={state}>`: everything inside can call `useWallet()`.
- Lines 77–80 — the header: the wallet's name and a role label.
- Line 81 — if the wallet is archived, a notice that nothing can change.
- Lines 82–86 — if there is an alert text, a red banner with a `Dismiss` button that clears it.
- Lines 87–92 — the tab bar: one `NavLink` per entry of `TABS`. The comment explains that `NavLink` adds the class `active` to the current tab. `end={path === ""}` means the Dashboard tab is active **only** on exactly `/wallets/1/`, not on every tab below it.
- Line 93 — `<Outlet />`: the chosen tab appears here.
- Lines 94–96 — closes the provider, the return and the function.
- Line 98 — a comment: how every tab reads the wallet, its people and its categories.
- Lines 99–103 — `useWallet()`: it reads the context; if it is `null` it throws `useWallet must be used inside <WalletLayout>`.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen), [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills).

### Connecting back

[react doc 04 section 3](../../react/docs/04%20routing.md#3-nested-routes-and-outlet) and [react doc 04 section 4](../../react/docs/04%20routing.md#4-useparams) taught nested routes and `useParams`, [react doc 04 section 5](../../react/docs/04%20routing.md#5-link-and-usenavigate) `NavLink`, [react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) and [react doc 05 section 4](../../react/docs/05%20context%20and%20custom%20hooks.md#4-custom-hooks) providers and custom hooks, and [react doc 06 section 5](../../react/docs/06%20talking%20to%20the%20backend.md#5-websockets-in-the-browser) websockets. Doc 1 [section 11](01%20app%20overview.md#11-live-updates) lists the live messages; the server side is `/ws/wallets/{id}` ([`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints)). Doc 4 follows a live message from the server to this file.

---

## 115. `frontend/src/pages/DashboardPage.tsx`: screen 4, the wallet dashboard

### Simple version

The first tab of a wallet. It asks the backend for one summary (`api.dashboard`) and draws four blocks: your balance with an Add expense button, a warning for each budget at 80% or more, the budget bars, and the latest expenses. Because `version` is in its dependency list, it reloads by itself whenever something changes in the wallet.

### Real-life example

A car dashboard: one glance shows fuel (the budgets), speed (your balance) and the last few stops (the latest expenses), and a warning light comes on at 80%.

### Real-world use case

A dashboard is an aggregate: the backend does the adding-up and the screen only draws. The warning rule here (80% orange, 100% red) matches the thresholds of the alerts.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { Link } from "react-router-dom";
 2  
 3  import { api } from "../api/endpoints";
 4  import { BalanceText, BudgetBar, ErrorBox, Money } from "../components/Feedback";
 5  import { useLoad } from "../hooks/useLoad";
 6  import { formatDate } from "../lib/dates";
 7  import { useWallet } from "./WalletLayout";
 8  
 9  // screen 4: the wallet dashboard (doc 1 section 4)
10  export function DashboardPage() {
11    const { wallet, version, canMoney } = useWallet();
12    // version is in the deps, so any live change in the wallet reloads the dashboard
13    const { data, error } = useLoad(() => api.dashboard(wallet.id), [wallet.id, version]);
14    if (error) return <ErrorBox message={error} />;
15    if (!data) return <p>Loading…</p>;
16  
17    const warnings = data.budgets.filter((b) => b.percent >= 80);
18    return (
19      <>
20        <section className="card">
21          <h2>Your balance</h2>
22          <p className="big"><BalanceText paise={data.my_balance_paise} /></p>
23          {canMoney && <Link className="button" to={`/wallets/${wallet.id}/expenses/new`}>Add expense</Link>}
24        </section>
25        {warnings.map((b) => (
26          <p key={b.category_id} className={b.percent >= 100 ? "alert" : "notice"}>
27            {b.category_name} has used {b.percent}% of its budget this month
28          </p>
29        ))}
30        <section className="card">
31          <h2>Budgets for {data.month}</h2>
32          {data.budgets.length === 0 && <p className="muted">No budgets set.</p>}
33          {data.budgets.map((b) => (
34            <div key={b.category_id} className="budget">
35              <div className="row"><span className="grow">{b.category_name}</span><Money paise={b.spent_paise} /> of <Money paise={b.limit_paise} /></div>
36              <BudgetBar percent={b.percent} />
37            </div>
38          ))}
39        </section>
40        <section className="card">
41          <h2>Latest expenses</h2>
42          {data.latest_expenses.length === 0 && <p className="muted">Nothing yet.</p>}
43          <table>
44            <tbody>
45              {data.latest_expenses.map((e) => (
46                <tr key={e.id}>
47                  <td>{formatDate(e.expense_date)}</td>
48                  <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link></td>
49                  <td>{e.paid_by_name}</td>
50                  <td className="num"><Money paise={e.amount_paise} /></td>
51                </tr>
52              ))}
53            </tbody>
54          </table>
55        </section>
56      </>
57    );
58  }
```

**What each line does:**

- Line 1 — `Link`.
- Line 3 — `api`.
- Line 4 — the small components `BalanceText`, `BudgetBar`, `ErrorBox` and `Money`.
- Line 5 — `useLoad`.
- Line 6 — `formatDate`.
- Line 7 — `useWallet`, to read the wallet from the layout.
- Line 9 — a comment: screen 4: the wallet dashboard.
- Line 10 — the component.
- Line 11 — it takes the `wallet`, the live `version` and `canMoney` from the wallet context.
- Line 12 — a comment: `version` is in the dependency list, so any live change in the wallet reloads the dashboard.
- Line 13 — it loads `api.dashboard(wallet.id)`, again whenever `wallet.id` or `version` changes. It takes `data` and `error`.
- Line 14 — if there is an error, draw only the error box.
- Line 15 — if the data has not arrived, draw `Loading…`.
- Line 17 — `warnings`: only the budgets whose `percent` is 80 or more.
- Lines 18–19 — `return (` and `<>`.
- Lines 20–21 — the first card, titled `Your balance`.
- Line 22 — the balance in large type, written by `BalanceText`.
- Line 23 — **only if** `canMoney` (an owner or member of a wallet that is not archived), a link styled as a button to `/wallets/<id>/expenses/new`. A viewer sees no button; the backend would answer 403 anyway.
- Line 24 — closes the card.
- Lines 25–29 — one line per warning: class `alert` (red) at 100% or more, otherwise `notice` (orange), with the text `Groceries has used 85% of its budget this month`.
- Lines 30–32 — the budgets card, titled `Budgets for 2027-01`; if there are none it says `No budgets set.`
- Lines 33–38 — one block per budget: the category name, `Money` of the spent amount `of` `Money` of the limit, and a `BudgetBar` that fills to the percent.
- Line 39 — closes the card.
- Lines 40–42 — the latest-expenses card, with `Nothing yet.` when the list is empty.
- Lines 43–44 — the table and its body.
- Lines 45–52 — one table row per expense: the date (`formatDate`), the description as a link to that expense's page, who paid, and the amount (right-aligned with the `num` class).
- Lines 53–55 — closes the body, the table and the card.
- Lines 56–58 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 03 section 4](../../react/docs/03%20effects%20and%20loading%20data.md#4-async-await-and-fetch) and [react doc 03 section 5](../../react/docs/03%20effects%20and%20loading%20data.md#5-loading-and-error-states) taught loading and the loading and error states. Doc 1 [section 4](01%20app%20overview.md#4-the-screens) and [section 10](01%20app%20overview.md#10-budgets-and-alerts) describe the screen. The backend is `GET /wallets/{id}/dashboard` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes)) and its numbers are checked by `test_dashboard` in [`backend/tests/test_budgets_and_live.py`](03%20code%20walkthrough_10.md#84-backendteststest_budgets_and_livepy-tests-for-budget-alerts-the-dashboard-and-the-live-websockets).

---
