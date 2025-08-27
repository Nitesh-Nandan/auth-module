from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserLogin(BaseModel):
    """User login schema."""
    identifier: str = Field(
        ..., 
        description="Email address or phone number",
        examples=["user@example.com", "+1234567890"],
        min_length=1,
        max_length=100
    )
    password: str = Field(
        ..., 
        min_length=6, 
        max_length=128,
        description="User password",
        examples=["securepassword123"]
    )
    
    @field_validator('identifier')
    @classmethod
    def validate_identifier(cls, v):
        """Validate that identifier is either email or phone number."""
        if not v:
            raise ValueError('Identifier cannot be empty')
        if not v.strip():
            raise ValueError('Identifier cannot be whitespace only')
        return v.strip()


class UserLoginResponse(BaseModel):
    """User login response schema."""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(..., description="Token type (usually 'bearer')")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user_id: UUID = Field(..., description="User ID")
    email: Optional[str] = Field(None, description="User email address")
    name: str = Field(..., description="User's full name")
    role: str = Field(..., description="User's role")


class TokenRefresh(BaseModel):
    """Token refresh schema."""
    refresh_token: str = Field(..., description="Valid refresh token")


class TokenRefreshResponse(BaseModel):
    """Token refresh response schema."""
    access_token: str = Field(..., description="New JWT access token")
    token_type: str = Field(..., description="Token type (usually 'bearer')")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class TokenData(BaseModel):
    """Token data schema."""
    user_id: Optional[UUID] = Field(None, description="User ID from token")
    token_type: Optional[str] = Field(None, description="Token type")


class ChangePassword(BaseModel):
    """Change password schema."""
    current_password: str = Field(..., min_length=6, max_length=128, description="Current password")
    new_password: str = Field(..., min_length=6, max_length=128, description="New password")
    
    @field_validator('new_password')
    @classmethod
    def validate_new_password(cls, v):
        """Validate new password is different from current password."""
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v


class ForgotPassword(BaseModel):
    """Forgot password schema."""
    email: EmailStr = Field(..., description="User's email address")


class ResetPassword(BaseModel):
    """Reset password schema."""
    token: str = Field(..., description="Password reset token")
    new_password: str = Field(..., min_length=6, max_length=128, description="New password")


class AdminPasswordReset(BaseModel):
    """Admin password reset schema."""
    user_id: UUID = Field(
        ..., 
        description="User ID whose password should be reset"
    )
    new_password: str = Field(
        ..., 
        min_length=6, 
        max_length=128,
        description="New password",
        examples=["newsecurepassword123"]
    )
    
    @field_validator('new_password')
    @classmethod
    def validate_new_password(cls, v):
        """Validate new password strength."""
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v


class AdminPasswordResetResponse(BaseModel):
    """Admin password reset response schema."""
    message: str = Field(..., description="Response message")
    user_id: UUID = Field(..., description="User ID whose password was reset")


class LogoutResponse(BaseModel):
    """Logout response schema."""
    message: str = Field(..., description="Logout confirmation message")
    user_id: UUID = Field(..., description="User ID that was logged out")


class RoleBase(BaseModel):
    """Base role schema."""
    role_name: str = Field(..., min_length=1, max_length=50, description="Role name")
    description: Optional[str] = Field(None, max_length=200, description="Role description")


class RoleCreate(RoleBase):
    """Role creation schema."""


class RoleUpdate(RoleBase):
    """Role update schema."""
    role_name: Optional[str] = Field(None, min_length=1, max_length=50, description="Role name")
    description: Optional[str] = Field(None, max_length=200, description="Role description")


class Role(RoleBase):
    """Role schema."""
    id: int = Field(..., description="Role ID")
    created_at: datetime = Field(..., description="Role creation timestamp")
    updated_at: datetime = Field(..., description="Role last update timestamp")
    
    class Config:
        from_attributes = True


class PermissionBase(BaseModel):
    """Base permission schema."""
    permission_name: str = Field(..., min_length=1, max_length=100, description="Permission name")
    description: Optional[str] = Field(None, max_length=200, description="Permission description")


class PermissionCreate(PermissionBase):
    """Permission creation schema."""


class PermissionUpdate(PermissionBase):
    """Permission update schema."""
    permission_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Permission name")
    description: Optional[str] = Field(None, max_length=200, description="Permission description")


class Permission(PermissionBase):
    """Permission schema."""
    id: int = Field(..., description="Permission ID")
    created_at: datetime = Field(..., description="Permission creation timestamp")
    updated_at: datetime = Field(..., description="Permission last update timestamp")
    
    class Config:
        from_attributes = True


class RoleWithPermissions(Role):
    """Role with permissions schema."""
    permissions: List[Permission] = Field(default_factory=list, description="List of permissions for this role")


class JWTTokenBase(BaseModel):
    """Base JWT token schema."""
    token_type: str = Field(..., description="Token type (access/refresh)")
    is_revoked: bool = Field(default=False, description="Whether the token is revoked")
    expires_at: datetime = Field(..., description="Token expiration timestamp")


class JWTTokenCreate(JWTTokenBase):
    """JWT token creation schema."""
    token_hash: str = Field(..., description="Hashed token value")
    user_id: UUID = Field(..., description="User ID associated with the token")


class JWTToken(JWTTokenBase):
    """JWT token schema."""
    id: int = Field(..., description="Token ID")
    token_hash: str = Field(..., description="Hashed token value")
    user_id: UUID = Field(..., description="User ID associated with the token")
    created_at: datetime = Field(..., description="Token creation timestamp")
    revoked_at: Optional[datetime] = Field(None, description="Token revocation timestamp")
    
    class Config:
        from_attributes = True 