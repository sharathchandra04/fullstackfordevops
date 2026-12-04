"""Panda configuration — everything environment-specific comes from
environment variables, so the same code runs locally, in Docker, and in
Kubernetes without changes. See .env.example for the shape."""
import os


class Config:
    APP_ENV = os.environ.get("APP_ENV", "local")
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
