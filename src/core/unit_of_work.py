"""
Unit of Work pattern for managing database transactions and repositories.
"""
from typing import Generator
from contextlib import contextmanager
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.repositories.auth_repository import (
    RoleRepository, 
    PermissionRepository, 
    JWTTokenRepository
)
from src.repositories.base import BaseRepository


class UnitOfWork:
    """
    Unit of Work pattern implementation for managing database transactions
    and coordinating multiple repositories.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self._repositories = {}
        self._initialized = False
    
    def _initialize_repositories(self):
        """Initialize all repositories."""
        if self._initialized:
            return
        
        # Initialize repositories
        self._repositories['roles'] = RoleRepository(self.db)
        self._repositories['permissions'] = PermissionRepository(self.db)
        self._repositories['jwt_tokens'] = JWTTokenRepository(self.db)
        
        self._initialized = True
    
    def get_repository(self, name: str) -> BaseRepository:
        """Get a repository by name."""
        self._initialize_repositories()
        
        if name not in self._repositories:
            raise ValueError(f"Repository '{name}' not found. Available: {list(self._repositories.keys())}")
        
        return self._repositories[name]
    
    @property
    def roles(self) -> RoleRepository:
        """Get roles repository."""
        return self.get_repository('roles')
    
    @property
    def permissions(self) -> PermissionRepository:
        """Get permissions repository."""
        return self.get_repository('permissions')
    
    @property
    def jwt_tokens(self) -> JWTTokenRepository:
        """Get JWT tokens repository."""
        return self.get_repository('jwt_tokens')
    
    def commit(self):
        """Commit the current transaction."""
        self.db.commit()
    
    def rollback(self):
        """Rollback the current transaction."""
        self.db.rollback()
    
    def close(self):
        """Close the database session."""
        self.db.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if exc_type is not None:
            # Exception occurred, rollback
            self.rollback()
        else:
            # No exception, commit
            self.commit()
        self.close()


@contextmanager
def get_unit_of_work() -> Generator[UnitOfWork, None, None]:
    """Dependency to get UnitOfWork instance."""
    db = next(get_db())
    uow = UnitOfWork(db)
    try:
        yield uow
    except Exception:
        uow.rollback()
        raise
    finally:
        uow.close()


def get_uow() -> Generator[UnitOfWork, None, None]:
    """Alternative dependency function for UnitOfWork."""
    return get_unit_of_work() 