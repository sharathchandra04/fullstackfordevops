"""Echo API — the server shows you exactly what it received.

API #2: /echo (GET, POST, PUT, PATCH, DELETE)
HTTP is invisible until something reflects it back. /echo returns the
request method, path, query parameters, headers, cookies, body, and
client address as the server sees them. Call it with different methods,
headers, cookies, and bodies and watch the reflection change — this is
how you learn what a web server actually receives, including how
proxies (X-Forwarded-For) alter the picture.
"""
from flask import Blueprint, jsonify, request

echo_bp = Blueprint("echo", __name__)


def _read_body():
    """Return the request body in the most faithful form available."""
    if request.is_json:
        parsed = request.get_json(silent=True)
        if parsed is not None:
            return parsed
    if request.form:
        return dict(request.form)
    raw = request.get_data(as_text=True)
    return raw if raw else None


@echo_bp.route("/echo", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
def echo():
    """Reflect the incoming request back to the caller as JSON."""
    return jsonify(
        service="panda",
        endpoint="/echo",
        method=request.method,
        path=request.path,
        query_params=dict(request.args),
        headers=dict(request.headers),
        cookies=dict(request.cookies),
        body=_read_body(),
        client_ip=request.remote_addr,
        forwarded_for=request.headers.get("X-Forwarded-For"),
    )
