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
