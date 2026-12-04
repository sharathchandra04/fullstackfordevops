import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_counter_first_visit_sets_cookie_to_one():
    client = make_client()
    resp = client.get("/cookies/counter")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["previous_visits"] == 0
    assert body["cookie_received"] is False
    assert body["cookie_was_invalid"] is False
    # The server adds the cookie on this very first call.
    assert "visits=1" in resp.headers["Set-Cookie"]


def test_counter_increments_on_every_call():
    client = make_client()
    for expected in (1, 2, 3, 4):
        resp = client.get("/cookies/counter")
        body = resp.get_json()
        assert body["visits"] == expected
        assert body["previous_visits"] == expected - 1
        # Every call updates the cookie to the new count.
        assert f"visits={expected}" in resp.headers["Set-Cookie"]


def test_counter_cookie_is_persistent_not_session():
    client = make_client()
    resp = client.get("/cookies/counter")
    set_cookie = resp.headers["Set-Cookie"]
    # Max-Age present => the count survives a browser restart.
    assert "Max-Age=" in set_cookie
    assert resp.get_json()["cookie_set"]["max_age_seconds"] == 60 * 60 * 24 * 30


def test_counter_restarts_on_tampered_cookie():
    client = make_client()
    client.set_cookie("visits", "banana")
    resp = client.get("/cookies/counter")
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["cookie_received"] is True
    assert body["cookie_was_invalid"] is True
    assert "visits=1" in resp.headers["Set-Cookie"]


def test_counter_restarts_on_negative_cookie():
    client = make_client()
    client.set_cookie("visits", "-5")
    resp = client.get("/cookies/counter")
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["cookie_was_invalid"] is True


def test_counter_is_per_client():
    client_a = make_client()
    client_b = make_client()
    client_a.get("/cookies/counter")
    client_a.get("/cookies/counter")
    # A different client (no shared cookie jar) starts at 1.
    assert client_b.get("/cookies/counter").get_json()["visits"] == 1
    assert client_a.get("/cookies/counter").get_json()["visits"] == 3
