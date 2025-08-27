"""
Authentication service for user authentication and authorization.
"""
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.core.config import settings
from src.core.database import get_db
from src.core.exceptions import (
    AuthenticationError,
    NotFoundError,
)
from src.repositories.auth_repository import JWTTokenRepository
from src.models.user import User as UserModel
from src.schemas.auth import (
    TokenData,
    UserLogin,
)

logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)
security = HTTPBearer()


class AuthService:
    """Authentication service."""
    
    def __init__(self, db: Session):
        self.db = db
        self.token_repository = JWTTokenRepository(db)
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password."""
        return pwd_context.hash(password)
    
    def _hash_token(self, token: str) -> str:
        """Hash a token for storage."""
        import hashlib
        return hashlib.sha256(token.encode()).hexdigest()
    
    def _is_email(self, identifier: str) -> bool:
        """Check if identifier is an email."""
        return "@" in identifier
    
    def _is_phone(self, identifier: str) -> bool:
        """Check if identifier is a phone number."""
        return identifier.isdigit() and len(identifier) >= 10
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create an access token."""
        try:
            to_encode = data.copy()
            if expires_delta:
                expire = datetime.now(timezone.utc) + expires_delta
            else:
                expire = datetime.now(timezone.utc) + timedelta(minutes=self.access_token_expire_minutes)
            
            to_encode.update({"exp": expire, "type": "access"})
            encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
            return encoded_jwt
            
        except Exception as e:
            logger.error(f"Error creating access token: {str(e)}")
            raise AuthenticationError("Failed to create access token")
    
    def create_refresh_token(self, data: dict) -> str:
        """Create a refresh token."""
        try:
            to_encode = data.copy()
            expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
            to_encode.update({"exp": expire, "type": "refresh"})
            encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
            return encoded_jwt
            
        except Exception as e:
            logger.error(f"Error creating refresh token: {str(e)}")
            raise AuthenticationError("Failed to create refresh token")
    
    def verify_token(self, token: str) -> Optional[TokenData]:
        """Verify a token and return token data."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            token_type: str = payload.get("type")
            
            if user_id is None:
                return None
            
            if token_type != "access":
                return None
            
            return TokenData(user_id=user_id, token_type=token_type)
            
        except JWTError:
            return None
    
    def authenticate_user(self, identifier: str, password: str) -> Optional[UserModel]:
        """Authenticate a user by identifier (email or phone) and password."""
        try:
            user = None
            
            # Try to find user by email
            if self._is_email(identifier):
                user = self.db.query(UserModel).filter(UserModel.email == identifier).first()
            
            # Try to find user by phone number
            elif self._is_phone(identifier):
                user = self.db.query(UserModel).filter(UserModel.mobile_number == identifier).first()
            
            if not user:
                return None
            
            if not self.verify_password(password, user.password_hash):
                return None
            
            return user
            
        except SQLAlchemyError as e:
            logger.error(f"Database error during authentication: {str(e)}")
            return None
    
    def login_user(self, user_credentials: UserLogin) -> dict:
        """Authenticate user and return tokens."""
        try:
            # Authenticate user
            user = self.authenticate_user(user_credentials.identifier, user_credentials.password)
            
            if not user:
                raise AuthenticationError("Invalid credentials")
            
            if not user.is_active:
                raise AuthenticationError("User account is deactivated")
            
            # Create tokens
            access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
            access_token = self.create_access_token(
                data={"sub": str(user.user_id)},
                expires_delta=access_token_expires
            )
            
            refresh_token = self.create_refresh_token(
                data={"sub": str(user.user_id)}
            )
            
            # Store refresh token in database
            self.token_repository.store_token(
                token_hash=self._hash_token(refresh_token),
                user_id=user.user_id,
                token_type="refresh",
                expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
            )
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": self.access_token_expire_minutes * 60,
                "user_id": user.user_id
            }
            
        except AuthenticationError:
            raise
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            raise AuthenticationError("Login failed")
    
    def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token."""
        try:
            # Verify refresh token
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            token_type: str = payload.get("type")
            
            if user_id is None or token_type != "refresh":
                raise AuthenticationError("Invalid refresh token")
            
            # Check if token is stored in database
            token_hash = self._hash_token(refresh_token)
            stored_token = self.token_repository.get_token_by_hash(token_hash)
            
            if not stored_token or stored_token.is_revoked:
                raise AuthenticationError("Invalid or revoked refresh token")
            
            # Create new access token
            access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
            access_token = self.create_access_token(
                data={"sub": user_id},
                expires_delta=access_token_expires
            )
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": self.access_token_expire_minutes * 60
            }
            
        except JWTError:
            raise AuthenticationError("Invalid refresh token")
        except Exception as e:
            logger.error(f"Error refreshing token: {str(e)}")
            raise AuthenticationError("Token refresh failed")
    
    def change_password(self, user_id: UUID, current_password: str, new_password: str) -> bool:
        """Change user password."""
        try:
            user = self.db.query(UserModel).filter(UserModel.user_id == user_id).first()
            if not user:
                raise NotFoundError("User not found")
            
            if not self.verify_password(current_password, user.password_hash):
                raise AuthenticationError("Current password is incorrect")
            
            # Hash new password
            new_password_hash = self.get_password_hash(new_password)
            
            # Update password
            user.password_hash = new_password_hash
            user.updated_at = datetime.now(timezone.utc)
            
            self.db.commit()
            
            return True
            
        except (NotFoundError, AuthenticationError):
            raise
        except Exception as e:
            logger.error(f"Error changing password: {str(e)}")
            raise AuthenticationError("Failed to change password")
    
    def logout_user(self, user_id: UUID) -> bool:
        """Logout user by revoking all tokens."""
        try:
            # Revoke all tokens for the user
            self.token_repository.revoke_all_user_tokens(user_id)
            return True
            
        except Exception as e:
            logger.error(f"Error during logout: {str(e)}")
            return False
    
    def admin_reset_password(self, target_user_id: UUID, new_password: str) -> bool:
        """Admin password reset."""
        try:
            user = self.db.query(UserModel).filter(UserModel.user_id == target_user_id).first()
            if not user:
                raise NotFoundError("User not found")
            
            # Hash new password
            new_password_hash = self.get_password_hash(new_password)
            
            # Update password
            user.password_hash = new_password_hash
            user.updated_at = datetime.now(timezone.utc)
            
            self.db.commit()
            
            return True
            
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error during admin password reset: {str(e)}")
            raise AuthenticationError("Failed to reset password")


def get_current_user(
    token: str = Depends(security),
    db: Session = Depends(get_db)
) -> UserModel:
    """Get current authenticated user."""
    try:
        auth_service = AuthService(db)
        token_data = auth_service.verify_token(token.credentials)
        
        if token_data is None:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user = db.query(UserModel).filter(UserModel.user_id == token_data.user_id).first()
        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return user
        
    except Exception as e:
        logger.error(f"Error getting current user: {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) 