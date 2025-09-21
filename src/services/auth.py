from typing import Optional
from src.repositories.user import UserRepository
from src.utils.security import verify_password, create_access_token, create_refresh_token, decode_token
from src.common.exceptions.http_exceptions import UnauthorizedException


class AuthService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository


    def authenticate_user(self, email: str, password: str) -> Optional[dict]:
        user = self.user_repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            raise UnauthorizedException("User account is disabled")
        
        access_token = create_access_token({"sub": user.email})
        refresh_token = create_refresh_token({"sub": user.email})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": user
        }


    def refresh_token(self, refresh_token: str) -> Optional[dict]:
        data = decode_token(refresh_token)
        if not data or data.get("type") != "refresh":
            raise UnauthorizedException("Invalid refresh token")
        
        email = data.get("sub")
        if not email:
            raise UnauthorizedException("Invalid refresh token")
        
        user = self.user_repository.get_by_email(email)
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or inactive")
        
        access_token = create_access_token({"sub": user.email})
        new_refresh_token = create_refresh_token({"sub": user.email})
        
        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
        }


    # def get_current_user(self, token: str) -> dict:
    #     data = decode_token(token)
        
    #     if not data:
    #         raise UnauthorizedException("Invalid token")
        
    #     email = data.get("sub")
    #     if not email:
    #         raise UnauthorizedException("Invalid token")
        
    #     user = self.user_repository.get_by_email(email)
    #     if not user or not user.is_active:
    #         raise UnauthorizedException("User not found or inactive")
        
    #     return user