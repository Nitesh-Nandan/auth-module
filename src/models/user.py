"""
User model for database operations.
"""

from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .base import BaseModel
import uuid


class User(BaseModel):
    """User model."""
    
    __tablename__ = "user"
    
    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(100), unique=True, nullable=True, index=True)
    mobile_number = Column(String(20), unique=True, nullable=True, index=True)
    password_hash = Column(Text, nullable=False)
    name = Column(String(100), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    role = relationship("Role", back_populates="users")
    location = relationship("UserLocation", back_populates="user", uselist=False, cascade="all, delete-orphan")
    tokens = relationship("JWTToken", back_populates="user", cascade="all, delete-orphan")


class UserLocation(BaseModel):
    """User Location model."""
    
    __tablename__ = "user_location"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)
    latitude = Column(Numeric(9, 6), nullable=False)
    longitude = Column(Numeric(9, 6), nullable=False)
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="location") 