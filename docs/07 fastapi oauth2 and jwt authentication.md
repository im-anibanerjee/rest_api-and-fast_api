# 07 — OAuth2 & JWT Authentication (FastAPI)

This is doc 7. Doc 03 introduced `verify_api_key` — a single shared secret checked via an `X-API-Key` header, good enough for a machine-to-machine call where there's no concept of "a user," just "is this caller allowed at all." This doc is about something different: real per-user login, where the API needs to know *which* user is calling, not just whether the caller knows a shared secret. That's OAuth2's "password" flow plus a JWT (JSON Web Token) — register a user, let them log in with a username and password, hand them back a signed token, and require that token on protected routes afterward.

Everything below was run for real against the same Postgres database docs 04–06 built up, including a genuine registration, a genuine login producing a genuine signed token, a token actually inspected (header and payload decoded), and — deliberately — a token allowed to actually expire and actually get rejected, rather than described.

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

## 2. Storing a password safely: hashing, not encryption

### Simple version

A password is never stored as the literal text the user typed — it's stored as the output of a one-way hash function. "One-way" means there's no function that turns the hash back into the password; the only thing you can do with a hash is run the *same* hash function on a guess and see if the two hashes match.

### Real-life example

It's like a paper shredder with a very specific property: given the shredded confetti, you can't reconstruct the original page, but if someone hands you a *new* page, you can shred it the same way and compare the confetti piles. If they match, it was almost certainly the same original page.

### Real-world use case

If this app's database were ever stolen, hashed passwords mean the attacker doesn't get anyone's actual password — just hashes that are (with bcrypt specifically) computationally expensive to reverse by guessing, one guess at a time.

### Technical deep dive — proven for real

```python
# app/security.py
import bcrypt


def hash_password(plain_password: str) -> str:
    """bcrypt works on bytes and returns bytes; we decode to store a plain
    string in the database column. The salt is embedded in the hash itself,
    so verify_password below needs nothing extra to check a password later."""
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
```

What each part does:

- `plain_password.encode("utf-8")` — bcrypt works on bytes, not Python strings, so the password text is turned into bytes first.
- `bcrypt.gensalt()` — makes a fresh random salt every time it's called. Checked for real: hashing the same password twice gives two different hashes.
- `bcrypt.hashpw(...)` — produces the hash, as bytes. Checked for real: the result is 60 bytes long and starts with `$2b$12$` — the bcrypt version (`2b`) and the cost factor (`12`, how deliberately slow each hash is), with the salt stored right after that, inside the same string.
- `hashed.decode("utf-8")` — turns those bytes back into a plain string, so it fits in the database's string column.
- `bcrypt.checkpw(plain, hashed)` — reads the salt back out of the stored hash, hashes the password the user just typed with that same salt, and compares the two. It returns `True` or `False` (checked for real with the right password and a wrong one). That's why `verify_password` needs nothing besides these two values.

Used in a new `User` model and `/register` route:

```python
# app/models.py (new addition)
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(100))
```

```python
# app/routers/auth.py
@router.post("/register", status_code=201)
async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.username == body.username))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(username=body.username, hashed_password=hash_password(body.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {"id": user.id, "username": user.username}
```

What each part does:

- `username: Mapped[str] = mapped_column(String(50), unique=True)` — `unique=True` makes the database itself refuse two users with the same username.
- `hashed_password: Mapped[str] = mapped_column(String(100))` — stores the bcrypt hash, never the password itself. A 60-character hash fits comfortably in 100.
- `select(User).where(User.username == body.username)` — looks for an existing user with that username first.
- `existing.scalar_one_or_none()` — gives back that one `User`, or `None` if there isn't one. If it isn't `None`, the username is taken, and the route stops with a 400.
- `User(username=..., hashed_password=hash_password(body.password))` — the plain password is hashed right here, before it ever reaches the model, so the real password is never stored anywhere.
- `db.add(user)` / `await db.commit()` / `await db.refresh(user)` — the same three steps as doc 04's `create_account`.
- `return {"id": user.id, "username": user.username}` — a hand-built dict with only the two safe fields.

Note the response only ever returns `id` and `username` — never `hashed_password`, even though it's a real column on the model. Nothing forces that; it's simply that the handler builds its own plain dict instead of returning the ORM object with a `response_model` that happens to include the hash.

Real output, including the duplicate-username rejection:

```
REGISTER 201 {'id': 1, 'username': 'ani'}
DUPLICATE REGISTER 400 {'detail': 'Username already taken'}
```

