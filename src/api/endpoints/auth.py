
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.schemas.auth import (
    ChangePassword,
    LogoutResponse,
    TokenRefresh,
    TokenRefreshResponse,
    UserLogin,
    UserLoginResponse,
    AdminPasswordReset,
    AdminPasswordResetResponse,
)
from src.schemas.user import User, UserCreate
from src.services.auth_service import AuthService, get_current_user
from src.services.service_factory import get_auth_service, get_user_service
from src.services.user_service import UserService

router = APIRouter(tags=["Authentication"])

# HTTP Bearer scheme for simple token authentication
security = HTTPBearer()


@router.post("/login", response_model=UserLoginResponse)
def login(
    user_credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
    user_service: UserService = Depends(get_user_service)
):
    """
    User login endpoint.
    
    Accepts either email address or phone number as identifier.
    Returns access token, refresh token, and user information.
    
    Examples:
    - Login with email: {"identifier": "user@example.com", "password": "password123"}
    - Login with phone: {"identifier": "+1234567890", "password": "password123"}
    """
    try:
        # Authenticate user and get tokens
        login_result = auth_service.login_user(user_credentials)
        
        # Get user details
        user = user_service.get_user(login_result["user_id"])
        
        return UserLoginResponse(
            access_token=login_result["access_token"],
            refresh_token=login_result["refresh_token"],
            token_type=login_result["token_type"],
            expires_in=login_result["expires_in"],
            user_id=user.user_id,
            email=user.email,
            name=user.name,
            role=user.role.role_name if user.role else "user"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Login failed: {str(e)}"
        )


@router.post("/register", response_model=UserLoginResponse)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    User registration endpoint.
    
    Creates a new user and returns access token, refresh token, and user information.
    Users can register with either email, phone number, or both.
    """
    try:
        # Create services with the same database session
        auth_service = AuthService(db)
        user_service = UserService(db)
        
        # Start transaction
        db.begin()
        
        try:
            # Create user using user service
            user = user_service.create_user(user_data)
            
            # Determine the identifier to use for login
            # Prefer email if available, otherwise use mobile number
            identifier = user_data.email if user_data.email else user_data.mobile_number
            
            # Create login credentials for the new user
            login_credentials = UserLogin(
                identifier=identifier,
                password=user_data.password
            )
            
            # Login the user to get tokens
            login_result = auth_service.login_user(login_credentials)
            
            # Commit transaction
            db.commit()
            
            return UserLoginResponse(
                access_token=login_result["access_token"],
                refresh_token=login_result["refresh_token"],
                token_type=login_result["token_type"],
                expires_in=login_result["expires_in"],
                user_id=user.user_id,
                email=user.email,
                name=user.name,
                role=user.role.role_name if user.role else "user"
            )
            
        except Exception as e:
            # Rollback transaction on error
            db.rollback()
            raise e
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/refresh", response_model=TokenRefreshResponse)
def refresh_token(
    refresh_data: TokenRefresh,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Refresh access token using refresh token.
    
    Returns a new access token if the refresh token is valid.
    """
    try:
        refresh_result = auth_service.refresh_access_token(refresh_data.refresh_token)
        
        return TokenRefreshResponse(
            access_token=refresh_result["access_token"],
            token_type=refresh_result["token_type"],
            expires_in=refresh_result["expires_in"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token refresh failed: {str(e)}"
        )


@router.post("/change-password", response_model=dict)
def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Change user password.
    
    Requires current password verification.
    """
    try:
        auth_service.change_password(
            user_id=current_user.user_id,
            current_password=password_data.current_password,
            new_password=password_data.new_password
        )
        
        return {"message": "Password changed successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Password change failed: {str(e)}"
        )


@router.post("/logout", response_model=LogoutResponse)
def logout(
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Logout user.
    
    Invalidates the current access token.
    """
    try:
        auth_service.logout_user(current_user.user_id)
        
        return LogoutResponse(
            message="Logged out successfully",
            user_id=current_user.user_id
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout failed: {str(e)}"
        )


@router.post("/admin/reset-password", response_model=AdminPasswordResetResponse)
def admin_reset_password(
    reset_data: AdminPasswordReset,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Admin password reset endpoint.
    
    Allows administrators to reset user passwords without knowing the current password.
    """
    try:
        # Check if current user has admin role
        if not current_user.role or current_user.role.role_name.lower() not in ["admin", "administrator"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to reset passwords"
            )
        
        auth_service.admin_reset_password(
            target_user_id=reset_data.user_id,
            new_password=reset_data.new_password
        )
        
        return AdminPasswordResetResponse(
            message="Password reset successfully",
            user_id=reset_data.user_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Password reset failed: {str(e)}"
        )


@router.get("/me", response_model=User)
def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user information.
    
    Returns the authenticated user's profile information.
    """
    return current_user 

