from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import json
from src.models.revision import Revision, GrammarCheck
from src.models.note import Note
from src.schemas.revision import RevisionCreate
from src.common.exceptions.http_exceptions import NotFoundException, ForbiddenException


class RevisionRepository:
    def __init__(self, db: Session):
        self.db = db


    def get_by_id(self, revision_id: int, user_id: int) -> Optional[Revision]:
        revision  = self.db.query(Revision).filter(Revision.id == revision_id).first()
        if not revision:
            return None
        
        # if user has access to the note?
        note = self.db.query(Note).filter(
            Note.id == revision.note_id,
            Note.deleted_at.is_(None),
            or_(Note.owner_id == user_id, Note.is_public == True)
        ).first()
        
        return revision if note else None


    def get_by_note_id(self, note_id: int, user_id: int, skip: int = 0, limit: int = 100) -> List[Revision]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.deleted_at.is_(None),
            or_(Note.owner_id == user_id, Note.is_public == True)
        ).first()
        
        if not note:
            raise NotFoundException("Note not found")
        
        return self.db.query(Revision).filter(
            Revision.note_id == note_id,
        ).order_by(Revision.created_at.desc()).offset(skip).limit(limit).all()


    def create(self, note_id: int, revision: RevisionCreate, user_id: int) -> Revision:
        
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.deleted_at.is_(None),
            Note.owner_id == user_id
        ).first()
        
        if not note:
            raise NotFoundException("Note not found")
        
        db_revision = Revision(
            note_id=note_id,
            content=revision.content 
        )
        
        self.db.add(db_revision)
        self.db.commit()
        self.db.refresh(db_revision)
        return db_revision


    def create_grammar_check(self, revision_id: int, issues: List[dict], user_id: int) -> GrammarCheck:
        revision = self.get_by_id(revision_id, user_id)
        if not revision:
            raise NotFoundException("Revision not found")
        
        db_grammar_check = GrammarCheck(
            revision_id=revision_id,
            issues=json.dumps(issues)
        )
        
        self.db.add(db_grammar_check)
        self.db.commit()
        self.db.refresh(db_grammar_check)
        return db_grammar_check


    def get_grammar_checks(self, revision_id: int, user_id: int) -> List[GrammarCheck]:
        revision = self.get_by_id(revision_id, user_id)
        if not revision:
            raise NotFoundException("Revision not found")
        
        return self.db.query(GrammarCheck).filter(
            GrammarCheck.revision_id == revision_id
        ).order_by(GrammarCheck.checked_at.desc()).all()