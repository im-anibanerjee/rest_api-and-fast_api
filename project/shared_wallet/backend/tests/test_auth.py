from datetime import UTC, datetime, timedelta

import jwt

from app.config import settings


def test_register_login_and_me(api):
    """ an account can log in and see itself; the hash never leaves the server """
    api.register("ravi")
    me = api.get("ravi", "/auth/me")
    assert me.status_code == 200
    assert me.json() == {"id": 1, "username": "ravi", "display_name": "Ravi", "email": "ravi@example.com"}


def test_username_and_email_are_unique_ignoring_case(api):
    """ "RAVI" is the same username as "ravi" """
    api.register("ravi")
    again = api.post(None, "/auth/register", json={"username": "RAVI", "display_name": "R", "email": "x@example.com", "password": "secret123"})
    assert again.status_code == 409
    assert again.json() == {"error": "conflict", "detail": "That username is already taken"}
    email = api.post(None, "/auth/register", json={"username": "ravi2", "display_name": "R", "email": "RAVI@example.com", "password": "secret123"})
    assert email.json()["detail"] == "That email is already registered"


def test_wrong_password_and_unknown_user_look_the_same(api):
    """ the answer doesn't reveal which usernames exist """
    api.register("ravi")
    wrong = api.post(None, "/auth/token", data={"username": "ravi", "password": "nope-nope"})
    unknown = api.post(None, "/auth/token", data={"username": "nobody", "password": "nope-nope"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json() == {"error": "not_authenticated", "detail": "Incorrect username or password"}


def test_register_rules(api):
    """ username letters/digits/_ 3-30, a real email, password 8+ """
    bad = api.post(None, "/auth/register", json={"username": "a b", "display_name": "A", "email": "not-an-email", "password": "short"})
    assert bad.status_code == 422
    assert bad.json()["error"] == "validation_error"
    assert {f["field"] for f in bad.json()["fields"]} == {"username", "email", "password"}


def test_expired_token_is_refused(api):
    """ a token past its exp gets 401 "Token has expired" """
    user_id = api.register("ravi")
    old = jwt.encode({"sub": str(user_id), "exp": datetime.now(UTC) - timedelta(minutes=1)}, settings.secret_key, algorithm=settings.algorithm)
    response = api.client.get("/auth/me", headers={"Authorization": f"Bearer {old}"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Token has expired"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_no_token(api):
    """ no Authorization header at all """
    response = api.get(None, "/wallets")
    assert response.status_code == 401
    # the same json shape as every other error, and the header that tells a client how to log in
    assert response.json() == {"error": "not_authenticated", "detail": "Not authenticated"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_profile_and_password(api):
    """ display name changes; the password changes only with the right old one """
    api.register("ravi")
    assert api.patch("ravi", "/auth/me", json={"display_name": "Ravi K"}).json()["display_name"] == "Ravi K"
    wrong = api.post("ravi", "/auth/me/password", json={"old_password": "nope-nope", "new_password": "newsecret1"})
    assert wrong.status_code == 422
    assert wrong.json()["detail"] == "The old password is incorrect"
    assert api.post("ravi", "/auth/me/password", json={"old_password": "secret123", "new_password": "newsecret1"}).status_code == 204
    assert api.post(None, "/auth/token", data={"username": "ravi", "password": "newsecret1"}).status_code == 200
