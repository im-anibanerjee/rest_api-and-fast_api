# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 14 of 14)

This is part 14 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the frontend, last part: the import, members, activity, notifications and profile screens**.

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
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- **part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125** (this part)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `frontend/src/pages/` do, in one line? → [the `frontend/src/pages/` file list](#folder-frontendsrcpages-5-files)
- What does `ImportPage.tsx` in `frontend/src/pages/` do, line by line? → [section 121](#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement)
- What does `MembersPage.tsx` in `frontend/src/pages/` do, line by line? → [section 122](#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings)
- What does `ActivityPage.tsx` in `frontend/src/pages/` do, line by line? → [section 123](#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history)
- What does `NotificationsPage.tsx` in `frontend/src/pages/` do, line by line? → [section 124](#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications)
- What does `ProfilePage.tsx` in `frontend/src/pages/` do, line by line? → [section 125](#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile)

---

## Folder: `frontend/src/pages/` (5 files)

The screens, third part (3 of 3): import, members, activity, notifications and profile. With these, every file of this folder has been explained.

**The files in this folder, in the order they are explained:**

- [`ImportPage.tsx`](#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement) — choose a .csv or .xlsx file, upload it, watch "Processing row 40 of 120..." live, and read the list of past imports with their skipped rows.
- [`MembersPage.tsx`](#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings) — the people in the wallet with their roles and balances, pending invites, and (for the owner) rename, categories and archive.
- [`ActivityPage.tsx`](#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history) — the wallet's permanent history, newest first, 30 per page, with two dropdowns to filter by person and by kind of change.
- [`NotificationsPage.tsx`](#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications) — every notification across all your wallets, unread ones highlighted; clicking one marks it read and opens the screen it points to.
- [`ProfilePage.tsx`](#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile) — shows your username and email, and two small forms: change the display name, change the password.

## 121. `frontend/src/pages/ImportPage.tsx`: screen 10, importing a bank statement

### Simple version

The upload itself is quick: the file travels to the backend, which answers at once and does the slow work **after** the answer, in the background. This screen therefore has two jobs: send the file, and then **listen**. The wallet frame keeps a live connection open; the newest message from it is `lastMessage`, and when that message is a progress message the screen shows it. When the backend finishes it sends another message, the frame raises `version`, and the list of imports loads again with the final status.

### Real-life example

Handing a stack of receipts to an accountant at the counter. She stamps "received" immediately, and then you stand by the window while she calls out "40 of 120 done...", and at the end she hands you a slip saying how many were entered and which ones she could not read.

### Real-world use case

Any long job (video conversion, a big report, a bulk import) is started by one request and followed by progress messages, so the page never freezes and a slow job never times out a request.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { Fragment, useState, type FormEvent } from "react";
 2  
 3  import { api } from "../api/endpoints";
 4  import { ErrorBox } from "../components/Feedback";
 5  import { useLoad } from "../hooks/useLoad";
 6  import { formatDateTime } from "../lib/dates";
 7  import { useWallet } from "./WalletLayout";
 8  
 9  // screen 10: upload a bank statement and watch it being processed (doc 1 section 13)
10  export function ImportPage() {
11    const { wallet, version, lastMessage, canMoney } = useWallet();
12    const jobs = useLoad(() => api.imports(wallet.id), [wallet.id, version]);
13    const [file, setFile] = useState<File | null>(null);
14    const [error, setError] = useState<string | null>(null);
15    const [open, setOpen] = useState<number | null>(null);
16  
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
33  
34    // the newest progress message from the wallet's websocket ("row 40 of 120")
35    const progress = lastMessage?.type === "import_progress" ? lastMessage : null;
36  
37    return (
38      <>
39        {canMoney && (
40          <form className="card" onSubmit={upload}>
41            <h2>Import a statement</h2>
42            <p className="muted">A .csv or .xlsx file up to 1 MB and 1,000 rows, with columns date, description, amount and (optional) category.
43              Each row becomes an expense paid by you and split equally between the owners and members.</p>
44            {/* a file input can't be controlled by state; we just read the chosen file (react doc 06 section 6) */}
45            <input type="file" accept=".csv,.xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
46            <button disabled={!file}>Upload</button>
47            {progress && (
48              <p>Processing row {progress.row} of {progress.total}…</p>
49            )}
50          </form>
51        )}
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
65                </tr>
66                {open === job.id && job.problems.map((p) => (
67                  <tr key={`${job.id}-${p.row}`} className="detail">
68                    <td />
69                    <td colSpan={4}>{p.row > 0 ? `Row ${p.row}: ` : ""}{p.reason}</td>
70                  </tr>
71                ))}
72              </Fragment>
73            ))}
74          </tbody>
75        </table>
76      </>
77    );
78  }
```

**What each line does:**

- Line 1 — `Fragment` (a wrapper that draws nothing; explained at line 57), `useState`, and `FormEvent`.
- Line 3 — `api`.
- Line 4 — `ErrorBox`.
- Line 5 — `useLoad`.
- Line 6 — `formatDateTime`, for the "When" column.
- Line 7 — `useWallet`.
- Line 9 — a comment: screen 10.
- Line 10 — the component.
- Line 11 — from the wallet context: the wallet, the live `version`, `lastMessage` (the newest live message) and `canMoney`.
- Line 12 — loads the list of this wallet's imports; again when the wallet or `version` changes. It also gives `reload`, a function that loads it right now.
- Line 13 — `file`: the chosen file, a `File` object or `null`. The type `File | null` means "one of those two".
- Line 14 — `error`, a message or `null`.
- Line 15 — `open`: the id of the import whose problems are shown, or `null`.
- Line 17 — `upload`, the submit handler.
- Line 18 — stops the browser's own form submit.
- Line 19 — with no file chosen, do nothing.
- Line 20 — a comment: the form element is kept now, because after the `await` below `event.currentTarget` is no longer set.
- Line 21 — `form`: the form element that raised the event, typed as `HTMLFormElement` so that `.reset()` is allowed.
- Line 22 — clears the old error.
- Line 23 — `try {`.
- Line 24 — `api.uploadStatement` sends the file (as multipart form data) to `POST /wallets/{id}/imports` and waits for the quick answer, which is the new job in the state `pending`.
- Line 25 — a comment: reset the file box too, so that it matches the state.
- Line 26 — `form.reset()` empties the file box, which React cannot do through state (see line 44).
- Line 27 — sets `file` back to `null`, which also disables the Upload button.
- Line 28 — `jobs.reload()` loads the list at once, so the new row appears without waiting for a live message.
- Lines 29–31 — on failure show the message, e.g. `Only .csv and .xlsx files can be imported` or `The file is larger than 1 MB`.
- Line 32 — closes the function.
- Line 34 — a comment: the newest progress message from the wallet's websocket.
- Line 35 — `progress` is `lastMessage` if its type is `import_progress`, otherwise `null`. Because `lastMessage` is replaced by every later message, the progress line disappears as soon as another kind of message (such as `import_finished`) arrives.
- Lines 37–38 — `return (` and a fragment.
- Line 39 — the upload form is drawn only for people with a money role.
- Lines 40–41 — the form and its title.
- Lines 42–43 — a grey note with the rules: `.csv` or `.xlsx`, up to 1 MB and 1,000 rows (the backend's `max_import_bytes` is 1,000,000 and `max_import_rows` is 1000, in `config.py`), the four columns, and that each row becomes an expense paid by you and split equally.
- Line 44 — a comment: a file box cannot be controlled by state; the page only reads the chosen file.
- Line 45 — the file box. `accept=".csv,.xlsx"` makes the file chooser show only those types. `onChange` stores the first chosen file (`e.target.files?.[0]`), or `null` if there is none.
- Line 46 — the Upload button, disabled until a file is chosen.
- Lines 47–49 — if `progress` exists, a line `Processing row 40 of 120…` using the message's `row` and `total` fields (the backend sends one when the row number minus 1 is a multiple of 10, and one after the last row).
- Lines 50–51 — closes the form and the condition.
- Line 52 — one error box for the list's load and the upload.
- Lines 53–55 — the table, its header and its body.
- Line 56 — one block per import.
- Line 57 — a comment: a `Fragment` groups the row and its problem rows; it takes the `key` because it is what `map` returns.
- Line 58 — the `Fragment` with `key={job.id}`.
- Line 59 — the main row. Clicking it toggles `open`: if this job is already open, close it (`null`), otherwise open it. The class `clickable` makes the cursor a hand.
- Line 60 — the upload time.
- Line 61 — the file's name.
- Line 62 — the status: `pending`, `running`, `done` or `failed`.
- Line 63 — how many rows were added.
- Line 64 — how many were skipped, with ` (show)` added when the job has problems.
- Line 65 — closes the row.
- Line 66 — if this job is the open one, one extra row per problem; `&&` draws the list only when the condition is true.
- Line 67 — the problem row, keyed by job id and row number.
- Line 68 — an empty cell, for the column alignment.
- Line 69 — a cell across the other four columns (`colSpan={4}`): `Row 7: ` plus the reason, and for a problem with row `0` (a problem with the whole file, not one row) only the reason.
- Lines 70–71 — closes the row and the inner loop.
- Line 72 — closes the `Fragment`.
- Line 73 — closes the loop.
- Lines 74–75 — closes the body and the table.
- Lines 76–78 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 06 section 6](../../react/docs/06%20talking%20to%20the%20backend.md#6-uploading-a-file-with-formdata) taught uploading a file with `FormData` and [react doc 06 section 5](../../react/docs/06%20talking%20to%20the%20backend.md#5-websockets-in-the-browser) WebSockets in the browser; [react doc 02 section 1](../../react/docs/02%20state%20and%20events.md#1-usestate) state. Doc 1 [section 13](01%20app%20overview.md#13-importing-a-bank-statement) is the screen. The upload route is `POST /wallets/{id}/imports` in [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes) (it queues `run_import` as a background task), the rules and the progress messages are in [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background). Doc 5 follows a statement import from upload to the last row. Doc 4 traces the Upload button.

---

## 122. `frontend/src/pages/MembersPage.tsx`: screen 11, members, invites and wallet settings

### Simple version

Many small actions, one pattern. Every button runs the same helper, `act`: it optionally asks "are you sure?", runs the API call, shows the error if it fails, and on success calls `reloadAll()` so the whole wallet (people, categories, name) is fetched again. The screen decides **what to show** from your role; the backend decides **what to allow**.

### Real-life example

The club's membership office. The secretary (owner) can change roles, invite people, send a member away or hand over the keys; ordinary members only see the list and may leave; and everyone sees who owes what before anyone leaves.

### Real-world use case

Roles screens in every team product are this: a table, a role dropdown, invite, remove, and a leave button. Keeping every action behind one helper means the error and reload handling is written once.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { useState, type FormEvent } from "react";
  2  import { useNavigate } from "react-router-dom";
  3  
  4  import { api } from "../api/endpoints";
  5  import type { Role } from "../api/types";
  6  import { ErrorBox, Money } from "../components/Feedback";
  7  import { useLoad } from "../hooks/useLoad";
  8  import { useWallet } from "./WalletLayout";
  9  
 10  // screen 11: people, roles, invites, leaving, and (for the owner) the wallet's settings (doc 1 section 6)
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
 35  
 36    const invite = (event: FormEvent) => {
 37      event.preventDefault();
 38      act(async () => {
 39        await api.invite(wallet.id, username, role);
 40        setUsername("");
 41      });
 42    };
 43  
 44    const leave = () =>
 45      act(async () => {
 46        await api.leave(wallet.id);
 47        navigate("/");
 48      }, `Leave ${wallet.name}?`);
 49  
 50    return (
 51      <>
 52        <ErrorBox message={members.error ?? error} />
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
 68                <td>
 69                  {editable && m.role === "member" && (
 70                    <button className="link" onClick={() => act(() => api.transferOwnership(wallet.id, m.user_id), `Make ${m.display_name} the owner? You become a member.`)}>
 71                      Make owner
 72                    </button>
 73                  )}
 74                  {editable && m.role !== "owner" && (
 75                    <button className="link" onClick={() => act(() => api.removeMember(wallet.id, m.user_id), `Remove ${m.display_name}?`)}>Remove</button>
 76                  )}
 77                </td>
 78              </tr>
 79            ))}
 80          </tbody>
 81        </table>
 82        {!owner && !wallet.archived && <button className="secondary" onClick={leave}>Leave this wallet</button>}
 83  
 84        <section className="card">
 85          <h2>Pending invites</h2>
 86          {invites.data?.length === 0 && <p className="muted">None.</p>}
 87          {invites.data?.map((i) => (
 88            <div className="row" key={i.id}>
 89              <span className="grow">@{i.username} as {i.role}, invited by {i.invited_by_name}</span>
 90              {editable && <button className="link" onClick={() => act(() => api.cancelInvite(wallet.id, i.id))}>Cancel</button>}
 91            </div>
 92          ))}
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
103        </section>
104  
105        {owner && (
106          <section className="card">
107            <h2>Wallet settings</h2>
108            {editable && (
109              <>
110                <form className="row" onSubmit={(e) => { e.preventDefault(); act(() => api.updateWallet(wallet.id, { name })); }}>
111                  <input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required />
112                  <button className="secondary">Rename</button>
113                </form>
114                <h3>Categories</h3>
115                {categories.map((c) => (
116                  <div className="row" key={c.id}>
117                    <span className={`grow ${c.hidden ? "muted" : ""}`}>{c.name}{c.hidden && " (hidden)"}</span>
118                    <button className="link" onClick={() => act(() => api.updateCategory(wallet.id, c.id, { hidden: !c.hidden }))}>
119                      {c.hidden ? "Unhide" : "Hide"}
120                    </button>
121                  </div>
122                ))}
123                <form className="row" onSubmit={(e) => { e.preventDefault(); act(async () => { await api.addCategory(wallet.id, newCategory); setNewCategory(""); }); }}>
124                  <input placeholder="new category" value={newCategory} onChange={(e) => setNewCategory(e.target.value)} maxLength={30} required />
125                  <button className="secondary">Add category</button>
126                </form>
127              </>
128            )}
129            <button className="secondary" onClick={() => act(() => api.archiveWallet(wallet.id, !wallet.archived),
130              wallet.archived ? undefined : "Archive this wallet? Nobody can change anything until you reopen it.")}>
131              {wallet.archived ? "Reopen wallet" : "Archive wallet"}
132            </button>
133          </section>
134        )}
135      </>
136    );
137  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`.
- Line 2 — `useNavigate`, to leave the page after leaving the wallet.
- Line 4 — `api`.
- Line 5 — the `Role` type: `owner`, `member` or `viewer`.
- Line 6 — `ErrorBox` and `Money`.
- Line 7 — `useLoad`.
- Line 8 — `useWallet`.
- Line 10 — a comment: screen 11.
- Line 11 — the component.
- Line 12 — from the wallet context: the wallet, the categories, the live `version`, `owner`, `me` and `reloadAll`.
- Line 13 — a comment: the members are loaded here and not taken from the wallet context, because their balances change with every expense.
- Line 14 — loads the members with their balances; again when `wallet.id` or `version` changes.
- Line 15 — loads the pending invites of this wallet, the same way.
- Line 16 — `username`: the text of the invite box.
- Line 17 — `role`: the role chosen for the invite, starting as `member`.
- Line 18 — `newCategory`: the text of the add-category box.
- Line 19 — `name`: the text of the rename box, starting as the wallet's current name.
- Line 20 — `error`.
- Line 21 — `navigate`.
- Line 22 — `editable`: the owner of a wallet that is not archived.
- Line 24 — a comment: `act` runs any change, shows its error if it fails and reloads on success.
- Line 25 — `act(action, confirmText?)`: `action` is a function that returns a promise (the API call); `confirmText` is optional (the `?`).
- Line 26 — if there is a question and the user answers Cancel in `window.confirm`, stop here.
- Line 27 — clears the old error.
- Line 28 — `try {`.
- Line 29 — runs the action and waits for it.
- Line 30 — `reloadAll()` raises both counters of the wallet frame, so the wallet, members, categories and every list reload.
- Lines 31–33 — `catch`: shows the backend's message, for example `Settle up first: Priya's balance is -₹33.33` when someone with a non-zero balance is removed.
- Line 34 — closes the function.
- Line 36 — `invite`, the handler of the invite form.
- Line 37 — stops the browser's reload.
- Line 38 — runs `act` with a small async function (the next three lines).
- Line 39 — `api.invite` sends `POST /wallets/{id}/invites` with the username and role.
- Line 40 — empties the username box.
- Lines 41–42 — closes the function passed to `act` and `invite`.
- Line 44 — `leave`, an arrow function that returns what `act` returns.
- Line 45 — `act` with an async function.
- Line 46 — `api.leave` sends `POST /wallets/{id}/leave`.
- Line 47 — `navigate("/")` goes to my wallets.
- Line 48 — closes the function and gives `act` the question `Leave <the wallet's name>?`.
- Lines 50–51 — `return (` and a fragment.
- Line 52 — the error box, for a failed load or a failed action.
- Lines 53–54 — the table and its header: Person, Role, Balance and an empty column for the buttons.
- Lines 55–56 — the body, and one row per member.
- Line 57 — the row, keyed by user id.
- Line 58 — the display name, `@username` in grey, and ` (you)` for my own row.
- Line 59 — the role cell.
- Line 60 — if I am the editing owner and this member is not the owner, draw a dropdown; otherwise (the `:` on line 65) a plain label.
- Line 61 — the dropdown, showing the member's role; choosing another calls `act` with `api.changeRole` (`PATCH .../members/{id}`). `e.target.value as Role` tells TypeScript that the text is one of the three roles.
- Lines 62–63 — the two choices: `member` and `viewer` (the owner's role is changed only by handing over ownership).
- Line 64 — closes the dropdown.
- Line 65 — the plain label: a `span` whose class is `role` plus the role's name, so the stylesheet can colour it.
- Line 66 — closes the cell.
- Line 67 — the member's balance, signed and coloured.
- Line 68 — the cell for the buttons.
- Line 69 — if I am the editing owner and this member is a `member`, a Make owner button.
- Lines 70–72 — clicking asks `Make Priya the owner? You become a member.` and then calls `api.transferOwnership` (`POST .../transfer-ownership`). The backend accepts only a member as the new owner.
- Line 73 — closes the condition.
- Lines 74–76 — if I am the editing owner and this person is not the owner, a Remove button that asks `Remove Priya?` and calls `api.removeMember` (`DELETE .../members/{id}`).
- Lines 77–81 — closes the cell, the row, the loop, the body and the table.
- Line 82 — for a person who is not the owner and in a wallet that is not archived, a Leave this wallet button, which runs `leave`.
- Lines 84–85 — the invites card and its title.
- Line 86 — `None.` when there are no pending invites.
- Line 87 — one row per invite.
- Line 88 — the row.
- Line 89 — the text `@priya as member, invited by Ravi`.
- Line 90 — a Cancel link for the editing owner, calling `api.cancelInvite` (`DELETE .../invites/{id}`).
- Lines 91–92 — closes the row and the loop.
- Line 93 — the invite form, only for the editing owner.
- Line 94 — the form; its `onSubmit` is `invite`.
- Line 95 — the username box.
- Lines 96–99 — the role dropdown with `as member` and `as viewer`.
- Line 100 — the Invite button.
- Lines 101–103 — closes the form, the condition and the card.
- Line 105 — the settings card is for the owner (even in an archived wallet, so that it can be reopened).
- Lines 106–107 — the card and its title.
- Lines 108–109 — the next part only while the wallet is open, in a fragment.
- Line 110 — the rename form. Its handler is written inline: stop the reload, then `act` with `api.updateWallet(wallet.id, { name })` (`PATCH /wallets/{id}`).
- Line 111 — the name box, at most 50 characters.
- Lines 112–113 — the Rename button and the end of the form.
- Line 114 — the heading `Categories`.
- Line 115 — one row per category.
- Line 116 — the row.
- Line 117 — the name in a `span`; a hidden category is grey and gets ` (hidden)`.
- Lines 118–120 — the Hide / Unhide button, which sends `api.updateCategory(wallet.id, c.id, { hidden: !c.hidden })`: the opposite of the current value.
- Lines 121–122 — closes the row and the loop.
- Line 123 — the add-category form, with an inline handler: stop the reload, then `act` with an async function that adds the category and empties the box.
- Line 124 — the box, at most 30 characters.
- Lines 125–126 — the Add category button and the end of the form.
- Lines 127–128 — closes the fragment and the condition.
- Lines 129–130 — the archive button. It calls `act(() => api.archiveWallet(wallet.id, !wallet.archived), question)` (`PUT /wallets/{id}/archive` with the opposite of the current value); the question is `undefined` (no question) when reopening and `Archive this wallet? Nobody can change anything until you reopen it.` when archiving.
- Line 131 — the button's text: `Reopen wallet` or `Archive wallet`.
- Lines 132–137 — closes the button, the card, the condition, the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 4](../../react/docs/02%20state%20and%20events.md#4-passing-callbacks-down) taught callbacks, [react doc 03 section 5](../../react/docs/03%20effects%20and%20loading%20data.md#5-loading-and-error-states) loading states and [react doc 04 section 5](../../react/docs/04%20routing.md#5-link-and-usenavigate) `useNavigate`. Doc 1 [section 6](01%20app%20overview.md#6-wallets-and-invites) is the screen and [section 3](01%20app%20overview.md#3-roles-owner-member-and-viewer) the roles. The rules (a zero balance before leaving, ownership handover, one pending invite per person) are in [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites) and [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard); the routes are in [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes) and [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes). The person who receives an invite accepts it on [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form). Doc 4 traces Invite, Make owner and Archive.

---

## 123. `frontend/src/pages/ActivityPage.tsx`: screen 12, the activity history

### Simple version

The simplest list screen in the app: two filter values and a page number kept in **state**, one load that depends on all of them, and a list. Unlike the expenses screen, the filters are not in the address, so a refresh starts again at "Everyone, every kind, page 1". Changing a filter always puts the page back to 1, because page 3 of a different search may not exist.

### Real-life example

A ship's logbook that nobody may erase: every line says who did what and when, and you can ask to see only one sailor's lines or only the lines about the cargo.

### Real-world use case

An audit trail screen ("who changed this, and from what to what") is needed in anything that handles money or permissions, and a filter by person and by kind is the first thing people ask for.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState } from "react";
 2  
 3  import { api } from "../api/endpoints";
 4  import { ErrorBox, Pager } from "../components/Feedback";
 5  import { useLoad } from "../hooks/useLoad";
 6  import { formatDateTime } from "../lib/dates";
 7  import { useWallet } from "./WalletLayout";
 8  
 9  // the kinds of change you can filter by; "expense" matches expense.added, .edited and .deleted
10  const KINDS = ["expense", "settlement", "budget", "recurring", "import", "member", "invite", "category", "wallet"];
11  
12  // screen 12: the wallet's permanent history, newest first, 30 per page (doc 1 section 14)
13  export function ActivityPage() {
14    const { wallet, members, version } = useWallet();
15    const [actor, setActor] = useState<number | undefined>();
16    const [kind, setKind] = useState<string | undefined>();
17    const [page, setPage] = useState(1);
18    const { data, error } = useLoad(() => api.activity(wallet.id, { actor_id: actor, action: kind }, page), [wallet.id, actor, kind, page, version]);
19  
20    return (
21      <>
22        <div className="row">
23          <select value={actor ?? ""} onChange={(e) => { setActor(Number(e.target.value) || undefined); setPage(1); }}>
24            <option value="">Everyone</option>
25            {members.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
26          </select>
27          <select value={kind ?? ""} onChange={(e) => { setKind(e.target.value || undefined); setPage(1); }}>
28            <option value="">Every kind of change</option>
29            {KINDS.map((k) => <option key={k} value={k}>{k}</option>)}
30          </select>
31        </div>
32        <ErrorBox message={error} />
33        <ul className="timeline">
34          {data?.items.map((a) => (
35            <li key={a.id}>
36              <span className="muted">{formatDateTime(a.created_at)}</span> {a.summary}
37              {/* an edit's old and new values: "amount: ₹900.00 → ₹950.00" */}
38              {Object.entries(a.changes).map(([field, [before, after]]) => (
39                <div key={field} className="change">{field}: {String(before)} → {String(after)}</div>
40              ))}
41            </li>
42          ))}
43        </ul>
44        {data && <Pager page={page} total={data.total} pageSize={data.page_size} onPage={setPage} />}
45      </>
46    );
47  }
```

**What each line does:**

- Line 1 — `useState`.
- Line 3 — `api`.
- Line 4 — `ErrorBox` and `Pager`.
- Line 5 — `useLoad`.
- Line 6 — `formatDateTime`.
- Line 7 — `useWallet`.
- Line 9 — a comment: the kinds of change you can filter by; `expense` matches `expense.added`, `expense.edited` and `expense.deleted`.
- Line 10 — `KINDS`: the nine words. The backend keeps only rows whose `action` **starts with** the chosen word.
- Line 12 — a comment: screen 12.
- Line 13 — the component.
- Line 14 — from the wallet context: the wallet, the members (for the person dropdown) and the live `version`.
- Line 15 — `actor`: the chosen person's id, or `undefined` for everyone. `useState<number | undefined>()` starts as `undefined`.
- Line 16 — `kind`: the chosen word, or `undefined`.
- Line 17 — `page`, starting at 1.
- Line 18 — loads `api.activity(wallet.id, { actor_id: actor, action: kind }, page)`, again when any of the five values in the list changes. It gives `data` and `error`. The filters that are `undefined` are skipped when the request's address is built.
- Lines 20–21 — `return (` and a fragment.
- Line 22 — a row for the two dropdowns.
- Line 23 — the person dropdown. Its value is `actor ?? ""` (an empty string selects `Everyone`). On change it stores `Number(e.target.value) || undefined` (the id, or `undefined` for the empty choice) and sets the page back to 1.
- Line 24 — the first choice, `Everyone`, with the empty value.
- Line 25 — one choice per member.
- Line 26 — closes the dropdown.
- Line 27 — the kind dropdown, the same way: the text, or `undefined` for the empty choice, and back to page 1.
- Line 28 — the first choice, `Every kind of change`.
- Line 29 — one choice per word in `KINDS`.
- Lines 30–31 — closes the dropdown and the row.
- Line 32 — the error box.
- Line 33 — the list.
- Line 34 — one line per activity of this page.
- Line 35 — the item, keyed by the activity's id.
- Line 36 — the time in grey and then the summary the service wrote, like `Ravi edited "Groceries"`.
- Line 37 — a comment: an edit's old and new values.
- Line 38 — `Object.entries(a.changes)` turns the changes object into pairs; each is destructured into the field's name and a pair `[before, after]`.
- Line 39 — one small line per changed field, like `amount: ₹900.00 → ₹950.00`; `String(...)` turns the values into text.
- Line 40 — closes the loop.
- Lines 41–43 — closes the item, the loop and the list.
- Line 44 — the page buttons, drawn once `data` has arrived; `onPage={setPage}` passes the state's setter straight in.
- Lines 45–47 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 1](../../react/docs/02%20state%20and%20events.md#1-usestate) taught state, [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) why every value that the load reads is in the dependency list, and [react doc 01 section 5](../../react/docs/01%20react%20and%20typescript%20basics.md#5-lists-and-keys) lists and keys. Doc 1 [section 14](01%20app%20overview.md#14-activity-history) is the screen. The backend is `GET /wallets/{id}/activity` in [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) and `ACTIVITY_PAGE_SIZE = 30` in [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell); the lines are written by `record()` in each service. Doc 5 follows the audit trail from the write to this screen.

---

## 124. `frontend/src/pages/NotificationsPage.tsx`: screen 13, notifications

### Simple version

This page lives outside any one wallet: a notification can come from any wallet you belong to. It shares a counter with the bell in the top bar through a **context**: when a live message arrives, the bell's `version` rises, and this page (which lists `bell.version` in its dependencies) reloads itself. When the user reads something, the page tells the bell to refresh its number.

### Real-life example

A mail inbox. Unread lines stand out; clicking one opens it and takes the highlight off; "Mark all as read" clears them all at once.

### Real-world use case

Notification lists with an unread count and a link to the thing that caused them are in every app; the key trick is keeping the **count in the toolbar** and the **list on the page** in step.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useNavigate } from "react-router-dom";
 2  
 3  import { api } from "../api/endpoints";
 4  import type { Notification } from "../api/types";
 5  import { useBell } from "../auth/BellContext";
 6  import { ErrorBox } from "../components/Feedback";
 7  import { useLoad } from "../hooks/useLoad";
 8  import { formatDateTime } from "../lib/dates";
 9  
10  // screen 13: notifications across all wallets (doc 1 section 15)
11  export function NotificationsPage() {
12    const bell = useBell();
13    const { data, error, reload } = useLoad(() => api.notifications(), [bell.version]);
14    const navigate = useNavigate();
15  
16    // clicking one marks it read and opens the screen it links to
17    const open = async (n: Notification) => {
18      if (!n.read) await api.markRead(n.id);
19      bell.refresh();
20      if (n.link) navigate(n.link);
21      else reload();
22    };
23  
24    const readAll = async () => {
25      await api.markAllRead();
26      bell.refresh();
27      reload();
28    };
29  
30    return (
31      <>
32        <div className="row">
33          <h1 className="grow">Notifications</h1>
34          <button className="secondary" onClick={readAll} disabled={!data?.unread}>Mark all as read</button>
35        </div>
36        <ErrorBox message={error} />
37        {data?.items.length === 0 && <p className="muted">Nothing yet.</p>}
38        <ul className="notifications">
39          {data?.items.map((n) => (
40            <li key={n.id} className={n.read ? "" : "unread"} onClick={() => open(n)}>
41              <span className="muted">{formatDateTime(n.created_at)}</span> {n.message}
42            </li>
43          ))}
44        </ul>
45      </>
46    );
47  }
```

**What each line does:**

- Line 1 — `useNavigate`.
- Line 3 — `api`.
- Line 4 — the `Notification` type.
- Line 5 — `useBell`, the custom hook that reads the bell's context.
- Line 6 — `ErrorBox`.
- Line 7 — `useLoad`.
- Line 8 — `formatDateTime`.
- Line 10 — a comment: screen 13, notifications across all wallets.
- Line 11 — the component.
- Line 12 — `bell`: the context's value, `{ unread, version, refresh }`.
- Line 13 — loads `api.notifications()`, which answers `{ items, unread }`. The list says `[bell.version]`, so it loads again whenever a live message raises the bell's version. `reload` loads it right now.
- Line 14 — `navigate`.
- Line 16 — a comment: clicking one marks it read and opens the screen it links to.
- Line 17 — `open(n)`, run when a notification is clicked.
- Line 18 — if it is not read yet, `api.markRead` sends `POST /notifications/{id}/read` and waits.
- Line 19 — `bell.refresh()` reloads the top bar's own copy, so its number goes down.
- Line 20 — if the notification has a `link` (like `/wallets/1/balances`), go there.
- Line 21 — otherwise just reload this list.
- Line 22 — closes the function.
- Line 24 — `readAll`, the handler of the button.
- Line 25 — `api.markAllRead` sends `POST /notifications/read-all`.
- Line 26 — refreshes the bell.
- Line 27 — reloads this list.
- Line 28 — closes the function.
- Lines 30–31 — `return (` and a fragment.
- Line 32 — a row for the title and the button.
- Line 33 — the title, taking the free space.
- Line 34 — the Mark all as read button, disabled when `data.unread` is 0 or the list has not loaded.
- Line 35 — closes the row.
- Line 36 — the error box.
- Line 37 — if the list is empty: `Nothing yet.`
- Line 38 — the list.
- Line 39 — one line per notification.
- Line 40 — the item: unread ones get the class `unread` (a coloured bar on the left and heavier text), and clicking runs `open(n)`.
- Line 41 — the time in grey and the message.
- Lines 42–44 — closes the item, the loop and the list.
- Lines 45–47 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 05 section 2](../../react/docs/05%20context%20and%20custom%20hooks.md#2-createcontext-and-usecontext) taught `useContext` and [react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) the provider; the bell is [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar) and its live connection is `/ws/me` ([`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints)). Doc 1 [section 15](01%20app%20overview.md#15-notifications) is the screen. Notifications are written by `notify()` in the services and sent live after the commit. Doc 5 follows a notification from the service to the bell.

---

## 125. `frontend/src/pages/ProfilePage.tsx`: screen 14, your profile

### Simple version

Two independent forms on one page that share the same three jobs: send, say "done", or show the error. Instead of repeating that in each form, one helper `run` does it, and each form only says **which call** to make and **which message** to show.

### Real-life example

The counter at the club where you change the name on your card or ask for a new pin; either way the clerk tells you "done" or tells you what was wrong.

### Real-world use case

Account settings pages are this, with more forms. Writing one helper for "run, then say done or the error" keeps every form's code short and every message in the same place.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { useState, type FormEvent } from "react";
 2  
 3  import { api } from "../api/endpoints";
 4  import { useAuth } from "../auth/AuthContext";
 5  import { ErrorBox } from "../components/Feedback";
 6  
 7  // screen 14: profile; change display name or password (doc 1 section 5)
 8  export function ProfilePage() {
 9    const { user, setUser } = useAuth();
10    const [name, setName] = useState(user?.display_name ?? "");
11    const [oldPassword, setOldPassword] = useState("");
12    const [newPassword, setNewPassword] = useState("");
13    const [message, setMessage] = useState<string | null>(null);
14    const [error, setError] = useState<string | null>(null);
15  
16    // runs an api call, then shows done or the error
17    const run = async (event: FormEvent, action: () => Promise<void>, done: string) => {
18      event.preventDefault();
19      setError(null);
20      setMessage(null);
21      try {
22        await action();
23        setMessage(done);
24      } catch (err) {
25        setError((err as Error).message);
26      }
27    };
28  
29    return (
30      <>
31        <h1>Profile</h1>
32        <p>Username <b>{user?.username}</b> · {user?.email}</p>
33        {message && <p className="notice">{message}</p>}
34        <ErrorBox message={error} />
35        <form className="card" onSubmit={(e) => run(e, async () => setUser(await api.updateMe(name)), "Display name saved")}>
36          <h2>Display name</h2>
37          <label>Display name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
38          <button>Save</button>
39        </form>
40        <form className="card" onSubmit={(e) => run(e, async () => {
41          await api.changePassword(oldPassword, newPassword);
42          setOldPassword("");
43          setNewPassword("");
44        }, "Password changed")}>
45          <h2>Password</h2>
46          <label>Current password<input type="password" value={oldPassword} onChange={(e) => setOldPassword(e.target.value)} required /></label>
47          <label>New password<input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} minLength={8} required /></label>
48          <button>Change password</button>
49        </form>
50      </>
51    );
52  }
```

**What each line does:**

- Line 1 — `useState`, and `FormEvent`.
- Line 3 — `api`.
- Line 4 — `useAuth`, to read the logged-in user.
- Line 5 — `ErrorBox`.
- Line 7 — a comment: screen 14.
- Line 8 — the component.
- Line 9 — `user` and `setUser` from the auth context. `setUser` replaces the user everywhere the context is read.
- Line 10 — `name`: the display-name box, starting as the user's current name (or empty).
- Line 11 — `oldPassword`, the current-password box.
- Line 12 — `newPassword`, the new-password box.
- Line 13 — `message`: a "done" text or `null`.
- Line 14 — `error`: an error text or `null`.
- Line 16 — a comment: `run` runs an API call and then shows done or the error.
- Line 17 — `run(event, action, done)`: the form's submit event, a function that returns a promise, and the text to show on success.
- Line 18 — stops the browser's reload.
- Lines 19–20 — clears the old error and the old message.
- Line 21 — `try {`.
- Line 22 — runs the call and waits.
- Line 23 — shows the done text.
- Lines 24–26 — `catch`: shows the error's message, for example `The old password is incorrect`.
- Line 27 — closes the function.
- Lines 29–30 — `return (` and a fragment.
- Line 31 — the heading.
- Line 32 — the username in bold and the email.
- Line 33 — the done message, drawn only if there is one (class `notice`).
- Line 34 — the error box.
- Line 35 — the display-name form. Its handler calls `run` with a function that sends `api.updateMe(name)` (`PATCH /auth/me`) and gives the user it answers to `setUser`, and with the text `Display name saved`. Because the context is updated, every place that reads the user shows the new name without a reload.
- Lines 36–37 — the title and the box (at most 50 characters).
- Line 38 — the Save button.
- Line 39 — closes the form.
- Lines 40–44 — the password form. `run` is called with a function that sends `api.changePassword(oldPassword, newPassword)` (`POST /auth/me/password`), then empties both boxes, and with the text `Password changed`. The box is emptied only after success, because an exception on line 41 skips lines 42 and 43.
- Line 45 — the title.
- Line 46 — the current-password box, `type="password"` hides the letters.
- Line 47 — the new-password box; `minLength={8}` makes the browser refuse a short one (the backend checks 8 to 72).
- Line 48 — the button.
- Line 49 — closes the form.
- Lines 50–52 — closes the fragment, the return and the function.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) taught controlled inputs and [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app) holds `user` and `setUser`. Doc 1 [section 5](01%20app%20overview.md#5-signing-up-and-logging-in) is the screen. The routes are `PATCH /auth/me` and `POST /auth/me/password` in [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes); the password rules (at least 8 characters, and the old password must match) are in [`backend/app/schemas/auth.py`](03%20code%20walkthrough_3.md#30-backendappschemasauthpy-register-login-and-profile-shapes) and [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password).

---
