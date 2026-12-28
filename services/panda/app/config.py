"""Panda's settings — every value is written plainly in this file.

This code is for beginners, so there are no environment variables
and no hidden configuration: what you read here is exactly what
runs. To change how Panda behaves, change a value below and restart
the service.
"""
from pathlib import Path

# The folder this service lives in: services/panda/ when you run it
# locally, /app inside Docker. __file__ is this file (app/config.py);
# .parent.parent climbs from app/ up to the service folder.
SERVICE_DIR = Path(__file__).resolve().parent.parent


class Config:
    # The address and port Panda listens on. 0.0.0.0 means "all
    # network interfaces" — reachable from your browser and, in
    # Docker, from outside the container.
    HOST = "0.0.0.0"
    PORT = 5000

    # Sessions (APIs #7 and #8): the file that stores sessions, and
    # how long a session lives. Try SESSION_LIFETIME_SECONDS = 30 to
    # watch a session expire while you test.
    SESSION_FILE = str(SERVICE_DIR / "cookie_sessions.txt")
    SESSION_LIFETIME_SECONDS = 600  # 600 seconds = 10 minutes

    # Token sessions (APIs #10-#12): same idea, but the session ID
    # is a UUID token the client carries itself. Separate file and
    # lifetime so each mechanism can be changed on its own.
    TOKEN_SESSION_FILE = str(SERVICE_DIR / "token_sessions.txt")
    TOKEN_SESSION_LIFETIME_SECONDS = 600  # 600 seconds = 10 minutes

    # Login + JWT (APIs #13 and #14). USER_DATABASE_FILE is the
    # pre-populated user database (fictional demo users). JWT_SECRET
    # signs the tokens — it is a plain constant here so beginners can
    # see exactly how signing works; in a real system a secret like
    # this is injected at deploy time and never committed to git.
    USER_DATABASE_FILE = str(SERVICE_DIR / "userdatabase.txt")
    JWT_SECRET = "panda-demo-secret-do-not-use-in-production"
    JWT_LIFETIME_SECONDS = 180  # 180 seconds = 3 minutes

    # Protected data (APIs #15-#17): one hardcoded data file, three
    # guards. DATA_FILE ships with the code and never changes at
    # runtime; the three /protected APIs return its details only to
    # callers carrying the right credential (cookie session, UUID
    # token session, or JWT).
    DATA_FILE = str(SERVICE_DIR / "data.txt")

    # Web test pages (the /web-test routes in app/webtest.py): the
    # folder holding the two practice pages — panda-api-tasks.html
    # (Hindi) and panda-api-tasks-english.html (English). Panda serves
    # these files itself so the pages and the APIs share one address,
    # and the browser never blocks their calls (no CORS problem).
    WEB_TEST_DIR = str(SERVICE_DIR / "web-test")
