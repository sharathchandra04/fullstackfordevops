import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_missing_cookie_is_added():
    client = make_client()
    resp = client.get("/cookies/ensure-preference")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["action"] == "added"
    assert body["cookie_present_before"] is False
    assert body["found_value"] is None
    assert body["ensured_value"] == "movie_gossip"
    assert "preference=movie_gossip" in resp.headers["Set-Cookie"]


def test_present_correct_cookie_sets_nothing():
    client = make_client()
    client.set_cookie("preference", "movie_gossip")
    resp = client.get("/cookies/ensure-preference")
    body = resp.get_json()
    assert body["action"] == "already_present"
    assert body["cookie_present_before"] is True
    assert body["found_value"] == "movie_gossip"
    assert body["cookie_set"] is None
    # The whole point: no Set-Cookie header when nothing is needed.
    assert "Set-Cookie" not in resp.headers


def test_changed_cookie_is_restored():
    client = make_client()
    client.set_cookie("preference", "sports")
    resp = client.get("/cookies/ensure-preference")
    body = resp.get_json()
    assert body["action"] == "restored"
    assert body["found_value"] == "sports"
    assert "preference=movie_gossip" in resp.headers["Set-Cookie"]


def test_deleted_cookie_is_added_again():
    client = make_client()
    first = client.get("/cookies/ensure-preference")
    assert first.get_json()["action"] == "added"
    # Simulate the learner deleting the cookie in the browser.
    client.delete_cookie("preference")
    second = client.get("/cookies/ensure-preference")
    assert second.get_json()["action"] == "added"
    assert "preference=movie_gossip" in second.headers["Set-Cookie"]


def test_value_is_hardcoded_and_url_parameter_is_ignored():
    client = make_client()
    # Even asking for a different value changes nothing: the ensured
    # value is hardcoded to movie_gossip in the server code.
    resp = client.get("/cookies/ensure-preference?value=books")
    body = resp.get_json()
    assert body["action"] == "added"
    assert body["ensured_value"] == "movie_gossip"
    assert "preference=movie_gossip" in resp.headers["Set-Cookie"]
    resp2 = client.get("/cookies/ensure-preference?value=books")
    assert resp2.get_json()["action"] == "already_present"


def test_cookie_is_not_httponly_so_learners_can_edit_it():
    client = make_client()
    resp = client.get("/cookies/ensure-preference")
    assert "HttpOnly" not in resp.headers["Set-Cookie"]
