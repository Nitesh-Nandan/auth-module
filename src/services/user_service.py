"""
User service for business logic operations.
"""
import logging
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException
from passlib.context import CryptContext
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone

from src.schemas.user import (
    UserCreate, UserUpdate, User, UserSearch, UserStatistics, UserListResponse
)
from src.repositories.base import BaseRepository
from src.models.user import User as UserModel, UserLocation as UserLocationModel
from src.core.exceptions import (
    ValidationError, NotFoundError, ConflictError, handle_database_error,
    handle_generic_error
)

logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """User service."""
    
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = BaseRepository(UserModel, db)
        self.location_repository = BaseRepository(UserLocationModel, db)
    
    def _hash_password(self, password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)
    
    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user with business logic validation."""
        try:
            # Validate that at least one of email or mobile_number is provided
            if not user_data.email and not user_data.mobile_number:
                raise ValidationError("Either email or mobile number must be provided")
            
            # Check if user with email already exists (if email is provided)
            if user_data.email:
                existing_user = self.db.query(UserModel).filter(UserModel.email == user_data.email).first()
                if existing_user:
                    raise ConflictError("User with this email already exists")
            
            # Check if user with mobile number already exists (if mobile number is provided)
            if user_data.mobile_number:
                existing_user = self.db.query(UserModel).filter(UserModel.mobile_number == user_data.mobile_number).first()
                if existing_user:
                    raise ConflictError("User with this mobile number already exists")
            
            # Hash the password
            hashed_password = self._hash_password(user_data.password)
            
            # Create user data with hashed password
            user_create_data = UserModel(
                email=user_data.email,
                mobile_number=user_data.mobile_number,
                name=user_data.name,
                password_hash=hashed_password,
                role_id=user_data.role_id,
                is_active=user_data.is_active
            )
            
            # Create user in database
            self.db.add(user_create_data)
            self.db.commit()
            self.db.refresh(user_create_data)
            
            # Convert to response schema
            return User(
                user_id=user_create_data.user_id,
                email=user_create_data.email,
                mobile_number=user_create_data.mobile_number,
                name=user_create_data.name,
                role=user_create_data.role,
                is_active=user_create_data.is_active,
                created_at=user_create_data.created_at,
                updated_at=user_create_data.updated_at
            )
            
        except (ValidationError, ConflictError) as e:
            # Re-raise business logic errors
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except SQLAlchemyError as e:
            # Handle database errors
            error_response = handle_database_error(e, {"operation": "create_user", "user_data": user_data})
            raise error_response
        except Exception as e:
            # Handle unexpected errors
            error_response = handle_generic_error(e, {"operation": "create_user", "user_data": user_data})
            raise error_response
    
    def get_user(self, user_id: UUID) -> User:
        """Get a user by ID."""
        try:
            user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
            if not user:
                raise NotFoundError("User not found")
            
            return User(
                user_id=user.user_id,
                email=user.email,
                mobile_number=user.mobile_number,
                name=user.name,
                role=user.role,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        except NotFoundError as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except SQLAlchemyError as e:
            error_response = handle_database_error(e, {"operation": "get_user", "user_id": user_id})
            raise error_response
        except Exception as e:
            error_response = handle_generic_error(e, {"operation": "get_user", "user_id": user_id})
            raise error_response
    
    def get_users(self, search: UserSearch) -> UserListResponse:
        """Get users with search and pagination."""
        try:
            query = self.db.query(UserModel)
            
            # Apply filters
            if search.name:
                query = query.filter(UserModel.name.ilike(f"%{search.name}%"))
            if search.email:
                query = query.filter(UserModel.email.ilike(f"%{search.email}%"))
            if search.mobile_number:
                query = query.filter(UserModel.mobile_number.ilike(f"%{search.mobile_number}%"))
            if search.role_id is not None:
                query = query.filter(UserModel.role_id == search.role_id)
            if search.is_active is not None:
                query = query.filter(UserModel.is_active == search.is_active)
            
            # Get total count
            total = query.count()
            
            # Apply pagination
            offset = (search.page - 1) * search.size
            users = query.offset(offset).limit(search.size).all()
            
            # Convert to response schema
            user_list = []
            for user in users:
                user_list.append(User(
                    user_id=user.user_id,
                    email=user.email,
                    mobile_number=user.mobile_number,
                    name=user.name,
                    role=user.role,
                    is_active=user.is_active,
                    created_at=user.created_at,
                    updated_at=user.updated_at
                ))
            
            pages = (total + search.size - 1) // search.size
            
            return UserListResponse(
                users=user_list,
                total=total,
                page=search.page,
                size=search.size,
                pages=pages
            )
            
        except SQLAlchemyError as e:
            error_response = handle_database_error(e, {"operation": "get_users", "search": search})
            raise error_response
        except Exception as e:
            error_response = handle_generic_error(e, {"operation": "get_users", "search": search})
            raise error_response
    
    def update_user(self, user_id: UUID, user_data: UserUpdate) -> User:
        """Update a user."""
        try:
            user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
            if not user:
                raise NotFoundError("User not found")
            
            # Update fields if provided
            if user_data.name is not None:
                user.name = user_data.name
            if user_data.email is not None:
                user.email = user_data.email
            if user_data.mobile_number is not None:
                user.mobile_number = user_data.mobile_number
            if user_data.is_active is not None:
                user.is_active = user_data.is_active
            if user_data.role_id is not None:
                user.role_id = user_data.role_id
            if user_data.password is not None:
                user.password_hash = self._hash_password(user_data.password)
            
            user.updated_at = datetime.now(timezone.utc)
            
            self.db.commit()
            self.db.refresh(user)
            
            return User(
                user_id=user.user_id,
                email=user.email,
                mobile_number=user.mobile_number,
                name=user.name,
                role=user.role,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
            
        except NotFoundError as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except SQLAlchemyError as e:
            error_response = handle_database_error(e, {"operation": "update_user", "user_id": user_id, "user_data": user_data})
            raise error_response
        except Exception as e:
            error_response = handle_generic_error(e, {"operation": "update_user", "user_id": user_id, "user_data": user_data})
            raise error_response
    
    def delete_user(self, user_id: UUID) -> bool:
        """Delete a user."""
        try:
            user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
            if not user:
                raise NotFoundError("User not found")
            
            self.db.delete(user)
            self.db.commit()
            
            return True
            
        except NotFoundError as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except SQLAlchemyError as e:
            error_response = handle_database_error(e, {"operation": "delete_user", "user_id": user_id})
            raise error_response
        except Exception as e:
            error_response = handle_generic_error(e, {"operation": "delete_user", "user_id": user_id})
            raise error_response
    
    def get_user_statistics(self) -> UserStatistics:
        """Get user statistics."""
        try:
            total_users = self.db.query(UserModel).count()
            active_users = self.db.query(UserModel).filter(UserModel.is_active == True).count()
            inactive_users = total_users - active_users
            
            # Get users by role
            users_by_role = {}
            roles = self.db.query(UserModel.role_id).distinct().all()
            for role_id in roles:
                role_name = self.db.query(UserModel.role).filter(UserModel.role_id == role_id[0]).first().role.role_name
                count = self.db.query(UserModel).filter(UserModel.role_id == role_id[0]).count()
                users_by_role[role_name] = count
            
            return UserStatistics(
                total_users=total_users,
                active_users=active_users,
                inactive_users=inactive_users,
                users_by_role=users_by_role
            )
            
        except SQLAlchemyError as e:
            error_response = handle_database_error(e, {"operation": "get_user_statistics"})
            raise error_response
        except Exception as e:
            error_response = handle_generic_error(e, {"operation": "get_user_statistics"})
            raise error_response