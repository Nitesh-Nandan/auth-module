"""
Common Service Factory for all application services.
Provides centralized service creation and dependency injection.
"""
from typing import Any, Dict, Type, Optional
import logging

from fastapi import Depends
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.services.auth_service import AuthService
from src.services.user_service import UserService

logger = logging.getLogger(__name__)


class ServiceFactory:
    """Common factory for creating all application services."""
    
    def __init__(self):
        self._services: Dict[str, Type] = {
            'user': UserService,
            'auth': AuthService,
        }
        self._instances: Dict[str, Any] = {}
    
    def create_service(self, service_name: str, db: Session) -> Any:
        """Create a service instance by name."""
        if service_name not in self._services:
            available_services = list(self._services.keys())
            raise ValueError(
                f"Service '{service_name}' not found. "
                f"Available services: {available_services}"
            )
        
        try:
            service_class = self._services[service_name]
            return service_class(db)
        except Exception as e:
            logger.error(f"Failed to create service '{service_name}': {e}")
            raise RuntimeError(f"Service creation failed: {e}")
    
    def get_user_service(self, db: Session) -> UserService:
        """Get UserService instance."""
        return self.create_service('user', db)
    
    def get_auth_service(self, db: Session) -> AuthService:
        """Get AuthService instance."""
        return self.create_service('auth', db)
    
    def register_service(self, name: str, service_class: Type) -> None:
        """Register a new service class."""
        if name in self._services:
            logger.warning(f"Service '{name}' is already registered, overwriting")
        self._services[name] = service_class
        logger.info(f"Service '{name}' registered successfully")
    
    def get_available_services(self) -> list[str]:
        """Get list of available service names."""
        return list(self._services.keys())


# Global service factory instance (singleton)
_service_factory: Optional[ServiceFactory] = None


def get_service_factory() -> ServiceFactory:
    """Get the global service factory instance."""
    global _service_factory
    if _service_factory is None:
        _service_factory = ServiceFactory()
    return _service_factory


# Dependency injection functions for FastAPI
def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency to get UserService instance."""
    factory = get_service_factory()
    return factory.get_user_service(db)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Dependency to get AuthService instance."""
    factory = get_service_factory()
    return factory.get_auth_service(db)


# Generic service getter (for dynamic service creation)
def get_service(service_name: str, db: Session = Depends(get_db)) -> Any:
    """Generic dependency to get any service by name."""
    factory = get_service_factory()
    return factory.create_service(service_name, db) 