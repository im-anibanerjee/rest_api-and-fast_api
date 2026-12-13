# 07 — OAuth2 & JWT Authentication, part 1 of 2: what OAuth2 and JWT are, where the code lives, and the /token route (FastAPI)

This is doc 7. Doc 03 introduced `verify_api_key` — a single shared secret checked via an `X-API-Key` header, good enough for a machine-to-machine call where there's no concept of "a user," just "is this caller allowed at all." This doc is about something different: real per-user login, where the API needs to know *which* user is calling, not just whether the caller knows a shared secret. That's OAuth2's "password" flow plus a JWT (JSON Web Token) — register a user, let them log in with a username and password, hand them back a signed token, and require that token on protected routes afterward.

Everything below was run for real against the same Postgres database docs 04–06 built up, including a genuine registration, a genuine login producing a genuine signed token, a token actually inspected (header and payload decoded), and — deliberately — a token allowed to actually expire and actually get rejected, rather than described.

This is part 1 of doc 07, which has two parts. **Part 1** (this file) explains the ideas first: why an API key isn't enough ([section 1](#1-why-a-shared-api-key-isnt-enough-here)), what OAuth2 and JWT are and how they connect ([section 2](#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect)), where all the login code lives ([section 3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)), and what the `/token` route is ([section 4](#4-what-token-is--and-token-vs-token)). **Part 2**, `07 fastapi oauth2 and jwt authentication_2.md`, covers what's inside a JWT ([section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature)), the `Authorization` header ([section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels)), storing passwords ([section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption)), logging in ([section 8](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is)), protecting a route ([section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token)), and the interview and practice questions.

**Common questions about this doc, and where each one is answered:**

