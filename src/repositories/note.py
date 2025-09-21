from fastapi import  HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from sqlalchemy import or_
from datetime import datetime
from src.models.note import Note, NoteTag
from src.models.folder import Folder
from src.schemas.note import NoteCreate, NoteUpdate
from src.common.exceptions.http_exceptions import NotFoundException, ForbiddenException


class NoteRepository:
    def __init__(self, db: Session):
        self.db = db


    def get_by_id(self, note_id: int, user_id: int) -> Optional[Note]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            or_(Note.owner_id == user_id, Note.is_public == True),
            Note.deleted_at.is_(None)
        ).first()
        return note


    def get_all(self, user_id: int, skip: int = 0, limit: int = 100, folder_id: Optional[int] = None, search: Optional[str] = None) -> List[Note]:
        query = self.db.query(Note).filter(
            or_(Note.owner_id == user_id, Note.is_public == True),
            Note.deleted_at.is_(None)
        )
        if folder_id is not None:
            query = query.filter(Note.folder_id == folder_id)
        
        if search:
            query = query.filter(
                or_(Note.title.ilike(f"%{search}%"), Note.content.ilike(f"%{search}%"))
            )

        return query.offset(skip).limit(limit).all()


    def count_all(self, user_id: int, folder_id: Optional[int] = None, search: Optional[str] = None) -> int:
        query = self.db.query(Note).filter(
            or_(Note.owner_id == user_id, Note.is_public == True),
            Note.deleted_at.is_(None)
        )
        if folder_id is not None:
            query = query.filter(Note.folder_id == folder_id)
        if search:
            query = query.filter(
                or_(Note.title.ilike(f"%{search}%"), Note.content.ilike(f"%{search}%"))
            )
        return query.count()


    def create(self, note: NoteCreate, user_id: int) -> Note:
        if note.folder_id:
            folder = self.db.query(Folder).filter(
                Folder.id == note.folder_id,
                Folder.owner_id == user_id
            ).first()
            if not folder:
                raise NotFoundException(f"Folder with id {note.folder_id} does not exist")

        db_note = Note(
            title=note.title,
            content=note.content,
            is_public=note.is_public,
            owner_id=user_id,
            folder_id=note.folder_id
        )
        self.db.add(db_note)
        self.db.flush([db_note])
        
        # addded tages
        if note.tags:
            for tag_name in note.tags:
                tag = NoteTag(note_id=db_note.id, tag=tag_name)
                self.db.add(tag)

        self.db.commit()
        self.db.refresh(db_note)
        return db_note


    def update(self, note_id: int, note_update: NoteUpdate, user_id: int) -> Note:
        db_note = self.get_by_id(note_id, user_id)
        if not db_note:
            raise NotFoundException("Note not found")
        
        if db_note.owner_id != user_id:
            raise ForbiddenException("Don't have permission to update this note")
        
        if note_update.title is not None:
            db_note.title = note_update.title
        if note_update.content is not None:
            db_note.content = note_update.content
        if note_update.is_public is not None:
            db_note.is_public = note_update.is_public
        if note_update.folder_id is not None:
            db_note.folder_id = note_update.folder_id
        
        # if note_update.folder_id is not None:
        #     if note_update.folder_id:
        #         folder = self.db.query(Folder).filter(
        #             Folder.id == note_update.folder_id,
        #             Folder.owner_id == user_id
        #         ).first()
        #         if not folder:
        #             raise NotFoundException("Folder not found")
        #     db_note.folder_id = note_update.folder_id

        # Update tags
        if note_update.tags is not None:
            self.db.query(NoteTag).filter(NoteTag.note_id == note_id).delete()
            for tag_name in note_update.tags:
                tag = NoteTag(note_id=db_note.id, tag=tag_name)
                self.db.add(tag)
        
        db_note.updated_at = datetime.utcnow()
    
        self.db.commit()
        self.db.refresh(db_note)
        return db_note


    def delete(self, user_id: int, note_id: int) -> None:
        db_note = self.get_by_id(note_id, user_id)
        if not db_note:
            raise NotFoundException("Note not found")
        
        if db_note.owner_id != user_id:
            raise ForbiddenException("Don't have permission to update this note")
        
        # Soft delete
        db_note.deleted_at = datetime.utcnow()
        self.db.commit()


    def get_tags(self, user_id: int, note_id: int) -> List[str]:
        db_note = self.get_by_id(note_id, user_id)
        if not db_note:
            raise NotFoundException("Note not found")
        
        if db_note.owner_id != user_id:
            raise ForbiddenException("Don't have permission to update this note")
        
        return [tag.tag  for tag in db_note.tags]