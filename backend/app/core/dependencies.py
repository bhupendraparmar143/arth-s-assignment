"""Shared FastAPI dependencies (database session & auth dependencies)."""

from app.database.session import get_db

__all__ = ["get_db"]
