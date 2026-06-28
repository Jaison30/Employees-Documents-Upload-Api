"""ASGI shim so supervisor's `uvicorn server:app` command can serve the Django app."""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from config.asgi import application as app  # noqa: E402,F401
