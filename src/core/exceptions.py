"""
Custom exceptions and error handling for the application.
"""
import logging
import traceback
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, NoResultFound, SQLAlchemyError

# Configure logging
logger = logging.getLogger(__name__)

class BaseAppException(Exception):
    """Base exception for application errors."""
    
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

class DatabaseError(BaseAppException):
    """Database-related errors."""
    
    def __init__(self, message: str = "Database operation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=500, details=details)

class ValidationError(BaseAppException):
    """Data validation errors."""
    
    def __init__(self, message: str = "Validation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=400, details=details)

class AuthenticationError(BaseAppException):
    """Authentication-related errors."""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=401, details=details)

class AuthorizationError(BaseAppException):
    """Authorization-related errors."""
    
    def __init__(self, message: str = "Access denied", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=403, details=details)

class NotFoundError(BaseAppException):
    """Resource not found errors."""
    
    def __init__(self, message: str = "Resource not found", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=404, details=details)

class ConflictError(BaseAppException):
    """Resource conflict errors."""
    
    def __init__(self, message: str = "Resource conflict", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status_code=409, details=details)

def log_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> None:
    """Log error with context information."""
    error_context = {
        "error_type": type(error).__name__,
        "error_message": str(error),
        "traceback": traceback.format_exc(),
        "context": context or {}
    }
    
    logger.error(f"Application error: {error_context}")

def handle_database_error(error: SQLAlchemyError, context: Optional[Dict[str, Any]] = None) -> HTTPException:
    """Handle database errors and return appropriate HTTP response."""
    log_error(error, context)
    
    error_message = str(error).lower()
    
    if isinstance(error, IntegrityError):
        # Handle unique constraint violations
        if "duplicate key" in error_message or "already exists" in error_message:
            # Parse the specific constraint that was violated
            detail = parse_integrity_error_detail(error)
            return HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=detail
            )
        
        # Handle foreign key constraint violations
        if "foreign key" in error_message:
            detail = parse_foreign_key_error(error)
            return HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=detail
            )
        
        # Handle not null constraint violations
        if "not null" in error_message:
            detail = parse_not_null_error(error)
            return HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=detail
            )
        
        # Handle check constraint violations
        if "check" in error_message:
            detail = parse_check_constraint_error(error)
            return HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=detail
            )
        
        # Generic integrity error
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Data integrity violation: {parse_generic_integrity_error(error)}"
        )
    
    if isinstance(error, NoResultFound):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    
    # Generic database error
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Database operation failed"
    )

def parse_integrity_error_detail(error: IntegrityError) -> str:
    """Parse integrity error to provide specific field information."""
    error_message = str(error)
    
    # Handle unique constraint violations
    if "duplicate key value violates unique constraint" in error_message:
        # Extract table and constraint information
        if "lok_sabha_number" in error_message:
            return "Lok Sabha number already exists. Please use a different number."
        elif "lok_sabha_id" in error_message:
            return "Lok Sabha ID already exists. Please use a different ID."
        elif "state_code" in error_message:
            return "State code already exists. Please use a different state code."
        elif "campaign_name" in error_message:
            return "Campaign name already exists. Please use a different name."
        elif "email" in error_message:
            return "Email address already exists. Please use a different email."
        elif "mobile_number" in error_message:
            return "Mobile number already exists. Please use a different mobile number."
        elif "epic_no" in error_message:
            return "EPIC number already exists. Please use a different EPIC number."
        elif "booth_id" in error_message:
            return "Booth ID already exists. Please use a different booth ID."
        elif "vidhan_sabha_id" in error_message:
            return "Vidhan Sabha ID already exists. Please use a different ID."
        else:
            return "A record with this information already exists. Please check your data and try again."
    
    return "Resource already exists"

def parse_foreign_key_error(error: IntegrityError) -> str:
    """Parse foreign key constraint violations."""
    error_message = str(error)
    
    if "election_id" in error_message:
        return "Referenced election does not exist. Please provide a valid election ID."
    elif "lok_sabha_id" in error_message:
        return "Referenced Lok Sabha does not exist. Please provide a valid Lok Sabha ID."
    elif "vidhan_sabha_id" in error_message:
        return "Referenced Vidhan Sabha does not exist. Please provide a valid Vidhan Sabha ID."
    elif "campaign_id" in error_message:
        return "Referenced campaign does not exist. Please provide a valid campaign ID."
    elif "user_id" in error_message:
        return "Referenced user does not exist. Please provide a valid user ID."
    elif "role_id" in error_message:
        return "Referenced role does not exist. Please provide a valid role ID."
    elif "permission_id" in error_message:
        return "Referenced permission does not exist. Please provide a valid permission ID."
    elif "booth_id" in error_message:
        return "Referenced booth does not exist. Please provide a valid booth ID."
    elif "task_id" in error_message:
        return "Referenced task does not exist. Please provide a valid task ID."
    else:
        return "Referenced resource does not exist. Please check your data and try again."

