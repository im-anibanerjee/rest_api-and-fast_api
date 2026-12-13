# 07 — OAuth2 & JWT Authentication, part 2 of 2: inside a JWT, the Authorization header, passwords, login, and protected routes (FastAPI)

This is part 2 of doc 07. **Part 1**, `07 fastapi oauth2 and jwt authentication_1.md`, covers why an API key isn't enough, what OAuth2 and JWT are, where the login code lives, and what the `/token` route is (sections [1](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#1-why-a-shared-api-key-isnt-enough-here)–[4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token)). This part picks up at [section 5](#5-inside-a-jwt-header-payload-and-signature) — the section numbers carry on from part 1 — and ends with the interview and practice questions for the whole of doc 07.

Everything below was run for real against the same Postgres database docs 04–06 built up, including a genuine registration, a genuine login producing a genuine signed token, a token actually inspected (header and payload decoded), and — deliberately — a token allowed to actually expire and actually get rejected, rather than described.

---

## 5. Inside a JWT: header, payload and signature

### Simple version

A JWT is one long string with two dots in it, so it has three parts:

- **Header** — a tiny JSON saying how the token was signed: `{"alg":"HS256","typ":"JWT"}`.
- **Payload** — the facts the token carries: `{"sub":"ani","exp":1796837630}`. `sub` ("subject") is who the token is about; `exp` is when it expires, as a number of seconds since 1 January 1970.
- **Signature** — a seal that proves the first two parts were made by this server and haven't been changed.

