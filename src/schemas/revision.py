from pydantic import BaseModel
from typing import List, Any
from datetime import datetime


class RevisionBase(BaseModel):
    content: str


class RevisionCreate(RevisionBase):
    pass


class RevisionInDB(RevisionBase):
    id: int
    note_id: int
    created_at: datetime
    
    
    class Config:
        from_attributes = True


class RevisionResponse(RevisionInDB):
    pass


class GrammarIssue(BaseModel):
    message: str
    short_message: str
    replacements: List[str]
    length: int
    offset: int


class GrammarCheckRequest(BaseModel):
    revision_id: int


class GrammarCheckResponse(BaseModel):
    id: int
    revision_id: int
    issues: List[dict[str, Any]]
    checked_at: datetime | None = None
    
    
    class Config:
        from_attributes = True