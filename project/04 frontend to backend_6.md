# Shared Wallet, doc 4 of 5: from the button to the database and back (part 6 of 6)

This is part 6 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **screens 12 to 14, the frame around them, and the index of functions**.

**All the parts of doc 4:**

- [part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request](04%20frontend%20to%20backend_1.md)
- [part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard](04%20frontend%20to%20backend_2.md)
- [part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form](04%20frontend%20to%20backend_3.md)
- [part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills](04%20frontend%20to%20backend_4.md)
- [part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings](04%20frontend%20to%20backend_5.md)
- **part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions** (this part)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What happens when I use "Opening the Activity tab" on screen 12? → [Screen 12: Activity](#17-screen-12-activity)
- What happens when I use "Filtering the activity (person, then kind)" on screen 12? → [Screen 12: Activity](#17-screen-12-activity)
- What happens when I use "Opening Notifications (the bell)" on screen 13? → [Screen 13: Notifications](#18-screen-13-notifications)
- What happens when I use "Clicking one notification" on screen 13? → [Screen 13: Notifications](#18-screen-13-notifications)
- What happens when I use "Mark all as read button" on screen 13? → [Screen 13: Notifications](#18-screen-13-notifications)
- What happens when I use "Save (display name) button" on screen 14? → [Screen 14: Profile](#19-screen-14-profile)
- What happens when I use "Change password button (wrong old password)" on screen 14? → [Screen 14: Profile](#19-screen-14-profile)
- What happens when I use "Change password button (correct)" on screen 14? → [Screen 14: Profile](#19-screen-14-profile)
- What happens when I use "Dismiss (budget banner) link" on screen 15? → [Screen 15: The frame around every screen](#20-screen-15-the-frame-around-every-screen)
- What happens when I use "Log out button" on screen 15? → [Screen 15: The frame around every screen](#20-screen-15-the-frame-around-every-screen)
- What happens when I use "A request with an expired token" on screen 15? → [Screen 15: The frame around every screen](#20-screen-15-the-frame-around-every-screen)
- What happens when I use "Log in again, back to the page you wanted" on screen 15? → [Screen 15: The frame around every screen](#20-screen-15-the-frame-around-every-screen)
- What happens when I use "A person outside the wallet opens its address" on screen 15? → [Screen 15: The frame around every screen](#20-screen-15-the-frame-around-every-screen)
- Where is a function from a trace explained, and what does it do? → [the index](#21-index-of-every-function-that-appears-in-the-traces)

---

## 17. Screen 12: Activity

### Simple version

The Activity tab is the wallet's diary: one line for every change anybody ever made, newest first, 30 lines to a page. Two boxes narrow it down to one person or one kind of change.

### Real-life example

The logbook that hangs next to the fuse box of a flat: who changed what, and when. Nobody can tear a page out.

### Real-world use case

An audit trail. When two people disagree about "who changed this amount?", the answer is a line in a table that no screen of the app can edit or delete.

### Technical deep dive

The page only **reads**. Every other button in this doc writes a line into this history as a side effect (`BaseService.record`); this page is the one that shows them. The filters are plain state of the page (they are not in the address bar, unlike the filters of the Expenses tab), and the list is loaded again whenever a filter, the page number or the wallet's `version` changes.

**47. Opening the Activity tab**

Ravi opens the Activity tab. By now the wallet has 55 history lines, from the creation of the wallet to the moment it was reopened.

**The code:** from [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), lines 13 to 18:

```text
13  export function ActivityPage() {
14    const { wallet, members, version } = useWallet();
15    const [actor, setActor] = useState<number | undefined>();
16    const [kind, setKind] = useState<string | undefined>();
17    const [page, setPage] = useState(1);
18    const { data, error } = useLoad(() => api.activity(wallet.id, { actor_id: actor, action: kind }, page), [wallet.id, actor, kind, page, version]);
```

**The code:** from [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), lines 33 to 44:

```text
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
```

**The code:** from [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), lines 29 to 34:

```text
29  @router.get("/wallets/{wallet_id}/activity", response_model=Page[ActivityOut])
30  async def activity(access: Access, service: Annotated[ActivityService, Depends(get_activity)],
31                     actor_id: int | None = None, action: Annotated[str | None, Query(max_length=40)] = None,
32                     page: Annotated[int, Query(ge=1)] = 1):
33      """ the wallet's history, newest first, 30 per page """
34      return await service.page(access, actor_id, action, page)
```

**The code:** from [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), lines 18 to 23:

```text
18      async def page(self, access: WalletAccess, actor_id: int | None, action: str | None, page: int) -> Page[ActivityOut]:
19          """ newest first, 30 per page, optionally for one person or one kind of change """
20          rows, total = await ActivityRepository(self.db).page(access.wallet.id, actor_id, action, page, ACTIVITY_PAGE_SIZE)
21          items = [ActivityOut(id=a.id, actor_id=a.actor_id, actor_name=name or "Shared Wallet", action=a.action, entity_type=a.entity_type,
22                               entity_id=a.entity_id, summary=a.summary, changes=a.changes, created_at=a.created_at) for a, name in rows]
23          return Page[ActivityOut](items=items, total=total, page=page, page_size=ACTIVITY_PAGE_SIZE)
```

**The code:** from [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), lines 19 to 29:

```text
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
```

**What each part does:**

- Lines 15 to 17: three pieces of state: `actor` (a person, or `undefined` for everybody), `kind` (a kind of change, or `undefined`) and `page` (starts at 1).
- Line 18: one load: `api.activity(wallet.id, { actor_id: actor, action: kind }, page)`. The list of values after it (`wallet.id, actor, kind, page, version`) is what makes the page load again when any of them changes. The helper `query()` of `client.ts` leaves out an empty filter, so the request is `GET /wallets/1/activity?page=1`.
- Lines 24 and 25: the first box has `Everyone` and then one option per member of the wallet, taken from the wallet context (`members`), so no request is needed for it.
- Lines 28 and 29: the second box has `Every kind of change` and the nine kinds of line 10.
- Lines 34 to 41: one `<li>` per line: the time (`formatDateTime`), the `summary` text, and, for lines that have `changes`, one small row per changed field, written `field: before → after` (lines 38 to 40).
- Line 44: the pager `Page 1 of 2 (55 in all)`, drawn once the data has arrived.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/activity?page=1`*

```text
GET http://localhost:8000/wallets/1/activity?page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/activity?page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_activity()    [app/api/history.py:14]
18    BaseService.__init__()    [app/services/base.py:53]
19    -> ActivityService
20  activity(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ActivityService, actor_id=None, action=None, page=1)    [app/api/history.py:29]
21    ActivityService.page(access=WalletAccess(wallet=1, user=1, role=OWNER), actor_id=None, action=None, page=1)    [app/services/history.py:18]
22      ActivityRepository.page(wallet_id=1, actor_id=None, action=None, page=1, page_size=30)    [app/repositories/history.py:19]
23        SQL  SELECT count(*) AS count_1 FROM (SELECT activity.id AS id, activity.wallet_id AS wallet_id, activity.actor_id AS actor_id, activity.action AS action, activity.entity_type AS entity_type, activity.entity_id AS entity_id, activity.summary AS summary, activity...
24             params (1)
25        SQL  SELECT activity.id, activity.wallet_id, ... (10 columns) FROM activity LEFT OUTER JOIN users ON users.id = activity.actor_id WHERE activity.wallet_id = $1::INTEGER ORDER BY activity.id DESC LIMIT $2::INTEGER OFFSET $3::INTEGER
26             params (1, 30, 0)
27        -> ([(Activity(id=55), 'Ravi'), (Activity(id=54), 'Ravi'), (Activity(id=53), 'Ravi'), (Activity(id=52), 'Ravi'), ...], 55)
28      -> Page[ActivityOut](items=[{id: 55, actor_id: 1, actor_name: 'Ravi', action: 'wallet.reopened', ...}, {id: 54, actor_id...)
29    -> Page[ActivityOut](items=[{id: 55, actor_id: 1, actor_name: 'Ravi', action: 'wallet.reopened', ...}, {id: 54, actor_id...)
30  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
31  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_activity` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 14): one service per request
- Line 20 — `activity` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 29): the wallet's history, newest first, 30 per page
- Line 21 — `ActivityService.page` ([`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 18): newest first, 30 per page, optionally for one person or one kind of change
- Line 22 — `ActivityRepository.page` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 19): one page of history (newest first) with each actor's name, and the total count
- Line 23 — SQL `SELECT count(*) AS count_1 FROM (SELECT activity.id AS id, activity.wallet_id AS wallet_id, activity.actor_id AS actor_id, activity.action AS action, ...`: counts the rows of `activity` that the same search would return, **without** the page limit: the number the pager needs for "N in all" (the recorder shortens the long list of columns inside the brackets).
- Line 25 — SQL `SELECT activity.id, activity.wallet_id, ... (10 columns) FROM activity LEFT OUTER JOIN users ON users.id = activity.actor_id WHERE activity.wallet_id ...`: reads rows of `activity` where activity.wallet_id = $1::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 70d39a85
x-process-time: 10.8ms

{"items":[{"id":55,"actor_id":1,"actor_name":"Ravi","action":"wallet.reopened","entity_type":"wallet","entity_id":1,"summary":"Ravi reopened the wallet","changes":{"archived":[true,false]},"created_at":"2026-12-14T16:21:12.726822Z"},{"id":54,"actor_id":1,"actor_name":"Ravi","action":"wallet.archived","entity_type":"wallet","entity_id":1,"summary":"Ravi archived the wallet","changes":{"archived":[false,true]},"created ... (7011 characters in all)
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | ravi | `GET /wallets/1/activity?page=1` | 200 | 31 | 5 | button 47 ("Opening the Activity tab") |

**What to notice:**

- `GET /wallets/1/activity?page=1` returns `{"items":[...30 lines...],"total":55,"page":1,"page_size":30}`. The first item is `wallet.reopened` with `"changes":{"archived":[true,false]}`: the screen shows it as `archived: true → false`.
- The trace (31 lines) is the usual path: `get_current_user`, `get_wallet_access` (this person must be in the wallet, any role may read the history), then the route `activity`, `ActivityService.page` and `ActivityRepository.page`. The repository sends **two** statements: a `SELECT count(*)` over the same query (for the total, which feeds the pager) and the `SELECT activity.* ... LEFT OUTER JOIN users` for the 30 lines, with `ORDER BY activity.id DESC` (newest first), `LIMIT 30` and `OFFSET (page - 1) * 30`. The join brings in the author's name; `LEFT` means a line whose author no longer exists is still listed, with the name `Shared Wallet` (service line 21).
- Nothing here writes, so the trace ends with `ROLLBACK`.
- The request is sent twice in development (`StrictMode`); the second has the same shape.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/activity
Flat 302B OWNER [tabs] Everyone Ravi Arjun Priya Every kind of change expense settlement budget recurring import member invite category wallet 14 Dec 2026, 4:21 pm Ravi reopened the wallet archived: true → false 14 Dec 2026, 4:21 pm Ravi archived the wallet archived: false → true 14 Dec 2026, 4:21 pm Ravi changed the category Pets hidden: false → true 14 Dec 2026, 4:21 pm Ravi added the category Pets 14 Dec 2026, 4:21 pm Ravi changed the wallet's details name: Flat 302 → Flat 302B 14 Dec 2026, 4:21 pm Ravi removed Meera 14 Dec 2026, 4:20 pm Ravi made Meera a viewer role: member → viewer 14 Dec 2026, 4:20 pm Meera joined as member 14 Dec 2026, 4:20 pm Ravi invited Meera as member 14 Dec 2026, 4:20 pm Arjun imported statement.csv: 3 added, 2 skipped 14 Dec 2026, 4:20 pm Arjun started importing statement.csv 14 Dec 2026, 4:20 pm Ravi stopped the recurring bill "Rent" status: active → stoppe ...
```

**48. Filtering the activity (person, then kind)**

Ravi picks `Arjun` in the first box and then `settlement` in the second.

**The code:** from [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), lines 22 to 31:

```text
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
```

**The code:** from [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), lines 21 to 26:

```text
21          query = select(Activity, User.display_name).outerjoin(User, User.id == Activity.actor_id).where(Activity.wallet_id == wallet_id)
22          if actor_id:
23              query = query.where(Activity.actor_id == actor_id)
24          if action:
25              # "expense" matches expense.added, expense.edited and expense.deleted
26              query = query.where(Activity.action.startswith(action))
```

**What each part does:**

- Line 23: the person box. `onChange` sets `actor` to the chosen number (`Number(e.target.value) || undefined` turns the empty `Everyone` option into `undefined`) and `setPage(1)`, so a filter never leaves you on page 7 of a list that now has one page.
- Line 27: the kind box does the same with `kind`.
- Each change of state loads the list again (line 18), with the new values in the request.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `GET /wallets/1/activity?actor_id=3&page=1`*

```text
GET http://localhost:8000/wallets/1/activity?actor_id=3&page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/activity?actor_id=3&page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_activity()    [app/api/history.py:14]
18    BaseService.__init__()    [app/services/base.py:53]
19    -> ActivityService
20  activity(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ActivityService, actor_id=3, action=None, page=1)    [app/api/history.py:29]
21    ActivityService.page(access=WalletAccess(wallet=1, user=1, role=OWNER), actor_id=3, action=None, page=1)    [app/services/history.py:18]
22      ActivityRepository.page(wallet_id=1, actor_id=3, action=None, page=1, page_size=30)    [app/repositories/history.py:19]
23        SQL  SELECT count(*) AS count_1 FROM (SELECT activity.id AS id, activity.wallet_id AS wallet_id, activity.actor_id AS actor_id, activity.action AS action, activity.entity_type AS entity_type, activity.entity_id AS entity_id, activity.summary AS summary, activity...
24             params (1, 3)
25        SQL  SELECT activity.id, activity.wallet_id, ... (10 columns) FROM activity LEFT OUTER JOIN users ON users.id = activity.actor_id WHERE activity.wallet_id = $1::INTEGER AND activity.actor_id = $2::INTEGER ORDER BY activity.id DESC LIMIT $3::INTEGER OFFSET $4::IN...
26             params (1, 3, 30, 0)
27        -> ([(Activity(id=46), 'Arjun'), (Activity(id=45), 'Arjun'), (Activity(id=38), 'Arjun'), (Activity(id=5), 'Arjun')], 4)
28      -> Page[ActivityOut](items=[{id: 46, actor_id: 3, actor_name: 'Arjun', action: 'import.finished', ...}, {id: 45, actor_i...)
29    -> Page[ActivityOut](items=[{id: 46, actor_id: 3, actor_name: 'Arjun', action: 'import.finished', ...}, {id: 45, actor_i...)
30  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
31  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 23e9bf37
x-process-time: 15.1ms

{"items":[{"id":46,"actor_id":3,"actor_name":"Arjun","action":"import.finished","entity_type":"import","entity_id":1,"summary":"Arjun imported statement.csv: 3 added, 2 skipped","changes":{},"created_at":"2026-12-14T16:20:51.320754Z"},{"id":45,"actor_id":3,"actor_name":"Arjun","action":"import.started","entity_type":"import","entity_id":1,"summary":"Arjun started importing statement.csv","changes":{},"created_at":"20 ... (889 characters in all)
```

*Request 2: ravi → `GET /wallets/1/activity?actor_id=3&action=settlement&page=1`*

```text
GET http://localhost:8000/wallets/1/activity?actor_id=3&action=settlement&page=1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/activity?actor_id=3&action=settlement&page=1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
17  get_activity()    [app/api/history.py:14]
18    BaseService.__init__()    [app/services/base.py:53]
19    -> ActivityService
20  activity(access=WalletAccess(wallet=1, user=1, role=OWNER), service=ActivityService, actor_id=3, action='settlement', page=1)    [app/api/history.py:29]
21    ActivityService.page(access=WalletAccess(wallet=1, user=1, role=OWNER), actor_id=3, action='settlement', page=1)    [app/services/history.py:18]
22      ActivityRepository.page(wallet_id=1, actor_id=3, action='settlement', page=1, page_size=30)    [app/repositories/history.py:19]
23        SQL  SELECT count(*) AS count_1 FROM (SELECT activity.id AS id, activity.wallet_id AS wallet_id, activity.actor_id AS actor_id, activity.action AS action, activity.entity_type AS entity_type, activity.entity_id AS entity_id, activity.summary AS summary, activity...
24             params (1, 3, 'settlement')
25        SQL  SELECT activity.id, activity.wallet_id, ... (10 columns) FROM activity LEFT OUTER JOIN users ON users.id = activity.actor_id WHERE activity.wallet_id = $1::INTEGER AND activity.actor_id = $2::INTEGER AND (activity.action LIKE $3::VARCHAR || '%') ORDER BY ac...
26             params (1, 3, 'settlement', 30, ...)
27        -> ([(Activity(id=38), 'Arjun')], 1)
28      -> Page[ActivityOut](items=[{id: 38, actor_id: 3, actor_name: 'Arjun', action: 'settlement.recorded', ...}], total=1, pa...)
29    -> Page[ActivityOut](items=[{id: 38, actor_id: 3, actor_name: 'Arjun', action: 'settlement.recorded', ...}], total=1, pa...)
30  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
31  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: a8b40477
x-process-time: 16.2ms

{"items":[{"id":38,"actor_id":3,"actor_name":"Arjun","action":"settlement.recorded","entity_type":"settlement","entity_id":1,"summary":"Arjun paid Ravi ₹456.53","changes":{},"created_at":"2026-12-14T16:20:36.909881Z"}],"total":1,"page":1,"page_size":30}
```

**What to notice:**

- First request: `GET /wallets/1/activity?actor_id=3&page=1` returns `"total":4`. Second: `GET /wallets/1/activity?actor_id=3&action=settlement&page=1` returns `"total":1`: `Arjun paid Ravi ₹456.53` (`settlement.recorded`). The screen afterwards shows that one line and the pager `Page 1 of 1 (1 in all)`.
- The two filters are two `where` conditions added to the same query (repository lines 22 to 26): `Activity.actor_id == 3` and `Activity.action.startswith("settlement")`. The name of a kind is only the **start** of the action text, so `settlement` finds `settlement.recorded` and `settlement.deleted`, and `expense` finds `expense.added`, `expense.edited` and `expense.deleted` (the comment on line 25 of the repository).
- The count in the trace (`4` for the first request) is computed from the filtered query, not from the whole table, which is why the pager is right after a filter.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/activity
Flat 302B OWNER [tabs] Everyone Ravi Arjun Priya Every kind of change expense settlement budget recurring import member invite category wallet 14 Dec 2026, 4:20 pm Arjun paid Ravi ₹456.53 Previous Page 1 of 1 (1 in all) Next
```

### Connecting back

[`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history) is explained line by line in doc 3; the route is [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), the service [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell) and the SQL [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications). How a line gets into the table is explained at button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)), where the `record` call is in the trace.

---

## 18. Screen 13: Notifications

### Simple version

A list of short messages for **one person**, across all of their wallets: "Ravi added Tea 21", "Arjun imported statement.csv". An unread one is highlighted; clicking one marks it read and takes you to the screen it is about.

### Real-life example

The sticky notes a flatmate leaves on your door: each says one thing, and each tells you where to look.

### Real-world use case

Every collaborative app has a bell. The design choice worth noticing is that the backend **saves** each message (so it is still there tomorrow) and **also** pushes it live (so the number changes while you watch).

### Technical deep dive

Two parts of the frame share this data. The **bell** in the top bar (`BellProvider`) loads the list to get the unread number and listens to `/ws/me`; this page loads the list again to draw it. Whenever a live notification arrives, the bell's `version` goes up, and this page, which has `bell.version` in its list of loads, reloads too.

**The code:** from [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), lines 17 to 24:

```text
17  export function BellProvider({ children }: { children: ReactNode }) {
18    const [version, setVersion] = useState(0);
19    const { data, reload } = useLoad(() => api.notifications(), [version]);
20    useSocket("/ws/me", () => setVersion((v) => v + 1));
21    return (
22      <BellContext.Provider value={{ unread: data?.unread ?? 0, version, refresh: reload }}>{children}</BellContext.Provider>
23    );
24  }
```

**49. Opening Notifications (the bell)**

Priya clicks `Notifications` in the top bar. She has 24 unread messages; the newest ones are about Ravi's tea expenses.

**The code:** from [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), lines 11 to 14:

```text
11  export function NotificationsPage() {
12    const bell = useBell();
13    const { data, error, reload } = useLoad(() => api.notifications(), [bell.version]);
14    const navigate = useNavigate();
```

**The code:** from [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), lines 30 to 44:

```text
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
```

**The code:** from [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), lines 33 to 36:

```text
33      async def mine(self, user: User) -> NotificationsOut:
34          """ the newest 50 and the unread count """
35          items = [NotificationOut.model_validate(n) for n in await self.notifications.latest(user.id)]
36          return NotificationsOut(items=items, unread=await self.notifications.unread_count(user.id))
```

**What each part does:**

- Lines 12 and 13: the page asks the bell for its `version` and loads `api.notifications()` with `[bell.version]` as its list of loads.
- Line 34: the button `Mark all as read` is `disabled` when `data?.unread` is 0.
- Line 37: with no items the page says `Nothing yet.`
- Lines 38 to 44: one row per notification, the unread ones with the class `unread` (a different background), each with its time and `message`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: priya → `GET /notifications`*

```text
GET http://localhost:8000/notifications
Origin: http://localhost:5173
Authorization: Bearer <token>
```

This request has the same shape (method, path pattern and status) as the one first printed in button 1 ("Log in button"); it is printed again because it is the request this button exists for, and the values differ.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 2
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (2)
 8    -> User(id=2, username='priya')
 9  get_notifications()    [app/api/history.py:19]
10    NotificationService.__init__()    [app/services/history.py:29]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> NotificationService
13  notifications(user=User(id=2, username='priya'), service=NotificationService)    [app/api/history.py:43]
14    NotificationService.mine(user=User(id=2, username='priya'))    [app/services/history.py:33]
15      NotificationRepository.latest(user_id=2, limit=50)    [app/repositories/history.py:62]
16        SQL  SELECT notifications.id, notifications.user_id, ... (8 columns) FROM notifications WHERE notifications.user_id = $1::INTEGER ORDER BY notifications.id DESC LIMIT $2::INTEGER
17             params (2, 50)
18        -> [Notification(id=52), Notification(id=50), Notification(id=48), Notification(id=46), ...]
19      NotificationRepository.unread_count(user_id=2)    [app/repositories/history.py:69]
20        SQL  SELECT count(*) AS count_1 FROM notifications WHERE notifications.user_id = $1::INTEGER AND notifications.read IS false
21             params (2)
22        -> 24
23      -> NotificationsOut(items=[{id: 52, wallet_id: 1, kind: 'expense_added', message: 'Ravi added "Tea 21" ₹20.00, paid by R...)
24    -> NotificationsOut(items=[{id: 52, wallet_id: 1, kind: 'expense_added', message: 'Ravi added "Tea 21" ₹20.00, paid by R...)
25  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
26  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 95b10679
x-process-time: 8.6ms

{"items":[{"id":52,"wallet_id":1,"kind":"expense_added","message":"Ravi added \"Tea 21\" ₹20.00, paid by Ravi","link":"/wallets/1/expenses/22","read":false,"created_at":"2026-12-14T16:20:12.174391Z"},{"id":50,"wallet_id":1,"kind":"expense_added","message":"Ravi added \"Tea 20\" ₹20.00, paid by Ravi","link":"/wallets/1/expenses/21","read":false,"created_at":"2026-12-14T16:20:12.058089Z"},{"id":48,"wallet_id":1,"kind": ... (4546 characters in all)
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |

**What to notice:**

- `GET /notifications` returns `{"items":[...],"unread":24}`: the newest 50 (the service's docstring says so, and the trace shows `latest(user_id=2, limit=50)` with `ORDER BY notifications.id DESC LIMIT`) and the number of unread ones, which a second statement counts (`SELECT count(*) ... WHERE read IS false`). The page shows the items; the **top bar** shows the `unread` number.
- Only `user=User(id=2)` is passed down: this request has no wallet in its address, the notifications of a person belong to the person, so there is no `get_wallet_access` in the trace.
- The two identical requests are the page's load run twice (`StrictMode`).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /notifications
Notifications Mark all as read 14 Dec 2026, 4:20 pm Ravi added "Tea 21" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 20" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 19" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 18" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 17" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 16" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 15" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 14" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 13" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 12" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 11" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 10" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 9" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 8" ₹20.00, paid by Ravi 14  ...
```

**50. Clicking one notification**

Priya clicks the first row, `Ravi added "Tea 21" ₹20.00, paid by Ravi`. Its link is `/wallets/1/expenses/22`.

**The code:** from [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), lines 17 to 22:

```text
17    const open = async (n: Notification) => {
18      if (!n.read) await api.markRead(n.id);
19      bell.refresh();
20      if (n.link) navigate(n.link);
21      else reload();
22    };
```

**The code:** from [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), lines 40 to 40:

```text
40            <li key={n.id} className={n.read ? "" : "unread"} onClick={() => open(n)}>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 102 to 102:

```text
102    markRead: (notificationId: number) => request<void>("POST", `/notifications/${notificationId}/read`),
```

**The code:** from [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), lines 38 to 44:

```text
38      async def mark_read(self, user: User, notification_id: int) -> None:
39          """ one notification read """
40          notification = await self.notifications.get(user.id, notification_id)
41          if notification is None:
42              raise NotFound("Notification not found")
43          notification.read = True
44          await self.commit()
```

**What each part does:**

- Line 40: the whole row has `onClick={() => open(n)}`.
- Line 18: `if (!n.read) await api.markRead(n.id)`: only an unread notification sends a request. `POST /notifications/52/read`, answered by `204 No Content`.
- Line 19: `bell.refresh()` is the bell's `reload`: it loads `GET /notifications` again so that the number in the top bar goes down by one.
- Line 20: `navigate(n.link)` moves to `/wallets/1/expenses/22`. If a notification has no link, line 21 reloads the list instead.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: priya → `POST /notifications/52/read`*

```text
POST http://localhost:8000/notifications/52/read
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /notifications/52/read` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 2
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (2)
 8    -> User(id=2, username='priya')
 9  get_notifications()    [app/api/history.py:19]
10    NotificationService.__init__()    [app/services/history.py:29]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> NotificationService
13  mark_read(notification_id=52, user=User(id=2, username='priya'), service=NotificationService)    [app/api/history.py:49]
14    NotificationService.mark_read(user=User(id=2, username='priya'), notification_id=52)    [app/services/history.py:38]
15      NotificationRepository.get(user_id=2, notification_id=52)    [app/repositories/history.py:73]
16        SQL  SELECT notifications.id, notifications.user_id, ... (8 columns) FROM notifications WHERE notifications.user_id = $1::INTEGER AND notifications.id = $2::INTEGER
17             params (2, 52)
18        -> Notification(id=52)
19      BaseService.commit()    [app/services/base.py:73]
20        SQL  UPDATE notifications SET read=$1::BOOLEAN WHERE notifications.id = $2::INTEGER
21             params (True, 52)
22        SQL  COMMIT
23  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `mark_read` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 49): one notification read
- Line 14 — `NotificationService.mark_read` ([`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 38): one notification read
- Line 15 — `NotificationRepository.get` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 73): a notification, only if it belongs to this person
- Line 16 — SQL `SELECT notifications.id, notifications.user_id, ... (8 columns) FROM notifications WHERE notifications.user_id = $1::INTEGER AND notifications.id = $2...`: reads rows of `notifications` where notifications.user_id = $1::INTEGER AND notifications.id = $2::INTEGER.
- Line 20 — SQL `UPDATE notifications SET read=$1::BOOLEAN WHERE notifications.id = $2::INTEGER`: changes rows of `notifications`: read=$1::BOOLEAN WHERE notifications.id = $2::INTEGER.

*The response the browser got:*

```text
204 No Content
x-request-id: 7e7d6796
x-process-time: 7.3ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 3 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 7 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 8 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 9 | priya | `GET /wallets/1/expenses/22` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |
| 10 | priya | `GET /wallets/1/expenses/22` | 200 | 42 | 7 | button 10 ("Clicking an expense in the list") |

**What to notice:**

- The trace of the `POST`: `NotificationRepository.get(user_id=2, notification_id=52)` selects the row **with both numbers** in its `WHERE`, so a person can only mark their own notifications; a wrong id would raise `NotFound`. Then `notification.read = True`, `UPDATE notifications SET read=...` and `COMMIT`.
- Everything after the `204` is the page of the link opening: the wallet layout loads the wallet, its members and its categories (each twice, `StrictMode`), then opens `/ws/wallets/1` (only once the wallet has loaded), and the expense form loads `GET /wallets/1/expenses/22`.
- The heading the screen ends with is `Deleted expense`: expense 22 (`Tea 21`) was deleted earlier in this walk-through (the response says `"deleted":true,"version":2`), and the form cannot edit a deleted expense. A notification keeps its link even when the thing it points to has changed since.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses/22
Flat 302B MEMBER [tabs] Deleted expense Amount (₹) Description Date Category Rent Groceries Electricity Internet Eating out Travel Shopping Other Paid by Ravi Arjun Priya Split Equally Exact amounts Percentages Ravi Arjun Priya About ₹6.66 each Back
```

**51. Mark all as read button**

Priya, back on the Notifications page, presses **Mark all as read**.

**The code:** from [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), lines 24 to 28:

```text
24    const readAll = async () => {
25      await api.markAllRead();
26      bell.refresh();
27      reload();
28    };
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 103 to 103:

```text
103    markAllRead: () => request<void>("POST", "/notifications/read-all"),
```

**The code:** from [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), lines 46 to 49:

```text
46      async def mark_all_read(self, user: User) -> None:
47          """ every notification read """
48          await self.notifications.mark_all_read(user.id)
49          await self.commit()
```

**What each part does:**

- Line 25: `api.markAllRead()`: `POST /notifications/read-all`, answered by `204 No Content`.
- Line 26: `bell.refresh()` loads the list for the bell; line 27: `reload()` loads it for the page. They are two separate loads, which is why `GET /notifications` appears twice after the `POST`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 3: priya → `POST /notifications/read-all`*

```text
POST http://localhost:8000/notifications/read-all
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /notifications/read-all` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 2
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (2)
 8    -> User(id=2, username='priya')
 9  get_notifications()    [app/api/history.py:19]
10    NotificationService.__init__()    [app/services/history.py:29]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> NotificationService
13  mark_all_read(user=User(id=2, username='priya'), service=NotificationService)    [app/api/history.py:55]
14    NotificationService.mark_all_read(user=User(id=2, username='priya'))    [app/services/history.py:46]
15      NotificationRepository.mark_all_read(user_id=2)    [app/repositories/history.py:77]
16        SQL  UPDATE notifications SET read=$1::BOOLEAN WHERE notifications.user_id = $2::INTEGER AND notifications.read IS false
17             params (True, 2)
18      BaseService.commit()    [app/services/base.py:73]
19        SQL  COMMIT
20  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `mark_all_read` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 55): all notifications read
- Line 14 — `NotificationService.mark_all_read` ([`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 46): every notification read
- Line 15 — `NotificationRepository.mark_all_read` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 77): one update for all of a person's unread notifications
- Line 16 — SQL `UPDATE notifications SET read=$1::BOOLEAN WHERE notifications.user_id = $2::INTEGER AND notifications.read IS false`: changes rows of `notifications`: read=$1::BOOLEAN WHERE notifications.user_id = $2::INTEGER AND notifications.read IS false.

*The response the browser got:*

```text
204 No Content
x-request-id: 40f6ebed
x-process-time: 13.6ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 1 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 2 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 4 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 5 | priya | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |

**What to notice:**

- One statement does all the work: `UPDATE notifications SET read=... WHERE notifications.user_id = $2 AND notifications.read IS false`. It is limited to this person's rows, and to the unread ones, so it does not touch what is already read.
- The `GET /notifications` that follow now return `"unread":0`, so the badge of the top bar disappears (it is drawn only for `unread > 0`, AppLayout line 16) and the button disables itself again.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /notifications
Notifications Mark all as read 14 Dec 2026, 4:20 pm Ravi added "Tea 21" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 20" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 19" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 18" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 17" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 16" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 15" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 14" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 13" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 12" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 11" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 10" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 9" ₹20.00, paid by Ravi 14 Dec 2026, 4:20 pm Ravi added "Tea 8" ₹20.00, paid by Ravi 14  ...
```

### Connecting back

[`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications) and [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar) are explained line by line in doc 3; the backend is [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes) and [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell). [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop) explains the live channel.

---

## 19. Screen 14: Profile

### Simple version

Two small forms: one changes the name shown to other people, the other changes the password. The username and the email are shown but cannot be changed here.

### Real-life example

Changing the name on your door and changing the lock, at the same desk.

### Real-world use case

Every account page has these two forms. The thing to see is how the password form asks for the **old** password first, so somebody who finds an open laptop cannot lock the owner out.

### Technical deep dive

Both forms use the same helper, `run` (lines 17 to 27): stop the browser's reload, clear the old message, call the action, and then show either the success text or the error. Only the action and the text differ.

**The code:** from [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), lines 8 to 27:

```text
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
```

**52. Save (display name) button**

Ravi changes the display name box from `Ravi` to `Ravi Kumar` and presses **Save**.

**The code:** from [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), lines 35 to 39:

```text
35        <form className="card" onSubmit={(e) => run(e, async () => setUser(await api.updateMe(name)), "Display name saved")}>
36          <h2>Display name</h2>
37          <label>Display name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
38          <button>Save</button>
39        </form>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 30 to 30:

```text
 30    updateMe: (display_name: string) => request<User>("PATCH", "/auth/me", { display_name }),
```

**The code:** from [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), lines 38 to 42:

```text
38      async def update_profile(self, user: User, data: ProfileUpdate) -> User:
39          """ changes the display name """
40          user.display_name = data.display_name.strip()
41          await self.commit()
42          return user
```

**What each part does:**

- Line 35: the form's handler: `run(e, async () => setUser(await api.updateMe(name)), "Display name saved")`.
- `api.updateMe(name)`: `PATCH /auth/me` with `{"display_name":"Ravi Kumar"}`. The answer is the whole user, and `setUser(...)` puts it into the `AuthProvider`.
- Line 37: `maxLength={50}` and `required`.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `PATCH /auth/me`*

```text
PATCH http://localhost:8000/auth/me
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"display_name":"Ravi Kumar"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /auth/me` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_service()    [app/api/auth.py:13]
10    AuthService.__init__()    [app/services/auth.py:15]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> AuthService
13  update_me(data=ProfileUpdate(display_name='Ravi Kumar'), user=User(id=1, username='ravi'), service=AuthService)    [app/api/auth.py:39]
14    AuthService.update_profile(user=User(id=1, username='ravi'), data=ProfileUpdate(display_name='Ravi Kumar'))    [app/services/auth.py:38]
15      BaseService.commit()    [app/services/base.py:73]
16        SQL  UPDATE users SET display_name=$1::VARCHAR WHERE users.id = $2::INTEGER
17             params ('Ravi Kumar', 1)
18        SQL  COMMIT
19      -> User(id=1, username='ravi')
20    -> User(id=1, username='ravi')
21  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `update_me` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 39): changes the display name
- Line 14 — `AuthService.update_profile` ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 38): changes the display name
- Line 16 — SQL `UPDATE users SET display_name=$1::VARCHAR WHERE users.id = $2::INTEGER`: changes rows of `users`: display_name=$1::VARCHAR WHERE users.id = $2::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 30ebc998
x-process-time: 11.9ms

{"id":1,"username":"ravi","display_name":"Ravi Kumar","email":"ravi@example.com"}
```

**What to notice:**

- `200 OK`: `{"id":1,"username":"ravi","display_name":"Ravi Kumar","email":"ravi@example.com"}`.
- The top bar shows `Ravi Kumar` at once (the recorded screen), **without** another request, because it reads `user.display_name` from the same `AuthProvider` that `setUser` just changed. This is the point of putting the answer into the shared state instead of reloading.
- The trace is short: `get_current_user` (this route needs a logged-in person, so it begins with the token), `AuthService.update_profile`, `UPDATE users SET display_name`, `COMMIT`.
- Nothing is broadcast: other people see the new name the next time they load the members of a wallet (Arjun's list in button 58 ("Log in again, back to the page you wanted", in [section 20](04%20frontend%20to%20backend_6.md#20-screen-15-the-frame-around-every-screen)) shows `Ravi Kumar`). History lines already written keep the old name, because each line's `summary` was saved as text when it was written.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /profile
Shared Wallet Notifications5 Ravi Kumar Log out Profile Username ravi · ravi@example.com Display name saved Display name Display name Save Password Current password New password Change password
```

**53. Change password button (wrong old password)**

Ravi types a wrong old password in the first box and a new one in the second, and presses **Change password**.

**The code:** from [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), lines 40 to 49:

```text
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
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 31 to 32:

```text
 31    changePassword: (old_password: string, new_password: string) =>
 32      request<void>("POST", "/auth/me/password", { old_password, new_password }),
```

**The code:** from [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), lines 44 to 49:

```text
44      async def change_password(self, user: User, data: PasswordChange) -> None:
45          """ the old password must be right before the new one is saved """
46          if not verify_password(data.old_password, user.hashed_password):
47              raise RuleBroken("The old password is incorrect")
48          user.hashed_password = hash_password(data.new_password)
49          await self.commit()
```

**What each part does:**

- Line 41: `api.changePassword(oldPassword, newPassword)`: `POST /auth/me/password` with `{"old_password": ..., "new_password": ...}`.
- Line 47: the new password box has `minLength={8}`; the browser stops a shorter one before `run` is called.
- Line 25: the request failed, so the catch stores the backend's message and `ErrorBox` (line 34) draws it.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /auth/me/password`*

```text
POST http://localhost:8000/auth/me/password
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"old_password":"not-my-password","new_password":"newsecret456"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /auth/me/password` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_service()    [app/api/auth.py:13]
10    AuthService.__init__()    [app/services/auth.py:15]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> AuthService
13  change_password(data=PasswordChange(old_password='not-my-password', new_password='newsecret456'), user=User(id=1, username='ravi'), service=AuthService)    [app/api/auth.py:45]
14    AuthService.change_password(user=User(id=1, username='ravi'), data=PasswordChange(old_password='not-my-password', new_password='newsecret456'))    [app/services/auth.py:44]
15      verify_password(password='not-my-password', hashed='$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...')    [app/core/security.py:17]
16        -> False
17      AppError.__init__(detail='The old password is incorrect')    [app/core/errors.py:11]
18      !! RuleBroken: The old password is incorrect
19    !! RuleBroken: The old password is incorrect
20  SQL  ROLLBACK
21  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
22  app_error_handler(exc=RuleBroken(detail='The old password is incorrect'))    [app/core/errors.py:51]
23    -> <JSONResponse>
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `change_password` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 45): changes the password after checking the old one
- Line 14 — `AuthService.change_password` ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 44): the old password must be right before the new one is saved

*The response the browser got:*

```text
422 Unprocessable Content
x-request-id: 7a90558e
x-process-time: 249.0ms

{"error":"rule_broken","detail":"The old password is incorrect"}
```

**What to notice:**

- `422`: `{"error":"rule_broken","detail":"The old password is incorrect"}`. In the trace, `verify_password` returns `False`, `change_password` raises `RuleBroken` (line 47 of the service), the transaction ends with `ROLLBACK`, and `app_error_handler` makes the JSON.
- The status is **422**, not 401. This matters: the client's 401 handler (`client.ts` line 68) logs the person out, and a mistyped old password must not do that. The person is logged in; only this one value was wrong.
- The two password boxes keep what was typed (lines 42 and 43 run only after a success).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /profile
Profile Username ravi · ravi@example.com The old password is incorrect Display name Display name Save Password Current password New password Change password
```

**54. Change password button (correct)**

Ravi types the right old password and a new one.

**The code:** from [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), lines 40 to 44:

```text
40        <form className="card" onSubmit={(e) => run(e, async () => {
41          await api.changePassword(oldPassword, newPassword);
42          setOldPassword("");
43          setNewPassword("");
44        }, "Password changed")}>
```

**The code:** from [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), lines 44 to 49:

```text
44      async def change_password(self, user: User, data: PasswordChange) -> None:
45          """ the old password must be right before the new one is saved """
46          if not verify_password(data.old_password, user.hashed_password):
47              raise RuleBroken("The old password is incorrect")
48          user.hashed_password = hash_password(data.new_password)
49          await self.commit()
```

**What each part does:**

- The same line 41, now answered by `204 No Content`.
- Lines 42 and 43 empty both boxes, and `run` shows `Password changed` (line 33 draws it).

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /auth/me/password`*

```text
POST http://localhost:8000/auth/me/password
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"old_password":"secret123","new_password":"newsecret456"}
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
 9  get_service()    [app/api/auth.py:13]
10    AuthService.__init__()    [app/services/auth.py:15]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> AuthService
13  change_password(data=PasswordChange(old_password='secret123', new_password='newsecret456'), user=User(id=1, username='ravi'), service=AuthService)    [app/api/auth.py:45]
14    AuthService.change_password(user=User(id=1, username='ravi'), data=PasswordChange(old_password='secret123', new_password='newsecret456'))    [app/services/auth.py:44]
15      verify_password(password='secret123', hashed='$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...')    [app/core/security.py:17]
16        -> True
17      hash_password(password='newsecret456')    [app/core/security.py:10]
18        -> '$2b$12$BxPVBV.C3hZK6gEvu1AcSOlG5LglFG...'
19      BaseService.commit()    [app/services/base.py:73]
20        SQL  UPDATE users SET hashed_password=$1::VARCHAR WHERE users.id = $2::INTEGER
21             params ('$2b$12$BxPVBV.C3hZK6gEvu1AcSOlG5LglFG...', 1)
22        SQL  COMMIT
23  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 20 — SQL `UPDATE users SET hashed_password=$1::VARCHAR WHERE users.id = $2::INTEGER`: changes rows of `users`: hashed_password=$1::VARCHAR WHERE users.id = $2::INTEGER.

*The response the browser got:*

```text
204 No Content
x-request-id: 584a3f74
x-process-time: 498.9ms


```

**What to notice:**

- The trace: `verify_password` returns `True`, `hash_password` makes a new bcrypt hash of the new password (`$2b$12$...`, shortened by the recorder), `UPDATE users SET hashed_password` and `COMMIT`. The new password itself is never stored, only the hash.
- Nothing in `change_password` touches the token, so the token that is already in this browser keeps working; the new password is used the next time somebody logs in.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /profile
Profile Username ravi · ravi@example.com Password changed Display name Display name Save Password Current password New password Change password
```

### Connecting back

[`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile) is explained line by line in doc 3; the routes are in [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) and the rules in [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) and [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens).

---

## 20. Screen 15: The frame around every screen

### Simple version

Four pieces wrap the screens above: the top bar with the bell, the profile link and Log out; the guard that sends a stranger to the login page; the header and tabs of a wallet; and the live banner of a budget alert. They are drawn once and the screens change inside them.

### Real-life example

The building around the offices: the entrance with the receptionist (the guard), the signboard in the lobby (the top bar) and the floor plan on each floor (the tabs).

### Real-world use case

Every real app has a frame, and every frame has to answer two questions: what happens when you are not allowed in, and what happens when your pass runs out in the middle of the day. The steps below are exactly those cases.

### Technical deep dive

The frame has no screen of its own. Its parts are `AppLayout` and `TopBar` (every logged-in page), `RequireAuth` (the guard), and `WalletLayout` (everything of one wallet, explained at [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop)). Each step below is a button or an event that belongs to one of them.

**The code:** from [`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen), lines 7 to 35:

```text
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

**The code:** from [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), lines 6 to 14:

```text
 6  export function RequireAuth() {
 7    const { user, checking, expired } = useAuth();
 8    const location = useLocation();
 9    if (checking) return <p className="page">Loading…</p>;
10    // the one place that redirects to log in, so "from" is always the page you were really on
11    if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />;
12    // Outlet draws whichever child route matched (react doc 04 section 3)
13    return <Outlet />;
14  }
```

**55. Dismiss (budget banner) link**

After a big expense, a yellow banner `Groceries is at 90% of this month's budget` appeared at the top of every tab of the wallet (button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form))). Ravi presses **Dismiss** next to it.

**The code:** from [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), lines 50 to 60:

```text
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
```

**The code:** from [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), lines 82 to 86:

```text
 82        {alert && (
 83          <p className="alert">
 84            {alert} <button className="link" onClick={() => setAlert(null)}>Dismiss</button>
 85          </p>
 86        )}
```

**What each part does:**

- Lines 53 to 55: where the banner came from: a live message of the type `budget_alert` makes the layout set its state `alert` to the text. The banner is drawn at lines 83 to 86 while `alert` is not `null`.
- Line 85: `onClick={() => setAlert(null)}`: the whole button.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

- No request is sent: this button only changes what the screen shows, using data the page already has.

**What to notice:**

- **No request is sent**, and nothing is sent to the backend or to other people. The banner is only state of Ravi's page, so the lists of requests below are empty. It would also go away by itself with a reload of the page, because the backend does not repeat an alert: each level (80 and 100) is sent at most once for a category in a month.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/expenses
Flat 302 OWNER [tabs] [search form] Add expense Date Description Category Paid by Amount 15 Jan 2027 Groceries Groceries Ravi ₹900.00 Previous Page 1 of 1 (1 in all) Next
```

**56. Log out button**

Ravi presses **Log out** in the top bar.

**The code:** from [`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen), lines 19 to 19:

```text
19          <button className="link" onClick={logout}>Log out</button>
```

**The code:** from [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), lines 46 to 50:

```text
46    const logout = () => {
47      clearToken();
48      setUser(null);
49      setExpired(false);
50    };
```

**What each part does:**

- AppLayout line 19: `onClick={logout}`, the function of `AuthProvider`.
- AuthContext line 47: `clearToken()` removes the token from `localStorage`. Line 48: `setUser(null)`. Line 49: `setExpired(false)`, so the next login page does not say "your session ended": this was the person's own choice.
- With `user` now `null`, `RequireAuth` (line 11) renders `<Navigate to="/login" replace state={{ from: location.pathname, expired }} />` and the browser shows the login page.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

- No request is sent: this button only changes what the screen shows, using data the page already has.

**What to notice:**

- **No request is sent.** The backend does not remember who is logged in (the token is checked again on every request), so there is nothing there to forget. Logging out is only forgetting the token in the browser.
- The screen afterwards is `Shared Wallet Username Password Log in No account yet? Register`, with no notice above the boxes.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /login
Shared Wallet Username Password Log in No account yet? Register
```

**57. A request with an expired token**

Arjun opens `/wallets/1/balances` while his browser holds an old, invalid token (for this recording a token with an expiry in 1970 and a wrong signature was put in `localStorage`). He did not press any button: this is the frame reacting to a refused token.

**The code:** from [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), lines 22 to 25:

```text
22  export function AuthProvider({ children }: { children: ReactNode }) {
23    const [user, setUser] = useState<User | null>(null);
24    const [checking, setChecking] = useState(getToken() !== null);
25    const [expired, setExpired] = useState(false);
```

**The code:** from [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), lines 29 to 36:

```text
29      setUnauthorizedHandler(() => {
30        clearToken();
31        setUser(null);
32        setExpired(true);
33      });
34      // at start-up: if a token was saved, ask the backend who it belongs to
35      if (getToken() === null) return;
36      api.me().then(setUser).catch(() => undefined).finally(() => setChecking(false));
```

**The code:** from [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function), lines 46 to 49:

```text
46  export async function request<T>(method: string, path: string, body?: Body, withToken = true): Promise<T> {
47    const headers: Record<string, string> = {};
48    const token = withToken ? getToken() : null;
49    if (token) headers.Authorization = `Bearer ${token}`;
```

**The code:** from [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function), lines 65 to 70:

```text
65    if (response.status === 204) return undefined as T;
66    const data = await response.json().catch(() => null);
67    if (!response.ok) {
68      if (response.status === 401 && token) onUnauthorized();
69      throw new ApiError(response.status, data?.error ?? "error", data?.detail ?? response.statusText);
70    }
```

**The code:** from [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), lines 9 to 11:

```text
 9    if (checking) return <p className="page">Loading…</p>;
10    // the one place that redirects to log in, so "from" is always the page you were really on
11    if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />;
```

**The code:** from [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), lines 17 to 17:

```text
17    const state = useLocation().state as { from?: string; expired?: boolean; registered?: boolean } | null;
```

**The code:** from [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), lines 37 to 37:

```text
37        {state?.expired && <p className="notice">Your session ended. Log in again to carry on.</p>}
```

**What each part does:**

- AuthContext line 24: `checking` starts as `getToken() !== null`, so with a saved token `RequireAuth` shows `Loading…` (line 9) while the app finds out who the token belongs to.
- Lines 29 to 33: first the app registers what to do about a refused token: forget it (`clearToken`), forget the user (`setUser(null)`) and remember that the session **ended** (`setExpired(true)`).
- Line 36: `api.me()`: `GET /auth/me` with `Authorization: Bearer <the old token>`. `.catch(() => undefined)` ignores the error and `.finally` sets `checking` to false.
- `client.ts` line 68: the answer is 401 **and** a token was sent, so `onUnauthorized()` runs, which is the function of lines 29 to 33.
- `RequireAuth` line 11: `user` is `null`, so it redirects to `/login` with `state = { from: "/wallets/1/balances", expired: true }`. `from` is the page the person really wanted.
- LoginPage line 37: `state?.expired` is true, so the login page shows `Your session ended. Log in again to carry on.`

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: arjun → `GET /auth/me`*

```text
GET http://localhost:8000/auth/me
Origin: http://localhost:5173
Authorization: Bearer <token>
```

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
2  get_current_user(token='eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIzIiwi...')    [app/core/deps.py:23]
3    read_access_token(token='eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIzIiwi...')    [app/core/security.py:28]
4      AppError.__init__(detail='Could not validate credentials')    [app/core/errors.py:11]
5      !! NotAuthenticated: Could not validate credentials
6    !! NotAuthenticated: Could not validate credentials
7  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
8  app_error_handler(exc=NotAuthenticated(detail='Could not validate credentials'))    [app/core/errors.py:51]
9    -> <JSONResponse>
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
401 Unauthorized
x-request-id: c5f9e5c4
x-process-time: 1.1ms

{"error":"not_authenticated","detail":"Could not validate credentials"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /auth/me` | 401 | 9 | 0 | button 57 ("A request with an expired token") |

**What to notice:**

- Two `GET /auth/me` requests, both `401`: `{"error":"not_authenticated","detail":"Could not validate credentials"}`. (Two because of `StrictMode`.)
- The trace has **no SQL at all**: `get_current_user` calls `read_access_token`, which refuses the token (`NotAuthenticated`) before any user is looked up, and `app_error_handler` makes the 401. Nothing was written and no statement was sent, so there is no `ROLLBACK` either.
- The same path runs when a **good** token expires while the page is open: the next request of any screen gets a 401, `onUnauthorized` runs, and the guard sends the person to the login page. This is why one handler in one place (`AuthProvider`) is enough for the whole app.
- A wrong password at login is **not** handled this way, because that request is sent without a token (button 2 ("Log in with a wrong password", in [section 6](04%20frontend%20to%20backend_2.md#6-screen-1-log-in))).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /login
Shared Wallet Your session ended. Log in again to carry on. Username Password Log in No account yet? Register
```

**58. Log in again, back to the page you wanted**

Arjun, on the login page from the previous step, types his username and password and presses **Log in**.

**The code:** from [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), lines 17 to 26:

```text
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
```

**The code:** from [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), lines 11 to 11:

```text
11    if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />;
```

**What each part does:**

- The same `submit` as in button 1 ("Log in button", in [section 6](04%20frontend%20to%20backend_2.md#6-screen-1-log-in)): `POST /auth/token`, then `GET /auth/me`.
- LoginPage line 26: `navigate(state?.from ?? "/", { replace: true })`. This time `from` is **not** empty: it is `/wallets/1/balances`, which `RequireAuth` saved in the previous step, so Arjun lands on the Balances tab and not on the list of wallets.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: arjun → `POST /auth/token`*

```text
POST http://localhost:8000/auth/token
Origin: http://localhost:5173
Content-Type: application/x-www-form-urlencoded;charset=UTF-8

username=arjun&password=secret123
```

This request has the same shape (method, path pattern and status) as the one first printed in button 1 ("Log in button"); it is printed again because it is the request this button exists for, and the values differ.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_service()    [app/api/auth.py:13]
 3    AuthService.__init__()    [app/services/auth.py:15]
 4      BaseService.__init__()    [app/services/base.py:53]
 5    -> AuthService
 6  login(form=<OAuth2PasswordRequestForm>, service=AuthService)    [app/api/auth.py:27]
 7    AuthService.login(username='arjun', password='secret123')    [app/services/auth.py:31]
 8      UserRepository.get_by_username(username='arjun')    [app/repositories/users.py:21]
 9        SQL  BEGIN
10        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR
11             params ('arjun')
12        -> User(id=3, username='arjun')
13      verify_password(password='secret123', hashed='$2b$12$KQuNBgnpDUC2LDiyi6MEz.3SM1Mzqs...')    [app/core/security.py:17]
14        -> True
15      create_access_token(user_id=3)    [app/core/security.py:22]
16        -> 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....'
17      -> 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....'
18    -> TokenOut(access_token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....', token_type='bearer')
19  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
20  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: a247541e
x-process-time: 250.4ms

{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwiZXhwIjoxNzk3MjY4ODk0fQ.bx_i83hEYKvrgxZXKK2EKLHpYxFIAra8Pqdk_NzEP0U","token_type":"bearer"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | arjun | `GET /auth/me` | 200 | 12 | 1 | button 1 ("Log in button") |
| 3 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 4 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 5 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 6 | arjun | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 7 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 8 | arjun | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 9 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 10 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 11 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |
| 12 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 13 | arjun | `GET /wallets/1/settlements` | 200 | 36 | 5 | button 17 ("Opening the Balances tab") |
| 14 | arjun | `GET /wallets/1/balances` | 200 | 64 | 9 | button 17 ("Opening the Balances tab") |

**What to notice:**

- After the two login requests, everything in the table is the page he asked for opening, in the order of the frame: the wallet layout loads `/wallets/1`, its members and its categories, the bell loads `/notifications`, and the Balances tab loads `/wallets/1/balances` and `/wallets/1/settlements`. Each of them twice (`StrictMode`).
- The members of the wallet show `Ravi Kumar`: the name changed in button 52 ("Save (display name) button", in [section 19](04%20frontend%20to%20backend_6.md#19-screen-14-profile)).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1/balances
Flat 302B MEMBER [tabs] Balances Arjun +₹637.11 Ravi Kumar +₹366.24 Priya -₹1,003.35 Fewest payments to settle up Priya pays Arjun ₹637.11 Record this payment Priya pays Ravi Kumar ₹366.24 Record a payment From Ravi Kumar Arjun Priya To Ravi Kumar Arjun Priya Amount (₹) Date Note Record payment Past payments 15 Jan 2027 Arjun paid Ravi Kumar (deleted) ₹456.53
```

**59. A person outside the wallet opens its address**

Meera was removed from the wallet (button 39 ("Remove button", in [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings))). She types the address `/wallets/1` in her browser.

**The code:** from [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), lines 44 to 50:

```text
 44    const wallet = useLoad(() => api.wallet(walletId), [walletId, metaVersion]);
 45    const members = useLoad(() => api.members(walletId), [walletId, metaVersion]);
 46    const categories = useLoad(() => api.categories(walletId), [walletId, metaVersion]);
 47  
 48    // every message from /ws/wallets/{id} bumps the version; a budget alert also shows a banner (doc 1 section 11)
 49    // the socket opens only once the wallet has loaded; a stranger gets 404 and no socket at all
 50    useSocket(wallet.data ? `/ws/wallets/${walletId}` : null, (message) => {
```

**The code:** from [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), lines 62 to 63:

```text
 62    if (wallet.error) return <ErrorBox message={wallet.error} />;
 63    if (!wallet.data || !members.data || !categories.data || !user) return <p>Loading…</p>;
```

**The code:** from [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), lines 45 to 53:

```text
45  async def load_wallet_access(db: AsyncSession, wallet_id: int, user: User) -> WalletAccess:
46      """ 404 unless the user has a membership row in this wallet """
47      role = await db.scalar(
48          select(Membership.role).where(Membership.wallet_id == wallet_id, Membership.user_id == user.id)
49      )
50      wallet = await db.get(Wallet, wallet_id) if role else None
51      if wallet is None:
52          raise NotFound("Wallet not found")
53      return WalletAccess(wallet=wallet, user=user, role=Role(role))
```

**What each part does:**

- Lines 44 to 46: the wallet layout loads three things: the wallet, its members and its categories.
- Line 50: the socket address is `wallet.data ? ... : null`, so the socket is opened only once the wallet has loaded, and a stranger gets no socket at all.
- Line 62: `if (wallet.error) return <ErrorBox message={wallet.error} />`: the screen is the red text `Wallet not found` and nothing else.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: meera → `GET /auth/me`*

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
 4      -> 4
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (4)
 8    -> User(id=4, username='meera')
 9  me(user=User(id=4, username='meera'))    [app/api/auth.py:33]
10    -> User(id=4, username='meera')
11  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
12  SQL  ROLLBACK
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
200 OK
x-request-id: 28de3cf8
x-process-time: 3.9ms

{"id":4,"username":"meera","display_name":"Meera","email":"meera@example.com"}
```

*Request 3: meera → `GET /wallets/1`*

```text
GET http://localhost:8000/wallets/1
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 4
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (4)
 8    -> User(id=4, username='meera')
 9  get_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 4)
13      AppError.__init__(detail='Wallet not found')    [app/core/errors.py:11]
14      !! NotFound: Wallet not found
15    !! NotFound: Wallet not found
16  SQL  ROLLBACK
17  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
18  app_error_handler(exc=NotFound(detail='Wallet not found'))    [app/core/errors.py:51]
19    -> <JSONResponse>
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
404 Not Found
x-request-id: 66aa26bf
x-process-time: 9.7ms

{"error":"not_found","detail":"Wallet not found"}
```

*Request 5: meera → `GET /wallets/1/members`*

```text
GET http://localhost:8000/wallets/1/members
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/members` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 4
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (4)
 8    -> User(id=4, username='meera')
 9  get_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 4)
13      AppError.__init__(detail='Wallet not found')    [app/core/errors.py:11]
14      !! NotFound: Wallet not found
15    !! NotFound: Wallet not found
16  SQL  ROLLBACK
17  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
18  app_error_handler(exc=NotFound(detail='Wallet not found'))    [app/core/errors.py:51]
19    -> <JSONResponse>
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
404 Not Found
x-request-id: bd3b9378
x-process-time: 30.0ms

{"error":"not_found","detail":"Wallet not found"}
```

*Request 7: meera → `GET /wallets/1/categories`*

```text
GET http://localhost:8000/wallets/1/categories
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/categories` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 3    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 4      -> 4
 5    SQL  BEGIN
 6    SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER
 7         params (4)
 8    -> User(id=4, username='meera')
 9  get_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:56]
10    load_wallet_access(wallet_id=1, user=User(id=4, username='meera'))    [app/core/deps.py:45]
11      SQL  SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
12           params (1, 4)
13      AppError.__init__(detail='Wallet not found')    [app/core/errors.py:11]
14      !! NotFound: Wallet not found
15    !! NotFound: Wallet not found
16  SQL  ROLLBACK
17  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
18  app_error_handler(exc=NotFound(detail='Wallet not found'))    [app/core/errors.py:51]
19    -> <JSONResponse>
```

Every function and statement in this trace was explained earlier in this doc; the index at the end of the doc lists where.

*The response the browser got:*

```text
404 Not Found
x-request-id: 5574357a
x-process-time: 26.2ms

{"error":"not_found","detail":"Wallet not found"}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | meera | `GET /auth/me` | 200 | 12 | 1 | button 1 ("Log in button") |
| 4 | meera | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 6 | meera | `GET /wallets/1` | 404 | 19 | 2 | button 59 ("A person outside the wallet opens its address") |
| 8 | meera | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 9 | meera | `GET /wallets/1/members` | 404 | 19 | 2 | button 59 ("A person outside the wallet opens its address") |
| 10 | meera | `GET /wallets/1/categories` | 404 | 19 | 2 | button 59 ("A person outside the wallet opens its address") |

**What to notice:**

- All three requests return `404`: `{"error":"not_found","detail":"Wallet not found"}`. Each of the three traces is the same 19 lines: `get_current_user` accepts Meera's token (she is a real, logged-in person), `get_wallet_access` calls `load_wallet_access`, whose `SELECT memberships.role ...` finds **no row** for her in wallet 1, and the code raises `NotFound`; then `ROLLBACK` and `app_error_handler`.
- The answer is 404 and not 403 ("forbidden"): to somebody outside the wallet the app says the wallet does not exist, and does not confirm that it does. A person cannot learn which wallet numbers are in use.
- This is the **real** protection: the frontend hides things for convenience, and the backend decides. Everything of the wallet goes through `get_wallet_access`, so one rule covers every route.
- Her bell still works (`GET /notifications` is `200`), and it shows `You were removed from Flat 302`, the notification written in button 39 ("Remove button", in [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings)).

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1
Wallet not found
```

### Connecting back

[`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen), [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs) and [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function) are all explained line by line in doc 3; [react doc 04 section 6](../../react/docs/04%20routing.md#6-protected-routes) explains the guard.

---

## 21. Index of every function that appears in the traces

Every function that was printed in a trace of this doc, in the order of its first appearance, with the sentence its own docstring gives, a link to its file in doc 3, and the button where it was first explained.

| Function | Where it is written | What it does | First explained in |
|---|---|---|---|
| `register_middleware.<locals>.request_id_and_timing` | [`backend/app/core/middleware.py`](03%20code%20walkthrough_1.md#9-backendappcoremiddlewarepy-the-request-id-and-timing), line 14 | gives every request an id, times it, and turns a crash into a clean 500 | section 3 |
| `get_current_user` | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 23 | reads the bearer token and loads the user it belongs to | section 3 |
| `read_access_token` | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 28 | checks the signature and expiry, then returns the user id inside the token | section 3 |
| `get_wallet_access` | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 56 | dependency for every /wallets/{wallet_id}/... route | section 3 |
| `load_wallet_access` | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 45 | 404 unless the user has a membership row in this wallet | section 3 |
| `get_members` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 12 | one service per request | section 3 |
| `MemberService.__init__` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 23 | builds the member service. | section 3 |
| `BaseService.__init__` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 53 | the shared start of every service: keeps the session, an empty outbox of live messages and the list of things to announce after commit. | section 3 |
| `list_members` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 26 | everyone with their role and balance | section 3 |
| `MemberService.list_members` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 27 | everyone in the wallet with their role and balance | section 3 |
| `load_balances` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 40 | every relevant person's balance, worked out from saved expenses and settle-ups (never stored) | section 3 |
| `ExpenseRepository.paid_totals` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 68 | user id -> total they paid, over all non-deleted expenses | section 3 |
| `ExpenseRepository.share_totals` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 76 | user id -> total of their shares, over all non-deleted expenses | section 3 |
| `ExpenseRepository.settlement_totals` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 143 | (user id -> total sent, user id -> total received) over non-deleted settle-ups | section 3 |
| `WalletRepository.money_member_ids` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 55 | owners and members (the people who can pay and owe), in a stable order | section 3 |
| `compute_balances` | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 13 | balance = paid - own shares + settle-ups sent - settle-ups received; positive means others owe you | section 3 |
| `WalletRepository.list_members` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 42 | everyone in the wallet with their user row, owner first | section 3 |
| `get_service` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 13 | one service per request, sharing the request's session | button 1 |
| `AuthService.__init__` | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 15 | builds the service: it keeps the database session and the repositories it will use. | button 1 |
| `login` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 27 | the oauth2 password flow: form fields username and password in, a jwt out (fastapi doc 07) | button 1 |
| `AuthService.login` | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 31 | a token for a right username and password; one message for every kind of wrong | button 1 |
| `UserRepository.get_by_username` | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 21 | case-insensitive, so "Ravi" and "ravi" are the same person | button 1 |
| `verify_password` | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 17 | true if the typed password matches the stored hash | button 1 |
| `create_access_token` | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 22 | a signed jwt holding the user id ("sub") and an expiry time ("exp") | button 1 |
| `me` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 33 | the logged-in user | button 1 |
| `get_service` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 13 | one service per request, sharing the request's session | button 1 |
| `WalletService.__init__` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 25 | builds the wallet service (session and repositories). | button 1 |
| `my_wallets` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 21 | the my-wallets screen | button 1 |
| `WalletService.mine` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 40 | one card per wallet the user is in, with their balance there | button 1 |
| `WalletRepository.list_for_user` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 21 | every wallet the user is in, with their role, newest first | button 1 |
| `WalletRepository.member_counts` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 29 | wallet id -> how many people are in it | button 1 |
| `get_invites` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 17 | one service per request | button 1 |
| `InviteService.__init__` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 118 | builds the invite service (session and repositories). | button 1 |
| `my_invites` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 74 | invites waiting for my answer | button 1 |
| `InviteService.mine` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 161 | invites waiting for this person's answer | button 1 |
| `InviteRepository.pending_for_user` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 45 | invites waiting for this person's answer | button 1 |
| `InviteRepository._with_names` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 31 | an invite plus the wallet name, the invitee's username and the inviter's name | button 1 |
| `get_notifications` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 19 | one service per request | button 1 |
| `NotificationService.__init__` | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 29 | builds the notification service. | button 1 |
| `notifications` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 43 | the bell's list | button 1 |
| `NotificationService.mine` | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 33 | the newest 50 and the unread count | button 1 |
| `NotificationRepository.latest` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 62 | a person's newest notifications | button 1 |
| `NotificationRepository.unread_count` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 69 | the number on the bell | button 1 |
| `AppError.__init__` | [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with), line 11 | builds the error: a message and an HTTP status (the class decides the status, for example 409 for `Conflict`). | button 2 |
| `app_error_handler` | [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with), line 51 | one json shape for every app error: {"error": code, "detail": message} | button 2 |
| `register` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 21 | creates an account | button 3 |
| `AuthService.register` | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 19 | creates an account; usernames and emails are unique, ignoring case | button 3 |
| `UserRepository.get_by_email` | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 25 | case-insensitive email lookup | button 3 |
| `hash_password` | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 10 | turns a password into a bcrypt hash; the password itself is never stored | button 3 |
| `UserRepository.add` | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 13 | stages a new user; the service commits | button 3 |
| `BaseService.commit` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 73 | saves everything, then sends the queued messages; a rollback means nothing was announced (fastapi doc 09 section 10) | button 3 |
| `create_wallet` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 27 | a new wallet, owned by the caller | button 4 |
| `WalletService.create` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 29 | the creator becomes the owner; the eight default categories are added | button 4 |
| `WalletRepository.add` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 17 | stages a new wallet or membership | button 4 |
| `CategoryRepository.add_defaults` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 19 | the eight categories every new wallet starts with | button 4 |
| `BaseService.record` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 57 | adds one line to the wallet's activity history (same transaction as the change itself) | button 4 |
| `wallet_out` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 16 | a wallet plus the asker's role | button 4 |
| `get_wallet` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 33 | one wallet; 404 if you're not in it | button 4 |
| `get_service` | [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 12 | one service per request | button 4 |
| `CategoryService.__init__` | [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 12 | builds the category service. | button 4 |
| `list_categories` | [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 20 | all categories, hidden ones too | button 4 |
| `CategoryService.for_wallet` | [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 16 | all categories; the screen greys out hidden ones | button 4 |
| `CategoryRepository.for_wallet` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 24 | all of a wallet's categories, hidden ones included | button 4 |
| `dashboard` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 51 | everything the dashboard shows | button 4 |
| `WalletService.dashboard` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 81 | the dashboard in one request: my balance, this month's budgets, the five newest expenses | button 4 |
| `ExpenseRepository.page` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 59 | one page of matching expenses (newest first) and how many match in total | button 4 |
| `ExpenseRepository._filtered` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 38 | builds the where clause from the filters | button 4 |
| `month_bounds` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 15 | first day of day's month, first day of the next month, and "YYYY-MM" | button 4 |
| `budget_statuses` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 17 | every budget of the wallet with what was spent in day's month | button 4 |
| `ExpenseRepository.spent_by_category` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 84 | category id -> total spent with expense_date in [start, end) | button 4 |
| `BudgetRepository.list_with_categories` | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 18 | every budget of a wallet with its category | button 4 |
| `expenses_out` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 23 | turns expense rows into api objects, filling in people's and categories' names | button 4 |
| `UserRepository.names` | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 29 | user id -> display name, for filling names into responses | button 4 |
| `CategoryRepository.names` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 38 | category id -> name | button 4 |
| `accept_invite` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 80 | join the wallet | button 5 |
| `InviteService.accept` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 172 | joins the wallet with the invited role | button 5 |
| `InviteService._my_pending` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 165 | a pending invite addressed to this person, or 404 | button 5 |
| `InviteRepository.get` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 21 | one invite by id | button 5 |
| `WalletRepository.get_membership` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 38 | one person's membership row, or None if they aren't in the wallet | button 5 |
| `BaseService.notify` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 63 | a notification row per person, plus a live "your bell changed" message after commit | button 5 |
| `BaseService.broadcast` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 69 | queues a message for everyone with the wallet open | button 5 |
| `ConnectionManager.to_user` | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 39 | every open tab of one person | button 5 |
| `ConnectionManager.send` | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 26 | sends one json message to everyone on the channel; a dead socket is dropped, not fatal | button 5 |
| `ConnectionManager.to_wallet` | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 35 | everyone who has this wallet open | button 5 |
| `wallet_invites` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 62 | the wallet's pending invites | button 5 |
| `InviteService.for_wallet` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 145 | the wallet's invites still waiting for an answer | button 5 |
| `InviteRepository.pending_for_wallet` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 41 | invites waiting for an answer in one wallet | button 5 |
| `invite_out` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 13 | (invite, wallet name, invitee username, inviter name) -> api object | button 5 |
| `decline_invite` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 86 | say no | button 6 |
| `InviteService.decline` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 186 | says no; the invite is closed | button 6 |
| `get_service` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 15 | one service per request | button 7 |
| `ExpenseService.__init__` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 70 | builds the expense service. | button 7 |
| `get_filters` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 23 | the query string's filters as one object (fastapi doc 03, a class-like dependency) | button 7 |
| `list_expenses` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 32 | filtered, newest first, 20 per page | button 7 |
| `ExpenseService.search` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 115 | one filtered page, newest first | button 7 |
| `get_expense` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 45 | one expense | button 10 |
| `ExpenseService.get` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 120 | one expense (deleted ones too, so old links still open) | button 10 |
| `ExpenseRepository.get` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 34 | an expense, only if it belongs to this wallet | button 10 |
| `add_expense` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 39 | a new expense (owner or member) | button 12 |
| `ExpenseService.create` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 99 | saves a new expense and its split, then checks the budget | button 12 |
| `require_money_role` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 34 | 403 for viewers | button 12 |
| `can_handle_money` | [`backend/app/domain/roles.py`](03%20code%20walkthrough_2.md#14-backendappdomainrolespy-the-three-roles), line 12 | only owners and members can pay, owe or be owed; viewers only look | button 12 |
| `ensure_open` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 22 | an archived wallet is read-only for everyone | button 12 |
| `ExpenseService._check_fields` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 75 | the date and category rules; returns the category name | button 12 |
| `CategoryRepository.get` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 28 | a category, only if it belongs to this wallet | button 12 |
| `build_shares` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 41 | checks the payer and the people in the split, then works out every share (used by expenses and recurring bills) | button 12 |
| `WalletRepository.roles` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 50 | user id -> role, for everyone currently in the wallet | button 12 |
| `compute_shares` | [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up), line 27 | returns user_id -> share in paise; the shares always add up to total_paise exactly | button 12 |
| `ExpenseRepository.add` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 30 | stages a new expense (with its shares) or settlement | button 12 |
| `announce_new_expense` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 57 | the history line, notifications and live message for a new expense (also used by recurring bills) | button 12 |
| `format_rupees` | [`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown), line 21 | 10000000 -> "₹1,00,000.00", -3666 -> "-₹36.66": indian grouping, for messages people read | button 12 |
| `check_budget` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 28 | after spending changes: sends the 80% and 100% alerts, each at most once per category per month | button 12 |
| `BudgetRepository.for_category` | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 26 | the budget of one category, if it has one | button 12 |
| `BudgetRepository.record_alert` | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 34 | saves "this alert was sent"; returns False if it was already saved (the unique key stops a second one) | button 12 |
| `edit_expense` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 51 | replace an expense and its split; send back the version you loaded | button 13 |
| `ExpenseService.update` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 127 | changes an expense and its split together; refuses if someone else saved it first | button 13 |
| `ExpenseService._load` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 87 | a live expense of this wallet, or 404 | button 13 |
| `ExpenseService._require_author_or_owner` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 94 | members can change only what they added; the owner can change anything | button 13 |
| `_diff` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 179 | field -> [old, new] for every field the edit changed, in words a person can read | button 13 |
| `_diff.<locals>.split_text` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 181 | helper inside `_diff`: writes a split as text for the before/after record. | button 13 |
| `_diff.<locals>.split_text.<locals>.<genexpr>` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 182 | a one-line loop inside `split_text`: one text piece per share (`name amount`), joined with commas. | button 13 |
| `delete_expense` | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), line 57 | soft delete | button 16 |
| `ExpenseService.delete` | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 165 | soft delete: the row stays, marked deleted, and stops counting everywhere | button 16 |
| `get_service` | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 12 | one service per request | button 17 |
| `BalanceService.__init__` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 19 | builds the balance service. | button 17 |
| `balances` | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 20 | balances and who should pay whom | button 17 |
| `BalanceService.balances` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 23 | each person's balance and the fewest payments that clear them all | button 17 |
| `BalanceService.balances.<locals>.<lambda>` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 32 | the sort key of line 32: people are listed with the biggest balance first (`-balances[u]`), and by name when two balances are equal. | button 17 |
| `suggest_payments` | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 18 | greedy: the person who owes most pays the person owed most, until everyone is at zero | button 17 |
| `suggest_payments.<locals>.<genexpr>` | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 20 | a one-line loop of `suggest_payments`: it collects the people with a negative (debtors, line 20) or a positive (creditors, line 21) balance into a list that is then sorted, biggest first. | button 17 |
| `suggest_payments.<locals>.<genexpr>` | [`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 21 | a one-line loop of `suggest_payments`: it collects the people with a negative (debtors, line 20) or a positive (creditors, line 21) balance into a list that is then sorted, biggest first. | button 17 |
| `settlements` | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 26 | recorded payments, newest first | button 17 |
| `BalanceService.settlements` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 45 | every recorded payment, newest first | button 17 |
| `ExpenseRepository.list_settlements` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 136 | all settle-ups of a wallet, newest first, deleted ones included | button 17 |
| `BalanceService._settlements_out` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 38 | settlement rows -> api objects with names | button 17 |
| `record_payment` | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 32 | record a payment made outside the app | button 19 |
| `BalanceService.record_payment` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 49 | records "from paid to" outside the app; balances move by that amount | button 19 |
| `BalanceService.record_payment.<locals>.<genexpr>` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 58 | a one-line loop over the two people of the payment: it is true if **either** of them is not an owner or a member of this wallet, which makes `any(...)` refuse the payment. | button 19 |
| `delete_payment` | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes), line 38 | soft delete a payment | button 20 |
| `BalanceService.delete_payment` | [`backend/app/services/balances.py`](03%20code%20walkthrough_6.md#52-backendappservicesbalancespy-balances-suggestions-and-settle-up-payments), line 74 | soft delete, by whoever recorded it or the owner | button 20 |
| `ExpenseRepository.get_settlement` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 132 | a settlement, only if it belongs to this wallet | button 20 |
| `get_service` | [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 13 | one service per request | button 21 |
| `BudgetService.__init__` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 50 | builds the budget service. | button 21 |
| `budgets` | [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 21 | every budget with spending for the month (this month if none is given) | button 21 |
| `BudgetService.for_month` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 54 | every budget with this month's spending | button 21 |
| `get_reports` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 24 | one service per request | button 21 |
| `monthly_report` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 37 | totals by category and by person for ?month=YYYY-MM | button 21 |
| `ReportService.monthly` | [`backend/app/services/reports.py`](03%20code%20walkthrough_7.md#57-backendappservicesreportspy-the-monthly-report), line 17 | totals by category (with budget use) and by person (paid vs share) for one month | button 21 |
| `ExpenseRepository.paid_in` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 101 | user id -> what they paid in [start, end) | button 21 |
| `ExpenseRepository.shares_in` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 111 | user id -> their shares of expenses in [start, end) | button 21 |
| `ExpenseRepository.month_count` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 94 | how many non-deleted expenses fall in [start, end) | button 21 |
| `set_budget` | [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 28 | set or change a category's limit (owner) | button 22 |
| `BudgetService.set` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 58 | creates or changes a category's limit, then rechecks alerts | button 22 |
| `require_owner` | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 28 | 403 unless the person asking is the owner | button 22 |
| `BudgetRepository.add` | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 14 | stages a new budget | button 22 |
| `remove_budget` | [`backend/app/api/budgets.py`](03%20code%20walkthrough_8.md#65-backendappapibudgetspy-budget-routes), line 34 | remove a category's limit (owner) | button 24 |
| `BudgetService.delete` | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 82 | removes a category's limit | button 24 |
| `BudgetRepository.delete` | [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 30 | removes a budget | button 24 |
| `get_service` | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 12 | one service per request | button 25 |
| `RecurringService.__init__` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 33 | builds the recurring-bill service. | button 25 |
| `list_bills` | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 20 | every recurring bill | button 25 |
| `RecurringService.for_wallet` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 53 | every bill of the wallet | button 25 |
| `RecurringRepository.for_wallet` | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 23 | all bills of a wallet, stopped ones last | button 25 |
| `RecurringService._out` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 44 | bill rows -> api objects with names | button 25 |
| `RecurringIn.check_day` | [`backend/app/schemas/recurring.py`](03%20code%20walkthrough_3.md#34-backendappschemasrecurringpy-recurring-bills), line 25 | the allowed range of day depends on the frequency | button 26 |
| `add_bill` | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 26 | a new recurring bill (owner) | button 26 |
| `RecurringService.create` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 57 | the owner adds a bill; its first due date is worked out from the start date | button 26 |
| `RecurringService._validate` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 37 | the same checks as an expense: a visible category, money people, a split that adds up | button 26 |
| `first_due_on_or_after` | [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills), line 13 | the first date on or after start that matches the rule; day is 1-28 for monthly, 0-6 (monday=0) for weekly | button 26 |
| `next_due` | [`backend/app/domain/schedule.py`](03%20code%20walkthrough_2.md#17-backendappdomainschedulepy-due-dates-of-recurring-bills), line 21 | the due date after current | button 26 |
| `RecurringRepository.add` | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 15 | stages a new bill | button 26 |
| `schedule_text` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 25 | "monthly on day 1" or "weekly on Friday", for history lines | button 26 |
| `edit_bill` | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 32 | change a bill from its next due date on (owner) | button 27 |
| `RecurringService.update` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 88 | edits a bill; already-added expenses are not touched | button 27 |
| `RecurringService._load_changeable` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 77 | an owner-only, not-stopped bill of this wallet | button 27 |
| `RecurringRepository.get` | [`backend/app/repositories/recurring.py`](03%20code%20walkthrough_4.md#43-backendapprepositoriesrecurringpy-queries-about-recurring-bills), line 19 | a bill, only if it belongs to this wallet | button 27 |
| `_diff` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 182 | field -> [old, new] for every field an edit changed, in words a person can read | button 27 |
| `_diff.<locals>.split` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 187 | helper inside `_diff`: writes a split as text for the before/after record. | button 27 |
| `_diff.<locals>.split.<locals>.<genexpr>` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 188 | a one-line loop inside `split`: one text piece per person of the split (`name (value)`), joined with commas. | button 27 |
| `_diff.<locals>.schedule` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 184 | helper inside `_diff`: writes a bill's schedule as text for the before/after record. | button 27 |
| `set_bill_status` | [`backend/app/api/recurring.py`](03%20code%20walkthrough_8.md#66-backendappapirecurringpy-recurring-bill-routes), line 38 | pause, resume or stop (owner) | button 28 |
| `RecurringService.set_status` | [`backend/app/services/recurring.py`](03%20code%20walkthrough_7.md#54-backendappservicesrecurringpy-recurring-bills-and-the-scheduled-job), line 110 | pause, resume or stop; resuming skips the dates missed while paused | button 28 |
| `get_service` | [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 13 | one service per request | button 31 |
| `ImportService.__init__` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 92 | builds the import service. | button 31 |
| `list_imports` | [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 21 | past imports and their results | button 31 |
| `ImportService.for_wallet` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 96 | past imports with their results | button 31 |
| `ImportRepository.for_wallet` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 46 | a wallet's imports, newest first | button 31 |
| `upload_statement` | [`backend/app/api/imports.py`](03%20code%20walkthrough_8.md#67-backendappapiimportspy-statement-import-routes), line 27 | saves the file and answers at once; the rows are processed after the response (fastapi doc 08 section 9) | button 32 |
| `ImportService.start` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 100 | checks the file type and size, saves it, and answers straight away; processing happens after the response | button 32 |
| `ImportRepository.add` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 38 | stages a new import | button 32 |
| `run_import` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 198 | the background task: its own session, because the request's session is closed by now | button 32 |
| `ImportService.process` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 117 | turns each good row into an expense; one transaction, so a crash adds nothing | button 32 |
| `ImportRepository.get` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 42 | one import by id | button 32 |
| `ImportService._process` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 133 | the row loop; raises BadFile for a file that can't be used at all | button 32 |
| `read_rows` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 35 | csv or xlsx -> a list of {column name in lower case: value}, empty rows dropped | button 32 |
| `read_rows.<locals>.<genexpr>` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 56 | a one-line loop inside `read_rows`: it is true for a row of the file that has at least one value that is not empty, so a fully empty row is dropped. | button 32 |
| `parse_date` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 62 | an excel date, or text as 2027-01-31, 31/01/2027 or 31-01-2027 | button 32 |
| `parse_amount` | [`backend/app/services/imports.py`](03%20code%20walkthrough_7.md#55-backendappservicesimportspy-statement-imports-saved-at-once-and-processed-in-the-background), line 76 | an excel number or text like "1,250.50" -> paise; must be positive | button 32 |
| `rupees_to_paise` | [`backend/app/domain/money.py`](03%20code%20walkthrough_2.md#13-backendappdomainmoneypy-money-in-paise-and-how-it-is-shown), line 7 | turns "900", "900.5" or "900.50" into 90050 paise; raises ValueError for anything else | button 32 |
| `ExpenseRepository.is_duplicate` | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 121 | true if a non-deleted expense with the same date, amount and description already exists | button 32 |
| `invite` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 56 | invite a username (owner) | button 35 |
| `InviteService.create` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 123 | the owner invites a username as member or viewer | button 35 |
| `InviteRepository.pending` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 25 | the pending invite for this person in this wallet, if there is one | button 35 |
| `InviteRepository.add` | [`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 17 | stages a new invite | button 35 |
| `cancel_invite` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 68 | take back a pending invite (owner) | button 36 |
| `InviteService.cancel` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 149 | the owner takes back a pending invite | button 36 |
| `change_role` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 32 | member <-> viewer (owner) | button 37 |
| `MemberService.change_role` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 48 | the owner switches someone between member and viewer | button 37 |
| `MemberService._other_member` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 35 | someone else's membership in this wallet, or 404 | button 37 |
| `UserRepository.get` | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 17 | one user by id | button 37 |
| `MemberService._require_zero_balance` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 42 | nobody leaves or stops handling money while they still owe or are owed | button 37 |
| `remove_member` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 38 | take someone out at a zero balance (owner) | button 39 |
| `MemberService.remove` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 67 | the owner takes someone out, only at a zero balance | button 39 |
| `WalletRepository.delete_membership` | [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 69 | takes someone out of the wallet | button 39 |
| `leave` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 44 | leave at a zero balance (not the owner) | button 40 |
| `MemberService.leave` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 82 | anyone but the owner can leave, at a zero balance | button 40 |
| `update_wallet` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 39 | rename or re-describe (owner) | button 41 |
| `WalletService.update` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 50 | renames the wallet or changes its description | button 41 |
| `add_category` | [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 26 | a new category (owner) | button 42 |
| `CategoryService.create` | [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 26 | the owner adds a category | button 42 |
| `CategoryService._require_free_name` | [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 20 | names are unique inside a wallet, ignoring case | button 42 |
| `CategoryRepository.get_by_name` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 32 | case-insensitive name lookup inside one wallet | button 42 |
| `CategoryRepository.add` | [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 15 | stages a new category | button 42 |
| `update_category` | [`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 32 | rename, hide or unhide (owner) | button 43 |
| `CategoryService.update` | [`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 40 | the owner renames, hides or unhides a category; old expenses keep it either way | button 43 |
| `archive_wallet` | [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 45 | archive or reopen (owner) | button 44 |
| `WalletService.set_archived` | [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 68 | archives the wallet (read-only for everyone) or opens it again | button 44 |
| `transfer_ownership` | [`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 50 | hand the owner role to a member (owner) | button 46 |
| `MemberService.transfer_ownership` | [`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 96 | a member becomes the owner; the old owner becomes a member | button 46 |
| `get_activity` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 14 | one service per request | button 47 |
| `activity` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 29 | the wallet's history, newest first, 30 per page | button 47 |
| `ActivityService.page` | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 18 | newest first, 30 per page, optionally for one person or one kind of change | button 47 |
| `ActivityRepository.page` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 19 | one page of history (newest first) with each actor's name, and the total count | button 47 |
| `mark_read` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 49 | one notification read | button 50 |
| `NotificationService.mark_read` | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 38 | one notification read | button 50 |
| `NotificationRepository.get` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 73 | a notification, only if it belongs to this person | button 50 |
| `mark_all_read` | [`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 55 | all notifications read | button 51 |
| `NotificationService.mark_all_read` | [`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 46 | every notification read | button 51 |
| `NotificationRepository.mark_all_read` | [`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 77 | one update for all of a person's unread notifications | button 51 |
| `update_me` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 39 | changes the display name | button 52 |
| `AuthService.update_profile` | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 38 | changes the display name | button 52 |
| `change_password` | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 45 | changes the password after checking the old one | button 53 |
| `AuthService.change_password` | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 44 | the old password must be right before the new one is saved | button 53 |

---
