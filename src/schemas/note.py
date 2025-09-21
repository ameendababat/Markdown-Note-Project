from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .user import UserResponse 

class NoteBase(BaseModel):
    title: str
    content: str
    is_public: bool = False
    folder_id: Optional[int] = None


class NoteCreate(NoteBase):
    tags: Optional[List[str]] = None


class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_public: Optional[bool] = None
    folder_id: Optional[int] = None
    tags: Optional[List[str]] = None
    
    
class NoteIndb(NoteBase):
    id: int
    owner_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    
    
    class Config:
        from_attributes = True


class NoteResponse(NoteIndb):
    tags: List[str] = []
    owner: UserResponse


class NoteListResponse(BaseModel):
    notes: List[NoteResponse]
    total: int
    
    
    class Config:
        from_attributes = True