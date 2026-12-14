# Shared Wallet, doc 4 of 5: from the button to the database and back (part 1 of 6)

This is part 1 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **how the frontend and the backend start, and the path of one request**.

**All the parts of doc 4:**

- **part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request** (this part)
- [part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard](04%20frontend%20to%20backend_2.md)
- [part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form](04%20frontend%20to%20backend_3.md)
- [part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills](04%20frontend%20to%20backend_4.md)
- [part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings](04%20frontend%20to%20backend_5.md)
- [part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions](04%20frontend%20to%20backend_6.md)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What is the exact command that starts the frontend, and what does it print? → [How the frontend starts](#1-how-the-frontend-starts)
- Which file runs first, and which screen appears first? → [How the frontend starts](#1-how-the-frontend-starts)
- Why do some requests appear twice? → [How the frontend starts](#1-how-the-frontend-starts)
- What is the exact command that starts the backend, and what does it print? → [How the backend starts](#2-how-the-backend-starts)
- In which order are the files imported? → [How the backend starts](#2-how-the-backend-starts)
- What does `main.py` build, and in which order? → [How the backend starts](#2-how-the-backend-starts)
- What does a request look like on the wire, and what comes back? → [The path of one request](#3-the-path-of-one-request)
- How does one request travel through middleware, dependencies, route, service, repository and SQL? → [The path of one request](#3-the-path-of-one-request)
- What does `request()` in `client.ts` do? → [The path of one request](#3-the-path-of-one-request)
- How does a change in one browser reach the other browsers? → [The live-update loop](#4-the-live-update-loop)
- Why are the messages sent only after the commit? → [The live-update loop](#4-the-live-update-loop)
- What exactly arrives over the websocket? → [The live-update loop](#4-the-live-update-loop)
- How do I read a trace (indentation, `->`, `SQL`, `[file:line]`)? → [How to read a trace](#5-how-to-read-a-trace)
- How were the traces recorded, and are they real? → [How to read a trace](#5-how-to-read-a-trace)

---

## 1. How the frontend starts

### Simple version

The frontend is a small web server called Vite that hands the browser a few files. The browser runs them, React draws a login screen in an empty box, and nothing is asked of the backend until you log in.

### Real-life example

A restaurant opens its doors before it has any food on the plates: the lights go on (Vite is ready), the first guest walks in and is shown to the reception desk (`RequireAuth`) because he has no reservation (no token). Only when he gives his name (Log in) does the kitchen (the backend) get its first order.

### Real-world use case

Every single-page app starts this way: one HTML file, one script, an empty box, and a guard that decides between the login screen and the app. This is also what a production site does; only the files come from a static host instead of Vite.

### Technical deep dive

**1.1 The command that starts the frontend**

The frontend is started from the `frontend` folder with one command. It is the line that is written in `package.json` under `scripts`, so `npm run dev` means "run the script called dev", which is the program `vite`. This is the real output, recorded when the command was run for this doc:

```text

> shared-wallet-frontend@1.0.0 dev
> vite


  VITE v8.4.2  ready in 147 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

**What each part does:**

- `shared-wallet-frontend@1.0.0 dev` and `vite`: npm prints the name and version of the project and the script it is about to run. The second line is the script itself.
- `VITE v8.4.2  ready in 147 ms`: Vite is the dev server. It did **not** build the whole app; it only started a small web server, which is why it is ready in a fraction of a second. It turns each file into something the browser can run at the moment the browser asks for it.
- `Local: http://localhost:5173/`: the address to open in the browser. Port 5173 matters: the backend only accepts requests from pages that come from exactly this address (`cors_origins` in [`backend/app/config.py`](03%20code%20walkthrough_1.md#2-backendappconfigpy-the-settings), line 15), so the frontend must really be on 5173. The project's `vite.config.ts` ([`frontend/vite.config.ts`](03%20code%20walkthrough_11.md#92-frontendviteconfigts-the-dev-servers-settings), line 8) sets `strictPort: true`, which makes Vite stop with an error instead of quietly moving to 5174 when 5173 is busy.
- `Network: use --host to expose`: only your own computer can reach the server, which is what you want while developing.

**1.2 What the browser asks for when you open that address**

Nothing has run in the browser yet, so the first request is for the page itself. The browser then follows the `<script>` tag inside it, and that script imports other files, which the browser requests one by one as it reads them. This is the real list of requests that a fresh browser sent in this order, recorded in the first step of the real run (the `?v=...` parts are Vite's version stamps for libraries, shortened here):

```text
 1  GET /  ->  200
 2  GET /@vite/client  ->  200
 3  GET /src/main.tsx  ->  200
 4  GET /@react-refresh  ->  200
 5  GET /node_modules/.vite/deps/react.js?v=...  ->  200
 6  GET /node_modules/.vite/deps/react-dom_client.js?v=...  ->  200
 7  GET /node_modules/.vite/deps/react-router-dom.js?v=...  ->  200
 8  GET /src/App.tsx  ->  200
 9  GET /src/auth/AuthContext.tsx  ->  200
10  GET /src/styles.css  ->  200
11  GET /node_modules/.vite/deps/react_jsx-dev-runtime.js?v=...  ->  200
12  GET /node_modules/.vite/deps/react-KD50BIoF.js?v=...  ->  200
13  GET /node_modules/.vite/deps/react-dom-C6ZTrTOY.js?v=...  ->  200
14  GET /src/auth/RequireAuth.tsx  ->  200
15  GET /src/components/AppLayout.tsx  ->  200
16  GET /src/pages/ActivityPage.tsx  ->  200
17  GET /src/pages/BalancesPage.tsx  ->  200
18  GET /src/pages/BudgetsPage.tsx  ->  200
19  GET /src/pages/DashboardPage.tsx  ->  200
20  GET /src/pages/ExpenseFormPage.tsx  ->  200
21  GET /src/pages/ExpensesPage.tsx  ->  200
22  GET /src/pages/ImportPage.tsx  ->  200
23  GET /src/pages/LoginPage.tsx  ->  200
24  GET /src/pages/MembersPage.tsx  ->  200
25  GET /src/pages/NotificationsPage.tsx  ->  200
26  GET /src/pages/ProfilePage.tsx  ->  200
27  GET /src/pages/RecurringPage.tsx  ->  200
28  GET /src/pages/RegisterPage.tsx  ->  200
29  GET /src/pages/WalletLayout.tsx  ->  200
30  GET /src/pages/WalletsPage.tsx  ->  200
31  GET /src/api/client.ts  ->  200
32  GET /src/api/endpoints.ts  ->  200
33  GET /src/auth/BellContext.tsx  ->  200
34  GET /src/components/Feedback.tsx  ->  200
35  GET /src/hooks/useLoad.ts  ->  200
36  GET /src/lib/dates.ts  ->  200
37  GET /src/lib/money.ts  ->  200
38  GET /src/components/SplitEditor.tsx  ->  200
39  GET /src/hooks/useSocket.ts  ->  200
40  GET /src/lib/roles.ts  ->  200
41  GET /node_modules/vite/dist/client/env.mjs  ->  200
```

**How to read this list:** it has 41 lines. Line 1 is the HTML page. Line 2 (`@vite/client`) is a small Vite helper that keeps a websocket open to the dev server (to `ws://localhost:5173`, not to the backend) so that a saved file can refresh the page; it is not part of the app. Line 3 is `main.tsx`, the first file of the app, and line 4 is Vite's helper for refreshing React components. Lines 5 to 7 are the libraries `main.tsx` imports (React, ReactDOM, the router), which Vite has already prepared; lines 11 to 13 are more library files those need. From line 8 on, each of the app's own files is requested because an earlier file imported it: `main.tsx` imports `App.tsx`, `AuthContext.tsx` and `styles.css`, `App.tsx` imports the guard, the frame and every page, and the pages import `client.ts`, `endpoints.ts` and the hooks. **No request goes to port 8000 in this list**: the first screen needs no data, so the backend is not contacted at all.

**1.3 The files that run first, in order**

**The code:** from [`frontend/index.html`](03%20code%20walkthrough_11.md#88-frontendindexhtml-the-one-web-page-of-the-app), lines 1 to 13:

```text
 1  <!doctype html>
 2  <html lang="en">
 3    <head>
 4      <meta charset="UTF-8" />
 5      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
 6      <title>Shared Wallet</title>
 7    </head>
 8    <body>
 9      <!-- react draws the whole app inside this one div (react doc 07 section 4) -->
10      <div id="root"></div>
11      <script type="module" src="/src/main.tsx"></script>
12    </body>
13  </html>
```

**What each part does:**

- Line 10, `<div id="root"></div>`: an empty box. React will draw the whole app inside it; the page has no other content.
- Line 11, `<script type="module" src="/src/main.tsx">`: tells the browser to load and run `main.tsx`. `type="module"` lets that file use `import`. This one line is why the browser asks for `/src/main.tsx` in the list above.

**The code:** from [`frontend/src/main.tsx`](03%20code%20walkthrough_11.md#94-frontendsrcmaintsx-where-the-frontend-starts), lines 1 to 19:

```text
 1  import { StrictMode } from "react";
 2  import { createRoot } from "react-dom/client";
 3  import { BrowserRouter } from "react-router-dom";
 4  
 5  import { App } from "./App";
 6  import { AuthProvider } from "./auth/AuthContext";
 7  import "./styles.css";
 8  
 9  // the frontend starts here: find <div id="root"> in index.html and draw the app inside it (react doc 07 section 4)
10  createRoot(document.getElementById("root")!).render(
11    <StrictMode>
12      {/* the router reads the browser's address bar (react doc 04 section 1) */}
13      <BrowserRouter>
14        <AuthProvider>
15          <App />
16        </AuthProvider>
17      </BrowserRouter>
18    </StrictMode>,
19  );
```

**What each part does:**

- Line 10, `createRoot(document.getElementById("root")!).render(`: finds the `<div id="root">` and tells React to draw what follows inside it. The `!` only tells TypeScript that the box surely exists.
- Line 11, `<StrictMode>`: a development helper. In development it runs every effect twice on purpose, to expose code that is not safe to run twice. **This is why many requests in the recordings of this doc appear twice**; in a production build it does nothing.
- Line 13, `<BrowserRouter>`: lets the app read and change the browser's address bar without reloading the page.
- Line 14, `<AuthProvider>`: holds who is logged in, for every screen below it (explained below).
- Line 15, `<App />`: the table of routes, which decides which screen belongs to the address.

**The code:** from [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen), lines 22 to 48:

```text
22  export function App() {
23    return (
24      <Routes>
25        <Route path="/login" element={<LoginPage />} />
26        <Route path="/register" element={<RegisterPage />} />
27        {/* everything below needs a logged-in user */}
28        <Route element={<RequireAuth />}>
29          <Route element={<AppLayout />}>
30            <Route path="/" element={<WalletsPage />} />
31            <Route path="/notifications" element={<NotificationsPage />} />
32            <Route path="/profile" element={<ProfilePage />} />
33            <Route path="/wallets/:walletId" element={<WalletLayout />}>
34              <Route index element={<DashboardPage />} />
35              <Route path="expenses" element={<ExpensesPage />} />
36              <Route path="expenses/new" element={<ExpenseFormPage />} />
37              <Route path="expenses/:expenseId" element={<ExpenseFormPage />} />
38              <Route path="balances" element={<BalancesPage />} />
39              <Route path="budgets" element={<BudgetsPage />} />
40              <Route path="recurring" element={<RecurringPage />} />
41              <Route path="import" element={<ImportPage />} />
42              <Route path="members" element={<MembersPage />} />
43              <Route path="activity" element={<ActivityPage />} />
44            </Route>
45          </Route>
46        </Route>
47        <Route path="*" element={<Navigate to="/" replace />} />
48      </Routes>
```

**What each part does:**

- Lines 25 and 26, the `/login` and `/register` routes: these two screens can be seen by anyone.
- Line 28, `<Route element={<RequireAuth />}>`: a route with no address of its own. It wraps every route inside it and decides whether to show them (see the next piece).
- Line 29, `<Route element={<AppLayout />}>`: the frame (the top bar with the brand, the bell and Log out) around every logged-in screen.
- Lines 30 to 32, `/`, `/notifications`, `/profile`: the logged-in screens that are not inside a wallet.
- Lines 33 to 44, `/wallets/:walletId` and its children: `WalletLayout` loads one wallet and draws the tab bar; the child decides which tab: the index route is the dashboard, and `expenses`, `balances` and so on are the other tabs.
- Line 47, `path="*"` with `Navigate to="/"`: any address that matches nothing goes to `/`.

**The code:** from [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), lines 22 to 37:

```text
22  export function AuthProvider({ children }: { children: ReactNode }) {
23    const [user, setUser] = useState<User | null>(null);
24    const [checking, setChecking] = useState(getToken() !== null);
25    const [expired, setExpired] = useState(false);
26  
27    useEffect(() => {
28      // a rejected token anywhere: forget it and the user; RequireAuth then sends you to log in (doc 1 section 17)
29      setUnauthorizedHandler(() => {
30        clearToken();
31        setUser(null);
32        setExpired(true);
33      });
34      // at start-up: if a token was saved, ask the backend who it belongs to
35      if (getToken() === null) return;
36      api.me().then(setUser).catch(() => undefined).finally(() => setChecking(false));
37    }, []);
```

**What each part does:**

- Line 23, `useState<User | null>(null)`: nobody is logged in yet.
- Line 24, `useState(getToken() !== null)`: `checking` is true only if a token is saved in the browser's `localStorage`. The very first time, nothing is saved, so `checking` is false and the app does not wait for anything.
- Lines 28 to 33: registers what to do when the backend says a token is no longer good: forget the token and the user, and remember that the session expired. This is used in the "expired token" button later in this doc.
- Line 35, `if (getToken() === null) return;`: **no token, no request.** On the first visit this is where the start-up ends.
- Line 36, `api.me().then(setUser)...`: with a saved token, the app asks the backend `GET /auth/me` once to find out who it belongs to; `checking` stays true until the answer comes. This is the request you see at the start of a page refresh when you are already logged in.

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

**What each part does:**

- Line 9, `if (checking)`: while the app is asking who the saved token belongs to, it shows `Loading…` instead of flashing the login screen.
- Line 11, `if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />`: nobody is logged in, so the app moves to `/login`. `replace` means the Back button will not return to the guarded page. `state` carries the page you wanted (`from`) so that, after logging in, the app can bring you back to it.
- Line 13, `<Outlet />`: a user exists, so draw whichever child route matched.

![The frontend start-up as eight steps from top to bottom: 1. you type npm run dev, which runs Vite on port 5173; 2. the browser opens http://localhost:5173/ and asks Vite for /; 3. index.html, containing the div with id root and the script tag for /src/main.tsx; 4. main.tsx, which calls createRoot render with StrictMode, BrowserRouter, AuthProvider and App; 5. AuthProvider, which finds no saved token so the user is null and no request is sent; 6. App.tsx, where the address / matches the route inside RequireAuth; 7. RequireAuth, which sees that the user is null and navigates to /login; 8. LoginPage, the first screen, with Username, Password and the Log in button](../diagrams/wallet_flow_frontend_start.png)

**How to read this diagram:** follow the arrows from top to bottom; each box is one file or one program, in the order they run. Yellow is you, blue is the browser and the files it loads, purple is the code that decides who may see what, and green is the first thing you see. The path ends at the login screen because box 5 found no saved token: with a token, boxes 5 to 7 would instead send `GET /auth/me` and, if it succeeded, show the screen of the address you typed.

**1.4 The first screen, as the real browser showed it**

After those steps, the real browser's address bar and page text were read straight from the page:

```text
address: /login
text:    Shared Wallet Username Password Log in No account yet? Register
```

The address is `/login` although the person opened `/`: that is the `Navigate` of the code above. Seen from the network: no request after the files above, and none to the backend.

**1.5 What happens after "Log in" is pressed**

The code of the Log in button is explained in the login section of this doc (button 1 there). Here only the shape of what follows, because it is the same for every login. This is the order in which the real browser sent its requests, with the answers it got:

```text
1  POST /auth/token  ->  200
2  GET /auth/me  ->  200
3  GET /wallets  ->  200
4  GET /invites  ->  200
5  GET /notifications  ->  200
6  GET /wallets  ->  200
7  GET /invites  ->  200
8  GET /notifications  ->  200

and these are the two websockets it opened:
WS ws://localhost:8000/ws/me?token=<hidden>   (twice)
```

And this is the order in which the backend saw them (`OPTIONS` rows, the browser's permission questions, are left out here):

```text
1  POST /auth/token  ->  200
2  GET /auth/me  ->  200
3  WS /ws/me  ->  accepted
4  GET /wallets  ->  200
5  GET /invites  ->  200
6  GET /notifications  ->  200
7  GET /wallets  ->  200
8  WS /ws/me  ->  accepted
9  GET /invites  ->  200
10  GET /notifications  ->  200
```

**What to notice:**

- Request 1 is the only one without a token: you cannot have one before you log in. Its answer starts like this: `{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdW...` — a JWT, which `request()` saves in `localStorage` under the key `shared_wallet_token` and sends, from then on, in the header `Authorization: Bearer ...` of every request.
- Request 2, `GET /auth/me`, asks who owns the token, so the top bar can show the name `Ravi` (the answer was `{"id":1,"username":"ravi","display_name":"Ravi","email":"ravi@example.com"}`).
- Requests 3 to 8 are three loads, **each sent twice**: `/wallets` and `/invites` for the "My wallets" screen, `/notifications` for the bell in the top bar. The twins are `StrictMode` running each effect twice in development, not a bug in the app and not something a production build does. The backend really ran each twice, which is why the second list has two `GET /wallets`.
- The two `/ws/me` lines are the same story: the bell's websocket was opened by the first run of the effect, closed by React's cleanup, and opened again by the second run. The backend accepted both (`WS /ws/me  ->  accepted`); `useSocket`'s cleanup ([`frontend/src/hooks/useSocket.ts`](03%20code%20walkthrough_12.md#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops), lines 35 to 41) is written to close the first one as soon as it has opened, so only one stays.
- The order in which the backend saw requests 3 to 8 differs from the order in which the browser sent them: they travel on separate connections and each first needed its CORS permission check, so whichever finished first ran first. Nothing depends on the order.

### Connecting back

[`frontend/index.html`](03%20code%20walkthrough_11.md#88-frontendindexhtml-the-one-web-page-of-the-app), [`frontend/src/main.tsx`](03%20code%20walkthrough_11.md#94-frontendsrcmaintsx-where-the-frontend-starts), [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen), [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app) and [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen) are explained line by line in doc 3. [react doc 07 section 4](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#4-how-the-app-starts) explains how an app mounts into the root box; [react doc 04 section 6](../../react/docs/04%20routing.md#6-protected-routes) explains the guard. The next section starts the other half, the backend.

---

## 2. How the backend starts

### Simple version

A program called uvicorn imports `app/main.py`, which builds the FastAPI application with `create_app()` and runs a start-up function. After that it just waits for requests.

### Real-life example

Opening a shop in the morning: you unlock the door, turn on the lights and the till, put the sign on the door and start a background timer that restocks the shelves every hour. Customers can come in only when all of that has been done.

### Real-world use case

Every FastAPI service starts like this on a laptop and on a server. The only differences are the settings (database address, secret key, allowed origins), which come from the environment, so the same code runs everywhere.

### Technical deep dive

**2.1 The command that starts the backend**

From the `backend` folder, with the virtual environment active, the backend is started with `uvicorn app.main:app --reload`. In the recorded run the port was changed with `--port 8001` only because port 8000 was busy with the recorder of this doc; normally the port is 8000. This is the real output (the first line has the long folder name of the cloud machine where it was recorded, shortened here to `.../backend`):

```text
INFO:     Will watch for changes in these directories: ['.../backend']
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
INFO:     Started reloader process [7881] using StatReload
INFO:     Started server process [7883]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
2026-12-14 16:16:08,423 INFO shared_wallet: scheduled jobs: 0 recurring expenses added, 0 old notifications removed
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [7883]
INFO:     Stopping reloader process [7881]
```

**What each part does:**

- `uvicorn app.main:app`: uvicorn is the program that listens on the network port. `app.main:app` means "import the module `app.main` (the file `app/main.py`) and take the object called `app` out of it". That object is the FastAPI application.
- `--reload`: uvicorn starts a second process that watches the code folder and restarts the server when a file changes. That is why two processes are printed: `Started reloader process` (the watcher) and `Started server process` (the real server).
- `Uvicorn running on http://127.0.0.1:8001`: the server is listening; only your own computer can reach it.
- `Waiting for application startup.` and `Application startup complete.`: uvicorn ran the app's **lifespan** start-up (next piece). It is the moment the app is really ready.
- `scheduled jobs: 0 recurring expenses added, 0 old notifications removed`: not uvicorn but the app itself, printed by the scheduler job that starts at the end of the lifespan start-up. With an empty database there was nothing to add or to remove.
- The lines from `Shutting down` on appeared when the server was stopped with Ctrl+C: the lifespan shut-down ran (it stops the scheduler and closes the database connections).

**2.2 What Python loads, in order, before the first request**

Saying "import `app.main`" makes Python read `app/main.py`, which imports the routers, which import the services, which import the repositories and models. This is the real tree of that, recorded with Python's `-X importtime` option: **an indented module was loaded because the module above it imported it for the first time**. A module that was already loaded is not printed again, so each module appears once, under the first module that needed it:

```text
app.main
  app
  app.api
  app.api.auth
    app.core.deps
      app.core
      app.core.errors
      app.core.security
        app.config
      app.database
      app.domain.roles
        app.domain
      app.models
        app.models.activity
          app.models.base
        app.models.budget
        app.models.expense
        app.models.notification
        app.models.recurring
        app.models.statement_import
        app.models.user
        app.models.wallet
    app.schemas.auth
      app.schemas
      app.schemas.common
    app.services.auth
      app.services
      app.repositories.users
        app.repositories
      app.services.base
        app.core.realtime
        app.domain.balances
        app.repositories.expenses
        app.repositories.wallets
  app.api.balances
    app.schemas.expenses
      app.domain.money
    app.services.balances
  app.api.budgets
    app.schemas.budgets
    app.services.budgets
      app.repositories.budgets
      app.repositories.categories
  app.api.categories
    app.schemas.wallets
    app.services.categories
  app.api.expenses
    app.services.expenses
      app.domain.splits
  app.api.history
    app.schemas.misc
    app.services.history
      app.repositories.history
    app.services.reports
  app.api.imports
    app.services.imports
  app.api.members
    app.services.members
      app.repositories.invites
  app.api.recurring
    app.schemas.recurring
    app.services.recurring
      app.domain.schedule
      app.repositories.recurring
  app.api.wallets
    app.services.wallets
  app.api.ws
  app.core.middleware
  app.core.scheduler
```

**How to read this tree:** start at the top, `app.main`. Its first import is `app.api.auth`, the login routes, and that in turn pulls in `app.core.deps` (the dependencies that find the user), which pulls in `app.core.security`, `app.database`, `app.domain.roles` and `app.models` (all the 14 table classes, one per file). Then `app.schemas.auth` and `app.services.auth` follow, and `app.services.base` loads the layers every service shares. Everything after that is the other routers in alphabetical order, each loading only what is new: `app.api.balances`, `app.api.budgets` and so on. The last lines, `app.core.middleware` and `app.core.scheduler`, are imported by `main.py` itself. The tree shows how the layers are stacked: routes at the top level, services and schemas under them, repositories and models at the bottom.

**2.3 `create_app()`: building the application**

**The code:** from [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), lines 47 to 68:

```text
47  def create_app() -> FastAPI:
48      """ builds the app: middleware, error handlers and every router """
49      app = FastAPI(title="Shared Wallet", version="1.0.0", lifespan=lifespan)
50      register_middleware(app)
51      # added last, so it is the outermost layer and even error responses get cors headers (fastapi doc 11)
52      app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
53                         allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Request-ID"])
54      register_error_handlers(app)
55      app.add_exception_handler(RequestValidationError, validation_error_handler)
56      app.add_exception_handler(IntegrityError, integrity_error_handler)
57      for module in (auth, wallets, members, categories, expenses, balances, budgets, recurring, imports, history, ws):
58          app.include_router(module.router)
59  
60      @app.get("/health", tags=["health"])
61      async def health():
62          """ for a load balancer or a quick check that the server is up """
63          return {"status": "ok"}
64  
65      return app
66  
67  
68  app = create_app()
```

**What each part does:**

- Line 49: creates the `FastAPI` object, with the `lifespan` function to run at start-up and shut-down.
- Line 50, `register_middleware(app)`: adds the request-id and timing middleware ([`backend/app/core/middleware.py`](03%20code%20walkthrough_1.md#9-backendappcoremiddlewarepy-the-request-id-and-timing)), which wraps every request.
- Lines 52 and 53: adds the CORS middleware **after** the other one. The last middleware added is the outermost layer, so the CORS layer sees every request first and every response last, even error responses. This is why the browser's permission question (the `OPTIONS` preflight) is answered by it, and why none of the app's own functions run for it.
- Lines 54 to 56: error handlers: the app's own errors (`AppError`, with the status each class carries), validation errors (422 in the app's own shape) and database integrity errors (409).
- Lines 57 and 58: every router is attached, one by one. Between them they provide the 49 HTTP endpoints and the 2 websockets.
- Lines 60 to 63: `/health`, a tiny endpoint to check that the server is up.
- Line 68, `app = create_app()`: runs at import time. **This is the object uvicorn takes**; when line 68 finishes, the application exists but nothing is listening yet.

**2.4 The lifespan and the scheduler**

**The code:** from [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app), lines 21 to 32:

```text
21  @asynccontextmanager
22  async def lifespan(app: FastAPI):
23      """ start-up: launch the scheduled job; shut-down: stop it and close database connections """
24      task = None
25      if settings.run_scheduler and not settings.testing:
26          task = asyncio.create_task(scheduler_loop(settings.scheduler_interval_seconds))
27      yield
28      if task:
29          task.cancel()
30          with suppress(asyncio.CancelledError):
31              await task
32      await engine.dispose()
```

**What each part does:**

- Line 25: the scheduler is started only if `run_scheduler` is true and `testing` is false (both are settings in [`backend/app/config.py`](03%20code%20walkthrough_1.md#2-backendappconfigpy-the-settings)). The tests switch it off, so no background job runs during a test.
- Line 26: `asyncio.create_task(...)` starts `scheduler_loop` ([`backend/app/core/scheduler.py`](03%20code%20walkthrough_1.md#11-backendappcoreschedulerpy-the-hourly-background-job)) in the background. It runs the jobs at once (`run_jobs_once`, which adds recurring expenses that are due and deletes old notifications) and then every 3600 seconds. This is the line `scheduled jobs: 0 ...` printed right after `Application startup complete.`
- Line 27, `yield`: everything above it is the start-up and everything below it is the shut-down. The server handles requests while it waits here.
- Lines 28 to 32: when the server stops, the scheduler task is cancelled and the database connections are closed.

### Connecting back

[`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app) is explained line by line in doc 3, and [doc 2 section 1](02%20architecture.md#1-the-big-picture-three-programs) gives the overview of the three programs. The next section follows one request after the server is running.

---

## 3. The path of one request

### Simple version

A button calls a small function; that function calls `fetch`; the browser sends a text message to the backend; the backend runs a fixed chain of functions, asks the database, and answers with JSON; React then draws the new data.

### Real-life example

Ordering at a counter: you tell the cashier what you want (button), the cashier writes the ticket with your name on it (the request with the token), the kitchen checks that you may order that (dependencies), cooks (service), takes ingredients from the shelves (repositories), and the plate comes back with a receipt (response).

### Real-world use case

Every screen of every web app is built from this one pattern. Once you can read one trace from top to bottom, you can read all of them: the rest of this doc only changes which functions are in the middle.

### Technical deep dive

The spine of this whole doc is one request, the simplest that touches every layer: the **Members** tab asks `GET /wallets/1/members` for the people of a wallet. Every other button in this doc has the same shape, only with more steps in the middle. First the code that sends it, then the recorded request, trace and response.

**3.1 The function every request goes through**

**The code:** from [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function), lines 46 to 72:

```text
46  export async function request<T>(method: string, path: string, body?: Body, withToken = true): Promise<T> {
47    const headers: Record<string, string> = {};
48    const token = withToken ? getToken() : null;
49    if (token) headers.Authorization = `Bearer ${token}`;
50    let payload: BodyInit | undefined;
51    if (body instanceof FormData || body instanceof URLSearchParams) {
52      // the browser sets the right content-type (multipart or form) itself
53      payload = body;
54    } else if (body !== undefined) {
55      headers["Content-Type"] = "application/json";
56      payload = JSON.stringify(body);
57    }
58  
59    let response: Response;
60    try {
61      response = await fetch(API_URL + path, { method, headers, body: payload });
62    } catch {
63      throw new ApiError(0, "network", "Can't reach the server. Is the backend running?");
64    }
65    if (response.status === 204) return undefined as T;
66    const data = await response.json().catch(() => null);
67    if (!response.ok) {
68      if (response.status === 401 && token) onUnauthorized();
69      throw new ApiError(response.status, data?.error ?? "error", data?.detail ?? response.statusText);
70    }
71    return data as T;
72  }
```

**What each part does:**

- Line 46, `request(method, path, body, withToken = true)`: every button of the app ends up here. `endpoints.ts` has one small function per backend endpoint (for example ``members: (id: number) => request<Member[]>("GET", `${w(id)}/members`)``, where `w(id)` is `/wallets/` and the id) and each calls `request()`.
- Lines 48 and 49: reads the token from `localStorage` and, if there is one, adds the header `Authorization: Bearer <token>`. `withToken` is false only for the login call, so a wrong password cannot be mistaken for an expired session.
- Lines 51 to 57: decides the body: a form (`FormData`, used for the statement upload, or `URLSearchParams`, used for login) is passed as it is and the browser sets its content type; any other body becomes JSON with `Content-Type: application/json`; a request with no body (like this one) sends none.
- Line 61: `fetch(API_URL + path, ...)` is the moment the request leaves the browser, to `http://localhost:8000/wallets/1/members`.
- Lines 62 to 64: if the server cannot be reached at all, the error is `Can't reach the server. Is the backend running?` (status 0).
- Line 65: status 204 ("No Content", used by deletes) has no body to read, so it returns nothing.
- Line 66: reads the JSON body (`null` if there is none).
- Lines 67 to 70: any status of 400 or more is turned into an `ApiError` that carries the backend's `{"error", "detail"}`; a 401 **with** a token also calls the "token rejected" handler of `AuthProvider`, which logs the user out.
- Line 71: success: the JSON data goes back to the caller.

**3.2 What the browser sent**

This is the request exactly as the real browser sent it (the token is shortened for display; the recorder replaces it by `<token>`):

```text
GET http://localhost:8000/wallets/1/members
Origin: http://localhost:5173
Authorization: Bearer <token>
```

**What each part does:**

- The first line is the method, the address and the path: `GET` (read, change nothing), port 8000 (the backend), `/wallets/1/members`.
- `Origin: http://localhost:5173`: the browser adds this itself, to say which page is asking. The backend's CORS middleware compares it with the allowed list.
- `Authorization: Bearer <token>`: the JWT from the login. It is the only proof of who is asking.
- There is no body, so no `Content-Type`.

**3.3 The backend's trace of that request**

The backend recorder logged every app function that ran for this one request (nothing else is shown: not FastAPI's or SQLAlchemy's own internals). Each line is a function call with its arguments, each indented level is a function called by the one above it, `[file:line]` is where it is written, `->` is what it returned and `SQL` is a statement sent to PostgreSQL with its parameters on the next line. The lines are numbered here so that the explanation can point at them:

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

Functions and statements that appear here for the first time in this doc:

- Line 1 — `register_middleware.<locals>.request_id_and_timing` ([`backend/app/core/middleware.py`](03%20code%20walkthrough_1.md#9-backendappcoremiddlewarepy-the-request-id-and-timing), line 14): gives every request an id, times it, and turns a crash into a clean 500
- Line 2 — `get_current_user` ([`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 23): reads the bearer token and loads the user it belongs to
- Line 3 — `read_access_token` ([`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 28): checks the signature and expiry, then returns the user id inside the token
- Line 5 — SQL `BEGIN`: the database transaction begins (SQLAlchemy sends it with the first statement).
- Line 6 — SQL `SELECT users.id, users.username, ... (6 columns) FROM users WHERE users.id = $1::INTEGER`: reads rows of `users` where users.id = $1::INTEGER.
- Line 9 — `get_wallet_access` ([`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 56): dependency for every /wallets/{wallet_id}/... route
- Line 10 — `load_wallet_access` ([`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller), line 45): 404 unless the user has a membership row in this wallet
- Line 11 — SQL `SELECT memberships.role FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER`: reads rows of `memberships` where memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER.
- Line 13 — SQL `SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER`: reads rows of `wallets` where wallets.id = $1::INTEGER.
- Line 17 — `get_members` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 12): one service per request
- Line 18 — `MemberService.__init__` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 23): builds the member service.
- Line 19 — `BaseService.__init__` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 53): the shared start of every service: keeps the session, an empty outbox of live messages and the list of things to announce after commit.
- Line 21 — `list_members` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 26): everyone with their role and balance
- Line 22 — `MemberService.list_members` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 27): everyone in the wallet with their role and balance
- Line 23 — `load_balances` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 40): every relevant person's balance, worked out from saved expenses and settle-ups (never stored)
- Line 24 — `ExpenseRepository.paid_totals` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 68): user id -> total they paid, over all non-deleted expenses
- Line 25 — SQL `SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GRO...`: counts or adds up rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false.
- Line 28 — `ExpenseRepository.share_totals` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 76): user id -> total of their shares, over all non-deleted expenses
- Line 29 — SQL `SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id W...`: counts or adds up rows of `expense_shares` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false.
- Line 32 — `ExpenseRepository.settlement_totals` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 143): (user id -> total sent, user id -> total received) over non-deleted settle-ups
- Line 33 — SQL `SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settl...`: reads rows of `settlements` where settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false.
- Line 36 — `WalletRepository.money_member_ids` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 55): owners and members (the people who can pay and owe), in a stable order
- Line 37 — SQL `SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.ro...`: reads rows of `memberships` where memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR.
- Line 40 — `compute_balances` ([`backend/app/domain/balances.py`](03%20code%20walkthrough_2.md#16-backendappdomainbalancespy-who-owes-whom), line 13): balance = paid - own shares + settle-ups sent - settle-ups received; positive means others owe you
- Line 43 — `WalletRepository.list_members` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 42): everyone in the wallet with their user row, owner first
- Line 44 — SQL `SELECT memberships.id, memberships.wallet_id, ... (11 columns) FROM memberships JOIN users ON users.id = memberships.user_id WHERE memberships.wallet_...`: reads rows of `memberships` where memberships.wallet_id = $1::INTEGER.
- Line 50 — SQL `ROLLBACK`: the transaction is rolled back: nothing written so far is kept.

**The same trace, read in stages:**

- **Line 1, the middleware** (`request_id_and_timing`): it is the outermost app code. It starts a timer, calls the rest, and at the end adds the headers `X-Request-ID` and `X-Process-Time` to the answer. Its line is printed first because it started first, but it is still running until the very end. The CORS layer, outside it, is not app code and is not printed.
- **Lines 2 to 8, who is asking** (`get_current_user`): the first dependency. It reads the token (line 3, returns user id `1` on line 4), opens the database transaction (line 5, `BEGIN`) and loads the user (line 6, `SELECT ... FROM users WHERE users.id = $1`); line 8 is the result, `User(id=1, username='ravi')`. A bad token would stop here with 401.
- **Lines 9 to 16, may this person see this wallet** (`get_wallet_access`, `load_wallet_access`): two selects, the membership (line 11: Ravi's role in wallet 1) and the wallet (line 13). The result on line 15 is `WalletAccess(wallet=1, user=1, role=OWNER)`. A stranger gets a 404 here; this is shown in the stranger button of this doc.
- **Lines 17 to 20, building the service** (`get_members`): FastAPI creates a `MemberService` for this request, which sets up its shared parts (`BaseService.__init__`).
- **Lines 21 to 22, the route function runs** (`list_members` in `app/api/members.py`): it does nothing but hand the access and the request to the service; the route has no rules and no SQL.
- **Lines 23 to 42, the rule** (`MemberService.list_members` calling `load_balances`): to show each person's balance, the service reads what each person has paid (line 24), what each owes (line 28), the settlements (line 32), who takes part in money (line 36) and then calculates (line 40, `compute_balances`, a pure function without SQL). In this new wallet nothing exists yet, so every result is empty and Ravi's balance is `0`.
- **Lines 43 to 46, the members themselves** (`WalletRepository.list_members`): one select that joins `memberships` with `users`, ordered owner first; line 46 shows the one row.
- **Lines 47 and 48, the answer** is built: a list of `MemberOut` objects, which the route returns. FastAPI turns it into JSON.
- **Lines 49 and 50, the clean-up** (`get_db` after its `yield`): the response has been sent and the session closes. Because this request changed nothing, the transaction ends with `ROLLBACK`, which just means "nothing to keep". (A request that changes data ends with `COMMIT` instead; the expense button shows it.)

**3.4 The response the browser got**

```text
200 OK
x-request-id: 2608d396
x-process-time: 32.6ms

[{"user_id":1,"username":"ravi","display_name":"Ravi","role":"owner","balance_paise":0}]
```

**What each part does:**

- `200 OK`: success.
- `x-request-id` and `x-process-time`: added by the middleware (line 1 of the trace). The id lets a log line be matched with the request that caused it.
- The body is a JSON list with one member: `user_id`, `username`, `display_name`, `role` and `balance_paise` (money is whole paise, so `0` is ₹0.00). `request()` returns it, `useLoad` stores it with `setData`, and React draws the table of the Members tab.

![One request from the button to the screen, in twelve steps. In the browser: 1. a button or a page load calls a handler or useLoad; 2. api.members(id) in endpoints.ts builds the call; 3. request() in client.ts adds the token and calls fetch. Over HTTP: 4. an OPTIONS preflight asks whether this page may call the server; 5. the real request GET /wallets/1/members with the Authorization Bearer token. In the backend: 6. the middleware does CORS, the request id and the timer; 7. dependencies run get_current_user and get_wallet_access; 8a. the route function, 8b. the service with the rules, 8c. the repositories with the SQL, which talk to PostgreSQL and return rows and a result upwards. Over HTTP: 9. the response with a status and a JSON body. In the browser: 10. request() reads the JSON or throws the error message; 11. state changes with setData or setError; 12. React draws the screen again](../diagrams/wallet_flow_request.png)

**How to read this diagram:** the three coloured frames are the three places the request passes through: the browser (blue), the network (yellow) and the backend (purple). Follow the numbers 1 to 12. The solid arrows go down on the way in; the dashed arrows inside the backend go back up on the way out (`rows` from the repositories to the service, `result` from the service to the route). Steps 1 to 3 and 10 to 12 are the frontend code of this section; steps 6 to 8 are the numbered trace above. Step 4, the preflight, is not sent before every request: the browser remembers a permission for a short time, which is why some recorded requests in this doc have no `OPTIONS` before them.

### Connecting back

[`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function) and [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint) are explained in doc 3; the dependencies, services and repositories that appear in the trace are explained in the doc 3 files named in the next section's bullet list and in the index at the end of this doc. [Doc 2 section 3](02%20architecture.md#3-one-request-through-every-layer) draws the same chain for a POST.

---

## 4. The live-update loop

### Simple version

When something changes, the backend sends a tiny message to every browser that is looking, saying only what kind of change it was. Each browser then loads the fresh data it needs by an ordinary request.

### Real-life example

A shared whiteboard in an office: when somebody writes on it, a bell rings in every room. The bell does not say what was written; people walk over and look. The bell is the websocket message; walking over is the `GET`.

### Real-world use case

Chat apps, shared documents, trading screens and dashboards all use this idea. Sending only "something changed" instead of the data keeps the messages tiny and keeps the rules about who may see what in one place, the normal endpoints.

### Technical deep dive

Nothing in the app asks "is there something new?" on a timer. Instead, the backend **pushes** a small message through a websocket when something changes, and the screens that are open react to it by loading again. This section follows one real change, Ravi adding a ₹900.00 Groceries expense in a wallet that Priya and Arjun also have open, because it uses both kinds of live message.

**4.1 The two kinds of websocket**

- `/ws/wallets/{id}` is opened by `WalletLayout` ([`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), line 50) once the wallet has loaded. Everybody who has that wallet open listens on the channel `wallet:1`. Its messages are small, for example `{"type":"expense_added","expense_id":1}`; they only say *what kind of thing changed*, never the data.
- `/ws/me` is opened by `BellProvider` ([`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), line 20) on every logged-in screen. Each person listens on their own channel, `user:2` for Priya. Its messages are notifications such as `{"type":"notification","kind":"expense_added","message":"Ravi added ..."}`.
- Both are opened by the hook `useSocket` ([`frontend/src/hooks/useSocket.ts`](03%20code%20walkthrough_12.md#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops)), which puts the token in the address (`?token=...`) because a browser cannot add an `Authorization` header to a websocket. The backend checks it in `_check` ([`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints), line 13): a bad token or a wallet you are not in closes the socket at once with code 1008.

**4.2 The part of the POST's trace that matters here**

This is the end of the real backend trace of `POST /wallets/1/expenses` (lines 91 to 110 of 125 lines, the rest is explained in the expense section of this doc):

```text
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
```

**What each part does:**

- Lines 91 and 92: the budget check found Groceries at 90% and **queued** a notification and a wallet message (`notify`, `broadcast`). "Queued" means they were put in a list inside the service; nothing was sent yet.
- Lines 93 to 96, `BaseService.commit()`: the service first writes the queued notifications into the database (the `INSERT INTO notifications`), then commits (`SQL COMMIT`, line 96). Everything the request changed, the expense, its shares, the history line and the notification rows, becomes permanent in one moment.
- Lines 97 to 110: **only after the commit**, the queued messages are sent through the `ConnectionManager` ([`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel)): `to_user` for each person's bell, `to_wallet` for the wallet channel. This order is deliberate (the outbox idea): a browser must never be told about an expense that a later error could roll back.

**4.3 What the browsers received**

These are the real messages that arrived over the websockets of the three open browsers during that one click:

```text
priya  /ws/me           {"type":"notification","kind":"expense_added","message":"Ravi added \"Groceries\" ₹900.00, paid by Ravi"}
priya  /ws/me           {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
arjun  /ws/me           {"type":"notification","kind":"expense_added","message":"Ravi added \"Groceries\" ₹900.00, paid by Ravi"}
arjun  /ws/me           {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
ravi   /ws/me           {"type":"notification","kind":"budget_alert","message":"Groceries has passed 80% of its 2027-01 budget: ₹900.00 of ₹1,000.00"}
ravi   /ws/wallets/1    {"type":"expense_added","expense_id":1}
ravi   /ws/wallets/1    {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
priya  /ws/wallets/1    {"type":"expense_added","expense_id":1}
priya  /ws/wallets/1    {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
arjun  /ws/wallets/1    {"type":"expense_added","expense_id":1}
arjun  /ws/wallets/1    {"type":"budget_alert","category":"Groceries","percent":90,"level":80}
```

**How to read this list:** each row is one message: who received it, on which socket and its content. All three people got the same two `/ws/wallets/1` messages. Notice that Ravi, who made the change, also received them: his own screen reloads through the same mechanism instead of a special case. On `/ws/me`, Ravi got one notification (the budget alert) and Priya and Arjun two (the expense and the alert): nobody is told about their own action, but everybody is told about the alert.

**4.4 What each browser did with them**

**The code:** from [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), lines 48 to 60:

```text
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
```

**What each part does:**

- Line 50: the socket for this wallet opens only once the wallet has loaded (`wallet.data`), and `null` means "no socket"; so a stranger who gets a 404 never opens one.
- Line 52: an `import_progress` message only updates the progress display and must not make everything reload on every 10th row.
- Lines 53 to 55: a `budget_alert` shows the banner `Groceries is at 90% of this month's budget` (it is in the real screen text of the recording).
- Lines 56 to 58: changes to the people, the categories or the wallet itself also bump `metaVersion`, so the member and category lists reload.
- Line 59: `setVersion(v => v + 1)`: **the** line. Every page of the wallet lists `version` in the dependencies of its `useLoad` ([`frontend/src/hooks/useLoad.ts`](03%20code%20walkthrough_12.md#106-frontendsrchooksuseloadts-load-data-from-the-backend-with-loading-and-error-states), line 34), so changing it re-runs their loads. A page that is not open does not load anything.

The real GET requests the browsers sent *after* those messages, in the order they were sent (each is an ordinary request with a trace of its own, explained in its own section):

```text
priya  GET /notifications  ->  200
ravi   GET /notifications  ->  200
priya  GET /wallets/1/dashboard  ->  200
arjun  GET /wallets/1/dashboard  ->  200
arjun  GET /notifications  ->  200
priya  GET /notifications  ->  200
arjun  GET /wallets/1/dashboard  ->  200
priya  GET /wallets/1/dashboard  ->  200
ravi   GET /wallets/1/expenses?page=1  ->  200
ravi   GET /wallets/1/expenses?page=1  ->  200
```

**What to notice:** Ravi's expenses list loaded twice and the dashboards and bells loaded more than once for Priya and Arjun, because two messages arrived (`expense_added` and `budget_alert`) and each bumps the version. The app trades a few extra, cheap `GET`s for a design with no special code per message type: the message says only "something changed", and each screen loads what *it* needs.

![The live-update loop after Ravi presses Add expense. In Ravi's browser: 1. Add expense is pressed and sends POST /wallets/1/expenses; 9. Ravi's own page also gets the messages and reloads. In the backend, inside that one POST: 2. the service saves the expense, records history and queues messages; 3. COMMIT makes the data permanent; 4. only now ConnectionManager sends the queued messages. In Priya's browser, or any other open page of the wallet: 5a. /ws/wallets/1 receives expense_added and budget_alert; 6a. WalletLayout adds 1 to version and shows a banner; 7a. every useLoad that lists version loads again, for example GET dashboard; 5b. /ws/me receives notification messages; 6b. BellProvider adds 1 to its version; 7b. GET /notifications changes the bell number. 8. each reload is an ordinary GET with its own trace](../diagrams/wallet_flow_live.png)

**How to read this diagram:** it has one cause and three kinds of effect. Boxes 1 to 4 are one single request (purple frame, the backend); box 4 is the moment the messages leave. The green frame is the other browser: it has two independent chains, **a** for the wallet socket (the pages reload) and **b** for the bell socket (the number changes). Box 8 says that what the reloads send is nothing special: they are the same `GET` requests as for a normal page load. The dashed arrow to box 9 is Ravi's own page, which receives the same messages.

### Connecting back

[`frontend/src/hooks/useSocket.ts`](03%20code%20walkthrough_12.md#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints) and [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) are explained line by line in doc 3. [react doc 06 section 5](../../react/docs/06%20talking%20to%20the%20backend.md#5-websockets-in-the-browser) explains websockets in React. The expense button of this doc shows the whole POST.

---

## 5. How to read a trace

### Simple version

A trace is a list of the functions that ran for one request, indented to show who called whom, with the SQL in between. Read it like a table of contents of what the backend did.

### Real-life example

Imagine a security camera that records every room a visitor walks through in a building, in order, and what he picked up in each. The trace is that recording for one request.

### Real-world use case

Profilers, logs and the debugger's call stack all show the same thing. Being able to read a trace is the fastest way to understand code you did not write, and to find where a request went wrong.

### Technical deep dive

Every later section of this doc prints the backend's trace of the requests a button sends. This section is the reading guide and, at the same time, an honest statement of how the traces were made.

**5.1 The legend**

- `name(arg=value, ...)    [app/file.py:12]`: a function of the app was called, with these arguments. `[app/file.py:12]` is the file and the line where the function is written, so it can be found in doc 3. Long values are shortened with `...`; objects are shown briefly, for example `User(id=1, username='ravi')`.
- The indentation: a line indented one level deeper than the one above was called by it. Two lines at the same level were called one after the other by the same parent.
- `-> value`: what the function returned, indented like the function it belongs to. Functions that return nothing have no `->` line.
- `SQL  statement` and the `params (...)` line below it: a statement sent to PostgreSQL. The long column lists of `SELECT` are shortened to `(6 columns)`; the `$1`, `$2` are the places where the parameters go (this is how SQLAlchemy keeps values out of the SQL text).
- `SQL  BEGIN`, `SQL  COMMIT`, `SQL  ROLLBACK`: the transaction. It begins with the first statement of the request. A request that only reads ends with `ROLLBACK` (nothing to keep); one that changes data ends with `COMMIT`.
- `WS ...` or `ConnectionManager.send(channel=..., message=...)`: a message sent to browsers over a websocket.
- `get_db() continues after its yield: ...`: the cleanup that runs after the response, when the database session is closed.

**5.2 How the recordings were made**

- A real browser (Chromium, driven by Playwright) opened the real frontend from the real Vite dev server and was operated like a person: it typed into the fields and clicked the buttons. The scenario has four people, **Ravi** (the owner), **Priya** and **Arjun** (members) and **Meera** (invited, declines, and is later removed), each in their own browser, so the live messages between browsers are real too.
- The real backend ran on port 8000 against a real PostgreSQL database that was emptied before the run. The clock of the browser and the backend's idea of "today" were set to 15 January 2027, so that dates in the recordings are the same on every run.
- The traces come from a recorder **outside the app's code**: it uses Python's own monitoring hooks (`sys.monitoring`) to notice every call of a function that lives in the app's folder, and a hook on SQLAlchemy for the SQL. A small extra layer (written for this doc, not part of the app) tags every request with a number so that the lines of different requests do not mix when several run at once. The app itself is exactly the app of doc 3; not one line was changed for the recording.
- The network side (requests, answers, websocket messages, confirm boxes) was read from the browser's own events. The text of each screen was read from the page after it settled.
- Values that change on every run are shown as they were in this run: the token (shortened), the request ids (`x-request-id`) and the times (`x-process-time`).

**5.3 What is explained, and where**

- Each button section has the React code, the request and the trace. A function or a SQL statement is explained the **first time it appears**, in a list under that trace. Later traces mark them as already explained.
- The index at the end of the doc lists every function that was printed, with its docstring, a link to its file in doc 3 and the button where it first appeared.
- When a later button sends a request with exactly the same shape as an earlier one (same method, same path pattern, same status), only the values differ, so the doc says so and prints the number of trace lines instead of the whole trace again. The buttons with a different shape, such as an error response, are always printed in full.
- A few buttons send no request at all (copying a suggestion, showing the problems of an import). Their sections say so; the screen simply changes using data the page already has.

### Connecting back

The legend uses the layers of [doc 2 section 2](02%20architecture.md#2-the-backend-in-layers-and-why); every function that appears can be found in doc 3 through the index at the end of this doc. The next sections start the button-by-button part, in the order of the screens.

---