**Why not `passlib`?** A lot of older FastAPI tutorials reach for `passlib[bcrypt]` instead of calling `bcrypt` directly. `passlib` itself hasn't had a release in years and its bcrypt backend has had real compatibility breaks against newer versions of the `bcrypt` package (it probes for an internal `__about__.__version__` attribute that modern `bcrypt` releases removed, which prints a harmless-looking warning or can error depending on the exact versions involved). Calling `bcrypt.hashpw`/`bcrypt.checkpw` directly, as above, sidesteps that entirely — it's two functions, and this app doesn't need anything else `passlib` would have provided.

### Connecting back

This is the first time this app has stored anything that counts as a real secret. Every other model so far (`Account`) stored plain business data; `hashed_password` is the first column where "never log this, never return this in a response" genuinely matters.

---

## 3. Logging in: OAuth2's password flow, and what a JWT actually is

### Simple version

`/token` takes a username and password (sent as actual HTML form fields, not JSON — more on why below) and, if they're correct, returns a signed token. The client then sends that token on every later request instead of the password, in an `Authorization: Bearer <token>` header.

### Real-life example

It's like checking into a hotel: you show ID once at the front desk (username + password), and get a room key card (the token) that works for the rest of your stay without you re-showing ID at every door. The key card itself doesn't contain your identity in a way a stranger could read and reuse meaningfully without the hotel's own systems — and importantly, it expires.

### Real-world use case

A JWT (JSON Web Token) is a specific, very common shape for that "key card." It's not encrypted — anyone can decode and read its contents — but it's *signed*, so the server can tell if it's been tampered with. It carries a payload (here, just `{"sub": "ani", "exp": ...}` — `sub` is the OAuth2/JWT standard claim name for "subject," i.e., who this token is about) and an expiry.

### Technical deep dive — proven for real

```python
# app/security.py
import datetime
import jwt

SECRET_KEY = "demo-secret-key-do-not-use-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data: dict, expires_delta: datetime.timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.timezone.utc) + (
        expires_delta or datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode["exp"] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
```

What each part does:

- `SECRET_KEY` — the key used to sign every token. Anyone who has it can create valid tokens, which is why its own value says "do not use in production" (doc 10 moves it out of the code and into settings).
- `ALGORITHM = "HS256"` — the signing method: HMAC with SHA-256, a signature made with one shared secret key.
- `ACCESS_TOKEN_EXPIRE_MINUTES = 30` — how long a token stays valid when the caller doesn't ask for anything else.
- `to_encode = data.copy()` — works on a copy so the caller's own dict isn't changed. Checked for real: after the call, the original `{"sub": "ani"}` is untouched.
- `expire = datetime.datetime.now(datetime.timezone.utc) + (expires_delta or ...)` — the expiry time: now, in UTC, plus either the caller's own `expires_delta` (section 4 passes 1 second to prove expiry) or the 30-minute default.
- `to_encode["exp"] = expire` — `exp` is the standard JWT name for the expiry time. PyJWT turns the `datetime` into a plain Unix timestamp number when it encodes (checked: it decodes back as an `int`), and rejects the token once that time has passed.
- `jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)` — builds the three-part token and signs it. It returns a plain string.

```python
# app/routers/auth.py
@router.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(form_data.password, user.hashed_password):
        # Deliberately the same error for "no such user" and "wrong
        # password" - telling an attacker which one it was is a free hint
        # about which usernames are real.
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    access_token = create_access_token(data={"sub": user.username})
    return Token(access_token=access_token)
```

What each part does:

- `form_data: OAuth2PasswordRequestForm = Depends()` — reads `username` and `password` from form fields, not JSON (why is explained just below). Checked for real: sending the same two values as a JSON body instead gets a `422`.
- `select(User).where(User.username == form_data.username)` and `scalar_one_or_none()` — finds the user, or `None`.
- `if user is None or not verify_password(...)` — one check for both failures: no such user, or wrong password. Both get the same `401` message on purpose, as the comment in the code explains.
- `create_access_token(data={"sub": user.username})` — `sub` ("subject") is the standard JWT name for who the token is about. Here it's the username, which `get_current_user` reads back later.
- `return Token(access_token=access_token)` — sends the token back in the `Token` response model's shape.

