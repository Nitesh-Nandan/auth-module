"""
Application configuration settings.
"""
from typing import List, Union

from pydantic import field_validator, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env", 
        case_sensitive=True,
        env_file_encoding='utf-8'
    )

    PROJECT_NAME: str = "Auth Module"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database
    DATABASE_URL: str = ""
    
    # Database DDL Control
    ALLOW_DDL: bool = True  # Set to False to restrict DDL operations
    DDL_MODE: str = "strict"  # Options: "strict", "warn", "log"
    
    # Database Connection Pool Settings
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600

    # Security
    SECRET_KEY: str = ""  # Must be set via environment variable
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 24 * 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    @field_validator("SECRET_KEY")
    def validate_secret_key(cls, v: str) -> str:
        """Validate that SECRET_KEY is properly set."""
        if not v or v == "your-secret-key-here":
            raise ValueError(
                "SECRET_KEY must be set via environment variable. "
                "Generate a secure key using: "
                "python -c 'import secrets; print(secrets.token_urlsafe(32))'"
            )
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    @field_validator("DDL_MODE")
    def validate_ddl_mode(cls, v: str) -> str:
        allowed_modes = ["strict", "warn", "log"]
        if v not in allowed_modes:
            raise ValueError(f"DDL_MODE must be one of {allowed_modes}")
        return v

    @field_validator("DATABASE_URL")
    def validate_database_url(cls, v: str) -> str:
        """Validate database URL format."""
        if not v:
            raise ValueError("DATABASE_URL must be set")
        if not any(prefix in v.lower() for prefix in ["postgresql://", "mysql://", "sqlite://"]):
            raise ValueError("DATABASE_URL must be a valid database connection string")
        return v

    @field_validator("ENVIRONMENT")
    def validate_environment(cls, v: str) -> str:
        """Validate environment setting."""
        allowed_environments = ["development", "staging", "production", "testing"]
        if v not in allowed_environments:
            raise ValueError(f"ENVIRONMENT must be one of {allowed_environments}")
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.ENVIRONMENT == "production"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.ENVIRONMENT == "testing"


# Create settings instance
settings = Settings()

# Environment-specific overrides
if settings.is_production:
    settings.DEBUG = False
    settings.ALLOW_DDL = False
    settings.DB_POOL_SIZE = 10
    settings.DB_MAX_OVERFLOW = 20
elif settings.is_testing:
    settings.DEBUG = True
    settings.ALLOW_DDL = True 