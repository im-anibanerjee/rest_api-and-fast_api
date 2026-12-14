# Shared Wallet, doc 4 of 5: from the button to the database and back (part 2 of 6)

This is part 2 of doc 4. Doc 3 explained every file line by line; this doc **connects** them: it follows what happens when the app starts and when each button is pressed, from the React code in the browser, through the HTTP request and every layer of the backend to the SQL, and back to the screen. Everything in it was recorded from a real run: a real browser clicked the real buttons of the real frontend against the real backend, with a recorder inside the server logging every function call and SQL statement of each request. This part covers **screens 1 to 4: login, register, my wallets and the dashboard**.

**All the parts of doc 4:**

- [part 1 (`04 frontend to backend_1.md`): how the frontend and the backend start, and the path of one request](04%20frontend%20to%20backend_1.md)
- **part 2 (`04 frontend to backend_2.md`): screens 1 to 4: login, register, my wallets and the dashboard** (this part)
- [part 3 (`04 frontend to backend_3.md`): screens 5 and 6: the expenses list and the expense form](04%20frontend%20to%20backend_3.md)
- [part 4 (`04 frontend to backend_4.md`): screens 7 to 9: balances, budgets and recurring bills](04%20frontend%20to%20backend_4.md)
- [part 5 (`04 frontend to backend_5.md`): screens 10 and 11: importing a statement, members and settings](04%20frontend%20to%20backend_5.md)
- [part 6 (`04 frontend to backend_6.md`): screens 12 to 14, the frame around them, and the index of functions](04%20frontend%20to%20backend_6.md)

**How the buttons are explained:** each screen is a numbered section with the five parts of every doc in this series. In its *Technical deep dive*, every button has a numbered bold title, the React code it runs (with line numbers and a link to doc 3 for the line-by-line detail), what each part of that code does, and then the recorded story in order: the request the browser sent, the preflight, the backend's trace (middleware, route, dependencies, service, repository, SQL), the response, the live messages that reached the other open screens, and the screen afterwards. A function is explained the first time it appears in a trace; the index at the end lists them all.

**Common questions about this doc, and where each one is answered:**

