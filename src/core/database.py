"""
Database configuration and session management.
"""
from typing import Generator
import logging

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import QueuePool

from src.core.config import settings

logger = logging.getLogger(__name__)

# Create database engine with improved configuration
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
    echo=settings.DEBUG,
    future=True,
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine,
    expire_on_commit=False
)

# Create base class for models
Base = declarative_base()

# DDL prevention (only if configured)
if not getattr(settings, 'ALLOW_DDL', True):
    @event.listens_for(engine, "before_cursor_execute")
    def prevent_ddl_operations(conn, cursor, statement, parameters, context, executemany):
        """Prevent DDL operations while allowing DML."""
        ddl_keywords = ['CREATE', 'DROP', 'ALTER', 'TRUNCATE', 'GRANT', 'REVOKE']
        statement_upper = statement.upper().strip()
        
        for keyword in ddl_keywords:
            if statement_upper.startswith(keyword):
                raise RuntimeError(f"DDL operation '{keyword}' is not allowed")
        
        if 'COMMENT ON' in statement_upper:
            raise RuntimeError("DDL operation 'COMMENT ON' is not allowed")

# Connection event listeners for better monitoring
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas for better performance."""
    if "sqlite" in settings.DATABASE_URL:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_connection, connection_record, connection_proxy):
    """Log connection checkout for debugging."""
    if settings.DEBUG:
        logger.debug("Database connection checked out")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_connection, connection_record):
    """Log connection checkin for debugging."""
    if settings.DEBUG:
        logger.debug("Database connection checked in")


def get_db() -> Generator[Session, None, None]:
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close() 