Why `OAuth2PasswordRequestForm` instead of a normal Pydantic JSON body: the OAuth2 "password" grant is a published standard, and the standard specifies the token endpoint receives `application/x-www-form-urlencoded` fields literally named `username` and `password` — FastAPI's `OAuth2PasswordRequestForm` parses exactly that shape. It's not a FastAPI preference; it's what makes `/token` interoperable with any standard OAuth2 client (including the "Authorize" button Swagger UI itself generates once `OAuth2PasswordBearer` is in play, in section 4 below).

Real output — wrong password and a nonexistent user both get the same generic error, then a correct login actually succeeds and produces a real token:

```
LOGIN wrong password      401 {'detail': 'Incorrect username or password'}
LOGIN nonexistent user    401 {'detail': 'Incorrect username or password'}
LOGIN correct             200 {'access_token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTU5NTk1ODh9.X7VRUqFvr3VDJd9s2eqI39Xf8UoUD-Kbk_st5oSIPMA', 'token_type': 'bearer'}
```

Before decoding it, look at the shape of that real token string itself: it's three chunks of text separated by two dots (`.`) — `eyJhbGci...` then `eyJzdWIi...` then `X7VRUqFv...`. That's not incidental formatting; a JWT is always exactly these three dot-separated segments, in this fixed order: **header**.**payload**.**signature**. The first two segments are each independently base64url-encoded JSON (plain text, just encoded so it's safe to put in a URL/header — not encrypted, decodable by anyone with no key at all); the third segment is the actual cryptographic signature, and it is *not* JSON — splitting this real token's own third segment apart and trying to decode it the same way the other two decode confirms that directly:

```
header segment (36 chars) decodes to:    {"alg":"HS256","typ":"JWT"}
payload segment (40 chars) decodes to:   {"sub":"ani","exp":1795959588}
signature segment (43 chars) decodes to: raw bytes, not valid JSON/text at all
```

![This app's own real JWT split into its three dot-separated segments: the blue HEADER box decoding to {"alg":"HS256","typ":"JWT"}, the green PAYLOAD box decoding to {"sub":"ani","exp":1795959588}, and the purple SIGNATURE box whose bytes are not JSON and are not meant to be read directly — with the token = base64url(header) + "." + base64url(payload) + "." + signature formula underneath, and the note that this is signed, not encrypted: anyone can read the header/payload, only the server holding SECRET_KEY can produce or verify a valid signature](../diagrams/doc07_jwt_structure.png)

That's the actual answer to "what three parts make up a JWT, and which is protected from tampering": the header names the signing algorithm, the payload carries the actual claims (`sub`, `exp`), and the signature is what `create_access_token`'s call to `jwt.encode(..., SECRET_KEY, algorithm=ALGORITHM)` computed over the header+payload using `SECRET_KEY` — change one character of the header or payload and the signature no longer matches what the server recomputes on decode, which is exactly the tamper-detection practice question 5 below asks you to prove for yourself. Decoding that real token's header and payload — without even checking its signature, just to show it's genuinely plain, readable JSON underneath, base64-encoded, not encrypted:

```python
import jwt as pyjwt

print(pyjwt.get_unverified_header(token))
print(pyjwt.decode(token, options={"verify_signature": False}))
```

```
HEADER  {'alg': 'HS256', 'typ': 'JWT'}
PAYLOAD {'sub': 'ani', 'exp': 1795959588}
```

`exp` is a Unix timestamp — decoding it confirms it really is "30 minutes from when the token was issued," matching `ACCESS_TOKEN_EXPIRE_MINUTES` above.

### Connecting back

`Token` here is a Pydantic response model, exactly like `AccountOut` from doc 04/06 — same mechanism, just a different shape of data going out.

---

## 4. Protecting a route: `get_current_user`, and what happens to a bad token

### Simple version

A protected route declares a dependency that decodes the token from the `Authorization` header, looks up the real user behind it, and raises a 401 if anything about that process fails — no token, garbage token, tampered token, or expired token, all before the route's own code ever runs.

### Real-life example

It's a bouncer checking a key card at an inner door, separate from the front desk that issued it. The bouncer doesn't re-verify your identity from scratch — they trust the card's signature, the same way this dependency trusts the JWT's cryptographic signature instead of hitting the database to re-check a password.

### Real-world use case

This is the same nested-dependency pattern as `get_account_or_404` from doc 03/06 — a dependency that itself depends on something else (here, `oauth2_scheme`, which pulls the raw token string out of the `Authorization: Bearer ...` header) and raises its own HTTP error before the route body runs.

### Technical deep dive — tested for real, every failure mode

```python
# app/dependencies.py
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> User:
    credentials_error = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise credentials_error

    username = payload.get("sub")
    if username is None:
        raise credentials_error

    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_error
    return user
```

What each part does:

- `oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")` — does two jobs. Used as a dependency, it pulls the token out of the `Authorization: Bearer <token>` header and hands it over as a plain string. And `tokenUrl="/token"` tells Swagger UI where to log in for its "Authorize" button (checked: it appears in the app's OpenAPI spec as an OAuth2 password flow pointing at `/token`).
- `token: str = Depends(oauth2_scheme)` — if the header is missing, `oauth2_scheme` itself answers `401 {"detail": "Not authenticated"}` and this function never runs (checked for real).
- `credentials_error = HTTPException(...)` — one ready-made 401, reused for every "something's wrong with this token" case below.
- `payload = decode_access_token(token)` — a small helper in `app/security.py` (its code isn't shown in this doc) that checks the token's signature and expiry with the same `SECRET_KEY` and `ALGORITHM`, and gives back the payload. When the check fails, PyJWT's own error comes out of it, which is why the two `except` clauses name PyJWT's exception types.
- `except jwt.ExpiredSignatureError:` — a token whose `exp` has passed gets its own message, `"Token has expired"`.
- `except jwt.InvalidTokenError:` — any other bad token (garbage, a tampered signature) gets the generic `credentials_error`. The order of these two clauses matters, explained below the expiry test.
- `payload.get("sub")` — the username that `/token` put in. No `sub` means this isn't a token this app issued, so `credentials_error`.
- The final `select(User)...` — makes sure that user still exists. If not, `credentials_error`; if so, the `User` is returned, and the route receives it as `current_user`.

Wired onto account creation:

```python
# app/routers/accounts.py
@router.post("", status_code=201, response_model=AccountOut)
async def create_account(
    account_in: AccountIn,
    service: AccountService = Depends(get_account_service),
    current_user: User = Depends(get_current_user),
):
    # current_user isn't used for anything here except proving the request
    # carried a valid token - FastAPI runs get_current_user and raises its
    # own 401 before this function body ever executes if the token is
    # missing, invalid, or expired.
    return await service.create_account(account_in.holder, account_in.balance)
```

Four real scenarios, each actually sent:

```
CREATE no token             401 {'detail': 'Not authenticated'}
CREATE garbage token        401 {'detail': 'Could not validate credentials'}
CREATE valid token          201 {'id': 2, 'holder': 'Secure Sam', 'balance': 200.0}
```

`"Not authenticated"` (no token at all) comes from `OAuth2PasswordBearer` itself, before `get_current_user`'s own body even runs — it's what FastAPI's security scheme raises when the `Authorization` header is simply missing. `"Could not validate credentials"` (a garbage/tampered token) is `get_current_user`'s own generic 401, from the `jwt.InvalidTokenError` branch.

One more piece worth naming since it's easy to walk past: every 401 above is sent back with `headers={"WWW-Authenticate": "Bearer"}` attached. This isn't this app's own invention — `WWW-Authenticate` is a standard HTTP response header (predates JWTs and OAuth2 entirely) whose whole job is to tell the client *how* it's expected to authenticate on a retry, not just that it failed. `Bearer` here is literally the name of the scheme this API expects (the same word from `Authorization: Bearer <token>`) — a generic HTTP client or browser reading a 401 with this header knows to prompt for or attach a bearer token specifically, rather than, say, a Basic-auth username/password popup, which is what `WWW-Authenticate: Basic` would signal instead. FastAPI's own `OAuth2PasswordBearer` attaches this automatically on its own "no token at all" rejection; `get_current_user`'s hand-written exceptions add it explicitly on the ones it raises itself, so every 401 from this route — no matter which check failed — carries the same standard hint back to the client.

And the expiry case, proven by actually letting a real token expire rather than asserting it would:

```python
short_lived = create_access_token(data={"sub": "ani"}, expires_delta=datetime.timedelta(seconds=1))
time.sleep(2)
# ... then use short_lived as the Authorization header
```

```
CREATE with expired token      401 {'detail': 'Token has expired'}
CREATE with still-valid token  201 {'id': 3, 'holder': 'Still Valid Val', 'balance': 50.0}
```

The distinct `"Token has expired"` message (versus the generic `"Could not validate credentials"` for every other kind of bad token) comes specifically from catching `jwt.ExpiredSignatureError` *before* the broader `jwt.InvalidTokenError` — `ExpiredSignatureError` is actually a subclass of `InvalidTokenError` in PyJWT, so the order of the `except` clauses matters: if the expired-specific `except` were written after the general one, it would never be reached, and every expired token would just say "Could not validate credentials" like any other invalid one.

### Connecting back

This is the exact dependency-with-a-dependency shape from doc 03 section 7 and doc 06 section 3 (`get_account_repository(db = Depends(get_db))`), just with `oauth2_scheme` in place of `get_db` as the thing being depended on.

---

## Interview questions

1. Why is a password hashed instead of encrypted before being stored?
2. What does bcrypt's salt actually protect against, that a plain unsalted hash wouldn't?
3. Why does `OAuth2PasswordRequestForm` read `username`/`password` as form fields instead of a JSON body, when literally every other endpoint in this app takes JSON?
4. What three parts make up a JWT, and which of them is actually protected from tampering?
5. Why can anyone decode a JWT's payload and read it, even though they can't forge a valid one?
6. In `get_current_user`, why does the `except jwt.ExpiredSignatureError` clause have to come before `except jwt.InvalidTokenError`, given their class relationship?
7. Why does `/register` never return `hashed_password` in its response, even though it's a real column on the `User` model being created?
8. What's the actual difference between how `transfers.router`'s `verify_api_key` and `accounts.router`'s `create_account` route decide whether to allow a request?
9. What does the `WWW-Authenticate: Bearer` header on a 401 response actually communicate to a client, and why is it included?
10. If the `SECRET_KEY` used to sign tokens were ever leaked, what would an attacker actually be able to do with it?

## Practice questions

1. **Add a `/me` route** that returns the current logged-in user's `id` and `username`, protected by `get_current_user`, and prove it works with a valid token and correctly rejects a request with none.
2. **Protect `PATCH /accounts/{id}/balance`** the same way `create_account` is protected, and verify both the success case (valid token) and the rejection case (no token) with real requests.
3. **Reproduce the expired-token proof yourself with a different expiry window** (say, 2 seconds instead of 1), and capture the real timing and real response showing the rejection.
4. **Add a route-level dependency instead of a per-route one.** Move `Depends(get_current_user)` off individual routes and onto the whole `accounts.router` the way `transfers.router` already does with `verify_api_key` (`APIRouter(..., dependencies=[Depends(get_current_user)])`), and confirm every route under `/accounts` now requires a token, including `GET`.
5. **Prove a tampered signature is rejected distinctly from a malformed token.** Take a real valid token, flip one character inside its signature segment (the part after the second `.`), and send it — confirm you get the same `"Could not validate credentials"` response as the garbage-token case, and explain in writing why PyJWT can tell the difference between "wrong signature" and "not a JWT-shaped string at all," even though both end up in the same `except` clause here.

### How to run the practice code and test

Same two app-running options as every doc before this one (`TestClient`, or a real `uvicorn` server — see doc 04's "How to run" section for both). To exercise this doc's new routes against a live server with `curl`:

```
curl -X POST http://localhost:8000/register -H "Content-Type: application/json" \
  -d '{"username": "ani", "password": "correcthorsebattery"}'

curl -X POST http://localhost:8000/token \
  -d "username=ani&password=correcthorsebattery"
# -> {"access_token": "...", "token_type": "bearer"}

curl -X POST http://localhost:8000/accounts -H "Content-Type: application/json" \
  -H "Authorization: Bearer <paste the access_token here>" \
  -d '{"holder": "Secure Sam", "balance": 200}'
```

Swagger UI's `/docs` page also grows a real "Authorize" button once `OAuth2PasswordBearer` is used anywhere in the app — paste a username/password there and it calls `/token` for you, then attaches the resulting bearer token to every subsequent request made from the docs page.

## How the output in this doc was actually captured

Every response shown above — the registration, the duplicate-username rejection, both failed logins, the successful login and its real signed token, the decoded header/payload of that real token, all three authorization outcomes on `create_account` (no token, garbage token, valid token), and the expired-token rejection — was produced by actually running this app's `TestClient` against the real PostgreSQL database from docs 04–06, with a real `users` row and real `accounts` rows left behind afterward. The expired-token case specifically issued a token with a genuine 1-second expiry and genuinely waited past it with `time.sleep(2)` before sending it, rather than asserting what `jwt.decode` "would" raise.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 08 (middleware, exception handlers & background tasks) without waiting.*
