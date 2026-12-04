"""Public APIs — endpoints anyone can call, no authentication.

API #1: GET /public-api
The URL says what it is. There is no token check, no cookie check, no
login — that is the lesson: a public API answers every caller the same
way. Later APIs in this service will contrast this with protected ones.
"""
from flask import Blueprint, jsonify

public_bp = Blueprint("public", __name__)


@public_bp.get("/public-api")
def public_api():
    """Say hello to anyone. No authentication required."""
    return jsonify(
        message="Hi, I'm a public API. You can call me without any authentication.",
        service="panda",
        endpoint="/public-api",
        authentication_required=False,
    )
