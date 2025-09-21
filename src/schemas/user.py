from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class Userbase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(Userbase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    password: Optional[str] = None


class UserIndb(Userbase):
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime
    
    
    class Config:
        from_attributes = True
        


class UserResponse(UserIndb):
    pass

        
class Token(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str


class TokenData(BaseModel):
    email: Optional[str] = None