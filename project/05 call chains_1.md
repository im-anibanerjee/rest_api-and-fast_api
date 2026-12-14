# Shared Wallet, doc 5 of 5: the whole backend as call chains, by topic (part 1 of 4)

This is part 1 of doc 5. Doc 3 explained every file line by line, and doc 4 followed every button from the screen to the database. This doc takes the **third view**: it groups the code by **topic** (log in, add an expense, settle up, budget alerts, import, recurring bills, the audit trail, the tests) and shows, for each topic, the chain of functions that runs, in order, with the files they live in. Every chain was recorded from the real running app (not drawn from memory), and the pieces that doc 3 and doc 4 already explain are linked instead of repeated.

**All the parts of doc 5:**

- **part 1 (`05 call chains_1.md`): how to read the chains, login and the JWT, adding and splitting an expense** (this part)
- [part 2 (`05 call chains_2.md`): balances and settle-up, budget alerts over the websocket](05%20call%20chains_2.md)
- [part 3 (`05 call chains_3.md`): importing a statement in the background, recurring bills and the scheduler](05%20call%20chains_3.md)
- [part 4 (`05 call chains_4.md`): the audit trail, the tests, and the map of which file is in which chain](05%20call%20chains_4.md)

**Common questions about this doc, and where each one is answered:**

