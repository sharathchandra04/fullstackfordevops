import base64
import hashlib
import hmac
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app import auth as auth_module

TEST_DB = """# test users
arjun|arjun123|Arjun|Mehta|12 Lake View Road|Bengaluru|reading;football;music
priya|priya123|Priya|Nair|48 Temple Street|Chennai|painting;dance;gardening
"""


def make_client(tmp_path, lifetime=180):
    db_file = tmp_path / "userdatabase.txt"
    db_file.write_text(TEST_DB, encoding="utf-8")
    app = create_app()
    app.config.update(
        TESTING=True,
        USER_DATABASE_FILE=str(db_file),
        JWT_LIFETIME_SECONDS=lifetime,
    )
    return app, app.test_client(), db_file


def login(client, username="arjun", password="arjun123"):
    return client.post("/auth/login", json={"username": username, "password": password})


def decode_part(part):
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def test_shipped_userdatabase_parses_to_three_users(tmp_path):
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        users = auth_module._read_users()
    assert set(users) == {"arjun", "priya", "rohan"}
    assert users["arjun"]["hobbies"] == ["reading", "football", "music"]
    assert users["priya"]["city"] == "Chennai"


def test_login_success_returns_signed_jwt(tmp_path):
    _, client, _ = make_client(tmp_path)
    resp = login(client)
    assert resp.status_code == 200
    body = resp.get_json()
    token = body["token"]
    header_b64, payload_b64, signature = token.split(".")
    assert decode_part(header_b64) == {"alg": "HS256", "typ": "JWT"}
    payload = decode_part(payload_b64)
    assert payload["sub"] == "arjun"
    # The 3-minute lifetime is baked into the token itself.
    assert payload["exp"] - payload["iat"] == 180
    assert body["expires_in_seconds"] == 180
    assert signature  # present; verified properly in profile tests


def test_login_wrong_password_and_unknown_user_look_identical(tmp_path):
    _, client, _ = make_client(tmp_path)
    wrong_password = login(client, password="wrong")
    unknown_user = login(client, username="nobody", password="whatever")
    assert wrong_password.status_code == 401
    assert unknown_user.status_code == 401
    # Same status, same message: no hint about which usernames exist.
    assert wrong_password.get_json()["error"] == unknown_user.get_json()["error"]
    assert wrong_password.get_json()["status"] == "invalid_credentials"


def test_login_rejects_missing_fields_and_non_json(tmp_path):
    _, client, _ = make_client(tmp_path)
    assert client.post("/auth/login", json={"username": "arjun"}).status_code == 400
    assert client.post("/auth/login", json={"password": "x"}).status_code == 400
    assert client.post("/auth/login", data="not json").status_code == 400


def test_profile_returns_public_fields_only(tmp_path):
    _, client, _ = make_client(tmp_path)
    token = login(client).get_json()["token"]
    resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["first_name"] == "Arjun"
    assert body["last_name"] == "Mehta"
    assert body["address"] == "12 Lake View Road"
    assert body["city"] == "Bengaluru"
    assert body["hobbies"] == ["reading", "football", "music"]
    # Credentials never come back.
    assert "username" not in body
    assert "password" not in body
    assert "arjun123" not in resp.get_data(as_text=True)


def test_profile_without_token_is_401(tmp_path):
    _, client, _ = make_client(tmp_path)
    resp = client.get("/auth/profile")
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "no_token"


def test_profile_rejects_tampered_payload(tmp_path):
    _, client, _ = make_client(tmp_path)
    token = login(client).get_json()["token"]
    header_b64, payload_b64, signature = token.split(".")
    payload = decode_part(payload_b64)
    payload["sub"] = "priya"  # try to become someone else
    forged_payload = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode()
    ).rstrip(b"=").decode()
    forged = f"{header_b64}.{forged_payload}.{signature}"
    resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {forged}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "bad_signature"


def test_profile_rejects_wrong_secret_signature(tmp_path):
    app, client, _ = make_client(tmp_path)
    with app.app_context():
        token = auth_module.make_jwt("arjun")
        # Re-sign the same content with an attacker's secret.
        signing_input = ".".join(token.split(".")[:2])
        forged_sig = base64.urlsafe_b64encode(
            hmac.new(b"attacker-secret", signing_input.encode(), hashlib.sha256).digest()
        ).rstrip(b"=").decode()
    forged = signing_input + "." + forged_sig
    resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {forged}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "bad_signature"


def test_profile_rejects_alg_none_and_garbage(tmp_path):
    _, client, _ = make_client(tmp_path)
    none_header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    payload = base64.urlsafe_b64encode(b'{"sub":"arjun","exp":9999999999}').rstrip(b"=").decode()
    for token in (f"{none_header}.{payload}.", "not-a-jwt", "a.b", ""):
        resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 401
        assert resp.get_json()["status"] in ("malformed_token", "no_token")


def test_profile_rejects_expired_token(tmp_path):
    app, client, _ = make_client(tmp_path, lifetime=-10)  # born expired
    with app.app_context():
        token = auth_module.make_jwt("arjun")
    resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "expired_token"


def test_profile_rejects_token_of_removed_user(tmp_path):
    _, client, db_file = make_client(tmp_path)
    token = login(client).get_json()["token"]
    # The user is removed from the database after the token was issued.
    db_file.write_text("# empty now\n", encoding="utf-8")
    resp = client.get("/auth/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401
    assert resp.get_json()["status"] == "unknown_user"


def test_each_user_gets_their_own_profile(tmp_path):
    _, client, _ = make_client(tmp_path)
    token = login(client, username="priya", password="priya123").get_json()["token"]
    body = client.get("/auth/profile", headers={"Authorization": f"Bearer {token}"}).get_json()
    assert body["first_name"] == "Priya"
    assert body["city"] == "Chennai"
    assert body["hobbies"] == ["painting", "dance", "gardening"]
