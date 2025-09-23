from fastapi import Depends, Request
from sqlalchemy.orm import Session
from src.common.db.connection import get_db
from src.repositories.user import UserRepository
from src.common.exceptions.http_exceptions import UnauthorizedException


def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_email = getattr(request.state, "user_email", None)
    if not user_email:
        raise UnauthorizedException("User not authenticated")

    user_repository = UserRepository(db)

    user = user_repository.get_by_email(user_email)

    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return user