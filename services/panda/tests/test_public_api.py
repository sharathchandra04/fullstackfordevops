import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_public_api_answers_without_authentication():
    client = make_client()
    # No Authorization header, no cookies — a completely anonymous caller.
    resp = client.get("/public-api")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["message"] == (
        "Hi, I'm a public API. You can call me without any authentication."
    )
    assert body["authentication_required"] is False
    assert body["service"] == "panda"


def test_public_api_ignores_bogus_credentials():
    client = make_client()
    # Even a nonsense token changes nothing: public means public.
    resp = client.get(
        "/public-api", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert resp.status_code == 200


def test_unknown_path_is_json_404():
    client = make_client()
    resp = client.get("/no-such-api")
    assert resp.status_code == 404
    assert resp.get_json()["error"] == "not found"
