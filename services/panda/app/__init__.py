"""Panda — the first microservice in the fullstackfordevops cluster.

Panda is a Flask service for learning how a web server works, one API at
a time. This module is the app factory: create_app() builds the Flask
application, loads config, registers blueprints, and installs JSON error
handlers so every response — success or failure — is clean JSON.
"""
from flask import Flask, jsonify

from .auth import auth_bp
from .config import Config
from .cookies import cookies_bp
from .echo import echo_bp
from .protected import protected_bp
from .public import public_bp
from .sessions import sessions_bp
from .tokens import tokens_bp
from .webtest import webtest_bp


def create_app(config: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config)

    app.register_blueprint(public_bp)
    app.register_blueprint(echo_bp)
    app.register_blueprint(cookies_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(tokens_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(protected_bp)
    app.register_blueprint(webtest_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error="not found", service="panda"), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify(error="method not allowed", service="panda"), 405

    return app
