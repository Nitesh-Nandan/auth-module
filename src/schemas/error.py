"""
Error response schemas for API responses.
"""
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Error detail information."""
    field: Optional[str] = None
    message: str
    value: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[List[ErrorDetail]] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    path: Optional[str] = Field(None, description="Request path")
    method: Optional[str] = Field(None, description="HTTP method")
    status_code: int = Field(..., description="HTTP status code")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid input data",
                "details": [
                    {
                        "field": "email",
                        "message": "Invalid email format",
                        "value": "invalid-email"
                    }
                ],
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/auth/register",
                "method": "POST",
                "status_code": 422
            }
        }


class DatabaseErrorResponse(ErrorResponse):
    """Database error response."""
    error: str = Field(default="DatabaseError", description="Error type")
    message: str = Field(default="Database operation failed", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "DatabaseError",
                "message": "Database operation failed",
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/users",
                "method": "POST",
                "status_code": 500
            }
        }


class AuthenticationErrorResponse(ErrorResponse):
    """Authentication error response."""
    error: str = Field(default="AuthenticationError", description="Error type")
    message: str = Field(default="Authentication failed", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "AuthenticationError",
                "message": "Invalid credentials",
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/auth/login",
                "method": "POST",
                "status_code": 401
            }
        }


class ValidationErrorResponse(ErrorResponse):
    """Validation error response."""
    error: str = Field(default="ValidationError", description="Error type")
    message: str = Field(default="Validation failed", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Validation failed",
                "details": [
                    {
                        "field": "email",
                        "message": "Invalid email format",
                        "value": "invalid-email"
                    }
                ],
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/auth/register",
                "method": "POST",
                "status_code": 422
            }
        }


class NotFoundErrorResponse(ErrorResponse):
    """Not found error response."""
    error: str = Field(default="NotFoundError", description="Error type")
    message: str = Field(default="Resource not found", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "NotFoundError",
                "message": "User not found",
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/users/123",
                "method": "GET",
                "status_code": 404
            }
        }


class ConflictErrorResponse(ErrorResponse):
    """Conflict error response."""
    error: str = Field(default="ConflictError", description="Error type")
    message: str = Field(default="Resource conflict", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ConflictError",
                "message": "User with this email already exists",
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/auth/register",
                "method": "POST",
                "status_code": 409
            }
        }


class InternalServerErrorResponse(ErrorResponse):
    """Internal server error response."""
    error: str = Field(default="InternalServerError", description="Error type")
    message: str = Field(default="Internal server error", description="Error message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "InternalServerError",
                "message": "Internal server error",
                "timestamp": "2023-01-01T00:00:00Z",
                "path": "/api/v1/users",
                "method": "POST",
                "status_code": 500
            }
        } 