"""
Base model with common columns.
"""

from sqlalchemy import Column, DateTime
from sqlalchemy.sql import func

# Import Base from the correct location
from src.core.database import Base


class BaseModel(Base):
    """Base model with common fields."""
    
    __abstract__ = True
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False) 