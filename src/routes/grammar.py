from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from src.schemas.revision import GrammarCheckRequest, GrammarCheckResponse, RevisionCreate
from src.repositories.revision import RevisionRepository
from src.services.grammar import GrammarService
from src.common.db.connection import get_db
from src.dependencies.auth import get_current_user
import json


router = APIRouter(prefix='/grammar', tags=['grammar'])

@router.post('/check', response_model=GrammarCheckResponse)
async def check_grammar(
    request: GrammarCheckRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    revision_repository = RevisionRepository(db)
    grammar_service = GrammarService()
    
    revision = revision_repository.get_by_id(request.revision_id, current_user.id)
    
    if not revision:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Revision not found"
        )
        
    def check_and_save_grammar():
        issues = grammar_service.check_grammar(revision.content)
        formatted_issues = grammar_service.format_grammar_issues(issues)
        revision_repository.create_grammar_check(request.revision_id, formatted_issues, current_user.id)
        
        
    background_tasks.add_task(check_and_save_grammar)
    
    return GrammarCheckResponse(
        id=0, 
        revision_id=request.revision_id,
        issues=[],
        checked_at=None
    )


@router.get("/checks/{revision_id}", response_model=List[GrammarCheckResponse])
async def get_grammar_checks(
    revision_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    revision_repository = RevisionRepository(db)
    checks = revision_repository.get_grammar_checks(revision_id, current_user.id)
    
    response = []
    for check in checks:
        issues = json.loads(check.issues) if check.issues else []
        response.append(GrammarCheckResponse(
            id=check.id,
            revision_id=check.revision_id,
            issues=issues,
            checked_at=check.checked_at
        ))
    return response


@router.post("/apply-fixes/{revision_id}")
async def apply_grammar_fixes(
    revision_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    revision_repository = RevisionRepository(db)
    grammar_service = GrammarService()
    
    revision = revision_repository.get_by_id(revision_id, current_user.id)
    if not revision:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Revision not found"
        )
        
    checks = revision_repository.get_grammar_checks(revision_id, current_user.id)
    
    if not checks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No grammar checks found for this revision"
        )
        
    latest_check = checks[0]
    
    issues = json.loads(latest_check.issues) if latest_check.issues  else []
    
    fixed_content = grammar_service.apply_fixes(revision.content, issues)
    
    new_revision = revision_repository.create(
        revision.note_id,
        RevisionCreate(content=fixed_content),
        current_user.id
    )
    
    return {"revision_id": new_revision.id, "fixed_content": fixed_content}