def parse_not_null_error(error: IntegrityError) -> str:
    """Parse not null constraint violations."""
    error_message = str(error)
    
    if "lok_sabha_name" in error_message:
        return "Lok Sabha name is required and cannot be empty."
    elif "state" in error_message:
        return "State is required and cannot be empty."
    elif "state_code" in error_message:
        return "State code is required and cannot be empty."
    elif "campaign_name" in error_message:
        return "Campaign name is required and cannot be empty."
    elif "candidate_contact_number" in error_message:
        return "Candidate contact number is required and cannot be empty."
    elif "password_hash" in error_message:
        return "Password is required and cannot be empty."
    elif "name" in error_message:
        return "Name is required and cannot be empty."
    elif "role_name" in error_message:
        return "Role name is required and cannot be empty."
    elif "permission_name" in error_message:
        return "Permission name is required and cannot be empty."
    elif "booth_id" in error_message:
        return "Booth ID is required and cannot be empty."
    elif "vidhan_sabha_id" in error_message:
        return "Vidhan Sabha ID is required and cannot be empty."
    elif "election_id" in error_message:
        return "Election ID is required and cannot be empty."
    else:
        return "Required field is missing. Please check your data and try again."

def parse_check_constraint_error(error: IntegrityError) -> str:
    """Parse check constraint violations."""
    error_message = str(error)
    
    if "total_voters" in error_message:
        return "Total voters must be a positive number."
    elif "total_booths" in error_message:
        return "Total booths must be a positive number."
    elif "total_vidhan_sabha" in error_message:
        return "Total Vidhan Sabha must be a positive number."
    elif "male_voters" in error_message or "female_voters" in error_message or "other_voters" in error_message:
        return "Voter counts must be non-negative numbers."
    elif "latitude" in error_message or "longitude" in error_message:
        return "Latitude and longitude must be within valid ranges (-90 to 90 for latitude, -180 to 180 for longitude)."
    else:
        return "Data does not meet validation requirements. Please check your data and try again."

def parse_generic_integrity_error(error: IntegrityError) -> str:
    """Parse generic integrity errors."""
    error_message = str(error)
    
    # Try to extract table name
    if "table" in error_message:
        # Look for table name in the error
        import re
        table_match = re.search(r'table "([^"]+)"', error_message)
        if table_match:
            table_name = table_match.group(1)
            return f"Data validation failed for table '{table_name}'. Please check your input data."
    
    return "Data validation failed. Please check your input data and try again."

def handle_validation_error(error: ValidationError, context: Optional[Dict[str, Any]] = None) -> HTTPException:
    """Handle validation errors and return appropriate HTTP response."""
    log_error(error, context)
    
    # Parse validation errors to provide more specific information
    detailed_errors = []
    for validation_error in error.errors():
        field_name = validation_error.get('loc', ['unknown'])[-1] if validation_error.get('loc') else 'unknown'
        error_type = validation_error.get('type', 'validation_error')
        error_msg = validation_error.get('msg', 'Validation failed')
        
        # Provide more user-friendly error messages
        if error_type == 'missing':
            detailed_errors.append(f"Field '{field_name}' is required but missing")
        elif error_type == 'value_error':
            if 'email' in field_name.lower():
                detailed_errors.append(f"Field '{field_name}' must be a valid email address")
            elif 'url' in field_name.lower():
                detailed_errors.append(f"Field '{field_name}' must be a valid URL")
            elif 'uuid' in field_name.lower():
                detailed_errors.append(f"Field '{field_name}' must be a valid UUID")
            else:
                detailed_errors.append(f"Field '{field_name}' has an invalid value: {error_msg}")
        elif error_type == 'type_error':
            detailed_errors.append(f"Field '{field_name}' must be of type {validation_error.get('expected_type', 'unknown')}")
        elif error_type == 'value_error.any_str.min_length':
            detailed_errors.append(f"Field '{field_name}' must be at least {validation_error.get('ctx', {}).get('min_length', 'unknown')} characters long")
        elif error_type == 'value_error.any_str.max_length':
            detailed_errors.append(f"Field '{field_name}' must be no more than {validation_error.get('ctx', {}).get('max_length', 'unknown')} characters long")
        elif error_type == 'value_error.number.ge':
            detailed_errors.append(f"Field '{field_name}' must be greater than or equal to {validation_error.get('ctx', {}).get('ge', 'unknown')}")
        elif error_type == 'value_error.number.le':
            detailed_errors.append(f"Field '{field_name}' must be less than or equal to {validation_error.get('ctx', {}).get('le', 'unknown')}")
        elif error_type == 'value_error.number.gt':
            detailed_errors.append(f"Field '{field_name}' must be greater than {validation_error.get('ctx', {}).get('gt', 'unknown')}")
        elif error_type == 'value_error.number.lt':
            detailed_errors.append(f"Field '{field_name}' must be less than {validation_error.get('ctx', {}).get('lt', 'unknown')}")
        else:
            detailed_errors.append(f"Field '{field_name}': {error_msg}")
    
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail={
            "message": "Validation failed",
            "errors": detailed_errors,
            "raw_errors": error.errors()  # Keep raw errors for debugging
        }
    )

def handle_generic_error(error: Exception, context: Optional[Dict[str, Any]] = None) -> HTTPException:
    """Handle generic errors and return appropriate HTTP response."""
    log_error(error, context)
    
    # Provide more specific error messages based on error type
    error_type = type(error).__name__
    
    if "connection" in str(error).lower() or "timeout" in str(error).lower():
        return HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service temporarily unavailable. Please try again later."
        )
    elif "permission" in str(error).lower() or "access" in str(error).lower():
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. You don't have permission to perform this action."
        )
    elif "not found" in str(error).lower():
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The requested resource was not found."
        )
    elif "validation" in str(error).lower():
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(error)}"
        )
    else:
        # For development, provide more details
        import os
        if os.getenv('ENVIRONMENT', 'development') == 'development':
            return HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Internal server error: {error_type} - {str(error)}"
            )
        else:
            return HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error. Please contact support if the problem persists."
            ) 