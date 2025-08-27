from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.models.auth import JWTToken, Permission, Role
from .base import BaseRepository


class RoleRepository(BaseRepository[Role, dict, dict]):
    """Role repository."""
    
    def __init__(self, db: Session):
        super().__init__(Role, db)
    
    def get_by_name(self, role_name: str) -> Optional[Role]:
        """Get role by name."""
        return self.db.query(Role).filter(Role.role_name == role_name).first()
    
    def get_with_permissions(self, role_id: int) -> Optional[Role]:
        """Get role with permissions."""
        return self.db.query(Role).filter(Role.id == role_id).first()


class PermissionRepository(BaseRepository[Permission, dict, dict]):
    """Permission repository."""
    
    def __init__(self, db: Session):
        super().__init__(Permission, db)
    
    def get_by_name(self, permission_name: str) -> Optional[Permission]:
        """Get permission by name."""
        return self.db.query(Permission).filter(Permission.permission_name == permission_name).first()
    
    def get_by_role(self, role_id: int) -> List[Permission]:
        """Get permissions by role."""
        role = self.db.query(Role).filter(Role.id == role_id).first()
        return role.permissions if role else []


class JWTTokenRepository(BaseRepository[JWTToken, dict, dict]):
    """JWT token repository."""
    
    def __init__(self, db: Session):
        super().__init__(JWTToken, db)
    
    def store_token(self, token_hash: str, user_id: UUID, token_type: str, expires_at: datetime) -> JWTToken:
        """Store a new JWT token."""
        token = JWTToken(
            token_hash=token_hash,
            user_id=user_id,
            token_type=token_type,
            expires_at=expires_at,
            is_revoked=False,
            created_at=datetime.utcnow()
        )
        self.db.add(token)
        self.db.commit()
        self.db.refresh(token)
        return token
    
    def get_token_by_hash(self, token_hash: str) -> Optional[JWTToken]:
        """Get token by hash."""
        return self.db.query(JWTToken).filter(JWTToken.token_hash == token_hash).first()
    
    def get_active_tokens_by_user(self, user_id: UUID) -> List[JWTToken]:
        """Get active tokens for a user."""
        return self.db.query(JWTToken).filter(
            JWTToken.user_id == user_id,
            JWTToken.is_revoked == False,
            JWTToken.expires_at > datetime.utcnow()
        ).all()
    
    def revoke_token(self, token_hash: str) -> Optional[JWTToken]:
        """Revoke a token."""
        token = self.get_token_by_hash(token_hash)
        if token:
            token.is_revoked = True
            token.revoked_at = datetime.utcnow()
            self.db.add(token)
            self.db.commit()
            self.db.refresh(token)
        return token
    
    def revoke_all_user_tokens(self, user_id: UUID) -> int:
        """Revoke all tokens for a user."""
        result = self.db.query(JWTToken).filter(
            JWTToken.user_id == user_id,
            JWTToken.is_revoked == False
        ).update({
            JWTToken.is_revoked: True,
            JWTToken.revoked_at: datetime.utcnow()
        })
        self.db.commit()
        return result
    
    def cleanup_expired_tokens(self) -> int:
        """Clean up expired tokens."""
        result = self.db.query(JWTToken).filter(
            JWTToken.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()
        return result 