from typing import Optional, List
from src.repositories.note import NoteRepository
from src.repositories.revision import RevisionRepository
from src.schemas.revision import RevisionCreate
from src.schemas.note import NoteCreate, NoteUpdate, NoteResponse
from src.common.exceptions.http_exceptions import NotFoundException


class NoteService:
    def __init__(self, note_repository: NoteRepository, revision_repository: RevisionRepository):
        self.note_repository = note_repository
        self.revision_repository = revision_repository


    def get_note(self, note_id: int, user_id: int) -> NoteResponse:
        note = self.note_repository.get_by_id(note_id, user_id)
        if not note:
            raise NotFoundException("Note not found")
        
        tags = self.note_repository.get_tags(user_id, note_id)
        
        return NoteResponse(
            id=note.id,
            title=note.title,
            content=note.content,
            is_public=note.is_public,
            owner_id=note.owner_id,
            folder_id=note.folder_id,
            created_at=note.created_at,
            updated_at=note.updated_at,
            deleted_at=note.deleted_at,
            tags=[tage_name for tage_name in tags],
            owner=note.owner
        )


    def get_notes(self, user_id: int, skip: int = 0, limit: int = 100,
                    folder_id: Optional[int] = None, search: Optional[str] = None) -> List[NoteResponse]:
        
        notes = self.note_repository.get_all(user_id, skip, limit, folder_id, search)
        
        result = []
        for note in notes:
            tags = self.note_repository.get_tags(user_id, note.id)
            result.append(NoteResponse(
                id=note.id,
                title=note.title,
                content=note.content,
                is_public=note.is_public,
                owner_id=note.owner_id,
                folder_id=note.folder_id,
                created_at=note.created_at,
                updated_at=note.updated_at,
                deleted_at=note.deleted_at,
                tags=[tag_name for tag_name in tags],
                owner=note.owner
            ))
            
        return result


    def create_note(self, note: NoteCreate, user_id: int) -> NoteResponse:
        db_note = self.note_repository.create(note, user_id)
        
        # Create initial revision
        self.revision_repository.create(db_note.id, RevisionCreate(content=db_note.content), user_id)
        
        tags = self.note_repository.get_tags(user_id, db_note.id)
        
        return NoteResponse(
            id=db_note.id,
            title=db_note.title,
            content=db_note.content,
            is_public=db_note.is_public,
            owner_id=db_note.owner_id,
            folder_id=db_note.folder_id,
            created_at=db_note.created_at,
            updated_at=db_note.updated_at,
            deleted_at=db_note.deleted_at,
            tags=tags,
            owner=db_note.owner
        )


    def update_note(self, note_id: int, note_update: NoteUpdate, user_id: int) -> NoteResponse:
        db_note = self.note_repository.update(note_id, note_update, user_id)
        
        # Create revision if content changed
        if (note_update.content is not None):
            self.revision_repository.create(note_id, RevisionCreate(content=db_note.content), user_id)
            
        tags = self.note_repository.get_tags(user_id, note_id)
        
        return NoteResponse(
            id=db_note.id,
            title=db_note.title,
            content=db_note.content,
            is_public=db_note.is_public,
            owner_id=db_note.owner_id,
            folder_id=db_note.folder_id,
            created_at=db_note.created_at,
            updated_at=db_note.updated_at,
            deleted_at=db_note.deleted_at,
            tags=tags,
            owner=db_note.owner
        )


    def delete(self, note_id: int, user_id: int) -> None:
        self.note_repository.delete(user_id, note_id)


    def count_notes(self, user_id: int, folder_id: Optional[int] = None, search: Optional[str] = None):
        return self.note_repository.count_all(user_id, folder_id, search)