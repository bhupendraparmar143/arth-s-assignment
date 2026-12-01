"""SQLAlchemy database engine configuration and connectivity checks."""

from sqlalchemy import Engine, create_engine, text

from app.core.config import get_settings


def create_db_engine(database_url: str | None = None) -> Engine:
    """Create a configured SQLAlchemy engine for PostgreSQL or SQLite."""
    url = database_url or get_settings().DATABASE_URL
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}

    return create_engine(
        url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


engine = create_db_engine()


def check_database_connection() -> bool:
    """Verify database connectivity with a lightweight SELECT 1 query."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
