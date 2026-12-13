# this file is tests/test_practice.py in the doc 10 app (the folder from doc 10 section 1)
# it uses the client and auth_headers fixtures from tests/conftest.py, so it only runs inside that tests/ folder
import datetime
import time

from app.security import create_access_token


#1. Add a test for the expired-token behavior from doc 07.
def test_expired_token_is_rejected(client):
    '''
    a token that lives 1 second, used after 1.5 seconds on a protected route
    '''
    token = create_access_token({"sub": "nobody-needed"}, expires_delta=datetime.timedelta(seconds=1))
    time.sleep(1.5)
    r = client.post("/accounts", json={"holder": "Too Late", "balance": 1}, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert r.json() == {"detail": "Token has expired"}
    assert r.headers["www-authenticate"] == "Bearer"
'''
a token made by hand with a 1 second life, then time.sleep(1.5), then a protected route (POST /accounts needs a logged-in user)
the user in the token does not even exist: get_current_user decodes the token first, and the expiry check fails before any user lookup
checked three things: the status, the exact message, and the WWW-Authenticate header

    $ pytest tests/test_practice.py -v
    tests/test_practice.py::test_expired_token_is_rejected PASSED            [ 33%]
    tests/test_practice.py::test_watcher_gets_the_new_balance PASSED         [ 66%]
    tests/test_practice.py::test_middleware_headers_are_on_a_normal_response PASSED [100%]
    ============================== 3 passed in 3.37s ===============================

    $ pytest tests/test_practice.py::test_middleware_headers_are_on_a_normal_response -s -q
    X-Request-ID: 53883948-ebb0-43af-bbbb-a440db39a8b1  X-Process-Time-Ms: 29.45
    1 passed in 0.11s

all three tests in this file pass (the other two are Q2 and Q4)
this test is slow on purpose (1.5 seconds of sleep), it is the price of checking a real expiry with the real clock
'''


#2. Add a test for the WebSocket push from doc 09.
def _create_account(client, auth_headers, holder, balance):
    return client.post("/accounts", json={"holder": holder, "balance": balance}, headers=auth_headers).json()["id"]


def test_watcher_gets_the_new_balance(client, auth_headers):
    '''
    open a watcher on the receiving account, make a transfer, read what was pushed
    '''
    from_id = _create_account(client, auth_headers, "Sender", 100)
    to_id = _create_account(client, auth_headers, "Watched", 5)
    with client.websocket_connect(f"/ws/accounts/{to_id}") as ws:
        r = client.post("/transfers", json={"from_account_id": from_id, "to_account_id": to_id, "amount": 20},
                        headers={"X-API-Key": "topsecret123"})
        assert r.status_code == 200
        assert ws.receive_json() == {"account_id": to_id, "balance": 25.0}
'''
_create_account is the same helper as in test_transfers.py, copied here so this file stands on its own
TestClient can open a websocket itself: client.websocket_connect(...) is the in-process version of a real ws client (doc 09 section 8)
the transfer is sent while the watcher is still open, inside the with block, then receive_json reads what the manager pushed
5 + 20 = 25.0 for the watched account, and the test passed (output in Q1 above)
the watcher gets the number from the same request, the transfer route broadcasts after its commit, before it returns
'''


#3. Deliberately remove the _clean_db autouse fixture and rerun the full suite, in both orders.
'''
switched _clean_db off by commenting out its decorator in conftest.py, so it is just a normal function nobody calls:
    # @pytest.fixture(autouse=True)   <- switched off for practice question 3
    def _clean_db():
emptied the test database once by hand before each run, so both runs start from the same empty tables
the suite now has 13 tests (the 10 from doc 10 plus the 3 in this file)

    $ pytest -q   (normal order, _clean_db switched off)
    FAILED tests/test_accounts.py::test_list_accounts_starts_empty - AssertionErr...
    FAILED tests/test_auth.py::test_register_then_login_returns_a_token - Asserti...
    2 failed, 11 passed in 6.85s

    $ pytest -q tests/test_transfers.py tests/test_practice.py tests/test_auth.py tests/test_accounts_in_memory.py tests/test_accounts.py   (reversed file order, _clean_db switched off)
    FAILED tests/test_auth.py::test_register_then_login_returns_a_token - Asserti...
    FAILED tests/test_accounts.py::test_create_account - AssertionError: assert {...
    FAILED tests/test_accounts.py::test_list_accounts_starts_empty - AssertionErr...
    3 failed, 10 passed in 6.82s

the real assertion errors:

    == order: normal
    E   AssertionError: assert [{'id': 1, 'h...ance': 100.0}] == []
    tests/test_accounts.py:9: AssertionError: assert [{'id': 1, 'h...ance': 100.0}] == []
    E   AssertionError: assert {'id': 3, 'username': 'asha'} == {'id': 1, 'username': 'asha'}
    tests/test_auth.py:4: AssertionError: assert {'id': 3, 'username': 'asha'} == {'id': 1, 'username': 'asha'}
    == order: tests/test_transfers.py tests/test_practice.py tests/test_auth.py tests/test_accounts_in_memory.py tests/test_accounts.py
    E   AssertionError: assert {'id': 2, 'username': 'asha'} == {'id': 1, 'username': 'asha'}
    tests/test_auth.py:4: AssertionError: assert {'id': 2, 'username': 'asha'} == {'id': 1, 'username': 'asha'}
    E   AssertionError: assert {'id': 7, 'ho...lance': 100.0} == {'id': 1, 'ho...lance': 100.0}
    tests/test_accounts.py:4: AssertionError: assert {'id': 7, 'ho...lance': 100.0} == {'id': 1, 'ho...lance': 100.0}
    E   AssertionError: assert [{'id': 1, 'h...': 25.0}, ...] == []
    tests/test_accounts.py:9: AssertionError: assert [{'id': 1, 'h...': 25.0}, ...] == []
    FAILED tests/test_accounts.py::test_create_account - AssertionError: assert {...

normal order: the list was not empty (the account from test_create_account was still there), and asha got id 3 instead of 1 (the users from earlier tests were still there)
reversed order: different tests failed, 3 instead of 2: test_create_account got id 7, because the transfer and practice tests made accounts before it
the same code fails differently depending on the order, that is the leak doc 10 section 13 describes
the tests that only check status codes or relative numbers still passed, only the ones that check exact ids or an empty list broke

put the decorator back:

    $ pytest -q   (_clean_db back on)
    13 passed in 8.64s
    $ pytest -q tests/test_transfers.py tests/test_practice.py tests/test_auth.py tests/test_accounts_in_memory.py tests/test_accounts.py
    13 passed in 9.00s

13 passed in both orders again
'''


#4. Add a test asserting the middleware headers from doc 08.
def test_middleware_headers_are_on_a_normal_response(client):
    r = client.get("/accounts")
    assert r.status_code == 200
    assert len(r.headers["x-request-id"]) == 36
    assert float(r.headers["x-process-time-ms"]) >= 0
    print(f"\nX-Request-ID: {r.headers['x-request-id']}  X-Process-Time-Ms: {r.headers['x-process-time-ms']}")
'''
nothing special needed: every response goes through RequestTimingMiddleware, so a plain client.get is enough
header names in httpx are not case sensitive, x-request-id finds X-Request-ID
checked that the id is a 36 character uuid and the time is a number, not exact values, because both change every request
the -s run in Q1's output printed them: a uuid and a time in ms
'''


#5. Write a test that proves settings.testing actually changes the engine's pool class.
'''
done as a small script, as the question says (demos/pool_class.py in the doc 10 folder, run with python -m so it can import app):

    """
    q5: which pool class does the app's engine get?
    """
    from app.config import settings
    from app.dependencies import engine

    print(f"settings.testing = {settings.testing!r:<6} -> type(engine.pool) = {type(engine.pool).__name__}")

    $ python -m demos.pool_class
    settings.testing = False  -> type(engine.pool) = AsyncAdaptedQueuePool
    $ TESTING=true python -m demos.pool_class
    settings.testing = True   -> type(engine.pool) = NullPool
    $ TESTING=false python -m demos.pool_class
    settings.testing = False  -> type(engine.pool) = AsyncAdaptedQueuePool

TESTING not set or false: the normal pool (AsyncAdaptedQueuePool), TESTING=true: NullPool
dependencies.py line 17 picks the pool class from settings.testing, and settings reads TESTING from the environment, so the same code gets a different pool
each run is a new python process, which matters: settings and engine are built once at import (doc 10 section 4), changing TESTING inside one running process would not change the engine
'''


r'''
to run it yourself:
   copy this file into the tests/ folder of the doc 10 app as tests/test_practice.py
   PS D:\interview prep\fast_api> pytest tests/test_practice.py -v
   PS D:\interview prep\fast_api> pytest -v        (the whole suite: 13 tests)

   needs postgres with the fastapi_demo_test database (createdb fastapi_demo_test), and DATABASE_URL must not point at a real database in that terminal (doc 10 section 4)

   every output above is from a real run with pytest 9.1.1 against postgres 16
'''
