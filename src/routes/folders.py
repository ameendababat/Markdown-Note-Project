from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from src.schemas.folder import FolderCreate, FolderUpdate, FolderResponse, FolderTreeResponse
from src.repositories.folder import FolderRepository
from src.common.db.connection import get_db
from src.dependencies.auth import get_current_user


router = APIRouter(prefix="/folders", tags=["folders"])

@router.get("/", response_model=List[FolderResponse])
async def get_folders(
    parent_id: int = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    folders = folder_repo.get_all(current_user.id, parent_id)
    
    return folders


@router.get("/tree", response_model=FolderTreeResponse)
async def get_folder_tree(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    folders = folder_repo.get_tree(current_user.id)
    print("Tree response:", folders)
    return FolderTreeResponse(folders=folders)


@router.get("/{folder_id}", response_model=FolderResponse)
async def get_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    folder = folder_repo.get_by_id(folder_id, current_user.id)
    
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found")
    
    return folder


@router.post("", response_model=FolderResponse, status_code=status.HTTP_201_CREATED)
async def create_folder(
    folder: FolderCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    return folder_repo.create(folder, current_user.id)


@router.put("/{folder_id}", response_model=FolderResponse)
async def update_folder(
    folder_id: int,
    folder_update: FolderUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    folder = folder_repo.get_by_id(folder_id, current_user.id)
    
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found")
    
    return folder_repo.update(folder_id, folder_update, current_user.id)


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    folder_repo = FolderRepository(db)
    folder = folder_repo.get_by_id(folder_id, current_user.id)
    
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found")
    
    folder_repo.delete(folder_id, current_user.id)
    return None