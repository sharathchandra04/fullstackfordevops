import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_echo_get_reflects_method_query_and_headers():
    client = make_client()
    resp = client.get(
        "/echo?animal=panda&learn=cookies",
        headers={"X-Custom-Header": "hello-panda"},
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["method"] == "GET"
    assert body["path"] == "/echo"
    assert body["query_params"] == {"animal": "panda", "learn": "cookies"}
    assert body["headers"]["X-Custom-Header"] == "hello-panda"
    assert body["body"] is None


def test_echo_post_reflects_json_body():
    client = make_client()
    resp = client.post("/echo", json={"flavor": "bamboo", "count": 3})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["method"] == "POST"
    assert body["body"] == {"flavor": "bamboo", "count": 3}


def test_echo_post_reflects_form_body():
    client = make_client()
    resp = client.post("/echo", data={"name": "panda", "mood": "sleepy"})
    assert resp.status_code == 200
    assert resp.get_json()["body"] == {"name": "panda", "mood": "sleepy"}


def test_echo_reflects_cookies():
    client = make_client()
    client.set_cookie("visitor", "abc123")
    resp = client.get("/echo")
    assert resp.status_code == 200
    assert resp.get_json()["cookies"] == {"visitor": "abc123"}


def test_echo_supports_put_patch_delete():
    client = make_client()
    for method in ("PUT", "PATCH", "DELETE"):
        resp = client.open("/echo", method=method, json={"m": method})
        assert resp.status_code == 200
        assert resp.get_json()["method"] == method


def test_echo_reports_forwarded_for():
    client = make_client()
    resp = client.get("/echo", headers={"X-Forwarded-For": "203.0.113.7"})
    assert resp.status_code == 200
    assert resp.get_json()["forwarded_for"] == "203.0.113.7"
