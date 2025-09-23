from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .user import UserResponse
from .note import NoteResponse


class FolderBase(BaseModel):
    name: str
    parent_id: Optional[int] = None


class FolderCreate(FolderBase):
    pass


class FolderUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None


class FolderIndb(FolderBase):
    id: int
    owner_id: int
    created_at: Optional[datetime] = None 
    updated_at: Optional[datetime] = None


    class Config:
        from_attributes = True


class FolderResponse(FolderIndb):
    owner: UserResponse
    notes: List[NoteResponse] = Field(default_factory=list)
    subfolders: List['FolderResponse'] = Field(default_factory=list)


class FolderTreeResponse(BaseModel):
    folders: List[FolderResponse]