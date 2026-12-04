import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_expiring_counter_first_visit_sets_short_cookie():
    client = make_client()
    resp = client.get("/cookies/counter-expiring")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["cookie_received"] is False
    # Default lifetime: 3 minutes.
    assert body["expires_in_seconds"] == 180
    assert "visits_short=1" in resp.headers["Set-Cookie"]
    assert "Max-Age=180" in resp.headers["Set-Cookie"]


def test_expiring_counter_increments_and_refreshes_expiry():
    client = make_client()
    for expected in (1, 2, 3):
        resp = client.get("/cookies/counter-expiring?minutes=2")
        body = resp.get_json()
        assert body["visits"] == expected
        assert body["expires_in_seconds"] == 120
        # Every call re-sets the cookie with a fresh Max-Age (sliding).
        assert f"visits_short={expected}" in resp.headers["Set-Cookie"]
        assert "Max-Age=120" in resp.headers["Set-Cookie"]


def test_expiring_counter_accepts_one_to_five_minutes():
    client = make_client()
    for minutes in (1, 5):
        resp = client.get(f"/cookies/counter-expiring?minutes={minutes}")
        assert resp.status_code == 200
        assert resp.get_json()["expires_in_seconds"] == minutes * 60
        assert f"Max-Age={minutes * 60}" in resp.headers["Set-Cookie"]


def test_expiring_counter_rejects_out_of_range_minutes():
    client = make_client()
    for bad in ("0", "6", "-1", "banana", "2.5"):
        resp = client.get(f"/cookies/counter-expiring?minutes={bad}")
        assert resp.status_code == 400
        assert "error" in resp.get_json()
        # No cookie is set on a rejected request.
        assert "Set-Cookie" not in resp.headers


def test_expiring_counter_reports_expiry_time():
    client = make_client()
    before = datetime.now(timezone.utc)
    resp = client.get("/cookies/counter-expiring?minutes=4")
    after = datetime.now(timezone.utc)
    expires_at = datetime.fromisoformat(resp.get_json()["expires_at"])
    assert before + timedelta(minutes=4) <= expires_at <= after + timedelta(minutes=4)


def test_expiring_counter_is_independent_of_long_counter():
    client = make_client()
    client.get("/cookies/counter")
    client.get("/cookies/counter")
    # The short counter uses its own cookie name and starts at 1.
    assert client.get("/cookies/counter-expiring").get_json()["visits"] == 1
    # ...and the long counter is untouched by short-counter calls.
    assert client.get("/cookies/counter").get_json()["visits"] == 3


def test_expiring_counter_restarts_on_tampered_cookie():
    client = make_client()
    client.set_cookie("visits_short", "banana")
    resp = client.get("/cookies/counter-expiring?minutes=1")
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["cookie_was_invalid"] is True
    assert "Max-Age=60" in resp.headers["Set-Cookie"]