- Are OAuth2 and JWT the same thing? What does each one do, and how do they work together? → [section 2](#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect)
- Is `app/security.py` a separate file? What does the whole app folder look like after adding login, and what are the imports in each file? → [section 3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)
- What is `/token` — a route or something else? What does the `login` function do, step by step, and is `Token` the same as `/token`? → [section 4](#4-what-token-is--and-token-vs-token), [section 8 (part 2)](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is)
- What are the header, the payload and the signature of a JWT, and what exactly is a signature? → [section 5 (part 2)](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature)
- What is the `Authorization` header, and how does the token get from the client to `get_current_user`? → [section 6 (part 2)](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels), [section 9 (part 2)](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token)
- Why isn't an API key enough for logging users in? → [section 1](#1-why-a-shared-api-key-isnt-enough-here)
- How are passwords stored safely? → [section 7 (part 2)](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption)

---

## 1. Why a shared API key isn't enough here

### Simple version

`verify_api_key` from doc 03 answers one question: "does this request know the secret?" It can't answer "which user is this?" — every caller who knows the key looks identical. A real login system needs to know *who* is making the request, because what they're allowed to do depends on who they are.

### Real-life example

An API key is like a building's front-door code — anyone who knows it gets in, and the door has no idea which specific person just walked through. A login system is like a badge with your name and photo on it — it actually identifies you, not just "someone authorized."

### Real-world use case

`transfers.router` in this app still uses `verify_api_key` (unchanged from doc 03) — that's appropriate for it, since nothing about transfers currently depends on which human triggered it. Creating an account, from this doc onward, requires a real logged-in user instead, because "who created this account" is a real, meaningful fact worth recording accurately.

### Technical deep dive

Two different, legitimate auth mechanisms now coexist in the same app, protecting different routes for different reasons — this isn't a migration away from API keys, it's adding a second kind of credential for a second kind of caller.

### Connecting back

Nothing from doc 03's `verify_api_key` changes in this doc. It's included here only to make clear that OAuth2/JWT isn't "the correct way" and API keys "the wrong way" — they solve different problems.

---

## 2. OAuth2 and JWT: what each one is, and how they connect

### Simple version

**They are not the same thing, and they are not competitors. They do two different jobs, and this app uses both together.**

- **OAuth2 is the set of steps** — a published standard (not a library) that says *how* a client logs in and *how* it carries proof afterwards. Its "password" flow, the one this app uses, has three steps:
  1. The client sends a username and password to one special address, the **token URL** (here `POST /token`), as form fields.
  2. If they're right, the server answers with `{"access_token": "...", "token_type": "bearer"}`.
  3. On every later request, the client sends that access token in a header: `Authorization: Bearer <access_token>`.

  OAuth2 does **not** say what the access token should look like inside. It could be a random string that the server looks up in a table.
- **A JWT (JSON Web Token) is a format for that token** — another published standard. A JWT is a string made of three parts joined by dots: `header.payload.signature`. The payload carries facts like "this token is for user `ani`" and "it expires at this time"; the signature lets the server prove the token was made by itself and hasn't been changed.

**How they connect:** OAuth2's step 2 hands back "an access token". This app chooses to make that access token a JWT. So OAuth2 decides **where you log in, what you get back, and how you send it**; the JWT decides **what the token contains and how the server checks it**. In the code, OAuth2 is `OAuth2PasswordRequestForm`, `OAuth2PasswordBearer` and the `/token` route; JWT is `jwt.encode` and `jwt.decode` in `app/security.py`.

### Real-life example

A concert:

- **OAuth2 is the venue's entry procedure**: "go to the ticket counter at Gate 1 (the token URL), show your ID and booking (username and password), get a wristband (the access token), and show the wristband at every door inside (the `Authorization` header)". The procedure doesn't say what the wristband is made of.
- **The JWT is the wristband itself**: printed with your name and the date it's valid for (the payload), in the venue's style (the header), with a hologram only the venue can produce (the signature). A guard can read the printing, and can tell a fake by the hologram — without phoning the ticket counter.

### Real-world use case

Almost every API you'll meet at work uses this pair: OAuth2 for the steps, JWTs as the tokens. "Login with Google" or "Login with Microsoft" are OAuth2 too, using a different OAuth2 flow (the "authorization code" flow, where you log in on Google's page instead of giving your password to the app); the tokens they hand out are very often JWTs. The password flow used in this doc is the simplest flow, and it's the one that fits when the app checks its own users' passwords itself.

### Technical deep dive — proven for real

![OAuth2 is the steps; a JWT is what the token looks like: the OAuth2 password flow has three steps between the client and the FastAPI app — 1. POST /token with form fields username and password, 2. a 200 reply {"access_token": "<the JWT>", "token_type": "bearer"}, 3. every later request carries Authorization: Bearer <the JWT>, and the server checks the token (get_current_user) before the route runs; zooming into the JWT from step 2, it has three parts joined by dots: the header {"alg":"HS256","typ":"JWT"}, the payload {"sub":"ani","exp":...}, and the signature, 32 bytes of HMAC-SHA256 over header.payload made with SECRET_KEY; anyone can read the header and payload, only someone with SECRET_KEY can make a signature that matches](../diagrams/doc07_oauth2_vs_jwt.png)

**1. Which code is OAuth2, and which is JWT.**

| Piece of code | File ([section 3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)) | OAuth2 or JWT? | Its job |
|---|---|---|---|
| `@router.post("/token")` | `app/routers/auth.py` | OAuth2 | the token URL: step 1 arrives here |
| `OAuth2PasswordRequestForm` | `app/routers/auth.py` | OAuth2 | reads the `username` and `password` form fields, as the OAuth2 standard says |
| `Token(access_token=..., token_type="bearer")` | `app/routers/auth.py` | OAuth2 | the reply shape from step 2 |
| `OAuth2PasswordBearer(tokenUrl="/token")` | `app/dependencies.py` | OAuth2 | step 3: reads `Authorization: Bearer ...`, and tells Swagger where the token URL is |
| `create_access_token` → `jwt.encode(...)` | `app/security.py` | JWT | makes the token: header, payload, signature |
| `decode_access_token` → `jwt.decode(...)` | `app/security.py` | JWT | checks the signature and the expiry, and reads the payload |
| `get_current_user` | `app/dependencies.py` | both | takes the token OAuth2 delivered, checks it as a JWT, and finds the user |

What each part does:

- **The OAuth2 rows** are all about *moving* things: where the password goes, what comes back, which header carries the token.
- **The JWT rows** are all about the token *itself*: building it and checking it.
- **`get_current_user`** is where the two meet: it receives the token from OAuth2's `oauth2_scheme`, then hands it to the JWT code to check.

**2. Seeing both sides in one run.** This script asks the app what it tells the world about logging in (the OAuth2 part of its OpenAPI spec), logs in, and then opens the token it got back (the JWT part):

```python
# oauth2_vs_jwt.py
import base64
import json

from fastapi.testclient import TestClient

from app.main import app


def b64url_json(part):
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


with TestClient(app) as client:
    print("=== the OAuth2 side: what the app tells the world about how to log in ===")
    print(app.openapi()["components"]["securitySchemes"])

    print("=== the OAuth2 side: POST /token with form fields, the reply has OAuth2's two fields ===")
    r = client.post("/token", data={"username": "ani", "password": "correcthorsebattery"})
    reply = r.json()
    print(r.status_code, "keys in the reply:", list(reply), "| token_type:", reply["token_type"])

    print("=== the JWT side: what is inside access_token ===")
    header, payload, signature = reply["access_token"].split(".")
    print("parts      :", 3, "(header.payload.signature)")
    print("header     :", b64url_json(header))
    print("payload    :", b64url_json(payload))
    print("signature  :", signature)
```

What each part does:

- `app.openapi()["components"]["securitySchemes"]` — the part of the app's OpenAPI spec (the description Swagger reads) that says how to log in. `OAuth2PasswordBearer` put it there.
- `client.post("/token", data={...})` — OAuth2 step 1: `data=` sends form fields, not JSON.
- `list(reply)` — OAuth2 step 2's reply has exactly two fields.
- `reply["access_token"].split(".")` and `b64url_json(...)` — opens the access token as a JWT: splits it at the dots and decodes the first two parts.

Real output:

```
=== the OAuth2 side: what the app tells the world about how to log in ===
{'OAuth2PasswordBearer': {'type': 'oauth2', 'flows': {'password': {'scopes': {}, 'tokenUrl': '/token'}}}}
=== the OAuth2 side: POST /token with form fields, the reply has OAuth2's two fields ===
200 keys in the reply: ['access_token', 'token_type'] | token_type: bearer
=== the JWT side: what is inside access_token ===
parts      : 3 (header.payload.signature)
header     : {'alg': 'HS256', 'typ': 'JWT'}
payload    : {'sub': 'ani', 'exp': 1796837744}
signature  : qyUBE82T7wfwU8Ffb5JhTQk-6vziFOiaaI2E18TvWFg
```

The first two blocks are pure OAuth2: a `password` flow whose token URL is `/token`, and a reply with `access_token` and `token_type: bearer`. The last block is pure JWT: the access token is three parts, the header says it was signed with `HS256`, and the payload says it's for `ani` and when it expires.

### Connecting back

- **The entry procedure** (OAuth2) is piece 1's OAuth2 rows: the ticket counter is `/token`, the wristband is handed back in `Token`, and it's shown at each door in the `Authorization` header.
- **The wristband** (JWT) is piece 1's JWT rows and piece 2's last block: printed facts in the payload, and a hologram (the signature) that [section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature) shows how to check.
- Sections [3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)–[6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels) now go through each piece: where the code lives ([section 3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)), the `/token` route ([section 4](#4-what-token-is--and-token-vs-token)), the JWT's three parts ([section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature)), and the `Authorization` header ([section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels)).

---

## 3. Where everything lives: the files and folders of the login app

### Simple version

Doc 07 adds login to the same app from doc 06. It adds **two new files** and changes **three existing ones**:

- **New: `app/security.py`** — the password and token tools: hash a password, check a password, make a JWT, check a JWT. Yes, it's a separate file of its own, directly inside `app/`.
- **New: `app/routers/auth.py`** — a new router file with two routes: `POST /register` (create a user) and `POST /token` (log in).
- **Changed: `app/models.py`** — gets a second table class, `User`, next to `Account`.
- **Changed: `app/dependencies.py`** — gets `oauth2_scheme` and `get_current_user`.
- **Changed: `app/main.py`** — plugs in the new `auth` router.
- **Changed: `app/routers/accounts.py`** — `create_account` now needs a logged-in user.

### Real-life example

It's like adding a security desk to an office building. You build one new room for the security team (`security.py`: the people who make and check badges), you open one new counter at the entrance (`auth.py`: where you sign up and get your badge), you add a visitor register next to the existing records (`User` in `models.py`), and you put a badge reader on some doors (`get_current_user` on `create_account`). The rest of the building doesn't move.

### Real-world use case

Real FastAPI projects almost always split it the same way: a `security.py` (or `core/security.py`) with the hashing and token functions, an `auth` router with the login routes, and the "who is the current user" dependency in the dependencies file. When you join a new project, these are the three places to look to understand its login.

### Technical deep dive — proven for real

**1. The folder after doc 07.** Listed for real with `find app -name "*.py" | sort` on the demo copy of the app used for every run in this doc:

```
app/__init__.py
app/dependencies.py
app/domain/__init__.py
app/domain/account.py
app/main.py
app/models.py
app/repositories/__init__.py
app/repositories/base.py
app/repositories/in_memory.py
app/repositories/sqlalchemy_repo.py
app/routers/__init__.py
app/routers/accounts.py
app/routers/auth.py
app/security.py
app/services/__init__.py
app/services/account_service.py
```

The same thing as a tree, with what's new in doc 07 (the demo copy leaves out doc 04's `routers/transfers.py` and doc 05's `alembic/`, which doc 07 doesn't change):

```
fast_api/
    alembic.ini, alembic/           <- doc 05, unchanged (a real project adds a migration for the users table)
    app/
        __init__.py
        main.py                      <- changed: plugs in the auth router
        models.py                    <- changed: new User table next to Account
        dependencies.py              <- changed: oauth2_scheme + get_current_user
        security.py                  <- NEW: hash/verify passwords, create/decode tokens
        domain/
            __init__.py
            account.py               <- doc 06, unchanged
        repositories/
            __init__.py
            base.py                  <- doc 06, unchanged
            sqlalchemy_repo.py       <- doc 06, unchanged
            in_memory.py             <- doc 06, unchanged
        services/
            __init__.py
            account_service.py       <- doc 06, unchanged
        routers/
            __init__.py
            accounts.py              <- changed: create_account needs a logged-in user
            auth.py                  <- NEW: POST /register and POST /token
            transfers.py             <- doc 04, unchanged (still uses verify_api_key)
```

**2. Every new or changed file, in full, with line numbers.** The traces in sections [4](#4-what-token-is--and-token-vs-token) and [6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels) point at these line numbers.

*`app/security.py`* (new):

```
 1  import datetime
 2
 3  import bcrypt
 4  import jwt
 5
 6  SECRET_KEY = "demo-secret-key-do-not-use-in-production"
 7  ALGORITHM = "HS256"
 8  ACCESS_TOKEN_EXPIRE_MINUTES = 30
 9
10
11  def hash_password(plain_password: str) -> str:
12      '''
13      turns a password into a bcrypt hash, a one-way scramble with a random salt
14      '''
15      hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
16      return hashed.decode("utf-8")
17
18
19  def verify_password(plain_password: str, hashed_password: str) -> bool:
20      '''
21      hashes the typed password the same way and compares
22      '''
23      return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
24
25
26  def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None) -> str:
27      '''
28      builds a jwt: header + payload (data plus an expiry) + signature
29      '''
30      to_encode = data.copy()
31      expire = datetime.datetime.now(datetime.timezone.utc) + (
32          expires_delta or datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
33      )
34      to_encode["exp"] = expire
35      return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
36
37
38  def decode_access_token(token: str) -> dict:
39      '''
40      checks the signature and the expiry, then gives back the payload
41      raises a pyjwt error if either check fails
42      '''
43      return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
```

What each part does:

- Lines 1–4 — `datetime` for the expiry time, `bcrypt` for passwords, `jwt` (the PyJWT package) for tokens.
- Lines 6–8 — the signing key, the signing method, and the default lifetime of a token ([section 8](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is) explains each).
- Lines 11–16 `hash_password` and lines 19–23 `verify_password` — [section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption) explains both.
- Lines 26–35 `create_access_token` — builds a JWT ([section 8](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is)).
- Lines 38–43 `decode_access_token` — the helper `get_current_user` calls. `jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])` re-computes the signature with `SECRET_KEY` and compares it with the token's own, checks that `exp` hasn't passed, and gives back the payload as a dict (for example `{'sub': 'ani', 'exp': 1796837745}`). If either check fails, PyJWT raises its own error (`InvalidSignatureError`, `ExpiredSignatureError`, ...), which is what `get_current_user`'s `except` clauses catch.

*`app/routers/auth.py`* (new):

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from fastapi.security import OAuth2PasswordRequestForm
 3  from pydantic import BaseModel
 4  from sqlalchemy import select
 5  from sqlalchemy.ext.asyncio import AsyncSession
 6
 7  from app.dependencies import get_db
 8  from app.models import User
 9  from app.security import create_access_token, hash_password, verify_password
10
11  router = APIRouter(tags=["auth"])
12
13
14  class RegisterIn(BaseModel):
15      username: str
16      password: str
17
18
19  class Token(BaseModel):
20      access_token: str
21      token_type: str = "bearer"
22
23
24  @router.post("/register", status_code=201)
25  async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
26      existing = await db.execute(select(User).where(User.username == body.username))
27      if existing.scalar_one_or_none() is not None:
28          raise HTTPException(status_code=400, detail="Username already taken")
29
30      user = User(username=body.username, hashed_password=hash_password(body.password))
31      db.add(user)
32      await db.commit()
33      await db.refresh(user)
34      return {"id": user.id, "username": user.username}
35
36
37  @router.post("/token", response_model=Token)
38  async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
39      result = await db.execute(select(User).where(User.username == form_data.username))
40      user = result.scalar_one_or_none()
41
42      if user is None or not verify_password(form_data.password, user.hashed_password):
43          # Deliberately the same error for "no such user" and "wrong
44          # password" - telling an attacker which one it was is a free hint
45          # about which usernames are real.
46          raise HTTPException(status_code=401, detail="Incorrect username or password")
47
48      access_token = create_access_token(data={"sub": user.username})
49      return Token(access_token=access_token)
```

What each part does:

- Lines 1–2 — FastAPI's tools, including `OAuth2PasswordRequestForm` (reads OAuth2's form fields).
- Lines 3–5 — `BaseModel` for the two Pydantic models, `select` and `AsyncSession` for the database (the same as doc 04).
- Lines 7–9 — this app's own pieces: `get_db` (the session), `User` (the table), and three functions from the new `security.py`.
- Line 11 — `router = APIRouter(tags=["auth"])`, with no `prefix`, so the paths are exactly `/register` and `/token`.
- Lines 14–16 `RegisterIn` — the JSON body for `/register`.
- Lines 19–21 `Token` — the reply shape for `/token`: `access_token`, plus `token_type` which is always `"bearer"`.
- Lines 24–34 `register` — [section 7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption). Lines 37–49 `login` — [section 4](#4-what-token-is--and-token-vs-token) goes through it line by line.

*`app/models.py`* (changed: lines 17–22 are new):

```
 1  from sqlalchemy import Float, String
 2  from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
 3
 4
 5  class Base(DeclarativeBase):
 6      pass
 7
 8
 9  class Account(Base):
10      __tablename__ = "accounts"
11
12      id: Mapped[int] = mapped_column(primary_key=True)
13      holder: Mapped[str] = mapped_column(String(50))
14      balance: Mapped[float] = mapped_column(Float)
15
16
17  class User(Base):
18      __tablename__ = "users"
19
20      id: Mapped[int] = mapped_column(primary_key=True)
21      username: Mapped[str] = mapped_column(String(50), unique=True)
22      hashed_password: Mapped[str] = mapped_column(String(100))
```

What each part does:

- Line 17 `class User(Base)` — a second table class, next to `Account`, using the same `Base`.
- Line 21 `unique=True` — the database refuses two users with the same username.
- Line 22 — stores the bcrypt hash, never the password.

*`app/dependencies.py`* (changed: lines 3–6, 9, 12 and 43–71 are new):

```
 1  from collections.abc import AsyncGenerator
 2
 3  import jwt
 4  from fastapi import Depends, HTTPException, Query
 5  from fastapi.security import OAuth2PasswordBearer
 6  from sqlalchemy import select
 7  from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
 8
 9  from app.models import User
10  from app.repositories.base import AccountRepository
11  from app.repositories.sqlalchemy_repo import SqlAlchemyAccountRepository
12  from app.security import decode_access_token
13  from app.services.account_service import AccountService
14
15  DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost/fastapi_layers"
16
17  engine = create_async_engine(DATABASE_URL)
18  SessionLocal = async_sessionmaker(engine, expire_on_commit=False)
19
20
21  class Pagination:
22      def __init__(self, skip: int = 0, limit: int = Query(default=10, le=100)):
23          self.skip = skip
24          self.limit = limit
25
26
27  async def get_db() -> AsyncGenerator[AsyncSession, None]:
28      async with SessionLocal() as session:
29          yield session
30
31
32  def get_account_repository(db: AsyncSession = Depends(get_db)) -> AccountRepository:
33      '''
34      the one place that picks the real database
35      '''
36      return SqlAlchemyAccountRepository(db)
37
38
39  def get_account_service(repo: AccountRepository = Depends(get_account_repository)) -> AccountService:
40      return AccountService(repo)
41
42
43  oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")
44
45
46  async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
47      credentials_error = HTTPException(
48          status_code=401,
49          detail="Could not validate credentials",
50          headers={"WWW-Authenticate": "Bearer"},
51      )
52      try:
53          payload = decode_access_token(token)
54      except jwt.ExpiredSignatureError:
55          raise HTTPException(
56              status_code=401,
57              detail="Token has expired",
58              headers={"WWW-Authenticate": "Bearer"},
59          )
60      except jwt.InvalidTokenError:
61          raise credentials_error
62
63      username = payload.get("sub")
64      if username is None:
65          raise credentials_error
66
67      result = await db.execute(select(User).where(User.username == username))
68      user = result.scalar_one_or_none()
69      if user is None:
70          raise credentials_error
71      return user
```

What each part does:

- Lines 3, 5, 6, 9, 12 — new imports for `get_current_user`: `jwt` (for its error types), `OAuth2PasswordBearer`, `select`, `User`, and `decode_access_token` from `security.py`.
- Line 43 `oauth2_scheme` — reads the `Authorization` header ([section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels)).
- Lines 46–71 `get_current_user` — turns a token into a `User`, or stops the request with a `401` ([section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) explains every branch; [section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels) traces it).

*`app/main.py`* (changed: lines 3 and 6):

```
 1  from fastapi import FastAPI
 2
 3  from app.routers import accounts, auth
 4
 5  app = FastAPI()
 6  app.include_router(auth.router)
 7  app.include_router(accounts.router)
```

What each part does:

- Line 3 — imports the new `auth` router file next to `accounts`.
- Line 6 — `app.include_router(auth.router)` plugs in `/register` and `/token`.

*`app/routers/accounts.py`* (changed: lines 4–5 and 41–51):

```
 1  from fastapi import APIRouter, Depends, HTTPException
 2  from pydantic import BaseModel, ConfigDict, Field
 3
 4  from app.dependencies import Pagination, get_account_service, get_current_user
 5  from app.models import User
 6  from app.services.account_service import AccountService
 7
 8  router = APIRouter(prefix="/accounts", tags=["accounts"])
 9
10
11  class AccountIn(BaseModel):
12      holder: str = Field(min_length=2, max_length=50)
13      balance: float = Field(ge=0)
14
15
16  class WithdrawIn(BaseModel):
17      amount: float
18
19
20  class AccountOut(BaseModel):
21      model_config = ConfigDict(from_attributes=True)
22
23      id: int
24      holder: str
25      balance: float
26
27
28  @router.get("", response_model=list[AccountOut])
29  async def list_accounts(pagination: Pagination = Depends(), service: AccountService = Depends(get_account_service)):
30      return await service.list_accounts(pagination.skip, pagination.limit)
31
32
33  @router.get("/{account_id}", response_model=AccountOut)
34  async def get_account(account_id: int, service: AccountService = Depends(get_account_service)):
35      account = await service.get_account(account_id)
36      if account is None:
37          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
38      return account
39
40
41  @router.post("", status_code=201, response_model=AccountOut)
42  async def create_account(
43      account_in: AccountIn,
44      service: AccountService = Depends(get_account_service),
45      current_user: User = Depends(get_current_user),
46  ):
47      '''
48      only a logged-in user can create an account
49      get_current_user runs first and stops the request with a 401 if the token is bad
50      '''
51      return await service.create_account(account_in.holder, account_in.balance)
52
53
54  @router.post("/{account_id}/withdraw", response_model=AccountOut)
55  async def withdraw(account_id: int, body: WithdrawIn, service: AccountService = Depends(get_account_service)):
56      '''
57      http only: read the body, call the service, turn its answer into http
58      '''
59      try:
60          account = await service.withdraw(account_id, body.amount)
61      except ValueError as exc:
62          raise HTTPException(status_code=400, detail=str(exc))
63      if account is None:
64          raise HTTPException(status_code=404, detail=f"Account {account_id} not found")
65      return account
```

What each part does:

- Line 4 — also imports `get_current_user` from `dependencies.py`. Line 5 — imports `User`, used as the type of `current_user`.
- Line 45 `current_user: User = Depends(get_current_user)` — the badge reader on this one door: FastAPI runs `get_current_user` before line 51, and a bad or missing token stops the request there.

### Connecting back

- **The new room** is `security.py`; **the new counter** is `auth.py`; **the visitor register** is `User` in `models.py`; **the badge reader** is line 45 of `accounts.py`.
- `security.py` is the file [section 9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) called "a small helper in `app/security.py`" — its full code is in piece 2 above.

---

## 4. What `/token` is — and `Token` vs `/token`

### Simple version

- **`/token` is a route** — an address, exactly like `/accounts`. In code it's the function `login`, in `app/routers/auth.py`, with `@router.post("/token")` above it. A client sends `POST /token` with a username and password, and gets a token back. It's called `/token` because OAuth2 calls this address the **token URL**: the place you go to get a token. Any path would work; `/token` is the usual name.
- **`Token` (capital T) is not a route.** It's a Pydantic model class — a description of the JSON that `/token` sends back: `{"access_token": "...", "token_type": "bearer"}`. The route uses it as `response_model=Token`.
- **So:** `/token` is *where* you go; `Token` is the *shape of what you get back*. The similar name is just because one returns the other — like `/accounts` returning an `AccountOut`.

**What `login` does, in plain steps:**

1. Read `username` and `password` from the form fields.
2. Look up that username in the `users` table.
3. If there's no such user, or the password is wrong, stop with `401 "Incorrect username or password"`.
4. Otherwise, make a JWT that says "this is `ani`, valid for 30 minutes".
5. Send it back as `{"access_token": "<the JWT>", "token_type": "bearer"}`.

### Real-life example

At the concert from [section 2](#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect), `/token` is **the ticket counter at Gate 1** — a place. `Token` is **the printed form of what the counter hands you**: "wristband: ..., type: standard". You go *to* the counter; you get *a* wristband.

### Real-world use case

Every OAuth2 login has a token URL; in OpenAPI it's written down as `tokenUrl`, which is how Swagger's "Authorize" button knows where to send your username and password. In apps you'll see it as `/token`, `/auth/token`, `/oauth/token` or `/login` — always a route, always answering with an access token.

### Technical deep dive — proven for real

**1. `/token` really is a route.** This script lists every route the app has, and the file and line of the function behind each one:

```python
# list_routes.py
import inspect

from app.main import app
from app.routers import accounts, auth

'''
lists every route the app has, and the file and line of the function behind it
'''
for module in (auth, accounts):
    for route in module.router.routes:
        func = route.endpoint
        where = inspect.getsourcefile(func).split("app07/")[-1]
        line = inspect.getsourcelines(func)[1]
        print(f"{sorted(route.methods)[0]:6} {route.path:32} -> {func.__name__}()  in {where}:{line}")

print()
print("paths in the app's OpenAPI spec:", list(app.openapi()["paths"]))
```

What each part does:

- `module.router.routes` — every route registered on that file's `router`.
- `route.endpoint` — the Python function that runs for that route.
- `inspect.getsourcefile(...)`, `inspect.getsourcelines(...)[1]` — the file and line where that function is written.
- `app.openapi()["paths"]` — the paths the app advertises in its OpenAPI spec.

Real output:

```
POST   /register                        -> register()  in app/routers/auth.py:24
POST   /token                           -> login()  in app/routers/auth.py:37
GET    /accounts                        -> list_accounts()  in app/routers/accounts.py:28
GET    /accounts/{account_id}           -> get_account()  in app/routers/accounts.py:33
POST   /accounts                        -> create_account()  in app/routers/accounts.py:41
POST   /accounts/{account_id}/withdraw  -> withdraw()  in app/routers/accounts.py:54

paths in the app's OpenAPI spec: ['/register', '/token', '/accounts', '/accounts/{account_id}', '/accounts/{account_id}/withdraw']
```

`POST /token` sits in the same list as `POST /accounts`: a route whose function is `login()` in `app/routers/auth.py`. (The line shown is where `@router.post("/token", ...)` is written; `def login` is on the next line.)

**2. `login`, line by line, with the real values.** The same tracing script as [doc 06 section 10](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_4.md#10-three-routes-followed-line-by-line-easy-intermediate-advanced), sending `POST /token` with the form fields `username=ani` and `password=correcthorsebattery`:

```
  0. CLIENT sends POST /token with form fields {'username': 'ani', 'password': 'correcthorsebattery'}
  1. CALL   get_db()   [app/dependencies.py:27]
  2.     line 28  async with SessionLocal() as session:
  3.     line 29  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   login(form_data=OAuth2PasswordRequestForm(username='ani', password='correcthorsebattery'), db=<AsyncSession object>)   [app/routers/auth.py:37]
  6.     line 39  result = await db.execute(select(User).where(User.username == form_data.username))
  7.       SQL -> PostgreSQL: BEGIN (implicit)
  8.       SQL -> PostgreSQL: SELECT users.id, users.username, users.hashed_password  FROM users  WHERE users.username = $1::VARCHAR
  9.       SQL values: [generated in 0.00055s] ('ani',)
 10.     line 40  user = result.scalar_one_or_none()
 11.     line 42  if user is None or not verify_password(form_data.password, user.hashed_password):
 12.     CALL   verify_password(plain_password='correcthorsebattery', hashed_password='$2b$12$R3qs.xeVrgAIrHEc2pwTo.vL1qcval5J8DpHsjn3hv4cSme4.RitK')   [app/security.py:19]
 13.         line 23  return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
 14.     RETURN verify_password -> True
 15.     line 48  access_token = create_access_token(data={"sub": user.username})
 16.     CALL   create_access_token(data={'sub': 'ani'}, expires_delta=None)   [app/security.py:26]
 17.         line 30  to_encode = data.copy()
 18.         line 31  expire = datetime.datetime.now(datetime.timezone.utc) + (
 19.         line 32  expires_delta or datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
 20.         line 31  expire = datetime.datetime.now(datetime.timezone.utc) + (
 21.         line 34  to_encode["exp"] = expire
 22.         line 35  return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
 23.     RETURN create_access_token -> 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A'
 24.     line 49  return Token(access_token=access_token)
 25. RETURN login -> Token(access_token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A', token_type='bearer')
 26. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 27.     line 28  async with SessionLocal() as session:
 28.       SQL -> PostgreSQL: ROLLBACK
 29. RETURN get_db -> None
  => CLIENT receives 200 {'access_token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A', 'token_type': 'bearer'}
```

Reading it (line numbers are `auth.py`'s and `security.py`'s from [section 3](#3-where-everything-lives-the-files-and-folders-of-the-login-app)):

- **Before step 1 (FastAPI's own work):** FastAPI matches `POST /token` to `login`, and because of `form_data: OAuth2PasswordRequestForm = Depends()`, reads the form fields into an `OAuth2PasswordRequestForm` object.
- **Steps 1–4** — `get_db()` opens a session, as in every route.
- **Step 5** — `login` starts with `form_data=OAuth2PasswordRequestForm(username='ani', password='correcthorsebattery')` and the session.
- **Steps 6–10** — line 39 looks the user up: `SELECT ... FROM users WHERE users.username = $1` with `('ani',)`; line 40 gets that one `User` (or `None`).
- **Steps 11–14** — line 42 calls `verify_password('correcthorsebattery', '$2b$12$...')`; `bcrypt.checkpw` (security.py line 23) hashes the typed password with the stored salt and compares: `True`.
- **Steps 15–23** — line 48 calls `create_access_token(data={'sub': 'ani'})`: copy the dict (line 30), work out "now + 30 minutes" (lines 31–33), add it as `exp` (line 34), and `jwt.encode` (line 35) returns the JWT string `'eyJhbGci...'`.
- **Steps 24–25** — line 49 wraps it: `Token(access_token='eyJ...', token_type='bearer')`. That's the `Token` model being *used*: the route returns one.
- **Steps 26–29** — `get_db` closes the session (`ROLLBACK`: nothing was changed).
- **After step 29 (FastAPI's own work):** `response_model=Token` turns the `Token` object into the JSON the client receives.

### Connecting back

- **The ticket counter** is the `login()` function at `POST /token` (piece 1); **the wristband's printed form** is the `Token` model filled in at step 24 (piece 2).
- Steps 15–23 are where OAuth2 hands over to JWT ([section 2](#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect)): the route is OAuth2's token URL, but the token it makes is a JWT. [Section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature) opens that JWT.

---

*Continued in part 2, `07 fastapi oauth2 and jwt authentication_2.md`: what's inside a JWT ([section 5](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#5-inside-a-jwt-header-payload-and-signature)), the `Authorization` header ([section 6](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#6-the-authorization-header-how-the-token-travels)), and the original sections on passwords, logging in and protecting a route (sections [7](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#7-storing-a-password-safely-hashing-not-encryption)–[9](07%20fastapi%20oauth2%20and%20jwt%20authentication_2.md#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token)).*
