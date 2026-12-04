import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client(tmp_path, lifetime=600):
    app = create_app()
    app.config.update(
        TESTING=True,
        TOKEN_SESSION_FILE=str(tmp_path / "token_sessions.txt"),
        TOKEN_SESSION_LIFETIME_SECONDS=lifetime,
    )
    return app.test_client(), Path(app.config["TOKEN_SESSION_FILE"])


def create(client, data="hello token"):
    resp = client.get(f"/token-sessions/create?data={data}")
    assert resp.status_code == 200
    return resp.get_json()


def test_create_returns_uuid_token_and_writes_file_line(tmp_path):
    client, session_file = make_client(tmp_path)
    resp = client.get("/token-sessions/create?data=hello token")
    assert resp.status_code == 200
    body = resp.get_json()
    token = body["token"]
    assert uuid.UUID(token).version == 4
    assert body["session_data"] == "hello token"
    # No cookie is set — the client carries the token itself.
    assert "Set-Cookie" not in resp.headers
    lines = session_file.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    stored_token, data, expiry_raw = lines[0].split(",", 2)
    assert stored_token == token
    assert data == "hello token"
    expiry = datetime.fromisoformat(expiry_raw)
    now = datetime.now(timezone.utc)
    assert now + timedelta(seconds=590) <= expiry <= now + timedelta(seconds=610)


def test_create_without_data_is_rejected(tmp_path):
    client, session_file = make_client(tmp_path)
    for url in ("/token-sessions/create", "/token-sessions/create?data="):
        assert client.get(url).status_code == 400
    assert not session_file.exists() or session_file.read_text(encoding="utf-8") == ""


def test_create_rejects_newlines_in_data(tmp_path):
    client, _ = make_client(tmp_path)
    assert client.get("/token-sessions/create?data=a%0Ab").status_code == 400


def test_data_by_url_returns_data(tmp_path):
    client, _ = make_client(tmp_path)
    token = create(client)["token"]
    resp = client.get(f"/token-sessions/data-by-url?token={token}")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "active"
    assert body["token_received_via"] == "url"
    assert body["session_data"] == "hello token"
    assert 0 < body["expires_in_seconds"] <= 600


def test_data_by_url_without_token_is_401(tmp_path):
    client, _ = make_client(tmp_path)
    resp = client.get("/token-sessions/data-by-url")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "no_token"


def test_data_by_header_returns_data(tmp_path):
    client, _ = make_client(tmp_path)
    token = create(client)["token"]
    resp = client.get(
        "/token-sessions/data-by-header",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "active"
    assert body["token_received_via"] == "header"
    assert body["session_data"] == "hello token"


def test_data_by_header_without_or_malformed_header_is_401(tmp_path):
    client, _ = make_client(tmp_path)
    token = create(client)["token"]
    for headers in ({}, {"Authorization": token}, {"Authorization": "Bearer"}, {"Authorization": f"Token {token}"}):
        resp = client.get("/token-sessions/data-by-header", headers=headers)
        assert resp.status_code == 401
        assert resp.get_json()["status"] == "no_token"
    # The scheme word is case-insensitive, as in real HTTP clients.
    resp = client.get(
        "/token-sessions/data-by-header",
        headers={"Authorization": f"bearer {token}"},
    )
    assert resp.status_code == 200


def test_unknown_token_is_401_both_ways(tmp_path):
    client, _ = make_client(tmp_path)
    ghost = str(uuid.uuid4())
    by_url = client.get(f"/token-sessions/data-by-url?token={ghost}")
    assert by_url.status_code == 401
    assert by_url.get_json()["status"] == "unknown_token"
    by_header = client.get(
        "/token-sessions/data-by-header",
        headers={"Authorization": f"Bearer {ghost}"},
    )
    assert by_header.status_code == 401
    assert by_header.get_json()["status"] == "unknown_token"


def test_unstored_generated_token_is_unknown(tmp_path):
    # API #9's lesson: a token nobody stored cannot be verified.
    client, _ = make_client(tmp_path)
    token = client.get("/tokens/generate").get_json()["token"]
    resp = client.get(f"/token-sessions/data-by-url?token={token}")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "unknown_token"


def test_expired_token_is_401_and_line_purged_both_ways(tmp_path):
    client, session_file = make_client(tmp_path)
    token = create(client, data="short lived")["token"]
    # Simulate time passing: move the expiry into the past.
    past = (datetime.now(timezone.utc) - timedelta(seconds=5)).isoformat()
    session_file.write_text(f"{token},short lived,{past}\n", encoding="utf-8")

    by_url = client.get(f"/token-sessions/data-by-url?token={token}")
    assert by_url.status_code == 401
    assert by_url.get_json()["status"] == "expired_token"
    assert token not in session_file.read_text(encoding="utf-8")

    # The line is gone, so the header way now sees an unknown token.
    by_header = client.get(
        "/token-sessions/data-by-header",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert by_header.status_code == 401
    assert by_header.get_json()["status"] == "unknown_token"


def test_comma_data_round_trips_by_header(tmp_path):
    client, _ = make_client(tmp_path)
    token = create(client, data="a,b,c")["token"]
    resp = client.get(
        "/token-sessions/data-by-header",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.get_json()["session_data"] == "a,b,c"


def test_two_token_sessions_stay_separate(tmp_path):
    client, session_file = make_client(tmp_path)
    first = create(client, data="one")["token"]
    second = create(client, data="two")["token"]
    assert first != second
    assert len(session_file.read_text(encoding="utf-8").splitlines()) == 2
    assert client.get(f"/token-sessions/data-by-url?token={first}").get_json()["session_data"] == "one"
    assert client.get(f"/token-sessions/data-by-url?token={second}").get_json()["session_data"] == "two"