The header and payload are **not secret**. They are only *encoded* (written in base64url, a way of writing data using letters, digits, `-` and `_`, so it's safe inside a URL or a header) — anyone can turn them back into JSON. Never put a password in a payload.

**What the signature is:** the server takes the text `header.payload`, mixes it with its own secret password, `SECRET_KEY`, using a one-way maths function called HMAC-SHA256, and gets 32 bytes. Those 32 bytes, written in base64url, are the signature. To check a token, the server does exactly the same calculation again and compares. Change even one letter of the payload, and the calculation gives a completely different answer, so the signatures don't match. And without `SECRET_KEY`, nobody else can produce the right answer. That's how the server can trust a token without looking anything up.

### Real-life example

A sealed letter from a bank with a wax seal made by the bank's unique signet ring:

- **The header** is the note on the envelope: "sealed with the bank's ring".
- **The payload** is the letter itself: anyone who opens it can read it — it's not in code.
- **The signature** is the wax seal. Only the bank has the ring (`SECRET_KEY`). If someone changes the letter, they'd have to make a new seal, and without the ring they can't make one that matches.

### Real-world use case

Because the signature can be checked with just the key, any server that has `SECRET_KEY` can check a token on its own — no shared session table, no database lookup for the token. That's why JWTs are popular when an app runs on many servers. The flip side, important in interviews: if `SECRET_KEY` leaks, anyone can make valid tokens for any user, and a token can't be "taken back" before its `exp` unless the server keeps an extra blocklist.

### Technical deep dive — proven for real

**1. Making the signature by hand, and trying to cheat it.** This script takes a real token from `create_access_token`, splits it into its three parts, computes the signature itself with Python's built-in `hmac` and `hashlib`, and then tries three ways of faking a token:

```python
# signature_demo.py
import base64
import hashlib
import hmac
import json

import jwt

from app.security import ALGORITHM, SECRET_KEY, create_access_token


def b64url_decode(part: str) -> bytes:
    '''
    base64url, with the missing "=" padding put back
    '''
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def sign(header_b64: str, payload_b64: str, key: str) -> str:
    '''
    hs256 by hand: hmac with sha-256 over "header.payload", using the key
    '''
    message = f"{header_b64}.{payload_b64}".encode()
    return b64url_encode(hmac.new(key.encode(), message, hashlib.sha256).digest())


token = create_access_token({"sub": "ani"})
header_b64, payload_b64, signature_b64 = token.split(".")

print("=== 1. the three parts of a real token ===")
print("header    :", header_b64, "->", b64url_decode(header_b64).decode())
print("payload   :", payload_b64, "->", b64url_decode(payload_b64).decode())
print("signature :", signature_b64, "->", len(b64url_decode(signature_b64)), "raw bytes")

print("=== 2. making the signature ourselves, with the same key ===")
mine = sign(header_b64, payload_b64, SECRET_KEY)
print("signature we computed :", mine)
print("same as PyJWT's?      :", mine == signature_b64)

print("=== 3. someone edits the payload: sub 'ani' -> 'admin', keeps the old signature ===")
forged_payload = json.loads(b64url_decode(payload_b64))
forged_payload["sub"] = "admin"
forged_payload_b64 = b64url_encode(json.dumps(forged_payload, separators=(",", ":")).encode())
forged = f"{header_b64}.{forged_payload_b64}.{signature_b64}"
try:
    jwt.decode(forged, SECRET_KEY, algorithms=[ALGORITHM])
except jwt.InvalidTokenError as exc:
    print("server says:", type(exc).__name__, "-", exc)

print("=== 4. they also re-sign it, but they don't know SECRET_KEY, so they guess one ===")
guessed = f"{header_b64}.{forged_payload_b64}.{sign(header_b64, forged_payload_b64, 'my-guess')}"
try:
    jwt.decode(guessed, SECRET_KEY, algorithms=[ALGORITHM])
except jwt.InvalidTokenError as exc:
    print("server says:", type(exc).__name__, "-", exc)

print("=== 5. only with the real SECRET_KEY would it pass (why the key must stay secret) ===")
with_real_key = f"{header_b64}.{forged_payload_b64}.{sign(header_b64, forged_payload_b64, SECRET_KEY)}"
print("server says:", jwt.decode(with_real_key, SECRET_KEY, algorithms=[ALGORITHM]))
```

What each part does:

- `b64url_decode` / `b64url_encode` — base64url, the encoding JWTs use. JWTs drop the `=` padding at the end, so decoding puts it back.
- `sign(header_b64, payload_b64, key)` — HS256 written out by hand: `hmac.new(key, "header.payload", hashlib.sha256).digest()` gives 32 bytes, encoded as base64url. This is what `jwt.encode` does internally.
- `token.split(".")` — the three parts.
- Step 2 — our own signature, compared with PyJWT's.
- Step 3 — changes `sub` from `ani` to `admin` in the payload but keeps the old signature.
- Step 4 — changes the payload and re-signs it with a guessed key.
- Step 5 — changes the payload and re-signs it with the real `SECRET_KEY`.

Real output:

```
=== 1. the three parts of a real token ===
header    : eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9 -> {"alg":"HS256","typ":"JWT"}
payload   : eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDZ9 -> {"sub":"ani","exp":1796837746}
signature : rhuvJfVMheZib3Poq0TjM3qxpk8C4hkWG13G9dv1ofU -> 32 raw bytes
=== 2. making the signature ourselves, with the same key ===
signature we computed : rhuvJfVMheZib3Poq0TjM3qxpk8C4hkWG13G9dv1ofU
same as PyJWT's?      : True
=== 3. someone edits the payload: sub 'ani' -> 'admin', keeps the old signature ===
server says: InvalidSignatureError - Signature verification failed
=== 4. they also re-sign it, but they don't know SECRET_KEY, so they guess one ===
server says: InvalidSignatureError - Signature verification failed
=== 5. only with the real SECRET_KEY would it pass (why the key must stay secret) ===
server says: {'sub': 'admin', 'exp': 1796837746}
```

What it shows:

- **Step 1** — the header and payload are plain JSON once decoded; the signature is 32 raw bytes (that's the size of a SHA-256 result), not text.
- **Step 2** — our hand-made signature is exactly PyJWT's: the signature really is "HMAC-SHA256 of `header.payload` with `SECRET_KEY`", nothing more.
- **Step 3** — editing the payload breaks the match: `InvalidSignatureError`. This is what `get_current_user` turns into `401 "Could not validate credentials"`.
- **Step 4** — re-signing with the wrong key also fails.
- **Step 5** — with the real key, a forged `admin` token passes. The whole system's safety is `SECRET_KEY` staying secret; that's why doc 10 moves it out of the code.

### Connecting back

- **The envelope note, the letter and the wax seal** are the header, the payload and the signature in step 1.
- **Only the bank has the ring**: steps 3 and 4 failed, and step 5 passed only because it had `SECRET_KEY`.
- [Section 8](#8-logging-in-oauth2s-password-flow-and-what-a-jwt-actually-is) shows `create_access_token` making these tokens, and [section 9](#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) shows `get_current_user` catching steps 3 and 4 as `401`s.

---

## 6. The `Authorization` header: how the token travels

### Simple version

**What a header is:** every HTTP request has three parts — a first line (`POST /accounts HTTP/1.1`), a list of **headers**, and then the **body** (the JSON data). Headers are short `Name: value` lines that describe the request: `Content-Type: application/json` says the body is JSON, `Host:` says which server it's for, and so on. They aren't part of the data; they're like the details written on the outside of a parcel.

**The `Authorization` header** is the standard header for "here is my proof of who I am". With OAuth2 it looks like this:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

- `Authorization` — the header's name.
- `Bearer` — the kind of proof: "a bearer token" (whoever *bears*, i.e. carries, this token is let in, like cash or a cinema ticket).
- `eyJ...` — the token from `/token`.

The client (your frontend, `curl`, Swagger) adds this header to every request after logging in. On the server, `oauth2_scheme` (`OAuth2PasswordBearer`) reads this header, checks it starts with `Bearer `, and hands the route only the token part. If the header is missing or doesn't start with `Bearer `, it answers `401 "Not authenticated"` before your code runs.

### Real-life example

A courier parcel: the body is what's inside the box; the headers are the label on the outside — address, weight, "fragile". The `Authorization` header is the "proof of identity" sticker on the label. The receiving desk reads the label, not the box, to decide whether to accept it.

### Real-world use case

Every token-protected API you'll call at work — your own services, GitHub's API, cloud APIs — expects the token in `Authorization: Bearer <token>`. When something returns `401`, the first debugging step is to look at the raw request (`curl -v`, or the browser's Network tab) and check that this header is really there and really starts with `Bearer `.

### Technical deep dive — proven for real

![What a request with a token really looks like: the request line POST /accounts HTTP/1.1, then the headers Host, Content-Type: application/json, Authorization: Bearer eyJhbGciOi...Wg0 (highlighted: header name Authorization, scheme Bearer meaning I'm carrying a token, then the token itself), Content-Length, then a blank line where the headers end, then the JSON body {"holder": "Secure Sam", "balance": 200}; OAuth2PasswordBearer (oauth2_scheme) reads this one header, checks it starts with "Bearer ", and hands the route only the part after it](../diagrams/doc07_http_request_anatomy.png)

**1. The whole login flow against a real server, showing the real headers.** The app was started with `uvicorn app.main:app --port 8008`, and this script was run. `curl -v` prints every header it sends (lines starting with `>`) and receives (lines starting with `<`):

```bash
# run_login_flow.sh
show() {
  # keeps only what was sent (>) and received (<), plus the body
  tr -d '\r' | grep -E '^[<>] .|^[{\[]' | grep -v '^{ \['
}

echo '=== 1. register a user (JSON body)'
curl -s -X POST localhost:8008/register -H 'Content-Type: application/json' \
  -d '{"username": "ani", "password": "correcthorsebattery"}'; echo

echo '=== 2. log in: POST /token with form fields (> = sent, < = received)'
curl -s -v -X POST localhost:8008/token -d 'username=ani&password=correcthorsebattery' 2>&1 | show; echo
TOKEN=$(curl -s -X POST localhost:8008/token -d 'username=ani&password=correcthorsebattery' | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

echo '=== 3. create an account with NO Authorization header'
curl -s -v -X POST localhost:8008/accounts -H 'Content-Type: application/json' \
  -d '{"holder": "Secure Sam", "balance": 200}' 2>&1 | show; echo

echo '=== 4. the same request WITH the token in the Authorization header'
curl -s -v -X POST localhost:8008/accounts -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"holder": "Secure Sam", "balance": 200}' 2>&1 | show; echo
```

What each part does:

- `show()` — keeps only the sent (`>`) and received (`<`) headers and the body from `curl -v`'s output.
- Step 1 — registers `ani` with a JSON body.
- Step 2 — logs in with `-d 'username=...&password=...'`, which `curl` sends as form fields; then logs in again to keep the token in the shell variable `TOKEN`.
- Step 3 — creates an account without any `Authorization` header.
- Step 4 — the same request with `-H "Authorization: Bearer $TOKEN"`.

Real output:

```
=== 1. register a user (JSON body)
{"id":1,"username":"ani"}
=== 2. log in: POST /token with form fields (> = sent, < = received)
> POST /token HTTP/1.1
> Host: localhost:8008
> User-Agent: curl/8.5.0
> Accept: */*
> Content-Length: 41
> Content-Type: application/x-www-form-urlencoded
< HTTP/1.1 200 OK
< date: Wed, 09 Dec 2026 17:05:41 GMT
< server: uvicorn
< content-length: 162
< content-type: application/json
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDJ9.d_NEOC5jbgSHkXh3sFYyAVVnZ7YrRyMgUqO9Mm-hnQo","token_type":"bearer"}

=== 3. create an account with NO Authorization header
> POST /accounts HTTP/1.1
> Host: localhost:8008
> User-Agent: curl/8.5.0
> Accept: */*
> Content-Type: application/json
> Content-Length: 40
< HTTP/1.1 401 Unauthorized
< date: Wed, 09 Dec 2026 17:05:41 GMT
< server: uvicorn
< www-authenticate: Bearer
< content-length: 30
< content-type: application/json
{"detail":"Not authenticated"}

=== 4. the same request WITH the token in the Authorization header
> POST /accounts HTTP/1.1
> Host: localhost:8008
> User-Agent: curl/8.5.0
> Accept: */*
> Content-Type: application/json
> Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDJ9.d_NEOC5jbgSHkXh3sFYyAVVnZ7YrRyMgUqO9Mm-hnQo
> Content-Length: 40
< HTTP/1.1 201 Created
< date: Wed, 09 Dec 2026 17:05:41 GMT
< server: uvicorn
< content-length: 46
< content-type: application/json
{"id":3,"holder":"Secure Sam","balance":200.0}
```

What it shows:

- **Step 2** — `curl` sent `Content-Type: application/x-www-form-urlencoded` (form fields, as OAuth2 requires), and the reply is the `Token` JSON.
- **Step 3** — no `Authorization` line in what was sent, so `401 {"detail":"Not authenticated"}`, with `www-authenticate: Bearer` in the reply ("send me a Bearer token").
- **Step 4** — the only difference is the `> Authorization: Bearer eyJ...` line, and the answer is `201 Created`.
- Both logins in step 2 produced the same token, because they ran in the same second: same payload (same `sub`, same `exp`), same key, so the same signature. HS256 has no randomness in it.

**2. What `oauth2_scheme` takes out of the header.** A tiny separate app with one route that shows every header it received, and what `oauth2_scheme` handed it:

```python
# headers_demo.py
from fastapi import Depends, FastAPI, Request
from fastapi.security import OAuth2PasswordBearer
from fastapi.testclient import TestClient

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")
app = FastAPI()


@app.get("/show-headers")
def show_headers(request: Request, token: str = Depends(oauth2_scheme)):
    '''
    shows every header that arrived, and what oauth2_scheme took out of them
    '''
    return {"headers_received": dict(request.headers), "what_oauth2_scheme_gave_the_route": token}


with TestClient(app) as client:
    print("=== 1. with an Authorization header ===")
    r = client.get("/show-headers", headers={"Authorization": "Bearer abc.def.ghi"})
    for name, value in r.json()["headers_received"].items():
        print(f"   {name}: {value}")
    print("   oauth2_scheme gave the route:", repr(r.json()["what_oauth2_scheme_gave_the_route"]))

    print("=== 2. the word Bearer is missing ===")
    r = client.get("/show-headers", headers={"Authorization": "abc.def.ghi"})
    print("  ", r.status_code, r.json(), "| www-authenticate:", r.headers.get("www-authenticate"))

    print("=== 3. no Authorization header at all ===")
    r = client.get("/show-headers")
    print("  ", r.status_code, r.json(), "| www-authenticate:", r.headers.get("www-authenticate"))
```

What each part does:

- `request: Request` — gives the route the raw request, so it can read `request.headers`.
- `token: str = Depends(oauth2_scheme)` — the same dependency `get_current_user` uses.
- Request 1 sends `Authorization: Bearer abc.def.ghi`; request 2 forgets the word `Bearer`; request 3 sends no `Authorization` header at all.

Real output:

```
=== 1. with an Authorization header ===
   host: testserver
   accept: */*
   accept-encoding: gzip, deflate
   connection: keep-alive
   user-agent: testclient
   authorization: Bearer abc.def.ghi
   oauth2_scheme gave the route: 'abc.def.ghi'
=== 2. the word Bearer is missing ===
   401 {'detail': 'Not authenticated'} | www-authenticate: Bearer
=== 3. no Authorization header at all ===
   401 {'detail': 'Not authenticated'} | www-authenticate: Bearer
```

What it shows:

- The server received the header as `authorization: Bearer abc.def.ghi` — header names are case-insensitive, and the server shows them in lowercase.
- The route got only `'abc.def.ghi'`: `oauth2_scheme` cut off `Bearer `.
- Without the word `Bearer`, or without the header, `oauth2_scheme` itself answered `401 Not authenticated`, and the route never ran.

**3. A protected request, line by line.** The tracing script from [section 4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token), sending `POST /accounts` with `Authorization: Bearer <the token from section 4>`:

```
  0. CLIENT sends POST /accounts with JSON {'holder': 'Secure Sam', 'balance': 200} and header Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A
  1. CALL   get_db()   [app/dependencies.py:27]
  2.     line 28  async with SessionLocal() as session:
  3.     line 29  yield session
  4. YIELD  get_db -> <AsyncSession object>   (FastAPI keeps it open until the response is sent)
  5. CALL   get_account_repository(db=<AsyncSession object>)   [app/dependencies.py:32]
  6.     line 36  return SqlAlchemyAccountRepository(db)
  7.     CALL   SqlAlchemyAccountRepository.__init__(session=<AsyncSession object>)   [app/repositories/sqlalchemy_repo.py:15]
  8.         line 16  self._session = session
  9.     RETURN SqlAlchemyAccountRepository.__init__ -> None
 10. RETURN get_account_repository -> <SqlAlchemyAccountRepository object>
 11. CALL   get_account_service(repo=<SqlAlchemyAccountRepository object>)   [app/dependencies.py:39]
 12.     line 40  return AccountService(repo)
 13.     CALL   AccountService.__init__(repo=<SqlAlchemyAccountRepository object>)   [app/services/account_service.py:11]
 14.         line 12  self._repo = repo
 15.     RETURN AccountService.__init__ -> None
 16. RETURN get_account_service -> <AccountService object>
 17. CALL   get_current_user(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A', db=<AsyncSession object>)   [app/dependencies.py:46]
 18.     line 47  credentials_error = HTTPException(
 19.     line 48  status_code=401,
 20.     line 49  detail="Could not validate credentials",
 21.     line 50  headers={"WWW-Authenticate": "Bearer"},
 22.     line 47  credentials_error = HTTPException(
 23.     line 52  try:
 24.     line 53  payload = decode_access_token(token)
 25.     CALL   decode_access_token(token='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbmkiLCJleHAiOjE3OTY4Mzc3NDV9.1IjcUDtwftk9N9ILK05c8WyW_hIQZOUbQxAruQBxT0A')   [app/security.py:38]
 26.         line 43  return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
 27.     RETURN decode_access_token -> {'sub': 'ani', 'exp': 1796837745}
 28.     line 63  username = payload.get("sub")
 29.     line 64  if username is None:
 30.     line 67  result = await db.execute(select(User).where(User.username == username))
 31.       SQL -> PostgreSQL: BEGIN (implicit)
 32.       SQL -> PostgreSQL: SELECT users.id, users.username, users.hashed_password  FROM users  WHERE users.username = $1::VARCHAR
 33.       SQL values: [generated in 0.00039s] ('ani',)
 34.     line 68  user = result.scalar_one_or_none()
 35.     line 69  if user is None:
 36.     line 71  return user
 37. RETURN get_current_user -> User row(id=1, username='ani', hashed_password='$2b$12$R3qs.'...)
 38. CALL   create_account(account_in=AccountIn(holder='Secure Sam', balance=200.0), service=<AccountService object>, current_user=User row(id=1, username='ani', hashed_password='$2b$12$R3qs.'...))   [app/routers/accounts.py:41]
 39.     line 51  return await service.create_account(account_in.holder, account_in.balance)
 40.     CALL   AccountService.create_account(holder='Secure Sam', balance=200.0)   [app/services/account_service.py:20]
 41.         line 21  if balance < 0:
 42.         line 23  return await self._repo.add(holder, balance)
 43.         CALL   SqlAlchemyAccountRepository.add(holder='Secure Sam', balance=200.0)   [app/repositories/sqlalchemy_repo.py:32]
 44.             line 33  row = AccountModel(holder=holder, balance=balance)
 45.             line 34  self._session.add(row)
 46.             line 35  await self._session.commit()
 47.               SQL -> PostgreSQL: INSERT INTO accounts (holder, balance) VALUES ($1::VARCHAR, $2::FLOAT) RETURNING accounts.id
 48.               SQL values: [generated in 0.00029s] ('Secure Sam', 200.0)
 49.               SQL -> PostgreSQL: COMMIT
 50.             line 36  await self._session.refresh(row)
 51.               SQL -> PostgreSQL: BEGIN (implicit)
 52.               SQL -> PostgreSQL: SELECT accounts.id, accounts.holder, accounts.balance  FROM accounts  WHERE accounts.id = $1::INTEGER
 53.               SQL values: [generated in 0.00019s] (4,)
 54.             line 37  return self._to_domain(row)
 55.             CALL   SqlAlchemyAccountRepository._to_domain(row=AccountModel row(id=4, holder='Secure Sam', balance=200.0))   [app/repositories/sqlalchemy_repo.py:18]
 56.                 line 22  return Account(id=row.id, holder=row.holder, balance=row.balance)
 57.             RETURN SqlAlchemyAccountRepository._to_domain -> Account(id=4, holder='Secure Sam', balance=200.0)
 58.         RETURN SqlAlchemyAccountRepository.add -> Account(id=4, holder='Secure Sam', balance=200.0)
 59.     RETURN AccountService.create_account -> Account(id=4, holder='Secure Sam', balance=200.0)
 60. RETURN create_account -> Account(id=4, holder='Secure Sam', balance=200.0)
 61. RESUME get_db   (the route is done, FastAPI finishes the dependency)
 62.     line 28  async with SessionLocal() as session:
 63.       SQL -> PostgreSQL: ROLLBACK
 64. RETURN get_db -> None
  => CLIENT receives 201 {'id': 4, 'holder': 'Secure Sam', 'balance': 200.0}
```

Reading it (line numbers from [section 3](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#3-where-everything-lives-the-files-and-folders-of-the-login-app)):

- **Before step 1 (FastAPI's own work):** `create_account` needs three things — `account_in` (from the JSON body), `service` and `current_user`. FastAPI also runs `oauth2_scheme` here: it reads the `Authorization` header and produces the token string. `oauth2_scheme` is FastAPI's own code, so it isn't in the trace; its result shows up at step 17.
- **Steps 1–16** — the session, repository and service chain from doc 06.
- **Step 17** — `get_current_user` starts with `token='eyJ...'` (what `oauth2_scheme` took from the header) and `db=` the **same** session from step 4: FastAPI runs `get_db` once per request and shares the result with every dependency that asks for it.
- **Steps 18–27** — lines 47–53 prepare the error and call `decode_access_token`; `jwt.decode` checks the signature and the expiry and returns `{'sub': 'ani', 'exp': ...}`.
- **Steps 28–37** — line 63 reads `sub`, line 67 looks `ani` up in `users`, line 71 returns the `User` row.
- **Step 38** — only now does the route run, with `current_user=User row(id=1, username='ani', ...)`.
- **Steps 39–60** — the doc 06 path: service → repository → `INSERT INTO accounts ...` → `COMMIT` → `Account(id=4, ...)`.
- **Steps 61–64** — the session closes. The client gets `201`.

### Connecting back

- **The label on the parcel** is the `>` header lines in piece 1; the `Authorization` sticker is the one line that turned step 3's `401` into step 4's `201`.
- **The receiving desk** is `oauth2_scheme` (piece 2): it reads only the label and passes the token in; `get_current_user` then checks it as a JWT ([section 5](#5-inside-a-jwt-header-payload-and-signature)) and finds the user (piece 3, steps 17–37).
- This is OAuth2's step 3 from [section 2](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect), seen on the wire.

---

## 7. Storing a password safely: hashing, not encryption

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
from sqlalchemy import Float, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# ... Base and Account from doc 04, unchanged ...


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(100))
```

```python
# app/routers/auth.py (a new file; all of it, with line numbers, is in section 3)
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models import User
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(tags=["auth"])


class RegisterIn(BaseModel):
    username: str
    password: str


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

- The two `import` lines in `models.py` — already there since doc 04; `User` uses the same `Base`, `Mapped`, `mapped_column` and `String` as `Account`.
- The `import` lines in `auth.py` — FastAPI's tools, Pydantic's `BaseModel`, SQLAlchemy's `select` and `AsyncSession`, and this app's own `get_db`, `User` and the three functions from `app/security.py`. [Section 3](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#3-where-everything-lives-the-files-and-folders-of-the-login-app) explains each one.
- `class RegisterIn(BaseModel)` — the JSON body `/register` expects: a `username` and a `password`.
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

## 8. Logging in: OAuth2's password flow, and what a JWT actually is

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
- `expire = datetime.datetime.now(datetime.timezone.utc) + (expires_delta or ...)` — the expiry time: now, in UTC, plus either the caller's own `expires_delta` ([section 9](#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) passes 1 second to prove expiry) or the 30-minute default.
- `to_encode["exp"] = expire` — `exp` is the standard JWT name for the expiry time. PyJWT turns the `datetime` into a plain Unix timestamp number when it encodes (checked: it decodes back as an `int`), and rejects the token once that time has passed.
- `jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)` — builds the three-part token and signs it. It returns a plain string.

```python
# app/routers/auth.py (the same file as /register above)
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models import User
from app.security import create_access_token, hash_password, verify_password


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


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

- The `import` lines — the same ones as the top of `auth.py` above; `OAuth2PasswordRequestForm` comes from `fastapi.security`, and `create_access_token` and `verify_password` from `app/security.py`.
- `class Token(BaseModel)` — the shape of the reply: the token in `access_token`, and `token_type`, which is always `"bearer"`. It's a model, not a route; [section 4](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#4-what-token-is--and-token-vs-token) explains `Token` vs `/token`.
- `form_data: OAuth2PasswordRequestForm = Depends()` — reads `username` and `password` from form fields, not JSON (why is explained just below). Checked for real: sending the same two values as a JSON body instead gets a `422`.
- `select(User).where(User.username == form_data.username)` and `scalar_one_or_none()` — finds the user, or `None`.
- `if user is None or not verify_password(...)` — one check for both failures: no such user, or wrong password. Both get the same `401` message on purpose, as the comment in the code explains.
- `create_access_token(data={"sub": user.username})` — `sub` ("subject") is the standard JWT name for who the token is about. Here it's the username, which `get_current_user` reads back later.
- `return Token(access_token=access_token)` — sends the token back in the `Token` response model's shape.

Why `OAuth2PasswordRequestForm` instead of a normal Pydantic JSON body: the OAuth2 "password" grant is a published standard, and the standard specifies the token endpoint receives `application/x-www-form-urlencoded` fields literally named `username` and `password` — FastAPI's `OAuth2PasswordRequestForm` parses exactly that shape. It's not a FastAPI preference; it's what makes `/token` interoperable with any standard OAuth2 client (including the "Authorize" button Swagger UI itself generates once `OAuth2PasswordBearer` is in play, in [section 9](#9-protecting-a-route-get_current_user-and-what-happens-to-a-bad-token) below).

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

## 9. Protecting a route: `get_current_user`, and what happens to a bad token

### Simple version

A protected route declares a dependency that decodes the token from the `Authorization` header, looks up the real user behind it, and raises a 401 if anything about that process fails — no token, garbage token, tampered token, or expired token, all before the route's own code ever runs.

### Real-life example

It's a bouncer checking a key card at an inner door, separate from the front desk that issued it. The bouncer doesn't re-verify your identity from scratch — they trust the card's signature, the same way this dependency trusts the JWT's cryptographic signature instead of hitting the database to re-check a password.

### Real-world use case

This is the same nested-dependency pattern as `get_account_or_404` from doc 03/06 — a dependency that itself depends on something else (here, `oauth2_scheme`, which pulls the raw token string out of the `Authorization: Bearer ...` header) and raises its own HTTP error before the route body runs.

### Technical deep dive — tested for real, every failure mode

```python
# app/dependencies.py (the new parts; the whole file, with line numbers, is in section 3)
import jwt
from fastapi import Depends, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.security import decode_access_token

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

- The `import` lines — `jwt` for PyJWT's error types, `OAuth2PasswordBearer` for reading the header, `select` and `AsyncSession` for the user lookup, `User` for the table, and `decode_access_token` from `app/security.py`.
- `oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")` — does two jobs. Used as a dependency, it pulls the token out of the `Authorization: Bearer <token>` header and hands it over as a plain string. And `tokenUrl="/token"` tells Swagger UI where to log in for its "Authorize" button (checked: it appears in the app's OpenAPI spec as an OAuth2 password flow pointing at `/token`).
- `token: str = Depends(oauth2_scheme)` — if the header is missing, `oauth2_scheme` itself answers `401 {"detail": "Not authenticated"}` and this function never runs (checked for real).
- `credentials_error = HTTPException(...)` — one ready-made 401, reused for every "something's wrong with this token" case below.
- `payload = decode_access_token(token)` — a small helper in `app/security.py` (its full code is in [section 3](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#3-where-everything-lives-the-files-and-folders-of-the-login-app)) that checks the token's signature and expiry with the same `SECRET_KEY` and `ALGORITHM`, and gives back the payload. When the check fails, PyJWT's own error comes out of it, which is why the two `except` clauses name PyJWT's exception types.
- `except jwt.ExpiredSignatureError:` — a token whose `exp` has passed gets its own message, `"Token has expired"`.
- `except jwt.InvalidTokenError:` — any other bad token (garbage, a tampered signature) gets the generic `credentials_error`. The order of these two clauses matters, explained below the expiry test.
- `payload.get("sub")` — the username that `/token` put in. No `sub` means this isn't a token this app issued, so `credentials_error`.
- The final `select(User)...` — makes sure that user still exists. If not, `credentials_error`; if so, the `User` is returned, and the route receives it as `current_user`.

Wired onto account creation:

```python
# app/routers/accounts.py
from app.dependencies import Pagination, get_account_service, get_current_user
from app.models import User

# ... router, AccountIn, AccountOut and the other routes, unchanged ...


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

This is the exact dependency-with-a-dependency shape from [doc 03 section 7](03%20fastapi%20routers%20and%20dependency%20injection.md#7-overriding-dependencies-for-testing) and [doc 06 section 13](06%20fastapi%20layered%20architecture%20and%20repository%20pattern_5.md#13-wiring-it-together-the-one-line-that-decides-the-backing-store) (`get_account_repository(db = Depends(get_db))`), just with `oauth2_scheme` in place of `get_db` as the thing being depended on.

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

Every response shown above — the registration, the duplicate-username rejection, both failed logins, the successful login and its real signed token, the decoded header/payload of that real token, all three authorization outcomes on `create_account` (no token, garbage token, valid token), and the expired-token rejection — was produced by actually running this app's `TestClient` against the real PostgreSQL database from docs 04–06, with a real `users` row and real `accounts` rows left behind afterward. The expired-token case specifically issued a token with a genuine 1-second expiry and genuinely waited past it with `time.sleep(2)` before sending it, rather than asserting what `jwt.decode` "would" raise. The demos in sections [2](07%20fastapi%20oauth2%20and%20jwt%20authentication_1.md#2-oauth2-and-jwt-what-each-one-is-and-how-they-connect)–[6](#6-the-authorization-header-how-the-token-travels) (`oauth2_vs_jwt.py`, `list_routes.py`, the line-by-line traces of `POST /token` and of a protected `POST /accounts`, `signature_demo.py`, `run_login_flow.sh` against a real uvicorn server, and `headers_demo.py`) were run for real too, against the same PostgreSQL database, with FastAPI `0.165.0` and PyJWT `2.15.0`.

---

*Share feedback on this one whenever you get to it — per your instruction, I'm continuing straight on to doc 08 (middleware, exception handlers & background tasks) without waiting.*
