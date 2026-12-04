import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app import sessions as sessions_module


def make_client(tmp_path, lifetime=600):
    app = create_app()
    app.config.update(
        TESTING=True,
        SESSION_FILE=str(tmp_path / "cookie_sessions.txt"),
        SESSION_LIFETIME_SECONDS=lifetime,
    )
    return app.test_client(), Path(app.config["SESSION_FILE"])


def test_animal_pool_has_exactly_100_unique_animals():
    assert len(sessions_module.ANIMALS) == 100
    assert len(set(sessions_module.ANIMALS)) == 100
    assert all(animal.isalpha() and animal.islower() for animal in sessions_module.ANIMALS)


def test_create_session_returns_animal_id_cookie_and_file_line(tmp_path):
    client, session_file = make_client(tmp_path)
    resp = client.get("/sessions/create?data=hello panda")
    assert resp.status_code == 200
    body = resp.get_json()
    session_id = body["session_id"]
    match = re.fullmatch(r"([a-z]+)(\d{1,3})", session_id)
    assert match is not None
    animal, number = match.group(1), int(match.group(2))
    assert animal in sessions_module.ANIMALS
    assert 1 <= number <= 100
    assert body["session_data"] == "hello panda"
    assert f"session_id={session_id}" in resp.headers["Set-Cookie"]
    # The file holds exactly one line: id,data,expiry — expiry ~600s ahead.
    lines = session_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    sid, data, expiry_raw = lines[0].split(",", 2)
    assert sid == session_id
    assert data == "hello panda"
    expiry = datetime.fromisoformat(expiry_raw)
    now = datetime.now(timezone.utc)
    assert now + timedelta(seconds=590) <= expiry <= now + timedelta(seconds=610)


def test_create_without_data_is_rejected(tmp_path):
    client, session_file = make_client(tmp_path)
    for url in ("/sessions/create", "/sessions/create?data="):
        resp = client.get(url)
        assert resp.status_code == 400
        assert "Set-Cookie" not in resp.headers
    assert not session_file.exists() or session_file.read_text(encoding="utf-8") == ""


def test_create_rejects_newlines_in_data(tmp_path):
    client, _ = make_client(tmp_path)
    resp = client.get("/sessions/create?data=line1%0Aline2")
    assert resp.status_code == 400
    assert "Set-Cookie" not in resp.headers


def test_data_with_commas_round_trips(tmp_path):
    client, _ = make_client(tmp_path)
    client.get("/sessions/create?data=a,b,c")
    resp = client.get("/sessions/data")
    assert resp.status_code == 200
    assert resp.get_json()["session_data"] == "a,b,c"


def test_id_collision_redraws_until_unique(tmp_path, monkeypatch):
    client, session_file = make_client(tmp_path)
    monkeypatch.setattr(sessions_module.random, "choice", lambda pool: "cat")
    draws = iter([42, 42, 7])
    monkeypatch.setattr(sessions_module.random, "randint", lambda a, b: next(draws))
    first = client.get("/sessions/create?data=first").get_json()
    second = client.get("/sessions/create?data=second").get_json()
    assert first["session_id"] == "cat42"
    # cat42 was taken, so the server drew again and landed on cat7.
    assert second["session_id"] == "cat7"
    lines = session_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2


def test_get_data_returns_stored_data(tmp_path):
    client, _ = make_client(tmp_path)
    created = client.get("/sessions/create?data=my note").get_json()
    resp = client.get("/sessions/data")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "active"
    assert body["session_id"] == created["session_id"]
    assert body["session_data"] == "my note"
    assert 0 < body["expires_in_seconds"] <= 600


def test_get_data_without_cookie_is_400(tmp_path):
    client, _ = make_client(tmp_path)
    resp = client.get("/sessions/data")
    assert resp.status_code == 400
    assert resp.get_json()["status"] == "no_cookie"


def test_get_data_with_unknown_id_is_404_and_deletes_cookie(tmp_path):
    client, _ = make_client(tmp_path)
    client.set_cookie("session_id", "cat99")
    resp = client.get("/sessions/data")
    assert resp.status_code == 404
    assert resp.get_json()["status"] == "not_found"
    assert "Max-Age=0" in resp.headers["Set-Cookie"]


def test_expired_session_is_410_cookie_deleted_and_line_removed(tmp_path):
    client, session_file = make_client(tmp_path)
    created = client.get("/sessions/create?data=short lived").get_json()
    session_id = created["session_id"]
    # Simulate time passing: move the expiry into the past.
    past = (datetime.now(timezone.utc) - timedelta(seconds=5)).isoformat()
    session_file.write_text(f"{session_id},short lived,{past}\n", encoding="utf-8")

    resp = client.get("/sessions/data")
    assert resp.status_code == 410
    body = resp.get_json()
    assert body["status"] == "expired"
    assert body["cookie_deleted"] is True
    assert "Max-Age=0" in resp.headers["Set-Cookie"]
    # The expired line is gone from the file...
    assert session_id not in session_file.read_text(encoding="utf-8")
    # ...so the same ID is now simply unknown.
    client.set_cookie("session_id", session_id)
    assert client.get("/sessions/data").status_code == 404


def test_two_sessions_coexist_and_cookie_points_at_latest(tmp_path):
    client, session_file = make_client(tmp_path)
    first = client.get("/sessions/create?data=one").get_json()
    second = client.get("/sessions/create?data=two").get_json()
    assert first["session_id"] != second["session_id"]
    assert len(session_file.read_text(encoding="utf-8").splitlines()) == 2
    # The cookie was overwritten by the second create.
    body = client.get("/sessions/data").get_json()
    assert body["session_id"] == second["session_id"]
    assert body["session_data"] == "two"
    # The first session still exists server-side for whoever holds its ID.
    client.set_cookie("session_id", first["session_id"])
    assert client.get("/sessions/data").get_json()["session_data"] == "one"
