import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app


def make_client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_web_test_serves_hindi_page():
    client = make_client()
    resp = client.get("/web-test")
    assert resp.status_code == 200
    assert resp.content_type.startswith("text/html")
    # The page's Base URL box is there — the page really is the
    # API tasks page, not an error message dressed as HTML.
    assert b"baseUrl" in resp.data


def test_web_test_serves_english_page():
    client = make_client()
    resp = client.get("/web-test/english")
    assert resp.status_code == 200
    assert resp.content_type.startswith("text/html")
    assert b"baseUrl" in resp.data


def test_web_test_pages_are_same_origin_with_apis():
    # The whole point of these routes: page and APIs share one
    # address, so calling an API from the served page is same-origin.
    client = make_client()
    page = client.get("/web-test")
    api = client.get("/public-api")
    assert page.status_code == 200
    assert api.status_code == 200