- What happens when I use "Log in button" on screen 1? → [Screen 1: Log in](#6-screen-1-log-in)
- What happens when I use "Log in with a wrong password" on screen 1? → [Screen 1: Log in](#6-screen-1-log-in)
- What happens when I use "Register button" on screen 2? → [Screen 2: Register](#7-screen-2-register)
- What happens when I use "Create wallet button" on screen 3? → [Screen 3: My wallets](#8-screen-3-my-wallets)
- What happens when I use "Accept button" on screen 3? → [Screen 3: My wallets](#8-screen-3-my-wallets)
- What happens when I use "Decline button" on screen 3? → [Screen 3: My wallets](#8-screen-3-my-wallets)

---

## 6. Screen 1: Log in

### Simple version

The login screen has two boxes and a button. Pressing the button sends the username and password to the backend; if they are right the backend returns a token, the app saves it, and from then on every request carries that token.

### Real-life example

Showing your ID at the door of an office. The guard checks it once, gives you a visitor badge, and after that you only show the badge at each door.

### Real-world use case

Every app with accounts does this. The token is the badge: the backend does not remember you between requests, it only checks the badge each time.

### Technical deep dive

This screen is the only place where a username and a password are ever sent. Everything after it uses the token. The two buttons below are the same button, once with the right password and once with a wrong one.

**1. Log in button**

Ravi, who has just registered, types his username and password and presses Log in. This is the first request of the app that reaches the backend with a real person behind it. The recording starts with the browser on `/login` and ends on the "My wallets" screen.

**The code:** from [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), lines 19 to 32:

```text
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
```

**The code:** from [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), lines 39 to 44:

```text
39    const login = async (username: string, password: string) => {
40      const { access_token } = await api.login(username, password);
41      setToken(access_token);
42      setUser(await api.me());
43      setExpired(false);
44    };
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 26 to 28:

```text
 26    // the oauth2 password flow wants form fields, not json (fastapi doc 07)
 27    login: (username: string, password: string) =>
 28      request<{ access_token: string }>("POST", "/auth/token", new URLSearchParams({ username, password }), false),
```

**What each part does:**

- `submit` (LoginPage line 20): the form's submit handler. `event.preventDefault()` (line 21) stops the browser's own reload of the page, `setBusy(true)` disables the button and changes its label to `Logging in…`, `setError(null)` clears an old message.
- Line 25, `await login(username, password)`: calls the `login` function of `AuthProvider`, which does the three steps below, and waits for it.
- AuthContext line 40, `api.login(username, password)`: sends the request. `endpoints.ts` builds it as `request("POST", "/auth/token", new URLSearchParams({ username, password }), false)`: a **form** body, not JSON, because the backend uses FastAPI's standard OAuth2 password form; and `false` means "do not add a token" (there is none yet).
- AuthContext line 41, `setToken(access_token)`: saves the JWT in the browser's `localStorage` under `shared_wallet_token`, so a refresh does not log you out.
- AuthContext line 42, `setUser(await api.me())`: asks `GET /auth/me` who the token belongs to, and stores the answer; the top bar shows `Ravi` from it.
- AuthContext line 43, `setExpired(false)`: forgets an earlier "session ended" notice.
- LoginPage line 26, `navigate(state?.from ?? "/", { replace: true })`: goes to the page the person originally wanted (`from`), or to `/`. Here `from` is empty, so `/`: "My wallets". `replace` keeps the login page out of the Back button's history.
- Lines 27 to 31: if any step threw an error, its message is shown in the red box and the button is enabled again.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /auth/token`*

```text
POST http://localhost:8000/auth/token
Origin: http://localhost:5173
Content-Type: application/x-www-form-urlencoded;charset=UTF-8

username=ravi&password=secret123
```

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_service()    [app/api/auth.py:13]
 3    AuthService.__init__()    [app/services/auth.py:15]
 4      BaseService.__init__()    [app/services/base.py:53]
 5    -> AuthService
 6  login(form=<OAuth2PasswordRequestForm>, service=AuthService)    [app/api/auth.py:27]
 7    AuthService.login(username='ravi', password='secret123')    [app/services/auth.py:31]
 8      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
 9        SQL  BEGIN
10        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR
11             params ('ravi')
12        -> User(id=1, username='ravi')
13      verify_password(password='secret123', hashed='$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...')    [app/core/security.py:17]
14        -> True
15      create_access_token(user_id=1)    [app/core/security.py:22]
16        -> 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....'
17      -> 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....'
18    -> TokenOut(access_token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....', token_type='bearer')
19  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
20  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 2 — `get_service` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 13): one service per request, sharing the request's session
- Line 3 — `AuthService.__init__` ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 15): builds the service: it keeps the database session and the repositories it will use.
- Line 6 — `login` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 27): the oauth2 password flow: form fields username and password in, a jwt out (fastapi doc 07)
- Line 7 — `AuthService.login` ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 31): a token for a right username and password; one message for every kind of wrong
- Line 8 — `UserRepository.get_by_username` ([`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 21): case-insensitive, so "Ravi" and "ravi" are the same person
- Line 10 — SQL `SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR`: reads rows of `users` where lower(users.username) = $1::VARCHAR.
- Line 13 — `verify_password` ([`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 17): true if the typed password matches the stored hash
- Line 15 — `create_access_token` ([`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 22): a signed jwt holding the user id ("sub") and an expiry time ("exp")

*The response the browser got:*

```text
200 OK
x-request-id: 1d723068
x-process-time: 245.1ms

{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk3MjY4Nzc1fQ.hrx0sTj9TOFhAE_QY2BPye90V5NqSPCaoyy9YdbyxZY","token_type":"bearer"}
```

*Request 2: ravi → `GET /auth/me`*

```text
GET http://localhost:8000/auth/me
Origin: http://localhost:5173
Authorization: Bearer <token>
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
 9  me(user=User(id=1, username='ravi'))    [app/api/auth.py:33]
10    -> User(id=1, username='ravi')
11  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
12  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 9 — `me` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 33): the logged-in user

*The response the browser got:*

```text
200 OK
x-request-id: e43872f4
x-process-time: 2.7ms

{"id":1,"username":"ravi","display_name":"Ravi","email":"ravi@example.com"}
```

*Request 3: ravi → `GET /wallets`*

```text
GET http://localhost:8000/wallets
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_service()    [app/api/wallets.py:13]
10    WalletService.__init__()    [app/services/wallets.py:25]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> WalletService
13  my_wallets(user=User(id=1, username='ravi'), service=WalletService)    [app/api/wallets.py:21]
14    WalletService.mine(user=User(id=1, username='ravi'))    [app/services/wallets.py:40]
15      WalletRepository.list_for_user(user_id=1)    [app/repositories/wallets.py:21]
16        SQL  SELECT wallets.id, wallets.name, ... (6 columns) FROM wallets JOIN memberships ON memberships.wallet_id = wallets.id WHERE memberships.user_id = $1::INTEGER ORDER BY wallets.archived, wallets.id DESC
17             params (1)
18        -> []
19      WalletRepository.member_counts(wallet_ids=[])    [app/repositories/wallets.py:29]
20        -> {}
21      -> []
22    -> []
23  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
24  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 9 — `get_service` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 13): one service per request, sharing the request's session
- Line 10 — `WalletService.__init__` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 25): builds the wallet service (session and repositories).
- Line 13 — `my_wallets` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 21): the my-wallets screen
- Line 14 — `WalletService.mine` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 40): one card per wallet the user is in, with their balance there
- Line 15 — `WalletRepository.list_for_user` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 21): every wallet the user is in, with their role, newest first
- Line 16 — SQL `SELECT wallets.id, wallets.name, ... (6 columns) FROM wallets JOIN memberships ON memberships.wallet_id = wallets.id WHERE memberships.user_id = $1::I...`: reads rows of `wallets` where memberships.user_id = $1::INTEGER.
- Line 19 — `WalletRepository.member_counts` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 29): wallet id -> how many people are in it

*The response the browser got:*

```text
200 OK
x-request-id: c07a1993
x-process-time: 11.3ms

[]
```

*Request 4: ravi → `GET /invites`*

```text
GET http://localhost:8000/invites
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /invites` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_invites()    [app/api/members.py:17]
10    InviteService.__init__()    [app/services/members.py:118]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> InviteService
13  my_invites(user=User(id=1, username='ravi'), service=InviteService)    [app/api/members.py:74]
14    InviteService.mine(user=User(id=1, username='ravi'))    [app/services/members.py:161]
15      InviteRepository.pending_for_user(user_id=1)    [app/repositories/invites.py:45]
16        InviteRepository._with_names()    [app/repositories/invites.py:31]
17          -> <Select>
18        SQL  SELECT invites.id, invites.wallet_id, ... (10 columns) FROM invites JOIN wallets ON wallets.id = invites.wallet_id JOIN users AS users_1 ON users_1.id = invites.user_id JOIN users AS users_2 ON users_2.id = invites.invited_by_id WHERE invites.status = $1::V...
19             params ('pending', 1)
20        -> []
21      -> []
22    -> []
23  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
24  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 9 — `get_invites` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 17): one service per request
- Line 10 — `InviteService.__init__` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 118): builds the invite service (session and repositories).
- Line 13 — `my_invites` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 74): invites waiting for my answer
- Line 14 — `InviteService.mine` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 161): invites waiting for this person's answer
- Line 15 — `InviteRepository.pending_for_user` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 45): invites waiting for this person's answer
- Line 16 — `InviteRepository._with_names` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 31): an invite plus the wallet name, the invitee's username and the inviter's name
- Line 18 — SQL `SELECT invites.id, invites.wallet_id, ... (10 columns) FROM invites JOIN wallets ON wallets.id = invites.wallet_id JOIN users AS users_1 ON users_1.id...`: reads rows of `invites` where invites.status = $1::V....

*The response the browser got:*

```text
200 OK
x-request-id: 25754432
x-process-time: 18.4ms

[]
```

*Request 5: ravi → `GET /notifications`*

```text
GET http://localhost:8000/notifications
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /notifications` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_notifications()    [app/api/history.py:19]
10    NotificationService.__init__()    [app/services/history.py:29]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> NotificationService
13  notifications(user=User(id=1, username='ravi'), service=NotificationService)    [app/api/history.py:43]
14    NotificationService.mine(user=User(id=1, username='ravi'))    [app/services/history.py:33]
15      NotificationRepository.latest(user_id=1, limit=50)    [app/repositories/history.py:62]
16        SQL  SELECT notifications.id, notifications.user_id, ... (8 columns) FROM notifications WHERE notifications.user_id = $1::INTEGER ORDER BY notifications.id DESC LIMIT $2::INTEGER
17             params (1, 50)
18        -> []
19      NotificationRepository.unread_count(user_id=1)    [app/repositories/history.py:69]
20        SQL  SELECT count(*) AS count_1 FROM notifications WHERE notifications.user_id = $1::INTEGER AND notifications.read IS false
21             params (1)
22        -> 0
23      -> NotificationsOut(items=[], unread=0)
24    -> NotificationsOut(items=[], unread=0)
25  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
26  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 9 — `get_notifications` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 19): one service per request
- Line 10 — `NotificationService.__init__` ([`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 29): builds the notification service.
- Line 13 — `notifications` ([`backend/app/api/history.py`](03%20code%20walkthrough_8.md#68-backendappapihistorypy-activity-report-and-notification-routes), line 43): the bell's list
- Line 14 — `NotificationService.mine` ([`backend/app/services/history.py`](03%20code%20walkthrough_7.md#56-backendappserviceshistorypy-the-activity-history-and-the-bell), line 33): the newest 50 and the unread count
- Line 15 — `NotificationRepository.latest` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 62): a person's newest notifications
- Line 16 — SQL `SELECT notifications.id, notifications.user_id, ... (8 columns) FROM notifications WHERE notifications.user_id = $1::INTEGER ORDER BY notifications.id...`: reads rows of `notifications` where notifications.user_id = $1::INTEGER.
- Line 19 — `NotificationRepository.unread_count` ([`backend/app/repositories/history.py`](03%20code%20walkthrough_4.md#44-backendapprepositorieshistorypy-queries-about-activity-imports-and-notifications), line 69): the number on the bell
- Line 20 — SQL `SELECT count(*) AS count_1 FROM notifications WHERE notifications.user_id = $1::INTEGER AND notifications.read IS false`: counts or adds up rows of `notifications` where notifications.user_id = $1::INTEGER AND notifications.read IS false.

*The response the browser got:*

```text
200 OK
x-request-id: bbec9506
x-process-time: 18.4ms

{"items":[],"unread":0}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 6 | ravi | `GET /wallets` | 200 | 24 | 2 | button 1 ("Log in button") |
| 7 | ravi | `GET /invites` | 200 | 24 | 2 | button 1 ("Log in button") |
| 8 | ravi | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |

**What to notice:**

- The login request is the first request of this doc **without** an `Authorization` header, and the trace of the backend has no `get_current_user`: the route is public. It starts with `get_service` (building the `AuthService`), goes straight into `AuthService.login`, and ends after the token is made.
- `verify_password` compares the typed password with the stored bcrypt hash (`$2b$12$...`, shortened by the recorder); the password is never stored or compared as plain text. `create_access_token(user_id=1)` makes the JWT; the response is `{"access_token": "...", "token_type": "bearer"}`.
- After the token is saved, the browser sends `GET /auth/me`, which **does** carry the token. Its trace starts with `get_current_user`, the dependency of every protected route; compare it with the login trace above it.
- The rest of the requests of this step belong to the "My wallets" screen that was opened: `/wallets` and `/invites` for its lists and `/notifications` for the bell. Each is sent twice in development because of `StrictMode` ([section 1](04%20frontend%20to%20backend_1.md#1-how-the-frontend-starts)), so the second of each pair has the same shape as the first.
- Everything this step needs from the database was a read, so each trace ends with `ROLLBACK`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /
Shared Wallet Notifications Ravi Log out My wallets No wallets yet. Create one below, or ask someone to invite you. New wallet Name Description Create wallet
```

**2. Log in with a wrong password**

The same form, with the right username and a wrong password. The only thing that changes is how the answer ends.

**The code:** from [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), lines 24 to 31:

```text
24      try {
25        await login(username, password);
26        navigate(state?.from ?? "/", { replace: true });
27      } catch (err) {
28        setError((err as Error).message);
29      } finally {
30        setBusy(false);
31      }
```

**The code:** from [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function), lines 66 to 70:

```text
66    const data = await response.json().catch(() => null);
67    if (!response.ok) {
68      if (response.status === 401 && token) onUnauthorized();
69      throw new ApiError(response.status, data?.error ?? "error", data?.detail ?? response.statusText);
70    }
```

**The code:** from [`frontend/src/components/Feedback.tsx`](03%20code%20walkthrough_12.md#104-frontendsrccomponentsfeedbacktsx-small-building-blocks-used-on-many-screens), lines 5 to 9:

```text
 5  // a red box with an error message; draws nothing when there is no error (react doc 01 section 6)
 6  export function ErrorBox({ message }: { message: string | null | undefined }) {
 7    if (!message) return null;
 8    return <p className="error">{message}</p>;
 9  }
```

**What each part does:**

- LoginPage lines 24 to 26: the `try` that calls `login`. If `login` throws, the program jumps to line 27.
- `client.ts` lines 66 to 70: the answer was not a success (status 401), so `request()` reads the JSON body (`{"error": ..., "detail": ...}`) and **throws** an `ApiError` carrying the backend's `detail` as its message. The 401 handler (line 68) is not called here, because this request had no token (`token` is `null`), so a wrong password cannot be mistaken for an expired session.
- LoginPage lines 27 and 28: `catch (err)` puts the message into the state `error`.
- `Feedback.tsx` lines 6 to 8, `ErrorBox`: draws `<p className="error">` with the message, or nothing when there is none. The recorded screen text shows it between the Password box and the Log in button.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /auth/token`*

```text
POST http://localhost:8000/auth/token
Origin: http://localhost:5173
Content-Type: application/x-www-form-urlencoded;charset=UTF-8

username=ravi&password=wrong-pass-1
```

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_service()    [app/api/auth.py:13]
 3    AuthService.__init__()    [app/services/auth.py:15]
 4      BaseService.__init__()    [app/services/base.py:53]
 5    -> AuthService
 6  login(form=<OAuth2PasswordRequestForm>, service=AuthService)    [app/api/auth.py:27]
 7    AuthService.login(username='ravi', password='wrong-pass-1')    [app/services/auth.py:31]
 8      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
 9        SQL  BEGIN
10        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR
11             params ('ravi')
12        -> User(id=1, username='ravi')
13      verify_password(password='wrong-pass-1', hashed='$2b$12$BxPVBV.C3hZK6gEvu1AcSOlG5LglFG...')    [app/core/security.py:17]
14        -> False
15      AppError.__init__(detail='Incorrect username or password')    [app/core/errors.py:11]
16      !! NotAuthenticated: Incorrect username or password
17    !! NotAuthenticated: Incorrect username or password
18  SQL  ROLLBACK
19  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
20  app_error_handler(exc=NotAuthenticated(detail='Incorrect username or password'))    [app/core/errors.py:51]
21    -> <JSONResponse>
```

Functions and statements that appear here for the first time in this doc:

- Line 15 — `AppError.__init__` ([`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with), line 11): builds the error: a message and an HTTP status (the class decides the status, for example 409 for `Conflict`).
- Line 20 — `app_error_handler` ([`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with), line 51): one json shape for every app error: {"error": code, "detail": message}

*The response the browser got:*

```text
401 Unauthorized
x-request-id: cf59dec8
x-process-time: 244.5ms

{"error":"not_authenticated","detail":"Incorrect username or password"}
```

**What to notice:**

- The trace shows the route working until the check fails: `AuthService.login` finds the user (`get_by_username`), `verify_password` returns `False`, and the service raises `NotAuthenticated('Incorrect username or password')`. The lines starting `!!` mark an exception that left a function; it travels up through each caller.
- The error is turned into a response by `app_error_handler` (printed after `get_db()`'s clean-up line, because exception handlers run outside the route). Its answer is `401` with `{"error":"not_authenticated","detail":"Incorrect username or password"}`: the **same message** whether the username does not exist or the password is wrong, so the screen does not reveal which usernames exist.
- The transaction ends with `ROLLBACK`; nothing was written.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /login
Shared Wallet Username Password Incorrect username or password Log in No account yet? Register
```

### Connecting back

[`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page) and [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app) are explained line by line in doc 3; [react doc 06 section 2](../../react/docs/06%20talking%20to%20the%20backend.md#2-keeping-the-token) explains where the token is kept; the backend side of the login ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens)) is in doc 3 as well. The next screen creates the account that this one logs into.

---

## 7. Screen 2: Register

### Simple version

The register screen has four boxes and a button. Pressing it sends the four values to the backend, which creates the account and then sends you to the login screen.

### Real-life example

Filling in a membership form at a library desk: the librarian files your card, and you come back to the lending desk with it afterwards.

### Real-world use case

Every sign-up form is this: collect a few fields, send them once, show a clear message if one is refused.

### Technical deep dive

Registering does not log you in; it creates the account and sends you to the login screen with a short note. In the recorded run Ravi, the owner of the wallet used in the rest of this doc, registered first.

**3. Register button**

Ravi fills in the four boxes (username `ravi`, display name `Ravi`, email `ravi@example.com`, password `secret123`) and presses Register.

**The code:** from [`frontend/src/pages/RegisterPage.tsx`](03%20code%20walkthrough_12.md#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page), lines 10 to 26:

```text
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
```

**The code:** from [`frontend/src/pages/RegisterPage.tsx`](03%20code%20walkthrough_12.md#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page), lines 32 to 38:

```text
32          <label>Username<input value={form.username} onChange={field("username")} pattern="[A-Za-z0-9_]{3,30}"
33                                title="3-30 letters, numbers or _" required /></label>
34          <label>Display name<input value={form.display_name} onChange={field("display_name")} maxLength={50} required /></label>
35          <label>Email<input type="email" value={form.email} onChange={field("email")} required /></label>
36          <label>Password<input type="password" value={form.password} onChange={field("password")} minLength={8} required /></label>
37          <ErrorBox message={error} />
38          <button>Register</button>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 24 to 25:

```text
 24    register: (data: { username: string; display_name: string; email: string; password: string }) =>
 25      request<User>("POST", "/auth/register", data),
```

**What each part does:**

- Line 10: one state object `form` holds all four values, so there is one `useState` instead of four.
- Line 15, `field(name)`: makes a change handler for one box. `setForm({ ...form, [name]: e.target.value })` copies the object and replaces one key, because React state is replaced, never edited in place.
- Lines 32 to 36: the four inputs. The browser itself checks the simple rules before the form can be submitted: the username pattern (3 to 30 letters, numbers or `_`), a display name of at most 50 characters, an email address and a password of at least 8 characters. A violation never reaches the backend.
- Line 20, `await api.register(form)`: sends `POST /auth/register` with the four values as JSON (`endpoints.ts` lines 24 and 25).
- Line 22, `navigate("/login", { state: { registered: true } })`: goes to the login screen and sends the note `registered: true` with it; the login page then shows `Account created. Log in with it now.` (the recorded screen text below shows it).
- Lines 23 to 25: if the backend refuses (for example the username is taken), the message is shown in the error box.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /auth/register`*

```text
POST http://localhost:8000/auth/register
Origin: http://localhost:5173
Content-Type: application/json

{"username":"ravi","display_name":"Ravi","email":"ravi@example.com","password":"secret123"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /auth/register` was answered with 200 by the CORS middleware, so no function of the app ran for it.

*The backend's trace of this request* (each indented level is a function called by the one above it; `[file:line]` says where it is written; `->` is what it returned):

```text
 1  register_middleware.<locals>.request_id_and_timing(call_next=<function>)    [app/core/middleware.py:14]
 2  get_service()    [app/api/auth.py:13]
 3    AuthService.__init__()    [app/services/auth.py:15]
 4      BaseService.__init__()    [app/services/base.py:53]
 5    -> AuthService
 6  register(data=RegisterIn(username='ravi', display_name='Ravi', email='ravi@example.com', password='secret123'), service=AuthService)    [app/api/auth.py:21]
 7    AuthService.register(data=RegisterIn(username='ravi', display_name='Ravi', email='ravi@example.com', password='secret123'))    [app/services/auth.py:19]
 8      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
 9        SQL  BEGIN
10        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.username) = $1::VARCHAR
11             params ('ravi')
12      UserRepository.get_by_email(email='ravi@example.com')    [app/repositories/users.py:25]
13        SQL  SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.email) = $1::VARCHAR
14             params ('ravi@example.com')
15      hash_password(password='secret123')    [app/core/security.py:10]
16        -> '$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...'
17      UserRepository.add(user=User(username='ravi'))    [app/repositories/users.py:13]
18      BaseService.commit()    [app/services/base.py:73]
19        SQL  INSERT INTO users (username, display_name, email, hashed_password) VALUES (...) RETURNING users.id, ...
20             params ('ravi', 'Ravi', 'ravi@example.com', '$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...')
21        SQL  COMMIT
22      -> User(id=1, username='ravi')
23    -> User(id=1, username='ravi')
24  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 6 — `register` ([`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), line 21): creates an account
- Line 7 — `AuthService.register` ([`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), line 19): creates an account; usernames and emails are unique, ignoring case
- Line 12 — `UserRepository.get_by_email` ([`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 25): case-insensitive email lookup
- Line 13 — SQL `SELECT users.id, users.username, ... (6 columns) FROM users WHERE lower(users.email) = $1::VARCHAR`: reads rows of `users` where lower(users.email) = $1::VARCHAR.
- Line 15 — `hash_password` ([`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens), line 10): turns a password into a bcrypt hash; the password itself is never stored
- Line 17 — `UserRepository.add` ([`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 13): stages a new user; the service commits
- Line 18 — `BaseService.commit` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 73): saves everything, then sends the queued messages; a rollback means nothing was announced (fastapi doc 09 section 10)
- Line 19 — SQL `INSERT INTO users (username, display_name, email, hashed_password) VALUES (...) RETURNING users.id, ...`: adds one or more rows to `users`.
- Line 21 — SQL `COMMIT`: the transaction is committed: everything written so far becomes permanent at once.

*The response the browser got:*

```text
201 Created
x-request-id: a614786b
x-process-time: 244.0ms

{"id":1,"username":"ravi","display_name":"Ravi","email":"ravi@example.com"}
```

**What to notice:**

- The request is JSON (`Content-Type: application/json`), unlike the login, which is a form.
- The trace has two checks before anything is written: `get_by_username` and `get_by_email` (each a `SELECT ... WHERE lower(...)`) make sure neither is taken, and only then does the service hash the password with bcrypt (`hash_password`) and add the user.
- `BaseService.commit()` runs the `INSERT INTO users` and then `COMMIT`: this is the first request of the doc that **changes** the database, and so the first with a `COMMIT`.
- The answer is status `201 Created` with the new user **without** the password (`{"id":1,"username":"ravi","display_name":"Ravi","email":"ravi@example.com"}`): the response model of the route has no password field, so it cannot leak.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /login
Shared Wallet Account created. Log in with it now. Username Password Log in No account yet? Register
```

### Connecting back

[`frontend/src/pages/RegisterPage.tsx`](03%20code%20walkthrough_12.md#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page) is explained line by line in doc 3, and [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) has the rules (the username and the email must be new). [react doc 02 section 3](../../react/docs/02%20state%20and%20events.md#3-controlled-form-inputs) explains forms with one state object. The login screen above is where it leads.

---

## 8. Screen 3: My wallets

### Simple version

This is the home screen after logging in. It lists the wallets you belong to, shows invitations waiting for you with Accept and Decline buttons, and has a small form to create a new wallet.

### Real-life example

The reception board of a shared flat building: your flats, the letters addressed to you, and a form to register a new flat.

### Real-world use case

Any multi-team product has a home screen like this: "your workspaces", "pending invitations" and "create new".

### Technical deep dive

This screen loads two lists (`GET /wallets` and `GET /invites`, whose traces are printed under the login button) and keeps them live: a new invitation arrives as a notification on the bell's websocket, which changes the bell's `version`, which this page lists in its dependencies, so the page reloads itself. The three buttons below are the three things you can do here.

**4. Create wallet button**

Ravi types the name `Flat 302` and the description `Rent, groceries and bills` and presses Create wallet. This single click starts a whole chain: the wallet is created, the app moves to its address, and the wallet's own screens load.

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 20 to 28:

```text
20    const create = async (event: FormEvent) => {
21      event.preventDefault();
22      try {
23        const wallet = await api.createWallet(name, description);
24        navigate(`/wallets/${wallet.id}`);
25      } catch (err) {
26        setError((err as Error).message);
27      }
28    };
```

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 69 to 74:

```text
69        <form className="card" onSubmit={create}>
70          <h2>New wallet</h2>
71          <label>Name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
72          <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={200} /></label>
73          <button>Create wallet</button>
74        </form>
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 36 to 37:

```text
 36    createWallet: (name: string, description: string) => request<Wallet>("POST", "/wallets", { name, description }),
 37    wallet: (id: number) => request<Wallet>("GET", w(id)),
```

**What each part does:**

- Lines 71 and 72: the two boxes. The name is required and limited to 50 characters; the description is optional and limited to 200.
- Line 23, `api.createWallet(name, description)`: sends `POST /wallets` with `{"name": ..., "description": ...}` and gets the new wallet back.
- Line 24, `navigate(`/wallets/${wallet.id}`)`: moves to the new wallet's address, here `/wallets/1`. This is what makes the next requests happen: the address matches the route `/wallets/:walletId`, so `WalletLayout` is drawn and loads the wallet, its members and its categories, then opens its websocket; and the child route (the dashboard) loads the dashboard.
- Lines 25 to 27: if the backend refuses, the message appears in the error box.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: ravi → `POST /wallets`*

```text
POST http://localhost:8000/wallets
Origin: http://localhost:5173
Content-Type: application/json
Authorization: Bearer <token>

{"name":"Flat 302","description":"Rent, groceries and bills"}
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_service()    [app/api/wallets.py:13]
10    WalletService.__init__()    [app/services/wallets.py:25]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> WalletService
13  create_wallet(data=WalletCreate(name='Flat 302', description='Rent, groceries and bills'), user=User(id=1, username='ravi'), service=WalletService)    [app/api/wallets.py:27]
14    WalletService.create(user=User(id=1, username='ravi'), data=WalletCreate(name='Flat 302', description='Rent, groceries and bills'))    [app/services/wallets.py:29]
15      WalletRepository.add(obj=Wallet(name='Flat 302'))    [app/repositories/wallets.py:17]
16      SQL  INSERT INTO wallets (name, description, archived) VALUES (...) RETURNING wallets.id, ...
17           params ('Flat 302', 'Rent, groceries and bills', False)
18      WalletRepository.add(obj=Membership(role=Role.OWNER))    [app/repositories/wallets.py:17]
19      CategoryRepository.add_defaults(wallet_id=1)    [app/repositories/categories.py:19]
20      BaseService.record(wallet_id=1, actor_id=1, action='wallet.created', entity_type='wallet', entity_id=1, summary='Ravi created the wallet "Flat 302"', changes=None)    [app/services/base.py:57]
21      BaseService.commit()    [app/services/base.py:73]
22        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
23             params (1, 1, 'wallet.created', 'wallet', ...)
24        SQL  INSERT INTO categories (wallet_id, name, hidden) SELECT ... FROM (VALUES ...) RETURNING categories.id, ...
25             params (1, 'Rent', False, 1, ...)
26        SQL  INSERT INTO memberships (wallet_id, user_id, role) VALUES (...) RETURNING memberships.id, ...
27             params (1, 1, Role.OWNER)
28        SQL  COMMIT
29      wallet_out(wallet=Wallet(id=1, name='Flat 302'), role=Role.OWNER)    [app/services/wallets.py:16]
30        -> WalletOut(id=1, name='Flat 302', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:1...)
31      -> WalletOut(id=1, name='Flat 302', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:1...)
32    -> WalletOut(id=1, name='Flat 302', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:1...)
33  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `create_wallet` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 27): a new wallet, owned by the caller
- Line 14 — `WalletService.create` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 29): the creator becomes the owner; the eight default categories are added
- Line 15 — `WalletRepository.add` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 17): stages a new wallet or membership
- Line 16 — SQL `INSERT INTO wallets (name, description, archived) VALUES (...) RETURNING wallets.id, ...`: adds one or more rows to `wallets`.
- Line 19 — `CategoryRepository.add_defaults` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 19): the eight categories every new wallet starts with
- Line 20 — `BaseService.record` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 57): adds one line to the wallet's activity history (same transaction as the change itself)
- Line 22 — SQL `INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...`: adds one or more rows to `activity`.
- Line 24 — SQL `INSERT INTO categories (wallet_id, name, hidden) SELECT ... FROM (VALUES ...) RETURNING categories.id, ...`: adds one or more rows to `categories`.
- Line 26 — SQL `INSERT INTO memberships (wallet_id, user_id, role) VALUES (...) RETURNING memberships.id, ...`: adds one or more rows to `memberships`.
- Line 29 — `wallet_out` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 16): a wallet plus the asker's role

*The response the browser got:*

```text
201 Created
x-request-id: 339accd8
x-process-time: 14.9ms

{"id":1,"name":"Flat 302","description":"Rent, groceries and bills","archived":false,"created_at":"2026-12-14T16:19:36.693887Z","my_role":"owner"}
```

*Request 2: ravi → `GET /wallets/1`*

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
17  get_wallet(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/api/wallets.py:33]
18    wallet_out(wallet=Wallet(id=1, name='Flat 302'), role=Role.OWNER)    [app/services/wallets.py:16]
19      -> WalletOut(id=1, name='Flat 302', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:1...)
20    -> WalletOut(id=1, name='Flat 302', description='Rent, groceries and bills', archived=False, created_at='2026-12-14T16:1...)
21  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
22  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_wallet` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 33): one wallet; 404 if you're not in it

*The response the browser got:*

```text
200 OK
x-request-id: a0a92f48
x-process-time: 17.2ms

{"id":1,"name":"Flat 302","description":"Rent, groceries and bills","archived":false,"created_at":"2026-12-14T16:19:36.693887Z","my_role":"owner"}
```

*Request 3: ravi → `GET /wallets/1/members`*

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
x-request-id: 1f344840
x-process-time: 46.7ms

[{"user_id":1,"username":"ravi","display_name":"Ravi","role":"owner","balance_paise":0}]
```

*Request 4: ravi → `GET /wallets/1/categories`*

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
21  list_categories(access=WalletAccess(wallet=1, user=1, role=OWNER), service=CategoryService)    [app/api/categories.py:20]
22    CategoryService.for_wallet(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/categories.py:16]
23      CategoryRepository.for_wallet(wallet_id=1)    [app/repositories/categories.py:24]
24        SQL  SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER ORDER BY categories.id
25             params (1)
26        -> [Category(id=1, name='Rent'), Category(id=2, name='Groceries'), Category(id=3, name='Electricity'), Category(id=4, name='Internet'), ...]
27      -> [CategoryOut(id=1, name='Rent', hidden=False), CategoryOut(id=2, name='Groceries', hidden=False), CategoryOut(id=3, name='Electricity', hidden=False), CategoryOut(id=4, name='Internet', hidden=False), ...]
28    -> [CategoryOut(id=1, name='Rent', hidden=False), CategoryOut(id=2, name='Groceries', hidden=False), CategoryOut(id=3, name='Electricity', hidden=False), CategoryOut(id=4, name='Internet', hidden=False), ...]
29  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
30  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 17 — `get_service` ([`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 12): one service per request
- Line 18 — `CategoryService.__init__` ([`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 12): builds the category service.
- Line 21 — `list_categories` ([`backend/app/api/categories.py`](03%20code%20walkthrough_8.md#62-backendappapicategoriespy-category-routes), line 20): all categories, hidden ones too
- Line 22 — `CategoryService.for_wallet` ([`backend/app/services/categories.py`](03%20code%20walkthrough_5.md#50-backendappservicescategoriespy-adding-renaming-and-hiding-categories), line 16): all categories; the screen greys out hidden ones
- Line 23 — `CategoryRepository.for_wallet` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 24): all of a wallet's categories, hidden ones included
- Line 24 — SQL `SELECT categories.id, categories.wallet_id, ... (5 columns) FROM categories WHERE categories.wallet_id = $1::INTEGER ORDER BY categories.id`: reads rows of `categories` where categories.wallet_id = $1::INTEGER.

*The response the browser got:*

```text
200 OK
x-request-id: 5d193611
x-process-time: 18.1ms

[{"id":1,"name":"Rent","hidden":false},{"id":2,"name":"Groceries","hidden":false},{"id":3,"name":"Electricity","hidden":false},{"id":4,"name":"Internet","hidden":false},{"id":5,"name":"Eating out","hidden":false},{"id":6,"name":"Travel","hidden":false},{"id":7,"name":"Shopping","hidden":false},{"id":8,"name":"Other","hidden":false}]
```

*Request 8: ravi → `GET /wallets/1/dashboard`*

```text
GET http://localhost:8000/wallets/1/dashboard
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /wallets/1/dashboard` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
30        -> ([], 0)
31      month_bounds(day=2027-01-15)    [app/services/base.py:15]
32        -> (2027-01-01, 2027-02-01, '2027-01')
33      load_balances(wallet_id=1)    [app/services/base.py:40]
34        ExpenseRepository.paid_totals(wallet_id=1)    [app/repositories/expenses.py:68]
35          SQL  SELECT expenses.paid_by_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expenses.paid_by_id
36               params (1)
37          -> {}
38        ExpenseRepository.share_totals(wallet_id=1)    [app/repositories/expenses.py:76]
39          SQL  SELECT expense_shares.user_id, sum(expense_shares.share_paise) AS sum_1 FROM expense_shares JOIN expenses ON expenses.id = expense_shares.expense_id WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false GROUP BY expense_shares.user_id
40               params (1)
41          -> {}
42        ExpenseRepository.settlement_totals(wallet_id=1)    [app/repositories/expenses.py:143]
43          SQL  SELECT settlements.from_user_id, settlements.to_user_id, settlements.amount_paise FROM settlements WHERE settlements.wallet_id = $1::INTEGER AND settlements.deleted IS false
44               params (1)
45          -> ({}, {})
46        WalletRepository.money_member_ids(wallet_id=1)    [app/repositories/wallets.py:55]
47          SQL  SELECT memberships.user_id FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.role != $2::VARCHAR ORDER BY CASE memberships.role WHEN $3::VARCHAR THEN $4::INTEGER WHEN $5::VARCHAR THEN $6::INTEGER ELSE $7::INTEGER END, memberships.id
48               params (1, 'viewer', 'owner', 0, ...)
49          -> [1]
50        compute_balances(paid={}, owed={}, sent={}, received={}, people=[1])    [app/domain/balances.py:13]
51          -> {1: 0}
52        -> {1: 0}
53      budget_statuses(wallet_id=1, day=2027-01-15)    [app/services/budgets.py:17]
54        month_bounds(day=2027-01-15)    [app/services/base.py:15]
55          -> (2027-01-01, 2027-02-01, '2027-01')
56        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
57          SQL  SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE GROUP BY expenses.category_id
58               params (1, 2027-01-01, 2027-02-01)
59          -> {}
60        BudgetRepository.list_with_categories(wallet_id=1)    [app/repositories/budgets.py:18]
61          SQL  SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $1::INTEGER ORDER BY categories.name
62               params (1)
63          -> []
64        -> []
65      expenses_out(expenses=[])    [app/services/expenses.py:23]
66        UserRepository.names(user_ids={})    [app/repositories/users.py:29]
67          -> {}
68        CategoryRepository.names(category_ids={})    [app/repositories/categories.py:38]
69          -> {}
70        -> []
71      -> DashboardOut(month='2027-01', today='2027-01-15', my_balance_paise=0, budgets=[], latest_expenses=[])
72    -> DashboardOut(month='2027-01', today='2027-01-15', my_balance_paise=0, budgets=[], latest_expenses=[])
73  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
74  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `dashboard` ([`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes), line 51): everything the dashboard shows
- Line 22 — `WalletService.dashboard` ([`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard), line 81): the dashboard in one request: my balance, this month's budgets, the five newest expenses
- Line 23 — `ExpenseRepository.page` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 59): one page of matching expenses (newest first) and how many match in total
- Line 24 — `ExpenseRepository._filtered` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 38): builds the where clause from the filters
- Line 26 — SQL `SELECT count(*) AS count_1 FROM (SELECT expenses.id AS id, expenses.wallet_id AS wallet_id, expenses.description AS description, expenses.amount_paise...`: counts the rows of `expenses` that the same search would return, **without** the page limit: the number the pager needs for "N in all" (the recorder shortens the long list of columns inside the brackets).
- Line 28 — SQL `SELECT expenses.id, expenses.wallet_id, ... (16 columns) FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false ORDER BY e...`: reads rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false.
- Line 31 — `month_bounds` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 15): first day of day's month, first day of the next month, and "YYYY-MM"
- Line 53 — `budget_statuses` ([`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts), line 17): every budget of the wallet with what was spent in day's month
- Line 56 — `ExpenseRepository.spent_by_category` ([`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups), line 84): category id -> total spent with expense_date in [start, end)
- Line 57 — SQL `SELECT expenses.category_id, sum(expenses.amount_paise) AS sum_1 FROM expenses WHERE expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AN...`: counts or adds up rows of `expenses` where expenses.wallet_id = $1::INTEGER AND expenses.deleted IS false AND expenses.expense_date >= $2::DATE AND expenses.expense_date < $3::DATE.
- Line 60 — `BudgetRepository.list_with_categories` ([`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts), line 18): every budget of a wallet with its category
- Line 61 — SQL `SELECT budgets.id, budgets.wallet_id, ... (10 columns) FROM budgets JOIN categories ON categories.id = budgets.category_id WHERE budgets.wallet_id = $...`: reads rows of `budgets` where budgets.wallet_id = $1::INTEGER.
- Line 65 — `expenses_out` ([`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), line 23): turns expense rows into api objects, filling in people's and categories' names
- Line 66 — `UserRepository.names` ([`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users), line 29): user id -> display name, for filling names into responses
- Line 68 — `CategoryRepository.names` ([`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories), line 38): category id -> name

*The response the browser got:*

```text
200 OK
x-request-id: 4f4ceb5c
x-process-time: 20.2ms

{"month":"2027-01","today":"2027-01-15","my_balance_paise":0,"budgets":[],"latest_expenses":[]}
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 5 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 7 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 9 | ravi | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |

**What to notice:**

- Request 1 is the click itself. Its trace shows the service (`WalletService.create`) adding the wallet, then the owner's membership, then the **eight default categories** (`CategoryRepository.add_defaults`: Rent, Groceries, Electricity, Internet, Eating out, Travel, Shopping, Other), then recording the first history line (`wallet.created`). All of it is written by `BaseService.commit()` in one transaction: if one insert failed, none would be kept.
- Requests 2 onwards are loads, not clicks. Look at their order in the table: `GET /wallets/1`, `GET /wallets/1/members` and `GET /wallets/1/categories` come from `WalletLayout` (three `useLoad`s), and the two `GET /wallets/1/dashboard` come from the dashboard screen, which only starts to load after the wallet's data has arrived, because `WalletLayout` shows `Loading…` until then. Doubled requests are `StrictMode`.
- A `WS /ws/wallets/1` line appears in the backend's list: the wallet's websocket was opened as soon as the wallet had loaded (`useSocket`, [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop)). A websocket has a trace of its own, shorter than a normal request.
- The first `GET` of each of those shapes is printed in full below: they are the requests that every wallet screen starts with.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /wallets/1
Shared Wallet Notifications Ravi Log out Flat 302 OWNER [tabs] Your balance you're even Add expense Budgets for 2027-01 No budgets set. Latest expenses Nothing yet.
```

**5. Accept button**

Priya was invited to Flat 302 by Ravi (the Invite button of the members screen, button 35 ("Invite button", in [section 16](04%20frontend%20to%20backend_5.md#16-screen-11-members-invites-and-wallet-settings))). On her "My wallets" screen the invitation is waiting; she presses Accept.

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 30 to 38:

```text
30    const answer = async (inviteId: number, accept: boolean) => {
31      try {
32        await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId));
33        invites.reload();
34        wallets.reload();
35      } catch (err) {
36        setError((err as Error).message);
37      }
38    };
```

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 45 to 56:

```text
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
```

**The code:** from [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), lines 51 to 53:

```text
 51    myInvites: () => request<Invite[]>("GET", "/invites"),
 52    acceptInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/accept`),
 53    declineInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/decline`),
```

**What each part does:**

- Lines 45 to 56: the "Invites waiting for you" card is drawn only if the list has something in it (`&&` draws the right side only when the left side is true). Each invite is a row with the text `Ravi invited you to Flat 302 as member` and two buttons.
- Line 51, `onClick={() => answer(invite.id, true)}`: Accept calls `answer` with the invite's id and `true`.
- Line 32, `await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId))`: chooses the call. Accept sends `POST /invites/1/accept` (`endpoints.ts` line 52), which has no body.
- Lines 33 and 34: after the answer, both lists reload (`invites.reload()`, `wallets.reload()`), so the invite card disappears and the new wallet card appears.
- Lines 35 to 37: a refusal is shown in the error box.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: priya → `POST /invites/1/accept`*

```text
POST http://localhost:8000/invites/1/accept
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /invites/1/accept` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_invites()    [app/api/members.py:17]
10    InviteService.__init__()    [app/services/members.py:118]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> InviteService
13  accept_invite(invite_id=1, user=User(id=2, username='priya'), service=InviteService)    [app/api/members.py:80]
14    InviteService.accept(user=User(id=2, username='priya'), invite_id=1)    [app/services/members.py:172]
15      InviteService._my_pending(user=User(id=2, username='priya'), invite_id=1)    [app/services/members.py:165]
16        InviteRepository.get(invite_id=1)    [app/repositories/invites.py:21]
17          SQL  SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.id = $1::INTEGER
18               params (1)
19          -> Invite(id=1, role='member')
20        -> Invite(id=1, role='member')
21      SQL  SELECT wallets.id, wallets.name, ... (5 columns) FROM wallets WHERE wallets.id = $1::INTEGER
22           params (1)
23      WalletRepository.get_membership(wallet_id=1, user_id=2)    [app/repositories/wallets.py:38]
24        SQL  UPDATE invites SET status=$1::VARCHAR WHERE invites.id = $2::INTEGER
25             params ('accepted', 1)
26        SQL  SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER
27             params (1, 2)
28      WalletRepository.add(obj=Membership(role='member'))    [app/repositories/wallets.py:17]
29      BaseService.record(wallet_id=1, actor_id=2, action='invite.accepted', entity_type='member', entity_id=2, summary='Priya joined as member', changes=None)    [app/services/base.py:57]
30      BaseService.notify(user_ids=[1], wallet_id=1, kind='invite_accepted', message='Priya joined Flat 302', link='/wallets/1/members')    [app/services/base.py:63]
31      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
32      BaseService.commit()    [app/services/base.py:73]
33        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
34             params (1, 2, 'invite.accepted', 'member', ...)
35        SQL  INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...
36             params (1, 1, 'invite_accepted', 'Priya joined Flat 302', ...)
37        SQL  INSERT INTO memberships (wallet_id, user_id, role) VALUES (...) RETURNING memberships.id, ...
38             params (1, 2, 'member')
39        SQL  COMMIT
40        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'invite_accepted', message: 'Priya joined Flat 302'})    [app/core/realtime.py:39]
41          ConnectionManager.send(channel='user:1', message={type: 'notification', kind: 'invite_accepted', message: 'Priya joined Flat 302'})    [app/core/realtime.py:26]
42        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
43          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
44  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `accept_invite` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 80): join the wallet
- Line 14 — `InviteService.accept` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 172): joins the wallet with the invited role
- Line 15 — `InviteService._my_pending` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 165): a pending invite addressed to this person, or 404
- Line 16 — `InviteRepository.get` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 21): one invite by id
- Line 17 — SQL `SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.id = $1::INTEGER`: reads rows of `invites` where invites.id = $1::INTEGER.
- Line 23 — `WalletRepository.get_membership` ([`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships), line 38): one person's membership row, or None if they aren't in the wallet
- Line 24 — SQL `UPDATE invites SET status=$1::VARCHAR WHERE invites.id = $2::INTEGER`: changes rows of `invites`: status=$1::VARCHAR WHERE invites.id = $2::INTEGER.
- Line 26 — SQL `SELECT memberships.id, memberships.wallet_id, ... (5 columns) FROM memberships WHERE memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2:...`: reads rows of `memberships` where memberships.wallet_id = $1::INTEGER AND memberships.user_id = $2::INTEGER.
- Line 30 — `BaseService.notify` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 63): a notification row per person, plus a live "your bell changed" message after commit
- Line 31 — `BaseService.broadcast` ([`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers), line 69): queues a message for everyone with the wallet open
- Line 35 — SQL `INSERT INTO notifications (user_id, wallet_id, kind, message, link, read) VALUES (...) RETURNING notifications.id, ...`: adds one or more rows to `notifications`.
- Line 40 — `ConnectionManager.to_user` ([`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 39): every open tab of one person
- Line 41 — `ConnectionManager.send` ([`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 26): sends one json message to everyone on the channel; a dead socket is dropped, not fatal
- Line 42 — `ConnectionManager.to_wallet` ([`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel), line 35): everyone who has this wallet open

*The response the browser got:*

```text
204 No Content
x-request-id: c447930b
x-process-time: 19.3ms


```

*Request 5: ravi → `GET /wallets/1/invites`*

```text
GET http://localhost:8000/wallets/1/invites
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
17  get_invites()    [app/api/members.py:17]
18    InviteService.__init__()    [app/services/members.py:118]
19      BaseService.__init__()    [app/services/base.py:53]
20    -> InviteService
21  wallet_invites(access=WalletAccess(wallet=1, user=1, role=OWNER), service=InviteService)    [app/api/members.py:62]
22    InviteService.for_wallet(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/members.py:145]
23      InviteRepository.pending_for_wallet(wallet_id=1)    [app/repositories/invites.py:41]
24        InviteRepository._with_names()    [app/repositories/invites.py:31]
25          -> <Select>
26        SQL  SELECT invites.id, invites.wallet_id, ... (10 columns) FROM invites JOIN wallets ON wallets.id = invites.wallet_id JOIN users AS users_1 ON users_1.id = invites.user_id JOIN users AS users_2 ON users_2.id = invites.invited_by_id WHERE invites.status = $1::V...
27             params ('pending', 1)
28        -> [<Row>]
29      invite_out(row=<Row>)    [app/services/members.py:13]
30        -> InviteOut(id=2, wallet_id=1, wallet_name='Flat 302', user_id=3, username='arjun', invited_by_name='Ravi', ...)
31      -> [InviteOut(id=2, wallet_id=1, wallet_name='Flat 302', user...)]
32    -> [InviteOut(id=2, wallet_id=1, wallet_name='Flat 302', user...)]
33  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
34  SQL  ROLLBACK
```

Functions and statements that appear here for the first time in this doc:

- Line 21 — `wallet_invites` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 62): the wallet's pending invites
- Line 22 — `InviteService.for_wallet` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 145): the wallet's invites still waiting for an answer
- Line 23 — `InviteRepository.pending_for_wallet` ([`backend/app/repositories/invites.py`](03%20code%20walkthrough_4.md#39-backendapprepositoriesinvitespy-queries-about-invites), line 41): invites waiting for an answer in one wallet
- Line 29 — `invite_out` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 13): (invite, wallet name, invitee username, inviter name) -> api object

*The response the browser got:*

```text
200 OK
x-request-id: 40b3318a
x-process-time: 54.2ms

[{"id":2,"wallet_id":1,"wallet_name":"Flat 302","user_id":3,"username":"arjun","invited_by_name":"Ravi","role":"member","status":"pending","created_at":"2026-12-14T16:19:41.580155Z"}]
```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets` | 200 | 48 | 7 | button 1 ("Log in button") |
| 3 | priya | `GET /invites` | 200 | 24 | 2 | button 1 ("Log in button") |
| 4 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 6 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 7 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 8 | ravi | `GET /notifications` | 200 | 26 | 3 | button 1 ("Log in button") |
| 9 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/me           in  {"type":"notification","kind":"invite_accepted","message":"Priya joined Flat 302"}
ravi   /ws/wallets/1    in  {"type":"members_changed"}
```

**What to notice:**

- The answer is `204 No Content`: the action worked and there is nothing to send back, so `request()` returns nothing (line 65 of `client.ts`).
- The ordinary requests of this step are Priya's two reloads (`GET /wallets` and `GET /invites`), now showing the wallet and no invite.
- **Ravi's screen reacted without being touched**: the requests `GET /wallets/1/members` and `GET /wallets/1/invites` at the end of this step were sent by Ravi's browser, because the backend sent a `members_changed` message over `/ws/wallets/1` and his Members tab reloaded (see the messages below, and [section 4](04%20frontend%20to%20backend_1.md#4-the-live-update-loop)).
- Ravi also got a notification on his bell that Priya accepted, hence `GET /notifications`.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /
My wallets Flat 302 Rent, groceries and bills MEMBER · 2 people you're even New wallet Name Description Create wallet
```

**6. Decline button**

Meera was invited too, and presses Decline instead.

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 30 to 38:

```text
30    const answer = async (inviteId: number, accept: boolean) => {
31      try {
32        await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId));
33        invites.reload();
34        wallets.reload();
35      } catch (err) {
36        setError((err as Error).message);
37      }
38    };
```

**The code:** from [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form), lines 52 to 52:

```text
52                <button className="secondary" onClick={() => answer(invite.id, false)}>Decline</button>
```

**What each part does:**

- Line 52, `onClick={() => answer(invite.id, false)}`: the same `answer` function as Accept, with `false`, so it sends `POST /invites/3/decline` instead.

**What happens when it is used, in order** (all of it recorded from a real browser; the backend trace is recorded inside the running server):

*Request 1: meera → `POST /invites/3/decline`*

```text
POST http://localhost:8000/invites/3/decline
Origin: http://localhost:5173
Authorization: Bearer <token>
```

Before it, the browser asked permission (CORS preflight): `OPTIONS /invites/3/decline` was answered with 200 by the CORS middleware, so no function of the app ran for it.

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
 9  get_invites()    [app/api/members.py:17]
10    InviteService.__init__()    [app/services/members.py:118]
11      BaseService.__init__()    [app/services/base.py:53]
12    -> InviteService
13  decline_invite(invite_id=3, user=User(id=4, username='meera'), service=InviteService)    [app/api/members.py:86]
14    InviteService.decline(user=User(id=4, username='meera'), invite_id=3)    [app/services/members.py:186]
15      InviteService._my_pending(user=User(id=4, username='meera'), invite_id=3)    [app/services/members.py:165]
16        InviteRepository.get(invite_id=3)    [app/repositories/invites.py:21]
17          SQL  SELECT invites.id, invites.wallet_id, ... (7 columns) FROM invites WHERE invites.id = $1::INTEGER
18               params (3)
19          -> Invite(id=3, role='member')
20        -> Invite(id=3, role='member')
21      BaseService.record(wallet_id=1, actor_id=4, action='invite.declined', entity_type='invite', entity_id=3, summary='Meera declined the invite', changes=None)    [app/services/base.py:57]
22      BaseService.broadcast(wallet_id=1, message={type: 'members_changed'})    [app/services/base.py:69]
23      BaseService.commit()    [app/services/base.py:73]
24        SQL  INSERT INTO activity (wallet_id, actor_id, action, entity_type, entity_id, summary, changes) VALUES (...) RETURNING activity.id, ...
25             params (1, 4, 'invite.declined', 'invite', ...)
26        SQL  UPDATE invites SET status=$1::VARCHAR WHERE invites.id = $2::INTEGER
27             params ('declined', 3)
28        SQL  COMMIT
29        ConnectionManager.to_wallet(wallet_id=1, message={type: 'members_changed'})    [app/core/realtime.py:35]
30          ConnectionManager.send(channel='wallet:1', message={type: 'members_changed'})    [app/core/realtime.py:26]
31  get_db() continues after its yield: the response is sent, the session closes    [app/database.py:14]
```

Functions and statements that appear here for the first time in this doc:

- Line 13 — `decline_invite` ([`backend/app/api/members.py`](03%20code%20walkthrough_8.md#61-backendappapimemberspy-member-and-invite-routes), line 86): say no
- Line 14 — `InviteService.decline` ([`backend/app/services/members.py`](03%20code%20walkthrough_5.md#49-backendappservicesmemberspy-members-roles-and-invites), line 186): says no; the invite is closed

*The response the browser got:*

```text
204 No Content
x-request-id: fa255383
x-process-time: 11.7ms


```

*The other requests of this step.* They have the same shape as requests printed earlier in this doc (the screens reloading their data, after the change or after a live message), so only the numbers are shown; the full trace of each shape is in the button named in the last column:

| Request | Sent by | Request line | Status | Trace lines | SQL statements | Full trace printed in |
|---|---|---|---|---|---|---|
| 2 | priya | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 3 | meera | `GET /wallets` | 200 | 24 | 2 | button 1 ("Log in button") |
| 4 | meera | `GET /invites` | 200 | 24 | 2 | button 1 ("Log in button") |
| 5 | priya | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 6 | priya | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 7 | priya | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 8 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 9 | ravi | `GET /wallets/1/invites` | 200 | 32 | 4 | button 5 ("Accept button") |
| 10 | ravi | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 11 | ravi | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 12 | arjun | `GET /wallets/1/dashboard` | 200 | 74 | 11 | button 4 ("Create wallet button") |
| 13 | arjun | `GET /wallets/1` | 200 | 22 | 3 | button 4 ("Create wallet button") |
| 14 | ravi | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |
| 15 | arjun | `GET /wallets/1/categories` | 200 | 30 | 4 | button 4 ("Create wallet button") |
| 16 | arjun | `GET /wallets/1/members` | 200 | 50 | 8 | button 4 ("Create wallet button") |

*Live messages the browsers received over their websockets during this step:*

```text
ravi   /ws/wallets/1    in  {"type":"members_changed"}
priya  /ws/wallets/1    in  {"type":"members_changed"}
arjun  /ws/wallets/1    in  {"type":"members_changed"}
```

**What to notice:**

- Everything about the browser side is the same as for Accept: a `204`, and both lists reload. The difference is in the backend: the invite is closed as declined, **no membership is created**, and Meera's "My wallets" screen shows no wallet.
- Ravi, Priya and Arjun, who have the wallet open, each received `{"type":"members_changed"}` over `/ws/wallets/1` (see the live messages below): the backend uses that one message for every change to the people or the invitations of the wallet, so their members and invite lists reload even though nobody joined. That is the reason for the requests of Priya, Arjun and Ravi in this step.

**The screen afterwards** (the text of the page, read from the browser after the step settled; `[tabs]` stands for the wallet's tab bar and `[search form]` for the labels of the expense filters):

```text
address: /
My wallets No wallets yet. Create one below, or ask someone to invite you. New wallet Name Description Create wallet
```

### Connecting back

[`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form) is explained line by line in doc 3. [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) explains the dependency list that makes the reload happen. Creating a wallet leads to the dashboard, the next screen.

---

## 9. Screen 4: The wallet dashboard

### Simple version

The dashboard is the first tab of a wallet. It shows your balance, a warning for every budget above 80%, the budgets of the month with a bar each, and the latest expenses.

### Real-life example

The front page of a household notebook: what you owe or are owed today, which jar of money is nearly empty, and the last few things bought.

### Real-world use case

Every finance or admin tool has a summary page. It reads a lot of data at once, so it is built from a single endpoint that returns exactly what the page draws.

### Technical deep dive

The dashboard has no button of its own that sends a request; it is a screen that **loads** when the wallet opens and **reloads** whenever a live message arrives. Its request, `GET /wallets/1/dashboard`, is printed in full under button 4 ("Create wallet button", in [section 8](04%20frontend%20to%20backend_2.md#8-screen-3-my-wallets)), and it appears again as the reload sent to Priya and Arjun in several later buttons (the expense button is the clearest one, button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form))).

**The code:** from [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), lines 10 to 23:

```text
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
```

**What each part does:**

- Line 11, `useWallet()`: reads the wallet, the live `version` and whether this person may handle money from the context that `WalletLayout` provides.
- Line 13, `useLoad(() => api.dashboard(wallet.id), [wallet.id, version])`: loads the dashboard, and again whenever `version` changes. This one line is the whole live-update mechanism of this screen.
- Lines 14 and 15: an error shows the error box, no data yet shows `Loading…`.
- Lines 21 to 23: the balance and the Add expense link, which is drawn only for people who may handle money (`canMoney`): a viewer does not see it.

**What to notice:**

- The dashboard's request is the biggest trace of the first section of this doc (74 lines for an empty wallet, 80 once there are expenses): the one endpoint reads the balance, the budgets with what was spent, and the latest expenses.
- In the recorded dashboard text, `Your balance you're even` is `BalanceText` (`Feedback.tsx`) for a balance of zero; later buttons show `you owe ₹300.00`.

### Connecting back

[`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard) is explained line by line in doc 3; the route is [`backend/app/api/wallets.py`](03%20code%20walkthrough_8.md#60-backendappapiwalletspy-wallet-routes) and the calculation of the page is `WalletService.dashboard` in [`backend/app/services/wallets.py`](03%20code%20walkthrough_5.md#48-backendappserviceswalletspy-creating-wallets-the-my-wallets-screen-and-the-dashboard). [react doc 03 section 2](../../react/docs/03%20effects%20and%20loading%20data.md#2-the-dependency-array) explains why a `version` in the list of loads makes a screen reload.

---
