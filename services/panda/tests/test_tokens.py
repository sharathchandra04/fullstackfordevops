import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_generate_returns_a_uuid4_token():
    client = make_client()
    resp = client.get("/tokens/generate")
    assert resp.status_code == 200
    body = resp.get_json()
    token = body["token"]
    # Parses as a UUID, is version 4 (random), canonical 36-char form.
    parsed = uuid.UUID(token)
    assert parsed.version == 4
    assert str(parsed) == token
    assert len(token) == 36
    assert body["token_format"].startswith("UUIDv4")


def test_every_call_generates_a_different_token():
    client = make_client()
    tokens = {client.get("/tokens/generate").get_json()["token"] for _ in range(10)}
    assert len(tokens) == 10


def test_token_carries_no_payload():
    client = make_client()
    body = client.get("/tokens/generate").get_json()
    # The whole point: nothing in it — no user, no claims, no expiry.
    assert "nothing" in body["contains"]
    assert "user" not in body
    assert "expires_at" not in body
