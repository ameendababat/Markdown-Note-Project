from sqlalchemy import String, Integer, Column, Boolean, ForeignKey, Text, DateTime, func
from sqlalchemy.orm import relationship
from .base import Base


class Note(Base):
    __tablename__ = "notes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=True)
    content = Column(Text, nullable=False)
    is_public = Column(Boolean, nullable=False)
    deleted_at =Column(DateTime, nullable=True)
    owner_id =Column(Integer, ForeignKey("users.id"), nullable=False)
    folder_id = Column(Integer, ForeignKey("folders.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="notes")
    folder = relationship("Folder", back_populates="notes")
    revisions = relationship("Revision", back_populates="note", cascade="all, delete-orphan")
    tags = relationship("NoteTag", back_populates="note", cascade="all, delete-orphan")


class NoteTag(Base):
    __tablename__ = "note_tags"
    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    tag = Column(String, nullable=False)

    note = relationship("Note", back_populates="tags")