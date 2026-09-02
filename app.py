"""Compatibility entry point for `uvicorn app:app`."""

from backend.app.main import app

__all__ = ["app"]
