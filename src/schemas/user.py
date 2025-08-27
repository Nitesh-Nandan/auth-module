"""
User schemas for API requests and responses.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, EmailStr, field_validator, model_validator
from uuid import UUID
from decimal import Decimal


class Role(BaseModel):
    """Role schema."""
    id: int
    role_name: str
    
    class Config:
        from_attributes = True


class UserBase(BaseModel):
    """Base user schema."""
    email: Optional[EmailStr] = None
    mobile_number: Optional[str] = None
    name: str
    is_active: bool = True


class UserCreate(UserBase):
    """User creation schema."""
    password: str
    role_id: int
    
    @model_validator(mode='after')
    def validate_contact_info(self):
        """Ensure at least one of email or mobile_number is provided."""
        if not self.email and not self.mobile_number:
            raise ValueError('Either email or mobile number must be provided')
        return self
    
    @field_validator('mobile_number')
    @classmethod
    def validate_mobile_number(cls, v):
        """Validate mobile number format if provided."""
        if v is not None and v.strip():
            # Basic validation - you can enhance this based on your requirements
            if not v.isdigit() or len(v) < 10:
                raise ValueError('Mobile number must contain only digits and be at least 10 characters long')
        return v


class UserUpdate(BaseModel):
    """User update schema - all fields optional for partial updates."""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile_number: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None
    role_id: Optional[int] = None
    
    @field_validator('mobile_number')
    @classmethod
    def validate_mobile_number(cls, v):
        """Validate mobile number format if provided."""
        if v is not None and v.strip():
            # Basic validation - you can enhance this based on your requirements
            if not v.isdigit() or len(v) < 10:
                raise ValueError('Mobile number must contain only digits and be at least 10 characters long')
        return v
    
    class Config:
        extra = "ignore"  # Ignore extra fields
        validate_assignment = True


class User(UserBase):
    """User schema."""
    user_id: UUID
    role: Role
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserInDB(User):
    """User schema with hashed password."""
    password_hash: str


class UserLocationBase(BaseModel):
    """Base user location schema."""
    latitude: Decimal
    longitude: Decimal

class UserLocationCreate(UserLocationBase):
    """User location creation schema."""

class UserLocationUpdate(UserLocationBase):
    """User location update schema."""

class UserLocation(UserLocationBase):
    """User location schema."""
    id: int
    user_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Response schema for user list."""
    users: List[User]
    total: int
    page: int
    size: int
    pages: int


class UserSearch(BaseModel):
    """User search parameters."""
    name: Optional[str] = None
    email: Optional[str] = None
    mobile_number: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[bool] = None
    page: int = 1
    size: int = 10


class UserBulkCreate(BaseModel):
    """Bulk user creation schema."""
    users: List[UserCreate]


class UserBulkResponse(BaseModel):
    """Response schema for bulk user creation."""
    created: List[User]
    failed: List[Dict[str, Any]]
    total_created: int
    total_failed: int


class UserStatistics(BaseModel):
    """User statistics schema."""
    total_users: int
    active_users: int
    inactive_users: int
    users_by_role: Dict[str, int]


class UsersOverviewStats(BaseModel):
    """Users overview statistics schema."""
    total_users: int
    active_users: int
    inactive_users: int
    users_created_today: int
    users_created_this_week: int
    users_created_this_month: int


class UserActivityStats(BaseModel):
    """User activity statistics schema."""
    user_id: UUID
    last_login: Optional[datetime] = None
    login_count: int = 0
    is_online: bool = False


class UserPreferences(BaseModel):
    """User preferences schema."""
    user_id: UUID
    theme: str = "light"
    language: str = "en"
    notifications_enabled: bool = True
    email_notifications: bool = True
    sms_notifications: bool = False


class UserPreferencesUpdate(BaseModel):
    """User preferences update schema."""
    theme: Optional[str] = None
    language: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    email_notifications: Optional[bool] = None
    sms_notifications: Optional[bool] = None


class VerificationResponse(BaseModel):
    """User verification response schema."""
    user_id: UUID
    is_verified: bool
    verification_method: str
    verified_at: Optional[datetime] = None


# ============================================================================
# USER LOCATIONS API SCHEMAS
# ============================================================================

class UserLocationResponse(BaseModel):
    """User location response for the locations API."""
    user_id: str
    role: str
    location: Dict[str, float]
    
    class Config:
        from_attributes = True


class Boundaries(BaseModel):
    """Geographic boundaries."""
    northWest: Dict[str, float]
    southEast: Dict[str, float]


class UserLocationsResponse(BaseModel):
    """Response schema for user locations API."""
    boundaries: Boundaries
    users: List[UserLocationResponse]
    total: int
    skip: int
    limit: int 