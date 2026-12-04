import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app import cookies as cookies_module


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_create_adds_a_cookie():
    client = make_client()
    resp = client.get("/cookies/action?action=create")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["action"] == "create"
    created = body["created_cookie"]
    assert created["name"].startswith("treat_")
    assert f"{created['name']}={created['value']}" in resp.headers["Set-Cookie"]


def test_create_accumulates_distinct_cookies():
    client = make_client()
    names = set()
    for _ in range(5):
        body = client.get("/cookies/action?action=create").get_json()
        names.add(body["created_cookie"]["name"])
    # Random 6-digit names: five creates should not all collide.
    assert len(names) > 1
    # And the client now presents the created cookies back.
    body = client.get("/cookies/action?action=create").get_json()
    assert set(names) <= set(body["cookies_present"])


def test_delete_removes_one_cookie_at_random(monkeypatch):
    # Pin the random pick so the outcome is deterministic.
    monkeypatch.setattr(cookies_module, "_random_cookie_to_delete", lambda names: "preference")
    client = make_client()
    client.set_cookie("visits", "3")
    client.set_cookie("preference", "movie_gossip")
    resp = client.get("/cookies/action?action=delete")
    body = resp.get_json()
    assert body["action"] == "delete"
    assert body["deleted_cookie"] == "preference"
    assert body["cookies_present"] == ["preference", "visits"]
    # Deletion is the same cookie re-sent already expired.
    set_cookie = resp.headers["Set-Cookie"]
    assert "preference=" in set_cookie
    assert "Max-Age=0" in set_cookie
    # The jar really dropped it; the other cookie survives.
    body2 = client.get("/cookies/action?action=delete").get_json()
    assert body2["cookies_present"] == ["visits"]


def test_delete_picks_from_the_present_cookies():
    client = make_client()
    for name in ("alpha", "beta", "gamma"):
        client.set_cookie(name, "x")
    body = client.get("/cookies/action?action=delete").get_json()
    assert body["deleted_cookie"] in ("alpha", "beta", "gamma")
    assert body["cookies_present"] == ["alpha", "beta", "gamma"]


def test_delete_with_no_cookies_deletes_nothing():
    client = make_client()
    resp = client.get("/cookies/action?action=delete")
    body = resp.get_json()
    assert resp.status_code == 200
    assert body["deleted_cookie"] is None
    assert body["cookies_present"] == []
    assert "Set-Cookie" not in resp.headers


def test_invalid_or_missing_action_is_rejected():
    client = make_client()
    for url in ("/cookies/action", "/cookies/action?action=explode", "/cookies/action?action="):
        resp = client.get(url)
        assert resp.status_code == 400
        assert "Set-Cookie" not in resp.headers
