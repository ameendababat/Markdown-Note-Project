from sqlalchemy import Column, Integer, Text, ForeignKey, func, DateTime
from sqlalchemy.orm import relationship
from .base import Base


class Revision(Base):
    __tablename__ = "revisions"
    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)

    note = relationship("Note", back_populates="revisions")
    grammar_checks = relationship("GrammarCheck", back_populates="revision", cascade="all, delete-orphan")


class GrammarCheck(Base):
    __tablename__ = "grammar_checks"
    id = Column(Integer, primary_key=True, index=True)
    revision_id = Column(Integer, ForeignKey("revisions.id"), nullable=False)
    issues = Column(Text, nullable=True)
    checked_at = Column(DateTime, default=func.now(), nullable=False)

    revision = relationship("Revision", back_populates="grammar_checks")