from sqlalchemy.orm import Session
from typing import Optional, List
from src.models.folder import Folder
from src.schemas.folder import FolderCreate, FolderUpdate
from src.common.exceptions.http_exceptions import NotFoundException, ForbiddenException


class FolderRepository:
    def __init__(self, db: Session):
        self.db = db


    def get_by_id(self, folder_id: int, user_id: int) ->Optional[Folder]:
        return self.db.query(Folder).filter(
            Folder.id == folder_id,
            Folder.owner_id == user_id
        ).first()


    def get_all(self, user_id: int, parent_id: Optional[int] = None) -> List[Folder]:
        query = self.db.query(Folder).filter(Folder.owner_id == user_id)
        
        if parent_id is None:
            query = query.filter(Folder.parent_id.is_(None))
        else:
            query = query.filter(Folder.parent_id == parent_id)
            
        return query.all()


    def get_tree(self, user_id: int, parent_id: Optional[int] = None) -> List[Folder]:
        folders = self.get_all(user_id, parent_id)
        
        for folder in folders:
            folder.subfolders = self.get_tree(user_id, folder.id)
        
        return folders


    def create(self, folder: FolderCreate, user_id: int) -> Folder:
        
        # check if parent folder exists and belong to user
        if folder.parent_id:
            parent_folder = self.get_by_id(folder.parent_id, user_id)
            if not parent_folder:
                raise NotFoundException("Parent folder not found")
        
        db_folder = Folder(
            name=folder.name,
            owner_id=user_id,
            parent_id=folder.parent_id
        )
        self.db.add(db_folder)
        self.db.commit()
        self.db.refresh(db_folder)
        return db_folder


    def update(self, folder_id: int, folder_update: FolderUpdate, user_id: int) -> Folder:
        db_folder =self.get_by_id(folder_id, user_id)
        if not db_folder:
            raise NotFoundException("Folder not found")
        
        if folder_update.name is not None:
            db_folder.name = folder_update.name
            
        if folder_update.parent_id is not None:
            if folder_update.parent_id:
                parent_folder = self.get_by_id(folder_update.parent_id, user_id)
                if not parent_folder:
                    raise NotFoundException("Parent folder not found")
                
                current_parent_id = folder_update.parent_id
                while current_parent_id:
                    if current_parent_id == folder_id:
                        raise ForbiddenException("Cannot create circular folder reference")
                    current_folder = self.get_by_id(current_parent_id, user_id)
                    current_parent_id = current_folder.parent_id if current_folder else None
            if folder_update.parent_id == 0:
                db_folder.parent_id = None
            else:        
                db_folder.parent_id = folder_update.parent_id
            
        self.db.commit()
        self.db.refresh(db_folder)
        return db_folder


    def delete(self, folder_id: int, user_id: int) -> None:
        db_folder = self.get_by_id(folder_id, user_id)
        if not db_folder:
            raise NotFoundException("Folder not found")
        
        if getattr(db_folder, "subfolders", None) or getattr(db_folder, "notes", None):
            raise ForbiddenException("Cannot delete folder that contains subfolders or notes")
        
        self.db.delete(db_folder)
        self.db.commit()