"""Database configuration and session dependency for the app.

Uses SQLite and SQLAlchemy ORM. Exposes `get_db` dependency for FastAPI
endpoints (dependency injection) and defines `Base` and `engine` objects.
"""
from __future__ import annotations

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

SQLALCHEMY_DATABASE_URL = "sqlite:///./addresses.db"

# For SQLite, `check_same_thread` must be False when using multiple threads.
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it's closed after use.

    Use in endpoints as: `db: Session = Depends(get_db)`
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
