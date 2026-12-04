import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app import cookies as cookies_module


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
    assert "visits_short=1" in resp.headers["Set-Cookie"]


def test_expiring_counter_lifetime_is_random_between_1_and_5_minutes():
    client = make_client()
    lifetimes = set()
    for _ in range(25):
        resp = client.get("/cookies/counter-expiring")
        body = resp.get_json()
        lifetime = body["expires_in_seconds"]
        # Every draw lands inside 60..300 seconds (1-5 minutes)...
        assert 60 <= lifetime <= 300
        # ...and the Set-Cookie Max-Age is exactly that draw.
        assert f"Max-Age={lifetime}" in resp.headers["Set-Cookie"]
        lifetimes.add(lifetime)
    # 25 draws from 241 values producing a single repeated value is
    # vanishingly unlikely — the lifetime really is re-rolled per call.
    assert len(lifetimes) > 1


def test_expiring_counter_increments_and_refreshes_expiry(monkeypatch):
    # Pin the random draw so the refresh behavior is deterministic.
    draws = iter([90, 240, 61])
    monkeypatch.setattr(cookies_module, "_random_lifetime_seconds", lambda: next(draws))
    client = make_client()
    for expected_visits, expected_lifetime in ((1, 90), (2, 240), (3, 61)):
        resp = client.get("/cookies/counter-expiring")
        body = resp.get_json()
        assert body["visits"] == expected_visits
        assert body["expires_in_seconds"] == expected_lifetime
        assert f"visits_short={expected_visits}" in resp.headers["Set-Cookie"]
        assert f"Max-Age={expected_lifetime}" in resp.headers["Set-Cookie"]


def test_expiring_counter_reports_expiry_time(monkeypatch):
    monkeypatch.setattr(cookies_module, "_random_lifetime_seconds", lambda: 137)
    client = make_client()
    before = datetime.now(timezone.utc)
    resp = client.get("/cookies/counter-expiring")
    after = datetime.now(timezone.utc)
    expires_at = datetime.fromisoformat(resp.get_json()["expires_at"])
    assert before + timedelta(seconds=137) <= expires_at <= after + timedelta(seconds=137)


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
    resp = client.get("/cookies/counter-expiring")
    body = resp.get_json()
    assert body["visits"] == 1
    assert body["cookie_was_invalid"] is True
    assert 60 <= body["expires_in_seconds"] <= 300
