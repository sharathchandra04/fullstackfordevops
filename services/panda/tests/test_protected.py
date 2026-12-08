import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app import protected as protected_module

TEST_DATA = """# test data
vault_name=Test Vault
launch_code=TEST-123
"""
EXPECTED_DATA = {"vault_name": "Test Vault", "launch_code": "TEST-123"}

TEST_DB = """# test users
arjun|arjun123|Arjun|Mehta|12 Lake View Road|Bengaluru|reading;football;music
"""


def make_client(tmp_path, jwt_lifetime=180):
    data_file = tmp_path / "data.txt"
    data_file.write_text(TEST_DATA, encoding="utf-8")
    db_file = tmp_path / "userdatabase.txt"
    db_file.write_text(TEST_DB, encoding="utf-8")
    app = create_app()
    app.config.update(
        TESTING=True,
        DATA_FILE=str(data_file),
        USER_DATABASE_FILE=str(db_file),
        SESSION_FILE=str(tmp_path / "cookie_sessions.txt"),
        TOKEN_SESSION_FILE=str(tmp_path / "token_sessions.txt"),
        JWT_LIFETIME_SECONDS=jwt_lifetime,
    )
    return app.test_client()


def past_time():
    return (datetime.now(timezone.utc) - timedelta(seconds=60)).isoformat()


# --- the shipped data.txt -------------------------------------------------

def test_shipped_data_file_parses():
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        data = protected_module._read_data()
    assert data["vault_name"] == "Panda Bamboo Vault"
    assert data["launch_code"] == "PANDA-2026-BAMBOO"
    assert "guardian_note" in data


# --- API #15: cookie session guard ----------------------------------------

def test_cookie_guard_rejects_without_cookie(tmp_path):
    client = make_client(tmp_path)
    resp = client.get("/protected/by-cookie-session")
    assert resp.status_code == 401
    body = resp.get_json()
    assert body["status"] == "no_cookie"
    assert "cookie session" in body["protected_by"]
    assert "sessions/create" in body["how_to_get_access"]
    assert "data" not in body


def test_cookie_guard_rejects_unknown_session(tmp_path):
    client = make_client(tmp_path)
    client.set_cookie("session_id", "cat99")
    resp = client.get("/protected/by-cookie-session")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "unknown_session"


def test_cookie_guard_rejects_expired_session(tmp_path):
    session_file = tmp_path / "cookie_sessions.txt"
    session_file.write_text(f"dog7,hello,{past_time()}\n", encoding="utf-8")
    client = make_client(tmp_path)
    client.set_cookie("session_id", "dog7")
    resp = client.get("/protected/by-cookie-session")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "expired_session"
    # The expired line is purged from the file.
    assert "dog7" not in session_file.read_text(encoding="utf-8")


def test_cookie_guard_accepts_created_session(tmp_path):
    client = make_client(tmp_path)
    create = client.get("/sessions/create?data=my+secret")
    assert create.status_code == 200
    resp = client.get("/protected/by-cookie-session")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "authorized"
    assert "cookie session" in body["protected_by"]
    assert body["data"] == EXPECTED_DATA
    assert body["credential"]["session_id"] == create.get_json()["session_id"]


# --- API #16: UUID token guard ---------------------------------------------

def test_token_guard_rejects_without_token(tmp_path):
    client = make_client(tmp_path)
    resp = client.get("/protected/by-uuid-token")
    assert resp.status_code == 401
    body = resp.get_json()
    assert body["status"] == "no_token"
    assert "UUID token" in body["protected_by"]
    assert "data" not in body


def test_token_guard_rejects_unstored_uuid(tmp_path):
    # A UUID from /tokens/generate was never stored, so it cannot open this.
    client = make_client(tmp_path)
    token = client.get("/tokens/generate").get_json()["token"]
    resp = client.get(f"/protected/by-uuid-token?token={token}")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "unknown_token"


def test_token_guard_rejects_expired_token(tmp_path):
    token_file = tmp_path / "token_sessions.txt"
    token = "12345678-1234-4234-8234-123456789abc"
    token_file.write_text(f"{token},hello,{past_time()}\n", encoding="utf-8")
    client = make_client(tmp_path)
    resp = client.get(f"/protected/by-uuid-token?token={token}")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "expired_token"


def test_token_guard_accepts_created_token_session(tmp_path):
    client = make_client(tmp_path)
    create = client.get("/token-sessions/create?data=my+secret")
    token = create.get_json()["token"]
    resp = client.get(f"/protected/by-uuid-token?token={token}")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "authorized"
    assert "UUID token" in body["protected_by"]
    assert body["data"] == EXPECTED_DATA


# --- API #17: JWT guard ------------------------------------------------------

def test_jwt_guard_rejects_without_header(tmp_path):
    client = make_client(tmp_path)
    resp = client.get("/protected/by-jwt")
    assert resp.status_code == 401
    body = resp.get_json()
    assert body["status"] == "no_token"
    assert "JWT" in body["protected_by"]
    assert "data" not in body


def test_jwt_guard_rejects_uuid_as_bearer(tmp_path):
    # A UUID token is not a JWT — wrong key for this lock.
    client = make_client(tmp_path)
    create = client.get("/token-sessions/create?data=my+secret")
    uuid_token = create.get_json()["token"]
    resp = client.get("/protected/by-jwt", headers={"Authorization": f"Bearer {uuid_token}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "malformed_token"


def test_jwt_guard_rejects_expired_jwt(tmp_path):
    client = make_client(tmp_path, jwt_lifetime=-10)
    login = client.post("/auth/login", json={"username": "arjun", "password": "arjun123"})
    jwt = login.get_json()["token"]
    resp = client.get("/protected/by-jwt", headers={"Authorization": f"Bearer {jwt}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "expired_token"


def test_jwt_guard_accepts_login_jwt(tmp_path):
    client = make_client(tmp_path)
    login = client.post("/auth/login", json={"username": "arjun", "password": "arjun123"})
    jwt = login.get_json()["token"]
    resp = client.get("/protected/by-jwt", headers={"Authorization": f"Bearer {jwt}"})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "authorized"
    assert "JWT" in body["protected_by"]
    assert body["data"] == EXPECTED_DATA
    assert body["credential"]["authenticated_user"] == "arjun"


# --- the guards are not interchangeable --------------------------------------

def test_jwt_does_not_open_token_guard(tmp_path):
    client = make_client(tmp_path)
    login = client.post("/auth/login", json={"username": "arjun", "password": "arjun123"})
    jwt = login.get_json()["token"]
    resp = client.get(f"/protected/by-uuid-token?token={jwt}")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "unknown_token"