- How do I read a call chain, and what was left out of the condensed ones? → [How to read the chains](#1-how-to-read-the-chains)
- How does login and the JWT work, call by call? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "Registering an account"? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "Logging in"? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "Using the token (GET /auth/me)"? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "A wrong password"? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "A token that is refused"? → [Login and the JWT](#2-login-and-the-jwt)
- What is the call chain of "The front door of a wallet route"? → [Login and the JWT](#2-login-and-the-jwt)
- Which tests cover "login and the jwt", which fixtures do they use and what do they check? → [Login and the JWT](#2-login-and-the-jwt)
- How does adding, splitting, editing and deleting an expense work, call by call? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)
- What is the call chain of "Adding an expense"? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)
- What is the call chain of "Editing an expense"? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)
- What is the call chain of "Two people save the same version"? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)
- What is the call chain of "Deleting an expense"? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)
- Which tests cover "adding, splitting, editing and deleting an expense", which fixtures do they use and what do they check? → [Adding, splitting, editing and deleting an expense](#3-adding-splitting-editing-and-deleting-an-expense)

---

## 1. How to read the chains

### Simple version

A call chain is the list of functions that run, one inside the other, from the moment a request arrives until the answer leaves. Reading one is like reading the route of a parcel: it shows every place the parcel passed through, in order, and which place handed it to which.

### Real-life example

A relay race on a track with several lanes. The route function takes the baton from the browser and hands it to a service; the service hands it to repositories to fetch or store things and to pure helper functions to calculate; every runner writes down where they ran. The chain is that list of runners, indented by how far from the starting line each one is.

### Real-world use case

When a bug report says "the budget alert came twice" or "the balance is wrong after an edit", the first job is to know **which functions ran, in what order**. A chain answers that in one screen, and a chain recorded from the real app (not drawn from memory) cannot be wrong about it.

### Technical deep dive

Doc 3 explained the code **file by file**, and doc 4 followed the app **button by button**. This doc follows it **topic by topic**: log in, add an expense, settle up, budget alerts, importing a statement, recurring bills, the audit trail, the tests. Each topic shows the chain of functions that runs, with the files they live in, so the three docs can be used like a map with three kinds of index: by place (doc 3), by action (doc 4) and by subject (this doc).

Every chain here was **recorded from the running app**. The traced server of doc 4 writes down each function call, each SQL statement and each live message while a request is handled; the chains of the scheduler and of the tests were recorded the same way by calling the job and the test client directly. The recording is long (the request to add an expense is 125 lines in the full recording and 56 once condensed), so the chains in this doc are **condensed**: lines that only repeat the line above are folded into `x2`, `x3`, and a few kinds of lines that add nothing to the story are left out (see the list below). Nothing is invented and nothing is reordered; what is left out is only what is listed here.

**How to read one line.** Take `ExpenseService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseIn(d...)    [app/services/expenses.py:99]`. It is the function (with its class), a shortened list of the arguments it was called with, and, in square brackets, the file and the line where it is written, so it can be found in doc 3 at once. A line indented more than the one above was **called by** that line. `SQL  SELECT users where id` is a statement sent to the database (the table and the columns of the `WHERE`, not the whole text). `-> {1: 30000, ...}` is what a pure `domain` function returned. A line starting with `!!` is an exception being raised. `x2` at the end of a line means that the same line appeared twice in a row.

**What was left out of the condensed chains** (and nothing else): the line of parameters that the recorder prints under every SQL statement; `__init__` calls and `get_db`; three tiny helpers (`format_rupees`, `can_handle_money`, `month_bounds`); everything inside lambdas and generator expressions (they are not functions of the app); `ConnectionManager.send`, the helper under `to_user` and `to_wallet` that does the actual sending; the return lines `->` of every function except the pure `domain` ones; and the dependency functions at the front of a request (`get_current_user`, `get_wallet_access`, `get_service`), which are folded into one line `(front door: ...)` except in the chains of [section 2](05%20call%20chains_1.md#2-login-and-the-jwt), where they are shown in full. The `HTTP` lines of the recorder (the status and the body of the answer) are left out too: the answers are in doc 4.

Each chain below is followed by a **stage table**: it cuts the chain into a few stages and says which layer each stage belongs to, what happens in it, and where doc 3 explains the lines of that file one by one. The numbers in its first column are the line numbers of the chain above it. After the stages come a few **things to notice** (the details that are easy to miss) and the **files** the chain passes through.

![Five boxes: route function, service, repository, domain and core, with PostgreSQL below the repositories; arrows show who calls whom](../diagrams/wallet_chain_layers.png)

**How to read this diagram:** Start at the blue box at the top-left. A route function (`app/api`) only reads the request and returns the answer; it calls a service (purple). The service holds the rules, and calls repositories (amber) to run SQL against PostgreSQL (grey cylinder) and domain functions (green) to calculate; the domain functions never touch the database. The dashed arrows are the two things that are not plain calls: the route's dependencies in `core` run **before** the route function, and the service asks `core` to send live messages, but only **after** the COMMIT. Every indented line of a chain below is one of these arrows.

### Connecting back

The functions named in a chain are explained line by line in doc 3 (the stage tables link to the right section), the screens and buttons that start each chain are in doc 4, and the one rule that explains most of the odd-looking orders is in [section 3](04%20frontend%20to%20backend_1.md#3-the-path-of-one-request) of doc 4: a request runs the route's dependencies first, then the route, then the service, and the messages go out last.

---

## 2. Login and the JWT

### Simple version

Registering stores a new account with a scrambled copy of the password. Logging in checks the typed password against that copy and, if it matches, hands back a signed token. Every later request carries the token, and the server reads it to know who is asking, without asking for the password again.

### Real-life example

A wristband at a festival. At the gate you show your ticket once (the password) and get a wristband (the token). Inside, nobody asks for the ticket again; they look at the wristband, check that it is genuine (the signature) and that the festival is not over (the expiry time).

### Real-world use case

Almost every web app works this way, because a server that has to look up and verify a password on every request would be slow, and would force the browser to keep the password. A signed token can be checked without a lookup of the password, and it expires by itself.

### Technical deep dive

Four chains follow, in the order a person meets them: registering (nothing exists yet), logging in (a password goes in, a token comes out), using the token (`GET /auth/me`, the same first step that every other protected request takes), and the two ways a request is turned away. The chains of this topic are recorded with the dependencies **shown in full** (no front-door line), because here the dependencies are the topic.

![Two groups of boxes: getting a token (register, then log in) and using the token on every other request](../diagrams/wallet_chain_auth.png)

**How to read this diagram:** Read the left group first, top to bottom: registering stores the user with a bcrypt hash; logging in checks the typed password against the hash and calls `create_access_token`. The dashed arrow in the middle is the browser keeping the token and sending it back. In the right group, every other request starts with `get_current_user`, which verifies the token and loads the user; the route only runs if that worked, otherwise the answer is 401.

**1. Registering an account**

Ravi fills in the register form. This is the shortest write in the app: two reads to check that the names are free, one scramble of the password, one INSERT.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  get_service()    [app/api/auth.py:13]
 2  register(data=RegisterIn(username='ravi', display_name='Ravi', email='ravi@e...)    [app/api/auth.py:21]
 3    AuthService.register(data=RegisterIn(username='ravi', display_name='Ravi', email='ravi@e...)    [app/services/auth.py:19]
 4      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
 5        SQL  BEGIN
 6        SQL  SELECT users where username
 7      UserRepository.get_by_email(email='ravi@example.com')    [app/repositories/users.py:25]
 8        SQL  SELECT users where email
 9      hash_password(password='secret123')    [app/core/security.py:10]
10      UserRepository.add(user=User(username='ravi'))    [app/repositories/users.py:13]
11      BaseService.commit()    [app/services/base.py:73]
12        SQL  INSERT users
13        SQL  COMMIT
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | route | The route's dependency builds an `AuthService` around the request's database session. There is no `get_current_user` here: nobody is logged in yet. | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 2 | route | The route function receives the already-validated `RegisterIn` (pydantic checked the username pattern, the email shape and the password length before this line ran). | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 3 | service | The service starts the work. | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) |
| 4 to 6 | repository | First rule: the username must be free (compared ignoring case). `BEGIN` is the start of the transaction, sent by SQLAlchemy just before its first statement. | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 7 to 8 | repository | Second rule: the email must be free. | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 9 | core | The password is turned into a bcrypt hash. Only the hash is stored. | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 10 | repository | The new `User` is added to the session (nothing is sent to the database yet). | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 11 to 13 | service | `commit` sends the INSERT and then COMMIT. Nothing is queued for live messages, so nothing is sent afterwards. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The password appears in the call line of `hash_password` only because the tracer prints arguments; it is a made-up test value of the local test app. The row that is stored holds the hash.
- Both uniqueness checks are in the service, and they compare in small letters (`func.lower` in the repository), which is why "RAVI" and "ravi" are the same username. The database has `UNIQUE` constraints on `username` and `email` too, but those compare the exact text: they are the safety net for two people registering exactly the same name at the same moment, and the friendly `409` ("That username is already taken") comes from the service.
- Failure shape: if the username is taken, the chain stops at the first `get_by_username` with a `Conflict`, and the error handler answers `409`. No INSERT happens.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) | `get_service`, `register` |
| [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) | `AuthService.register` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.get_by_username`, `UserRepository.get_by_email`, `UserRepository.add` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `hash_password` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `BaseService.commit` |

**2. Logging in**

Ravi types his username and password into the login form. The form is sent as form fields (not JSON): that is the OAuth2 "password flow" that FastAPI's `OAuth2PasswordRequestForm` understands.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  get_service()    [app/api/auth.py:13]
2  login(form=<OAuth2PasswordRequestForm>, service=AuthService)    [app/api/auth.py:27]
3    AuthService.login(username='ravi', password='secret123')    [app/services/auth.py:31]
4      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
5        SQL  BEGIN
6        SQL  SELECT users where username
7      verify_password(password='secret123', hashed='$2b$12$tDn3NeF7x/8jdzoUsj9uD.UV8T.po/...)    [app/core/security.py:17]
8      create_access_token(user_id=1)    [app/core/security.py:22]
9  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | route | The service is built as before. | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 2 | route | The route receives the form object and passes the two fields on. | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 3 | service | The service checks the credentials. | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) |
| 4 to 6 | repository | One SELECT finds the user by username (ignoring case). | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 7 | core | bcrypt compares the typed password with the stored hash. When the username does not exist the service compares against a fixed dummy hash instead, so the time taken and the message are the same for an unknown name and a wrong password. | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 8 to 9 | core | A signed token is made: the claims are `sub` (the user's id, as text) and `exp` (the expiry time). Nothing is stored in the database; the proof that the token is genuine is its signature. | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |

**What to notice:**

- There is no COMMIT: a login changes nothing, so the session just ends with `ROLLBACK` (the last line of the recorded trace).
- The wrong-password chain (chain 4 ("A wrong password", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt))) is this chain with `!! NotAuthenticated` instead of `create_access_token`.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) | `get_service`, `login` |
| [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) | `AuthService.login` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.get_by_username` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `verify_password`, `create_access_token` |

**3. Using the token (GET /auth/me)**

Right after logging in the page asks "who am I?". This is the smallest chain that goes through the **front door**, the same two or three dependency calls that open every protected request.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
2    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
3    SQL  BEGIN
4    SQL  SELECT users where id
5  me(user=User(id=1, username='ravi'))    [app/api/auth.py:33]
6  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | core | The dependency receives the token from the `Authorization: Bearer ...` header (read by `oauth2_scheme`). | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 2 | core | The signature and the expiry are checked, and the user id inside is returned. | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 3 | database | A transaction starts for the lookup. |  |
| 4 | database | `db.get(User, id)` loads the user the token names. If no such user exists any more, the answer is 401 "Could not validate credentials". |  |
| 5 | route | Only now does the route function run; it just returns the user it was given (the response model leaves out the password hash). | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 6 | database | The read-only transaction ends. |  |

**What to notice:**

- Every route that has a `CurrentUser` parameter starts exactly like this. The wallet routes add one more dependency after it, `get_wallet_access`, shown in full in chain 6 ("The front door of a wallet route", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt)).
- The token is not looked up in a table: `read_access_token` proves it with the secret key. The only database read is the user.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) | `get_current_user` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `read_access_token` |
| [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) | `me` |

**4. A wrong password**

Ravi types a wrong password. The chain is the login chain up to the comparison, then an error.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  get_service()    [app/api/auth.py:13]
 2  login(form=<OAuth2PasswordRequestForm>, service=AuthService)    [app/api/auth.py:27]
 3    AuthService.login(username='ravi', password='wrong-pass-1')    [app/services/auth.py:31]
 4      UserRepository.get_by_username(username='ravi')    [app/repositories/users.py:21]
 5        SQL  BEGIN
 6        SQL  SELECT users where username
 7      verify_password(password='wrong-pass-1', hashed='$2b$12$BxPVBV.C3hZK6gEvu1AcSOlG5Lg...)    [app/core/security.py:17]
 8      !! NotAuthenticated: Incorrect username or password
 9  SQL  ROLLBACK
10  app_error_handler(exc=NotAuthenticated(detail='Incorrect username or password'))    [app/core/errors.py:51]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | route | The service is built. | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 2 | route | The route passes the form on. | [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) |
| 3 | service | The service starts. | [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) |
| 4 to 6 | repository | The user is found. | [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) |
| 7 to 9 | core | The comparison fails, and the service raises `NotAuthenticated("Incorrect username or password")` (the line starting `!!` is the tracer showing the exception). | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 10 | core | The handler registered in `core/errors.py` turns the exception into the standard error shape with status 401. | [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) |

**What to notice:**

- The session is closed with `ROLLBACK` before the handler runs (line 9 of the trace), because FastAPI's dependency cleanup runs when the route function ends, whether it ended with an answer or with an exception.
- An unknown username gives exactly the same message, so the answer does not reveal which usernames exist (the test `test_wrong_password_and_unknown_user_look_the_same` checks it).

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes) | `get_service`, `login` |
| [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password) | `AuthService.login` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.get_by_username` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `verify_password` |
| [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) | `app_error_handler` |

**5. A token that is refused**

Arjun's browser sends an old, invalid token (for the recording, one with an expiry in 1970 and a wrong signature). The chain is cut short at the very first dependency.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
1  get_current_user(token='eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIzIiwi...')    [app/core/deps.py:23]
2    read_access_token(token='eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIzIiwi...')    [app/core/security.py:28]
3      !! NotAuthenticated: Could not validate credentials
4  app_error_handler(exc=NotAuthenticated(detail='Could not validate credentials'))    [app/core/errors.py:51]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | core | The dependency starts. | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 2 to 3 | core | Reading the token fails. `jwt.decode` checks the signature **before** the expiry, so a token with a wrong signature is reported as "Could not validate credentials". A correctly signed token that is simply too old is reported as "Token has expired" instead (that case is the test below). | [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) |
| 4 | core | The error becomes a 401 with the header `WWW-Authenticate: Bearer`. | [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) |

**What to notice:**

- No route function and no service ran: there are no SQL lines at all. A refused token costs no database work.
- The frontend reacts to any 401 by forgetting the token and showing the login page (see button 57 ("A request with an expired token", in [section 20](04%20frontend%20to%20backend_6.md#20-screen-15-the-frame-around-every-screen)) in doc 4).

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) | `get_current_user` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `read_access_token` |
| [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) | `app_error_handler` |

**6. The front door of a wallet route**

Every route under `/wallets/{id}/...` opens with the two dependencies of chain 3 ("Using the token (GET /auth/me)", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt)) plus a membership check. This is the beginning of the balances request, cut at the point where the route function starts, so that the whole front door is visible once. Every later chain in this doc shows it as the single line `(front door ...)`.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/deps.py:23]
 2    read_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9....')    [app/core/security.py:28]
 3    SQL  BEGIN
 4    SQL  SELECT users where id
 5  get_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:56]
 6    load_wallet_access(wallet_id=1, user=User(id=1, username='ravi'))    [app/core/deps.py:45]
 7      SQL  SELECT memberships where wallet_id, user_id
 8      SQL  SELECT wallets where id
 9  get_service()    [app/api/balances.py:12]
10  balances(access=WalletAccess(wallet=1, user=1, role=OWNER), service=BalanceS...)    [app/api/balances.py:20]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 to 4 | core | Who is asking: the token is read and the user loaded, exactly as in chain 3 ("Using the token (GET /auth/me)", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt)). | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 5 | core | The wallet id comes from the address (`/wallets/1/...`); the dependency asks `load_wallet_access` to find this person's membership in this wallet. | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 6 to 8 | core | Two reads: the person's **role** in the wallet (from `memberships`), and the wallet itself. If there is no membership row, the answer is `404 Wallet not found` (not 403), so a stranger cannot even learn that the wallet exists. | [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) |
| 9 | route | The service of this route is built, sharing the request's session. | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) |
| 10 | route | Now the route function runs, holding a `WalletAccess` (wallet, user, role) that its service will check against its rules. | [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) |

**What to notice:**

- The role is read here once and travels in `WalletAccess`; the service functions never query it again. `require_money_role` and `require_owner` (the first lines of most services) only look at `access.role`.
- A wallet websocket does the same check by hand, in `_check` (see chain 17 ("Opening a wallet page (websocket)", in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages))), because websockets cannot use the header-based dependencies.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) | `get_current_user`, `get_wallet_access`, `load_wallet_access` |
| [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) | `read_access_token` |
| [`backend/app/api/balances.py`](03%20code%20walkthrough_8.md#64-backendappapibalancespy-balance-and-settle-up-routes) | `get_service`, `balances` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_register_login_and_me` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 8) | `api` | 0, 3 | an account can log in and see itself; the hash never leaves the server |
| `test_username_and_email_are_unique_ignoring_case` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 16) | `api` | 0, 4 | "RAVI" is the same username as "ravi" |
| `test_wrong_password_and_unknown_user_look_the_same` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 26) | `api` | 0, 4 | the answer doesn't reveal which usernames exist |
| `test_register_rules` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 35) | `api` | 0, 1 | username letters/digits/_ 3-30, a real email, password 8+ |
| `test_expired_token_is_refused` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 43) | `api` | 0, 3 | a token past its exp gets 401 "Token has expired" |
| `test_no_token` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 53) | `api` | 0, 1 | no Authorization header at all |
| `test_profile_and_password` ([`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), line 62) | `api` | 0, 6 | display name changes; the password changes only with the right old one |

**A test followed step by step: `test_register_login_and_me`**

The shortest test of the suite uses the shortest chain of the app: it registers Ravi, logs him in, and asks who he is.

**The code:** from [`backend/tests/test_auth.py`](03%20code%20walkthrough_10.md#81-backendteststest_authpy-tests-for-sign-up-login-tokens-and-the-profile), lines 8 to 13:

```text
 8  def test_register_login_and_me(api):
 9      """ an account can log in and see itself; the hash never leaves the server """
10      api.register("ravi")
11      me = api.get("ravi", "/auth/me")
12      assert me.status_code == 200
13      assert me.json() == {"id": 1, "username": "ravi", "display_name": "Ravi", "email": "ravi@example.com"}
```

**What each part does:**

- Line 8: the test asks for one fixture, `api`. pytest finds it in `conftest.py`, sees that it needs `client`, and that `client` has an automatic dependency on the session fixture `database` (see the printout below).
- Line 10: `api.register("ravi")` is two HTTP requests inside the helper: `POST /auth/register` (the register chain above) and `POST /auth/token` (the login chain). The helper keeps the token and the id under the name `ravi`.
- Line 11: `api.get("ravi", "/auth/me")` sends the saved token (the "me" chain above).
- Lines 12 and 13: the answer must be `200` and exactly `{"id": 1, "username": "ravi", "display_name": "Ravi", "email": "ravi@example.com"}`. Two things are proven by that equality: `id` is `1` because `client` emptied every table with `RESTART IDENTITY`, and there is no `hashed_password` key because the response model leaves it out.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
SETUP    S database
        SETUP    F client
        SETUP    F api (fixtures used: client)
        tests/test_auth.py::test_register_login_and_me (fixtures used: api, client, database) .
        TEARDOWN F api
        TEARDOWN F client
```

**The HTTP requests it caused, in order** (recorded from the same run: 0 by the fixtures before the test body started, then 3 by the test itself; websocket connections are not in this list):

```text
test   POST /auth/register -> 201
test   POST /auth/token -> 200
test   GET /auth/me -> 200
```

**What to notice:**

- The `SETUP S database` line appears only in the printout of the very first test of the run: a session-scoped fixture is built once, and `pytest` shows its set-up where it first happens.
- The three requests the test makes are the three chains of this topic, in order.

### Connecting back

Doc 3 explains [`backend/app/api/auth.py`](03%20code%20walkthrough_8.md#59-backendappapiauthpy-register-log-in-profile-and-password-routes), [`backend/app/services/auth.py`](03%20code%20walkthrough_5.md#47-backendappservicesauthpy-sign-up-login-profile-and-password), [`backend/app/core/security.py`](03%20code%20walkthrough_1.md#7-backendappcoresecuritypy-passwords-and-tokens) and [`backend/app/core/deps.py`](03%20code%20walkthrough_1.md#8-backendappcoredepspy-the-dependencies-that-identify-the-caller) line by line; the screens that start these chains are button 3 ("Register button", in [section 7](04%20frontend%20to%20backend_2.md#7-screen-2-register)), button 1 ("Log in button", in [section 6](04%20frontend%20to%20backend_2.md#6-screen-1-log-in)), button 57 ("A request with an expired token", in [section 20](04%20frontend%20to%20backend_6.md#20-screen-15-the-frame-around-every-screen)) and button 2 ("Log in with a wrong password", in [section 6](04%20frontend%20to%20backend_2.md#6-screen-1-log-in)) in doc 4. Every chain in the next topics begins with the same front door that chain 3 ("Using the token (GET /auth/me)", in [section 2](05%20call%20chains_1.md#2-login-and-the-jwt)) shows in full.

---

## 3. Adding, splitting, editing and deleting an expense

### Simple version

Adding an expense means saving one row for the expense and one row per person for their share, telling the others, and checking whether a budget has been crossed, all in one all-or-nothing step. Editing and deleting go through the same checks, and editing also refuses to overwrite someone else's newer change.

### Real-life example

A shared bill at a restaurant. Someone pays, then the table works out who owes what. The waiter writes the total and each person's part on one slip; if it was wrong, he crosses out the whole slip and writes a new one, and the old one is kept in the folder with a line saying who changed it.

### Real-world use case

This is the core of every expense-sharing app: recording who paid, splitting fairly down to the last paisa, and keeping the history trustworthy when two people use the app at once.

### Technical deep dive

Four chains follow: adding an expense (the longest and most important chain of the app), editing it, the refused edit when two people clash, and deleting it. They share their first steps (the front door, the role check, the open-wallet check), which is why the later chains are shorter.

![The steps of adding an expense: front door, route, service checks, split, INSERTs, announce, budget check, commit, answer](../diagrams/wallet_chain_expense.png)

**How to read this diagram:** Follow the arrows from the front door at the top. The service checks who may do this, builds the shares with the pure `compute_shares`, saves the expense and its shares, then queues the announcements (nothing is sent yet) and runs the budget check, which may queue more. Only `commit()` writes everything for real and then sends the queued messages. The answer (`expenses_out`) is built last, after the commit.

**7. Adding an expense**

Ravi adds "Groceries", 900 rupees (90000 paise), paid by him, split equally between the three of them, with a Groceries budget in place that this expense takes past 80 per cent.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  add_expense(data=ExpenseIn(description='Groceries', amount_paise=90000, expense...)    [app/api/expenses.py:39]
 3    ExpenseService.create(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseIn(d...)    [app/services/expenses.py:99]
 4      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='add expe...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      ExpenseService._check_fields(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseIn(d...)    [app/services/expenses.py:75]
 7        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
 8          SQL  SELECT categories where wallet_id, id
 9      build_shares(wallet_id=1, amount_paise=90000, split_type='equal', shares=[ShareI...)    [app/services/expenses.py:41]
10        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
11          SQL  SELECT memberships where wallet_id
12        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
13          SQL  SELECT users where id
14        compute_shares(total_paise=90000, split_type=SplitType.EQUAL, people=[ShareInput(u...)    [app/domain/splits.py:27]
15          -> {1: 30000, 3: 30000, 2: 30000}
16      ExpenseRepository.add(obj=Expense())    [app/repositories/expenses.py:30]
17      SQL  INSERT expenses
18      SQL  INSERT expense_shares
19      announce_new_expense(service=ExpenseService, expense=Expense(id=1), actor_id=1, actor_na...)    [app/services/expenses.py:57]
20        UserRepository.names(user_ids={1})    [app/repositories/users.py:29]
21          SQL  SELECT users where id
22        BaseService.record(wallet_id=1, actor_id=1, action='expense.added', entity_type='expen...)    [app/services/base.py:57]
23        BaseService.notify(user_ids={2, 3}, wallet_id=1, kind='expense_added', message='Ravi a...)    [app/services/base.py:63]
24        BaseService.broadcast(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/services/base.py:69]
25      check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
26        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
27          SQL  INSERT activity
28          SQL  INSERT notifications
29          SQL  SELECT budgets where wallet_id, category_id
30        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
31          SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
32        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
33          SQL  SELECT categories where wallet_id, id
34        BudgetRepository.record_alert(wallet_id=1, category_id=2, month='2027-01', level=80)    [app/repositories/budgets.py:34]
35          SQL  INSERT budget_alerts
36        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
37          SQL  SELECT memberships where wallet_id
38        BaseService.notify(user_ids=<dict_keys>, wallet_id=1, kind='budget_alert', message='Gr...)    [app/services/base.py:63]
39        BaseService.broadcast(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', ...)    [app/services/base.py:69]
40      BaseService.commit()    [app/services/base.py:73]
41        SQL  INSERT notifications
42        SQL  COMMIT
43        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
44        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'expense_added', me...)    [app/core/realtime.py:39]
45        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_added', expense_id: 1})    [app/core/realtime.py:35]
46        ConnectionManager.to_user(user_id=1, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
47        ConnectionManager.to_user(user_id=2, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
48        ConnectionManager.to_user(user_id=3, message={type: 'notification', kind: 'budget_alert', mes...)    [app/core/realtime.py:39]
49        ConnectionManager.to_wallet(wallet_id=1, message={type: 'budget_alert', category: 'Groceries', ...)    [app/core/realtime.py:35]
50      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
51        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
52          SQL  BEGIN
53          SQL  SELECT users where id
54        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
55          SQL  SELECT categories where id
56  SQL  ROLLBACK
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first: who is asking, are they in this wallet, and the service is built. |  |
| 2 | route | The route receives the validated `ExpenseIn`. | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) |
| 3 | service | The service starts the work (`services/expenses.py` line 99). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 4 | service | Viewers may not add expenses. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 5 | service | An archived wallet is read-only. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 6 to 8 | service | The date and the category are checked: the date must not be in the future, and the category must belong to this wallet and must not be hidden (an old expense may keep a category that was hidden later). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 9 to 13 | service | The payer and everybody in the split must be an owner or a member; their names are loaded. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 14 to 15 | domain | The pure function splits 90000 paise: equal gives 30000 each. It touches no database. | [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) |
| 16 | repository | The `Expense` (with its `ExpenseShare` rows) is added to the session. | [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) |
| 17 to 18 | database | `create` calls `flush()` explicitly (line 109), so the two INSERTs are sent now and the new expense has an id, which `announce_new_expense` needs. |  |
| 19 to 24 | service | Three things are **queued**, not sent: a history line (`record`), a notification for each of the other two people (`notify`), and a live message for everyone with the wallet open (`broadcast`). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 25 to 39 | service | The budget check, followed on its own in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages): this expense takes Groceries past 80 per cent, so `record_alert` inserts the alert row and the alert is queued too. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 40 to 42 | service | Everything is written in one transaction: the INSERTs of the history line and the notifications, then COMMIT. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 43 to 49 | core | After the COMMIT, the queued messages are sent in the order they were queued: the bell messages and the wallet message of the expense, then those of the alert. | [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) |
| 50 to 56 | service | The answer is built (names of people and category) and returned with `201`. These reads start a new transaction, which is why the chain ends with a `ROLLBACK`. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |

**What to notice:**

- `compute_shares` returned `{1: 30000, 3: 30000, 2: 30000}`. With 90000 split three ways there is no leftover; with 10000 the extra paisa would go to the payer (the tests `test_equal_split_leftover_goes_to_payer` and `test_leftover_goes_to_first_person_when_payer_not_in_split` check both cases).
- The `SQL  INSERT activity` and `SQL  INSERT notifications` lines appear **under** `BudgetRepository.for_category`, not under `announce_new_expense`, which is where `record` and `notify` were called. The reason is SQLAlchemy's autoflush: `record` and `notify` only add objects to the session; the next SELECT (the one in `for_category`) makes the session send them first. The order of the SQL lines is the order of sending, not the order of the Python calls.
- The messages are sent only after COMMIT. If anything had raised before it, the transaction would have been rolled back and **nothing** would have been announced: nobody hears about an expense that does not exist.
- The first `SELECT users` inside `expenses_out` comes after a fresh `BEGIN`: after a COMMIT the session starts a new transaction for the next read.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) | `add_expense` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `ExpenseService.create`, `ExpenseService._check_fields`, `build_shares`, `announce_new_expense`, `expenses_out` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.notify`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get`, `CategoryRepository.names` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.add`, `ExpenseRepository.spent_by_category` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.record_alert` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_user`, `ConnectionManager.to_wallet` |

**8. Editing an expense**

Ravi changes the amount of the expense from 900 to 950 rupees and presses Save changes. The form sends the version number it loaded (`version`), which is the key of this chain.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  edit_expense(expense_id=1, data=ExpenseUpdate(description='Groceries', amount_pa...)    [app/api/expenses.py:51]
 3    ExpenseService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1, da...)    [app/services/expenses.py:127]
 4      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='edit exp...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1)    [app/services/expenses.py:87]
 7        ExpenseRepository.get(wallet_id=1, expense_id=1)    [app/repositories/expenses.py:34]
 8          SQL  SELECT expenses where wallet_id, id
 9          SQL  SELECT expense_shares where expense_id
10      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(...)    [app/services/expenses.py:94]
11      ExpenseService._check_fields(access=WalletAccess(wallet=1, user=1, role=OWNER), data=ExpenseUpda...)    [app/services/expenses.py:75]
12        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
13          SQL  SELECT categories where wallet_id, id
14      build_shares(wallet_id=1, amount_paise=95000, split_type='equal', shares=[ShareI...)    [app/services/expenses.py:41]
15        WalletRepository.roles(wallet_id=1)    [app/repositories/wallets.py:50]
16          SQL  SELECT memberships where wallet_id
17        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
18          SQL  SELECT users where id
19        compute_shares(total_paise=95000, split_type=SplitType.EQUAL, people=[ShareInput(u...)    [app/domain/splits.py:27]
20          -> {1: 31668, 3: 31666, 2: 31666}
21      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
22        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
23          SQL  SELECT users where id
24        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
25          SQL  SELECT categories where id
26      SQL  UPDATE expenses set amount_paise, updated_at WITH TIME ZONE, version
27      SQL  INSERT expense_shares
28      SQL  DELETE expense_shares
29      expenses_out(expenses=[Expense(id=1)])    [app/services/expenses.py:23]
30        UserRepository.names(user_ids={1, 2, 3})    [app/repositories/users.py:29]
31          SQL  SELECT users where id
32        CategoryRepository.names(category_ids={2})    [app/repositories/categories.py:38]
33          SQL  SELECT categories where id
34      _diff(before=ExpenseOut(id=1, wallet_id=1, description='Groceries', amoun...)    [app/services/expenses.py:179]
35      BaseService.record(wallet_id=1, actor_id=1, action='expense.edited', entity_type='expe...)    [app/services/base.py:57]
36      BaseService.broadcast(wallet_id=1, message={type: 'expense_updated', expense_id: 1})    [app/services/base.py:69]
37      check_budget(service=ExpenseService, wallet_id=1, category_id=2, day=2027-01-15)    [app/services/budgets.py:28]
38        BudgetRepository.for_category(wallet_id=1, category_id=2)    [app/repositories/budgets.py:26]
39          SQL  INSERT activity
40          SQL  SELECT budgets where wallet_id, category_id
41        ExpenseRepository.spent_by_category(wallet_id=1, start=2027-01-01, end=2027-02-01)    [app/repositories/expenses.py:84]
42          SQL  SELECT expenses where wallet_id, deleted, expense_date (sum)
43        CategoryRepository.get(wallet_id=1, category_id=2)    [app/repositories/categories.py:28]
44          SQL  SELECT categories where wallet_id, id
45        BudgetRepository.record_alert(wallet_id=1, category_id=2, month='2027-01', level=80)    [app/repositories/budgets.py:34]
46          SQL  INSERT budget_alerts
47      BaseService.commit()    [app/services/base.py:73]
48        SQL  COMMIT
49        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_updated', expense_id: 1})    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route receives the validated `ExpenseUpdate`, which includes `version`. | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) |
| 3 to 5 | service | The service starts (`services/expenses.py` line 127). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 6 to 9 | service | The expense and its shares are loaded (a missing or deleted expense is a `404`). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 10 | service | Only the person who added the expense, or the owner, may change it. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 11 to 13 | service | The new date and category are checked. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 14 to 20 | service | The new split is computed (95000 split three ways leaves 2 paise over, which go to the payer: `{1: 31668, 3: 31666, 2: 31666}`). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 21 to 25 | service | A snapshot of the expense **before** the change is built, so that the history can say what changed. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 26 to 28 | database | The fields are changed in Python and `flush()` sends the UPDATE. The `WHERE` clause of this UPDATE contains the old `version`, and the same statement sets `version = version + 1`. |  |
| 29 to 33 | service | The snapshot **after** the change. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 34 | service | A pure helper compares the two snapshots and lists, for each changed field, `[old, new]`. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 35 to 36 | service | The history line `expense.edited` is queued with those changes. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 37 to 46 | service | The budget check runs again for the new amount. | [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) |
| 47 to 49 | service | Everything is written and then the `expense_updated` message goes to everybody with the wallet open. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The version check happens twice. The cheap check is in the service (`if data.version != expense.version`, lines 133 and 134 of `services/expenses.py`); it needs no function call, so it is not a line of the chain. The second, in the UPDATE itself, catches the race where two saves pass the first check at the same moment: SQLAlchemy sees that **zero rows** matched and raises `StaleDataError`, which the service turns into the same `Conflict` (lines 149 to 152).
- `INSERT expense_shares` comes before `DELETE expense_shares`: the new share rows replace the old ones as a set (the shares relationship deletes the orphans).
- `INSERT budget_alerts` was attempted again for level 80 and did nothing, because the unique key already holds this month's alert: `record_alert` returned `False`, so no second alert was queued. That is the "once per month" rule working.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) | `edit_expense` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `ExpenseService.update`, `ExpenseService._load`, `ExpenseService._require_author_or_owner`, `ExpenseService._check_fields`, `build_shares`, `expenses_out`, `_diff` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.get`, `ExpenseRepository.spent_by_category` |
| [`backend/app/repositories/categories.py`](03%20code%20walkthrough_4.md#40-backendapprepositoriescategoriespy-queries-about-categories) | `CategoryRepository.get`, `CategoryRepository.names` |
| [`backend/app/repositories/wallets.py`](03%20code%20walkthrough_4.md#38-backendapprepositorieswalletspy-queries-about-wallets-and-memberships) | `WalletRepository.roles` |
| [`backend/app/repositories/users.py`](03%20code%20walkthrough_4.md#37-backendapprepositoriesuserspy-queries-about-users) | `UserRepository.names` |
| [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) | `compute_shares` |
| [`backend/app/services/budgets.py`](03%20code%20walkthrough_6.md#53-backendappservicesbudgetspy-budgets-and-the-80-and-100-alerts) | `check_budget` |
| [`backend/app/repositories/budgets.py`](03%20code%20walkthrough_4.md#42-backendapprepositoriesbudgetspy-queries-about-budgets-and-sent-alerts) | `BudgetRepository.for_category`, `BudgetRepository.record_alert` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet` |

**9. Two people save the same version**

Priya and Ravi have the same expense open. Ravi saved first (version 1 became 2). Priya now presses Save with the old version, 1.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  edit_expense(expense_id=1, data=ExpenseUpdate(description='Veg and fruit', amoun...)    [app/api/expenses.py:51]
 3    ExpenseService.update(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1, da...)    [app/services/expenses.py:127]
 4      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='edit exp...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=1)    [app/services/expenses.py:87]
 7        ExpenseRepository.get(wallet_id=1, expense_id=1)    [app/repositories/expenses.py:34]
 8          SQL  SELECT expenses where wallet_id, id
 9          SQL  SELECT expense_shares where expense_id
10      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(...)    [app/services/expenses.py:94]
11      !! Conflict: This expense was changed by someone else, reload it
12  SQL  ROLLBACK
13  app_error_handler(exc=Conflict(detail='This expense was changed by someone e...'))    [app/core/errors.py:51]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route receives her `ExpenseUpdate`, with `version: 1`. | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) |
| 3 to 5 | service | The service starts. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 6 to 9 | service | The expense is loaded; its `version` is now 2. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 10 | service | The rights check passes. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 11 to 12 |  | `1 != 2`: the service raises `Conflict("This expense was changed by someone else, reload it")`. Nothing was changed. |  |
| 13 | core | The answer is `409` and the page shows the reload banner. | [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) |

**What to notice:**

- The chain stops **before** `_check_fields` and `build_shares`: the cheap version comparison comes first, so a stale save costs two reads and nothing else.
- No history line, no notification and no live message: a refused save leaves no trace (the `ROLLBACK` closes the transaction).

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) | `edit_expense` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `ExpenseService.update`, `ExpenseService._load`, `ExpenseService._require_author_or_owner` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.get` |
| [`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with) | `app_error_handler` |

**10. Deleting an expense**

Ravi deletes an expense. It is a **soft delete**: the row stays, marked `deleted`, and stops counting everywhere.

**The call chain** (each indented level is a function called by the one above it; `[file:line]` says where it is written; `SQL` lines show the table and the columns of the condition; `->` is what a pure function returned):

```text
 1  (front door: the route's dependencies run first: get_current_user finds who is asking; on a wallet route get_wallet_access also checks the membership; get_service builds the service)
 2  delete_expense(expense_id=22, access=WalletAccess(wallet=1, user=1, role=OWNER), s...)    [app/api/expenses.py:57]
 3    ExpenseService.delete(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=22)    [app/services/expenses.py:165]
 4      require_money_role(access=WalletAccess(wallet=1, user=1, role=OWNER), action='delete e...)    [app/services/base.py:34]
 5      ensure_open(access=WalletAccess(wallet=1, user=1, role=OWNER))    [app/services/base.py:22]
 6      ExpenseService._load(access=WalletAccess(wallet=1, user=1, role=OWNER), expense_id=22)    [app/services/expenses.py:87]
 7        ExpenseRepository.get(wallet_id=1, expense_id=22)    [app/repositories/expenses.py:34]
 8          SQL  SELECT expenses where wallet_id, id
 9          SQL  SELECT expense_shares where expense_id
10      ExpenseService._require_author_or_owner(access=WalletAccess(wallet=1, user=1, role=OWNER), expense=Expense(...)    [app/services/expenses.py:94]
11      BaseService.record(wallet_id=1, actor_id=1, action='expense.deleted', entity_type='exp...)    [app/services/base.py:57]
12      BaseService.broadcast(wallet_id=1, message={type: 'expense_deleted', expense_id: 22})    [app/services/base.py:69]
13      BaseService.commit()    [app/services/base.py:73]
14        SQL  INSERT activity
15        SQL  UPDATE expenses set deleted, updated_at=now(), version
16        SQL  COMMIT
17        ConnectionManager.to_wallet(wallet_id=1, message={type: 'expense_deleted', expense_id: 22})    [app/core/realtime.py:35]
```

**The stages, in order:**

| Chain lines | Layer | What happens | Line by line in doc 3 |
|---|---|---|---|
| 1 | dependencies | The dependencies run first. |  |
| 2 | route | The route receives the expense id. | [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) |
| 3 to 5 | service | The service starts (`services/expenses.py` line 165). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 6 to 9 | service | The expense is loaded; a missing or already deleted expense is a `404` here (only the read route `get` still shows deleted expenses, so old links open). | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 10 | service | Only the author or the owner may delete. | [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) |
| 11 to 12 | service | The history line `expense.deleted` is queued with `{"deleted": [false, true]}`. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |
| 13 to 17 | service | `INSERT activity` and the `UPDATE expenses set deleted` are sent, then COMMIT, then the `expense_deleted` message. | [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) |

**What to notice:**

- The `UPDATE` is the line `expense.deleted = True` of the service, sent at commit. It also bumps `version`, so anybody who still had the expense open gets a conflict if they try to save it.
- Nothing is removed from the table: balances, reports and budgets all ask for `deleted = false`, so the expense simply stops counting, and the history still shows who deleted what.

**Files this chain passes through, in the order of first appearance:**

| File | Functions of it in this chain |
|---|---|
| [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters) | `delete_expense` |
| [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses) | `ExpenseService.delete`, `ExpenseService._load`, `ExpenseService._require_author_or_owner` |
| [`backend/app/services/base.py`](03%20code%20walkthrough_5.md#46-backendappservicesbasepy-the-shared-base-class-and-helpers) | `require_money_role`, `ensure_open`, `BaseService.record`, `BaseService.broadcast`, `BaseService.commit` |
| [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups) | `ExpenseRepository.get` |
| [`backend/app/core/realtime.py`](03%20code%20walkthrough_1.md#10-backendappcorerealtimepy-who-is-listening-on-which-channel) | `ConnectionManager.to_wallet` |

**Tests that cover this topic** (the numbers are the HTTP requests made by the fixtures, then by the test body):

| Test (line) | Fixtures it asks for | HTTP requests: fixtures, test | What it checks |
|---|---|---|---|
| `test_equal_split_leftover_goes_to_payer` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 13) | `api`, `flat` | 12, 1 | ₹100 / 3 paid by Ravi: Ravi ₹33.34, the others ₹33.33 (doc 1 section 8) |
| `test_leftover_goes_to_first_person_when_payer_not_in_split` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 20) | `api`, `flat` | 12, 1 | Ravi pays for Priya and Arjun only |
| `test_exact_split_must_add_up` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 25) | `api`, `flat` | 12, 2 | exact amounts must equal the total to the paisa |
| `test_percent_split` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 34) | `api`, `flat` | 12, 2 | percentages are basis points (1% = 100) and must add up to 100% |
| `test_field_rules` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 41) | `api`, `flat` | 12, 4 | no future dates, amount above zero and at most ₹10,00,000 |
| `test_who_can_edit` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 57) | `api`, `flat` | 12, 5 | members edit only what they added; the owner edits anything |
| `test_two_people_saving_the_same_version` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 68) | `api`, `flat` | 12, 3 | the second save with the old version number is refused |
| `test_edit_history_has_old_and_new_values` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 77) | `api`, `flat` | 12, 3 | the activity line for an edit lists what changed |
| `test_delete_is_soft` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 89) | `api`, `flat` | 12, 9 | a deleted expense stops counting but stays findable and in the history |
| `test_filters_and_pages` ([`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), line 102) | `api`, `flat` | 12, 32 | 20 per page, newest first, and every filter |

**A test followed step by step: `test_two_people_saving_the_same_version`**

This test is the "conflict" chain in four lines. It needs the `flat` fixture because it needs three people and a wallet.

**The code:** from [`backend/tests/test_expenses.py`](03%20code%20walkthrough_10.md#83-backendteststest_expensespy-tests-for-splitting-editing-deleting-searching-expenses-and-settling-up), lines 68 to 74:

```text
 68  def test_two_people_saving_the_same_version(api, flat):
 69      """ the second save with the old version number is refused """
 70      expense = add_expense(api, flat, "ravi", 6000, "ravi", EVERYONE).json()
 71      assert edit(api, flat, "ravi", expense, amount_paise=9000).json()["version"] == 2
 72      clash = edit(api, flat, "ravi", expense, amount_paise=12000)
 73      assert clash.status_code == 409
 74      assert clash.json()["detail"] == "This expense was changed by someone else, reload it"
```

**What each part does:**

- Line 68: the test asks for `api` and `flat`. `flat` is built by 12 HTTP requests before the first line of the test runs (see the list below).
- Line 70: `add_expense(...)` posts an expense of 6000 paise and returns the saved expense as JSON, with `version` equal to 1. This is the "add" chain.
- Line 71: `edit(...)` is a helper of the test file (line 49): it sends `PUT` with the expense's data and the `version` it has. The first edit succeeds and the answer has `version` 2 (the "edit" chain).
- Line 72: the **same** old `expense` dictionary (still version 1) is sent again. This is the "conflict" chain.
- Lines 73 and 74: the status must be `409` and the message must be the exact text of `Conflict`.

**The fixtures pytest set up for it, as pytest itself printed them** (`pytest -v --setup-show`; `S` is session scope, `F` is function scope; deeper indentation is the order of the dependency chain):

```text
        SETUP    F client
        SETUP    F api (fixtures used: client)
        SETUP    F flat (fixtures used: api)
        tests/test_expenses.py::test_two_people_saving_the_same_version (fixtures used: api, client, database, flat) .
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
test   POST /wallets/1/expenses -> 201
test   PUT /wallets/1/expenses/1 -> 200
test   PUT /wallets/1/expenses/1 -> 409
```

**What to notice:**

- The test has no sleeps, threads or tricks: reusing the old dictionary **is** the second browser tab.
- The service's check catches this case. The race of two saves at the same instant is caught by the `UPDATE ... WHERE version` and is not covered by this test, which is why the second mechanism is explained in the "edit" chain rather than tested here.

### Connecting back

Doc 3 explains [`backend/app/api/expenses.py`](03%20code%20walkthrough_8.md#63-backendappapiexpensespy-expense-routes-and-the-search-filters), [`backend/app/services/expenses.py`](03%20code%20walkthrough_6.md#51-backendappservicesexpensespy-adding-listing-editing-and-deleting-expenses), [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up) and [`backend/app/repositories/expenses.py`](03%20code%20walkthrough_4.md#41-backendapprepositoriesexpensespy-queries-about-expenses-shares-and-settle-ups). The screens are button 12 ("Add expense button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)), button 13 ("Save changes button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)), button 14 ("Save changes in the second tab (someone saved first)", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)) and button 16 ("Delete (expense) button", in [section 11](04%20frontend%20to%20backend_3.md#11-screen-6-the-expense-form)) in doc 4. The budget part of the add chain is followed on its own in [section 5](05%20call%20chains_2.md#5-budget-alerts-and-the-live-messages), and the lines that `record` writes are read back in [section 8](05%20call%20chains_4.md#8-the-audit-trail-and-the-notifications).

---
