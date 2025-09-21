from fastapi import APIRouter, Depends, HTTPException, status, Query, Request, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from src.schemas.note import NoteCreate, NoteUpdate, NoteResponse, NoteListResponse
from src.schemas.revision import RevisionResponse
from src.repositories.note import NoteRepository
from src.repositories.revision import RevisionRepository
from src.services.note import NoteService
from src.services.auth import AuthService
from src.services.render import RenderService
from src.common.db.connection import get_db
from src.middleware.auth import AuthMiddleware
from src.dependencies.auth import get_current_user


router = APIRouter(prefix='/notes', tags=['notes'])

@router.get("", response_model=NoteListResponse)
async def get_notes(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    folder_id: Optional[int]  = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    revision_repository  = RevisionRepository(db)
    note_service  = NoteService(note_repository, revision_repository)
    
    notes = note_service.get_notes(current_user.id, skip, limit, folder_id, search)
    total = note_service.count_notes(current_user.id, folder_id, search)
    

    return NoteListResponse(notes=notes, total=total)


@router.get('/{note_id}', response_model=NoteResponse)
async def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    revision_repository  = RevisionRepository(db)
    note_service  = NoteService(note_repository, revision_repository)
    
    return note_service.get_note(note_id, current_user.id)


@router.post("/add_note", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    note: NoteCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    revision_repository  = RevisionRepository(db)
    note_service  = NoteService(note_repository, revision_repository)
    
    return note_service.create_note(note, current_user.id)


@router.put('/{note_id}', response_model=NoteResponse)
async def update_note(
    note_id: int,
    note_update: NoteUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    revision_repository  = RevisionRepository(db)
    note_service  = NoteService(note_repository, revision_repository)
    
    return note_service.update_note(note_id, note_update, current_user.id)


@router.delete('/{note_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    revision_repository  = RevisionRepository(db)
    note_service  = NoteService(note_repository, revision_repository)
    
    note_service.delete(note_id, current_user.id)
    return None


@router.get('/{note_id}/revisions', response_model=List[RevisionResponse])
async def get_note_revisions(
    note_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    revision_repository  = RevisionRepository(db)
    revisions = revision_repository.get_by_note_id(note_id, current_user.id, skip, limit)
    return revisions


@router.get('/{note_id}/render')
async def render_note(
    note_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    note_repository = NoteRepository(db)
    note = note_repository.get_by_id(note_id, current_user.id)
    
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    
    render_service = RenderService()
    response = Response()
    
    result = render_service.get_rendered_content(note.content, response, request)
    
    if result.get("cached"):
        return Response(status_code=status.HTTP_304_NOT_MODIFIED)
    
    return {"html": result["html"]}