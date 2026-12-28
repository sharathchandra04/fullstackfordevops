"""Web test pages — Panda serves its own API practice pages.

Routes:
  GET /web-test           the practice page, Hindi version
  GET /web-test/english   the practice page, English version

Why does the server serve these pages itself? A browser page may only
read answers from the same address it came from (the "same-origin"
rule behind CORS errors). If you open the page as a file on your
computer (file://...) and it calls http://localhost:5000, the browser
blocks it from reading the answers. But when Panda itself serves the
page, the page and the APIs live at the very same address, so every
call is same-origin: the calls work, the answers come back, and the
cookies behave exactly the way the API lessons describe.

The two files live in the web-test folder next to this service's other
files; WEB_TEST_DIR in app/config.py points at that folder.
"""
from flask import Blueprint, current_app, send_from_directory

webtest_bp = Blueprint("webtest", __name__)


@webtest_bp.get("/web-test")
def web_test_hindi():
    """Serve the Hindi practice page (web-test/panda-api-tasks.html)."""
    return send_from_directory(
        current_app.config["WEB_TEST_DIR"], "panda-api-tasks.html"
    )


@webtest_bp.get("/web-test/english")
def web_test_english():
    """Serve the English practice page (web-test/panda-api-tasks-english.html)."""
    return send_from_directory(
        current_app.config["WEB_TEST_DIR"], "panda-api-tasks-english.html"
    )
