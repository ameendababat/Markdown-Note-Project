from sqlalchemy.orm import Session
from typing import Optional
from src.schemas.user import UserCreate, UserUpdate
from src.models.user import User
from src.utils.security import get_password_hash
from src.common.exceptions.http_exceptions import NotFoundException


class UserRepository:
    def __init__(self, db: Session):
        self.db = db


    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()


    def get_by_email(self, email: str) ->Optional[User]:
        return self.db.query(User).filter(User.email == email).first()


    def create(self, user: UserCreate) -> User:
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            hashed_password=hashed_password,
            full_name=user.full_name
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user


    def update(self, user_id: int, user_update: UserUpdate) -> User:
        db_user = self.get_by_id(user_id)
        if (not db_user):
            raise NotFoundException("User not found")
        if (user_update.full_name is not None):
            db_user.full_name = user_update.full_name
        if (user_update.password is not None):
            db_user.hashed_password = get_password_hash(user_update.password)
        
        self.db.commit()
        self.db.refresh(db_user)
        return db_user


    def delete(self, user_id: int) -> None:
        db_user = self.get_by_id(user_id)
        if (db_user is None):
            raise NotFoundException("User not found")
        db_user.is_active  = False
        self.db.commit()